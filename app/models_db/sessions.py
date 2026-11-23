import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import String, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class Sessions(Base):
    __tablename__ = "sessions"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String, nullable=False)
    token_hash: Mapped[str] = mapped_column(String)
    user_id: Mapped[str] = mapped_column(String, nullable=False)
    expires_at: Mapped[Numeric] = mapped_column(Numeric, nullable=True)

    user: Mapped["User"] = relationship(back_populates="sessions")