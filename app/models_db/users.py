from sqlalchemy import Integer, String, Numeric, TIMESTAMP, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase, relationship
from app.core.database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "registered_bmr_table"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False
    )
    user_name: Mapped[str] = mapped_column(String, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    token: Mapped[str] = mapped_column(String, nullable=False)
    
    sessions: Mapped[list["Sessions"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
