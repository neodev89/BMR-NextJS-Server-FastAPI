from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.crud.sessions_crud import get_login_session_user_to_db
from app.api.crud.sessions_crud import update_session_token
from app.api.crud.registered_crud import update_registered_user

from app.api.services.create_token_session import (
    create_token_session_user,
    get_session_expiry,
)
from app.models.model import SessionsModel

from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import EmailStr


async def append_new_token_user(
    email: EmailStr,
    db: AsyncSession,
) -> SessionsModel | None:

    email_user = email.strip()

    session_user = await get_login_session_user_to_db(email_user, db)
    if not session_user:
        return None

    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    last_session_user: SessionsModel = session_user[-1]

    # Se la scadenza è ancora nel futuro rispetto a now_ms, riutilizza la sessione corrente
    if (
        last_session_user.expires_at is not None
        and int(last_session_user.expires_at) > now_ms
    ):
        return last_session_user

    _, token_hash = await create_token_session_user()
    new_expires_at_ms = get_session_expiry(minutes=1)
    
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
    
    if updated & update_register:
        return SessionsModel(
            id=last_session_user.id,
            email=last_session_user.email,
            token_hash=token_hash,
            user_id=last_session_user.user_id,
            expires_at=new_expires_at_ms,
        )

    return None
