from sqlalchemy import (
    update, 
    and_,
    select,
    insert,
    values
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.model import UserModel
from app.models_db.users import User

from typing import Any
from pydantic import EmailStr

async def get_registered_user(
    email: EmailStr,
    db: AsyncSession
) -> UserModel | None:
    
    email_user = email.strip()
    
    stmt = (
        select(User).where(User.user_name == email_user)
    )
    res = await db.execute(stmt)
    source = res.scalar_one_to_none()
    
    if not source:
        return None
    
    parsed = UserModel.model_validate(source)
    if not parsed:
        return None
    
    return parsed

async def update_registered_user(
    email: EmailStr,
    token: str,
    db: AsyncSession
) -> UserModel | None:
    
    email_user = email.strip()
    
    stmt = (
        update(User)
        .where(User.user_name == email_user)
        .values(
            token=token
        )
    )
    res = await db.execute(stmt)
    source = res.scalar_one_or_none()
    await db.commit()
    
    parsed = UserModel.model_validate(source)
    if not parsed:
        return None
    return parsed
    