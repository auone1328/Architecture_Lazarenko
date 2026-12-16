from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.models import AerialImage, Site
from app.infrastructure.db_models import AerialImageORM, SiteORM


class SpatialRepository:
    """Реализация ISpatialRepository поверх SQLAlchemy AsyncSession"""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save_site_and_image(self, site: Site, image: AerialImage) -> AerialImage:
        site_orm = SiteORM(
            id=site.id,
            created_by=site.created_by,
            name=site.name,
            latitude=site.latitude,
            longitude=site.longitude,
            description=site.description,
            has_mechanogenesis=site.has_mechanogenesis,
            has_naphtohalogenesis=site.has_naphtohalogenesis,
            created_at=site.created_at,
        )
        image_orm = AerialImageORM(
            id=image.id,
            site_id=image.site_id,
            uploaded_by=image.uploaded_by,
            capture_date=image.capture_date,
            file_format=image.file_format.value,
            file_size_bytes=image.file_size_bytes,
            s3_key=image.s3_key,
            processing_status=image.processing_status.value,
            total_violation_area_m2=image.total_violation_area_m2,
            uploaded_at=image.uploaded_at,
        )
        self._session.add_all([site_orm, image_orm])
        await self._session.commit()
        return image