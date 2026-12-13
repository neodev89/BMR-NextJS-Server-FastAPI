from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.crud.sessions_crud import get_login_session_user_to_db
from app.api.crud.sessions_crud import update_session_token
from app.api.crud.registered_crud import update_registered_user
from app.api.crud.user_value_crud import update_user_value

from app.api.services.create_token_session import (
    create_token_session_user,
    get_expires_at_ms,
)
from app.models.model import SessionsModel, SessionDataRawToken

from app.utils.verify_session_token import verify_session_token

from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import EmailStr


async def append_new_token_user(
    email: EmailStr,
    db: AsyncSession,
) -> SessionDataRawToken | None:

    email_user = email.strip()

    session_user = await get_login_session_user_to_db(email_user, db)
    if not session_user:
        return None

    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    last_session_user: SessionsModel = session_user[-1]
    raw_token, token_hash = await create_token_session_user()
    ADD_TIME: int = 1000 * 60 * 10
    new_expires_at_ms = get_expires_at_ms(ttl_ms=ADD_TIME)

    # Se la scadenza è ancora nel futuro rispetto a now_ms, riutilizza la sessione corrente
    if (
        last_session_user.expires_at is not None
        and int(last_session_user.expires_at) > now_ms
    ):
        return None

    print(
        f"Paragono la data di adesso {now_ms} con la nuova scadenza del token {new_expires_at_ms}"
    )

    updated = await update_session_token(
        db=db,
        email=last_session_user.email,
        old_id=last_session_user.id,
        new_token_hash=token_hash,
        new_expires_at_ms=new_expires_at_ms,
    )

    update_register = await update_registered_user(
        email=email_user, token=token_hash, db=db
    )

    update_user_val = await update_user_value(email=email_user, token=token_hash, db=db)

    if not updated and not update_register and not update_user_val:
        return None

    return SessionDataRawToken(
        id=last_session_user.id,
        email=last_session_user.email,
        raw_token=raw_token,
        user_id=last_session_user.user_id,
        expires_at=new_expires_at_ms,
    )
