from datetime import datetime
from sqlalchemy import String, Integer, Boolean, DateTime, func, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    posts: Mapped[list["Post"]] = relationship("Post", back_populates="user", lazy="raise")

    __table_args__ = (
        Index("idx_users_active_created", "is_active", "created_at"),
    )