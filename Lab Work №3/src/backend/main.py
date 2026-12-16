import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import Depends, FastAPI
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.api.site_controller import get_monitoring_service, router as site_router
from app.application.monitoring_service import MonitoringService
from app.domain.geo_service import GeoAnalysisService
from app.infrastructure.broker import RabbitMQTaskPublisher
from app.infrastructure.db_models import Base
from app.infrastructure.repository import SpatialRepository
from app.infrastructure.storage import MinioStorageClient

logging.basicConfig(level=logging.INFO)

DATABASE_URL = "sqlite+aiosqlite:///./gis_monitoring.db"
engine = create_async_engine(DATABASE_URL, echo=False)
async_session_factory = async_sessionmaker(engine, expire_on_commit=False)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title="ГИС мониторинга механогенеза и нафтогалогенеза (Backend API)",
    version="1.0.0",
    lifespan=lifespan,
)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session


def build_monitoring_service(session: AsyncSession = Depends(get_db_session)) -> MonitoringService:
    return MonitoringService(
        geo_service=GeoAnalysisService(),
        repository=SpatialRepository(session=session),
        storage_client=MinioStorageClient(endpoint_url="http://localhost:9000"),
        queue_publisher=RabbitMQTaskPublisher(routing_key="segmentation_tasks"),
    )


app.dependency_overrides[get_monitoring_service] = build_monitoring_service
app.include_router(site_router)