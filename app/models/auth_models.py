from app.db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String,Boolean,DateTime,func,ForeignKey
from sqlalchemy import Enum as SQLEnum
from datetime import datetime
from app.schemas.auth_schema import UserRole

class User(Base):
    __tablename__ = "users"
    id:Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name:Mapped[str] = mapped_column(String(50), nullable=False)
    email:Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    hashed_password:Mapped[str] = mapped_column(String, nullable=True)
    role:Mapped[str] = mapped_column(SQLEnum(UserRole),default=UserRole.USER)
    is_active:Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified:Mapped[bool] = mapped_column(Boolean, default=False)
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    last_login:Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    refresh_tokens:Mapped[list["RefreshToken"]]= relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    id:Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id:Mapped[int] = mapped_column(ForeignKey("users.id"))
    token:Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    expires_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    is_revoked:Mapped[bool] = mapped_column(Boolean, default=False)
    device_info:Mapped[str] = mapped_column(String(255), nullable=True)
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    last_used_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    ip_address:Mapped[str] = mapped_column(String(45), nullable=True)
    # relationships
    user:Mapped["User"] = relationship("User", back_populates="refresh_tokens")