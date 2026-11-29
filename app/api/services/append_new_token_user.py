from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.services.create_token_session import create_token_session_user
from app.models.model import Sessions as SessionPy


async def append_new_token_user(
    session_user: SessionPy | None,
    db: AsyncSession,
) -> SessionPy | None:
    if session_user is None:
        return None

    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)

    # Se esiste già una scadenza ed è ancora nel futuro, mantieni la sessione attuale
    if session_user.expires_at is not None and int(session_user.expires_at) > now_ms:
        return session_user

    _, token_hash = await create_token_session_user()
    new_expires_at_ms = int(
        (datetime.now(timezone.utc) + timedelta(days=1)).timestamp() * 1000
    )

    update_database = await update_session_token(
        db=db,
        email=session_user.email,
        old_id=session_user.id,
        new_token_hash=token_hash,
        new_expires_at_ms=new_expires_at_ms,
    )

    if update_database:
        return SessionsPy(
            id=session_user.id,
            email=session_user.email,
            token_hash=token_hash,
            user_id=session_user.user_id,
            expires_at=new_expires_at_ms,
        )

    return None
