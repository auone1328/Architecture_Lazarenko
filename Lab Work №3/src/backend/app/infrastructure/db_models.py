from datetime import date, datetime
from uuid import UUID
from sqlalchemy import BigInteger, Boolean, Date, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


# DRY: общая часть для первичных ключей и временных меток
class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class SiteORM(Base, TimestampMixin):
    __tablename__ = "sites"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    created_by: Mapped[UUID] = mapped_column(nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    has_mechanogenesis: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    has_naphtohalogenesis: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class AerialImageORM(Base):
    __tablename__ = "aerial_images"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    site_id: Mapped[UUID] = mapped_column(ForeignKey("sites.id"), nullable=False)
    uploaded_by: Mapped[UUID] = mapped_column(nullable=False)
    capture_date: Mapped[date] = mapped_column(Date, nullable=False)
    file_format: Mapped[str] = mapped_column(String(10), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    s3_key: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    processing_status: Mapped[str] = mapped_column(String(20), nullable=False)
    total_violation_area_m2: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)