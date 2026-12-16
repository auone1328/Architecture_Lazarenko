from typing import Protocol
from uuid import UUID
from app.domain.models import AerialImage, Site


class ISpatialRepository(Protocol):
    """Интерфейс для сохранения и чтения метаданных участков и снимков"""
    async def save_site_and_image(self, site: Site, image: AerialImage) -> AerialImage: ...


class IStorageClient(Protocol):
    """Интерфейс для генерации ссылок загрузки в S3-хранилище"""
    async def generate_upload_url(self, site_id: UUID, filename: str) -> tuple[str, str]: ...


class ITaskQueuePublisher(Protocol):
    """Интерфейс для постановки задачи в очередь сегментации"""
    async def publish_segmentation_task(self, image_id: UUID, s3_key: str) -> None: ...