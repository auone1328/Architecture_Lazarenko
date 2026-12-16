from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum
from uuid import UUID, uuid4


class ImageFormat(str, Enum):
    GEOTIFF = "GEOTIFF"
    JPEG = "JPEG"
    PNG = "PNG"


class ProcessingStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class InvalidFileException(Exception):
    """Исключение при нарушении ограничений формата или размера снимка (FR-01)"""

@dataclass
class Site:
    name: str
    latitude: float
    longitude: float
    created_by: UUID
    description: str | None = None
    has_mechanogenesis: bool = False
    has_naphtohalogenesis: bool = False
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class AerialImage:
    site_id: UUID
    uploaded_by: UUID
    capture_date: date
    file_format: ImageFormat
    file_size_bytes: int
    s3_key: str
    processing_status: ProcessingStatus = ProcessingStatus.PENDING
    total_violation_area_m2: float = 0.0
    id: UUID = field(default_factory=uuid4)
    uploaded_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))