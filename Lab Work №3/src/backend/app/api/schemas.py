from datetime import date
from uuid import UUID
from pydantic import BaseModel, Field


class SiteImageUploadRequest(BaseModel):
    site_name: str = Field(..., min_length=2, max_length=255, examples=["Куст скважин №14 (Кунгурский р-н)"])
    latitude: float = Field(..., examples=[57.4321])
    longitude: float = Field(..., examples=[56.9482])
    description: str | None = Field(default=None, examples=["Участок с карстовыми воронками"])
    capture_date: date = Field(..., examples=["2026-07-15"])
    filename: str = Field(..., examples=["ortho_2026_07_15.tif"])
    file_size_bytes: int = Field(..., examples=[245_000_000])


class ImageUploadResponse(BaseModel):
    site_id: UUID
    image_id: UUID
    s3_key: str
    presigned_upload_url: str
    processing_status: str