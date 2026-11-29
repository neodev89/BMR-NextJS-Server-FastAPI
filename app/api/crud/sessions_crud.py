from sqlalchemy import update, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, values
from urllib.parse import unquote
from app.models_db.sessions import Sessions
from app.models.model import Sessions as SessionPy
from urllib.parse import unquote

async def get_login_session_user_to_db(email: str, db: AsyncSession) -> Sessions | None:
    if not email or not email.strip():
        return None
    
    email_user = unquote(email).lower().strip()
    
    stmt = select(Sessions).where(Sessions.email == email)
    res = await db.execute(stmt)
    source = res.scalar_one_or_none()

    if source is None:
        return None

    return SessionsPy(
        id=source["id"],
        email=source["email"],
        token_hash=source["token_hash"],
        user_id=source["user_id"],
        expires_at=source["expires_at"]
    )


async def update_session_token(
    db: AsyncSession,
    email: str,
    old_id: str,
    new_token_hash: str,
    new_expires_at_ms: int,
) -> bool:
    if not email or not email.strip():
        return None
    
    email_user = unquote(email).lower().strip()
    
    stmt = (
        update(Sessions)
        .where(and_(Sessions.email == email_user, Sessions.id == old_id))
        .values(
            token_hash=new_token_hash,
            expires_at=new_expires_at_ms,
        )
    )
    result = await db.execute(stmt)
    await db.commit()
    return (result.rowcount or 0) > 0
