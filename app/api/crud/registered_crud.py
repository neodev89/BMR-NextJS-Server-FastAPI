from sqlalchemy import update, and_, select, insert, values
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.model import UserModel
from app.models_db.users import User

from typing import Any
from pydantic import EmailStr


async def get_registered_user(email: EmailStr, db: AsyncSession) -> UserModel | None:

    email_user = email.strip()

    stmt = select(User).where(User.user_name == email_user)
    res = await db.execute(stmt)
    source = res.scalar_one_or_none()

    if not source:
        return None

    return source


async def update_registered_user(
    email: EmailStr, token: str, db: AsyncSession
) -> UserModel | None:
    try:
        email_user = email.strip().lower()

        stmt = (
            update(User)
            .where(User.user_name == email_user)
            .values(token=token)
            .returning(User)
        )
        res = await db.execute(stmt)
        source = res.scalar_one_or_none()
        await db.commit()

        return source
    except Exception as e:
        try:
            await db.rollback()
        except Exception as rollback_err:
            print(f"Errore durante il rollback: {rollback_err}")
        print(f"Errore nell'update {e}")
        return None
