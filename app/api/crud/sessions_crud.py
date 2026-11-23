from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, value
from urllib.parse import unquote
from app.models_db.sessions import Sessions

async def get_login_session_user_to_db(
    db: AsyncSession,
    email: str
) -> Sessions | None:
    
    stmt = (
        select(Sessions)
        .where(Sessions.email == email)
    )
    res = await db.execute(stmt)
    source = res.all()

    if source is None:
        return None
    
    return Sessions(
        id=source["id"],
        token_hash=source["token_hash"],
        user_id=source["user_id"],
        expires_at=source["created_at"] | None
    )
