from sqlalchemy import String, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class Sessions(Base):
    __tablename__ = "sessions"
    
    id: Mapped[str] = mapped_column(
        String, 
        ForeignKey("registered_bmr_table.id", ondelete="cascade"),
        primary_key=True
    )
    email: Mapped[str] = mapped_column(String, nullable=False)
    token_hash: Mapped[str] = mapped_column(String)
    user_id: Mapped[str] = mapped_column(String, nullable=False)
    expires_at: Mapped[Numeric] = mapped_column(Numeric, nullable=True)

    user: Mapped["User"] = relationship(back_populates="sessions")