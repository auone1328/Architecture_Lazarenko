from uuid import UUID, uuid4
from fastapi import APIRouter, Depends, HTTPException, status
from app.api.schemas import ImageUploadResponse, SiteImageUploadRequest
from app.application.monitoring_service import MonitoringService
from app.domain.models import InvalidFileException

router = APIRouter(prefix="/api/v1/sites", tags=["Sites & Imagery"])


def get_monitoring_service() -> MonitoringService:
    raise NotImplementedError("Dependency override is configured in main.py")


@router.post(
    "/images",
    response_model=ImageUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="UC-01 [FR-01]: Создание карточки участка и регистрация аэрофотоснимка",
)
async def create_site_and_upload_image(
    payload: SiteImageUploadRequest,
    service: MonitoringService = Depends(get_monitoring_service),
) -> ImageUploadResponse:
    demo_ecologist_id: UUID = uuid4()
    try:
        site, image, presigned_url = await service.register_site_and_image(
            site_name=payload.site_name,
            latitude=payload.latitude,
            longitude=payload.longitude,
            description=payload.description,
            capture_date=payload.capture_date,
            filename=payload.filename,
            file_size_bytes=payload.file_size_bytes,
            user_id=demo_ecologist_id,
        )
    except (InvalidFileException, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return ImageUploadResponse(
        site_id=site.id,
        image_id=image.id,
        s3_key=image.s3_key,
        presigned_upload_url=presigned_url,
        processing_status=image.processing_status.value,
    )