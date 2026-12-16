from datetime import date
from uuid import UUID
from app.application.interfaces import ISpatialRepository, IStorageClient, ITaskQueuePublisher
from app.domain.geo_service import GeoAnalysisService
from app.domain.models import AerialImage, Site


class MonitoringService:
    """Application Service: оркестрация сценария UC-01 [FR-01, FR-01.1, FR-02]"""

    def __init__(
        self,
        geo_service: GeoAnalysisService,
        repository: ISpatialRepository,
        storage_client: IStorageClient,
        queue_publisher: ITaskQueuePublisher,
    ) -> None:
        self._geo_service = geo_service
        self._repository = repository
        self._storage_client = storage_client
        self._queue_publisher = queue_publisher

    async def register_site_and_image(
        self,
        site_name: str,
        latitude: float,
        longitude: float,
        description: str | None,
        capture_date: date,
        filename: str,
        file_size_bytes: int,
        user_id: UUID,
    ) -> tuple[Site, AerialImage, str]:
        # Доменная валидация координат и файла снимка
        self._geo_service.validate_coordinates(latitude, longitude)
        image_format = self._geo_service.validate_image_file(filename, file_size_bytes)

        # Создание сущностей предметной области
        site = Site(
            name=site_name,
            latitude=latitude,
            longitude=longitude,
            description=description,
            created_by=user_id,
        )

        # Получение S3-ключа и presigned URL для прямой загрузки
        presigned_url, s3_key = await self._storage_client.generate_upload_url(site.id, filename)

        image = AerialImage(
            site_id=site.id,
            uploaded_by=user_id,
            capture_date=capture_date,
            file_format=image_format,
            file_size_bytes=file_size_bytes,
            s3_key=s3_key,
        )

        # Сохранение метаданных в БД и отправка задачи в очередь ML-воркеру
        saved_image = await self._repository.save_site_and_image(site, image)
        await self._queue_publisher.publish_segmentation_task(saved_image.id, saved_image.s3_key)

        return site, saved_image, presigned_url