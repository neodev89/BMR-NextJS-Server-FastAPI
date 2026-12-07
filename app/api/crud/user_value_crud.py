from sqlalchemy import update, select, insert, values, and_
from sqlalchemy.ext.asyncio import AsyncSession

from pydantic import EmailStr

from app.models_db.user_value import UserValue
from app.models_db.sessions import Sessions
from app.models.model import UserValueModel


async def get_user_value(
    email: EmailStr, db: AsyncSession
) -> UserValue | None:
    try:
        if not email or not email.strip():
            return None
        email_user = email.strip().lower()
        stmt = select(UserValue).where(
            and_(
                UserValue.user_name == email_user,
                UserValue.token_user == Sessions.token_hash,
            )
        )

        res = await db.execute(stmt)
        source = res.scalar_one_or_none()
        
        if source is None:
            return None
        
        return source
    
    except Exception as e:
        raise None


async def update_user_value(
    email: EmailStr,
    token: str,
    db: AsyncSession
) -> bool:
    try:
        if not email or not email.strip():
            return False
        
        if not token:
            return False
        
        stmt = (
            update(UserValue)
            .where(
                UserValue.user_name == email_user,
            )
            .value(
                token_user=token
            )
        )
        res = await db.execute(stmt)
        await db.commit()
        return (res.rowCount or 0) > 0
    
    except Exception as e:
        return False
