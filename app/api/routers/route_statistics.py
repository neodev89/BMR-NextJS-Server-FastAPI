from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import EmailStr
from app.models.model import (
    UserNotFoundError,
    EmptyBmrListError,
    ResponseAPI,
    StatisticUser,
)
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from urllib.parse import unquote
from app.utils.json_resp import create_json_responses
from app.api.services.statistic_service import process_and_save_statistic

routes = APIRouter(prefix="/api", tags=["statistics"])


@routes.get(
    "/statistic-for-user-review",
    response_model=ResponseAPI[StatisticUser],
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Utente non trovato o Storico BMR assente"
        }
    },
)
async def statistic_for_user_review(
    email: EmailStr,
    db: AsyncSession = Depends(get_db),
) -> ResponseAPI[StatisticUser]:
    normalized_email = str(email).strip().lower()

    try:
        statistic_data, message = await process_and_save_statistic(
            db=db,
            email=normalized_email,
        )
        if not statistic_data:
            payload_err = ResponseAPI[None](
                success=False,
                message=message,
                data=None,
                status=status.HTTP_404_NOT_FOUND
            )
            return create_json_responses(payload=payload_err)
        
        payload = ResponseAPI[StatisticUser](
            success=True,
            message=message,
            data=statistic_data,
            status=status.HTTP_200_OK,
        )
        return create_json_responses(payload=payload)

    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utente non trovato",
        ) from exc
    except EmptyBmrListError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Storico BMR assente",
        ) from exc




def render_pdf(html: str) -> bytes:
    return HTML(string=html).write_pdf()


@routes.post("/stat-pdf")
async def stat_pdf(stat: StatisticUser):

    new_statistic = PDFStatisticData(
        token=stat.token,
        email=stat.email,
        name=stat.name,
        list_weight=replace_dec_separator(stat.list_weight),
        list_height=replace_dec_separator(stat.list_height),
        list_age=stat.list_age,
        list_activity=stat.list_activity,
        list_bmr=replace_dec_separator(stat.list_bmr),
        average_weight=replace_dec_separator(stat.average_weight),
        average_height=replace_dec_separator(stat.average_height),
        average_age=stat.average_age,
        average_activity=stat.average_activity,
        average_bmr=replace_dec_separator(stat.average_bmr),
        creations_date=format_italian_date(stat.creations_date),
        list_order=stat.list_order,
    )

    template = env.get_template("bmr_template.html")
    stat.list_order = list(range(len(new_statistic.list_bmr)))
    html = template.render(stat=new_statistic)

    # WeasyPrint è sincrono → lo spostiamo in threadpool
    pdf_bytes = await asyncio.to_thread(render_pdf, html)

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": "inline; filename=bmr_statistiche.pdf"},
    )


@routes.get("/export-statistic-for-user/csv")
async def download_statistic_csv(email: str, db: AsyncSession = Depends(get_db)):
    try:
        # Controllo se l'email è None o una stringa vuota
        if not email or not email.strip():
            return ResponseAPI[None](
                success=False,
                message="Email non definita",
                data=None,
                status=400,
            )

        email_user = unquote(email).strip().lower()

        records = await get_all_statistic_user(db, email_user)

        if not records:
            return ResponseAPI[None](
                success=False,
                message="Nessun utente corrispondente alla mail",
                data=None,
                status=404,
            )

        csv_service_def = await csv_process_service(
            records=records, email_user=email_user
        )
        if not csv_service_def:
            return ResponseAPI[None](
                success=False,
                message="il CSV non è stato creato!",
                data=None,
                status=400,
            )

        return StreamingResponse(
            iter([csv_service_def.output.getvalue()]),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={csv_service_def.filename}"
            },
        )

    except Exception as e:
        return ResponseAPI[Any](
            success=False,
            message=f"API Fallita a causa dell'errore {e}",
            data=None,
            status=500,
        )


@routes.post("/send-statistic-pdf")
async def send_statistic_user_pdf(stat_user: StatisticUser):
    try:
        # 1. Genera il PDF in memoria e prepara il dizionario per Resend tramite il servizio
        params = await creation_email(stat_user, resend_from=resend_from)

        # 2. Invia effettivamente l'email tramite l'SDK di Resend
        email_response = resend.Emails.send(params)
        print(
            "✅ Email inviata con successo! Risposta grezza di Resend:", email_response
        )

        # 3. Restituisci la risposta di successo al client
        return ResponseAPI[dict](
            success=True,
            message="Report BMR generato e inviato via email con successo!",
            data={"resend_response": email_response},
            status=200,
        )

    except Exception as e:
        print(f"❌ Errore critico durante l'invio: {str(e)}")
        return ResponseAPI[None](
            success=False,
            message=f"Invio API fallito a causa di: {str(e)}",
            data=None,
            status=500,
        )
