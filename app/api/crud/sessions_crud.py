from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_, delete
from app.models_db.sessions import Sessions
from app.models.model import SessionsModel
from urllib.parse import unquote
from pydantic import EmailStr


async def get_login_session_user_to_db(
    email: EmailStr, db: AsyncSession
) -> list[Sessions] | None:
    if not email or not email.strip():
        return None

    email_user = str(email).strip().lower()
    stmt = select(Sessions).where(Sessions.email == email_user)
    res = await db.execute(stmt)
    source = list(res.scalars().all())

    if len(source) == 0:
        return None

    return source


async def update_session_token(
    db: AsyncSession,
    email: EmailStr,
    old_id: str,
    new_token_hash: str,
    new_expires_at_ms: int,
) -> bool:
    try:
        if not email or not email.strip():
            return False

        email_user = email.strip().lower()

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

    except Exception as e:
        try:
            await db.rollback()
        except Exception as rollback_err:
            print(f"Errore durante il rollback: {rollback_err}")
        print(f"Errore nell'update {e}")
        return False
    
async def delete_session_token(
    email: EmailStr,
    id: str,
    db: AsyncSession
) -> bool:
    try:
        if not email or not str(email).strip() or not id or not str(id).strip():
            return False  # o None, se mantieni -> None
    
        clean_email = str(email).strip().lower() if email else ""
        clean_id = str(session_id).strip() if session_id else ""
        
        stmt = (
            delete(Sessions)
            .where(and_(Sessions.email == email_user, Sessions.id == str(id)))
            .returning(Sessions)
        )
        
        res = await db.execute(stmt)
        delete_rows = list(res.scalars().all())
        await db.commit()
        return len(deleted_rows) > 0
    
    except Exception as e:
        try:
            await db.rollback()
        except Exception as rollback_err:
            print(f"Errore durante il rollback: {rollback_err}")
        print(f"Errore nella cancellazione sessione: {e}")
        return False
