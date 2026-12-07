# qui le routes per gestire le API utente
from fastapi import (
    APIRouter, 
    Body, 
    Response, 
    status, 
    HTTPException, 
    Depends,
    Body
)
from fastapi.responses import StreamingResponse, JSONResponse
import resend
import csv
import io
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.model import (
    ResponseAPI,
    UserModel,
    SessionsModel,
    SessionTokenUser,
    UserValueModel,
    JoinedUserTabModel,
    StatisticUser,
    PDFStatisticData,
    LoginUser,
)
from app.models_db.user_value import UserValue
from app.models_db.users import User
from app.models_db.statistic_users import StatisticUserMapped
from app.utils.hash_pw import hash_password, verify_password
from app.core.database import get_db
from sqlalchemy import select
from urllib.parse import unquote
import hashlib
from typing import Any
from datetime import datetime, timezone

from app.utils.response_example import make_response_example
from app.utils.statistic_words import (
    statistic_words,
    statistic_number,
    statistic_number_average,
    statistic_age_average,
)
from app.utils.calculate_statistic import calculate_user_statistics
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML
import io
import os
import asyncio
from app.api.services.statistic_service import process_and_save_statistic
from app.api.services.csv_service import csv_process_service
from app.api.crud.statistic_crud import (
    get_last_user_statistic,
    get_all_statistic_user,
    get_user_values_with_name
)
from app.api.services.append_new_token_user import append_new_token_user
from app.api.services.create_token_session import create_token_session_user
from app.api.services.append_new_token_user import append_new_token_user
from app.api.services.replace_dec_separator import replace_dec_separator
from app.api.services.format_date import format_italian_date

from app.utils.json_resp import create_json_responses
from app.utils.response_example import make_response_example

from app.api.services.send_pdf_email import creation_email
from collections import Counter
from dotenv import load_dotenv
from pathlib import Path
from pydantic import EmailStr

# Trova la cartella corrente del file in cui ti trovi
current_file_dir = Path(__file__).resolve().parent
print(f"ci troviamo nella rotta {current_file_dir}")

# Se questo codice è in /app/api/routes/file.py, dobbiamo salire di 3 livelli per arrivare alla root,
# oppure se è nel main.py alla root basta .parent
# Usiamo un metodo robusto che cerca il file .env risalendo le cartelle:
env_path = current_file_dir
while env_path != env_path.parent:
    if (env_path / ".env").exists():
        env_path = env_path / ".env"
        break
    env_path = env_path.parent

print(f"la rotta parent è {env_path.parent}")
print(f"la rotta Resend nelle env è {env_path}")

# 2. Carica esplicitamente il .env trovato
load_dotenv(dotenv_path=env_path)
resend_from = os.environ.get("RESEND_FROM")

# 3. Test immediato per verificare se ora lo legge
print("✅ RESEND_FROM caricato correttamente:", resend_from)

# Test immediato per vedere se ora lo legge
print("DEBUG RESEND_FROM:", resend_from)

routes = APIRouter(prefix="/api", tags=["user-token"])

env = Environment(loader=FileSystemLoader("templates"))
resend.api_key = os.environ.get("RESEND_KEY")


@routes.post(
    "/login-new-token-user",
    response_model=ResponseAPI[list[SessionsModel] | str | None],
    responses={
        **make_response_example(
            success=False,
            message="Parametro email non passato o corrotto!",
            data=SessionsModel(
                id="0",
                email="",
                token_hash="",
                user_id="",
                expires_at=1
            ),
            statusRes=201,
        ),
        **make_response_example(
            success=False,
            message="Parametro email non passato o corrotto!",
            data=None,
            statusRes=404,
        ),
        **make_response_example(
            success=False,
            message="Attenzione! Il parametro passato dal client presenta errori critici",
            data=None,
            statusRes=422,
        ),
        **make_response_example(
            success=False,
            message="Errore nel server al momento della richiesta",
            data=None,
            statusRes=500
        ),
    }
)
async def login_new_token_user(
    user: LoginUser = Body(embed=True), 
    db: AsyncSession = Depends(get_db)
):
    try:
        email = user.user_name.strip()
        print(f"EMAIL UTENTE INSERITA: {email}")
        records = await append_new_token_user(email=email, db=db)
        print(f"Cosa ritorna il record generato? {records}")

        if records is None:
            payload = ResponseAPI[None](
                success=False,
                message="Records non trovato!",
                data=None,
                status=404
            )
            print(f"L'errore generato deriva dal payload {payload}")
            return create_json_responses(payload)
        
        payload_res = ResponseAPI[SessionsModel](
            success=True,
            message="Sessione utente confermata!" ,
            data=SessionsModel.model_validate(records),
            status=201  
        )
        payload_prova = ResponseAPI[str](
            success=True,
            message="Sessione utente confermata!" ,
            data="Prova",
            status=201  
        )
        return create_json_responses(payload=payload_res)
    
    except Exception as e:
        payload = ResponseAPI[Any](
            success=False,
            message="Chiamata API Fallita!",
            data=str(e),
            status=500
        )
        return create_json_responses(payload=payload)


@routes.post(
    "/login-session-user",
    response_model=ResponseAPI[SessionTokenUser | str | None],
)
async def login_session_user(db: AsyncSession = Depends(get_db)):
    try:
        # Se invece la funzione è async:
        raw_token, token_hash = await create_token_session_user()
        if not raw_token and not token_hash:
            payload = ResponseAPI[None](
                success=False,
                message="Token offuscato non generato!",
                data=None,
                status=400,
            )
            return create_json_responses(payload)
        
        new_session = SessionTokenUser(
            raw=raw_token, 
            hash=token_hash
        )
        
        payload = ResponseAPI[SessionTokenUser](
            success=True,
            message="Token oscurato generato!",
            data=new_session,
            status=200
        )        
        return create_json_responses(payload)

    except Exception as e:
        return ResponseAPI[str](
            success=False, 
            message=f"API Fallita per errore {str(e)}", 
            data=str(e), 
            status=500
        )


