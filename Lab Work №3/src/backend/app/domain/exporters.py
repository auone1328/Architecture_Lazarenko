from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ExportArtifact:
    filename: str
    content_type: str
    payload: bytes


class BaseReportExporter(ABC):
    """Базовый контракт экспортёра отчётов (OCP/LSP)"""

    @abstractmethod
    def export(self, site_name: str, image_id: UUID, total_area_m2: float) -> ExportArtifact:
        """Возвращает готовый бинарный артефакт отчёта без выброса неожиданных исключений."""


class GeoJsonExporter(BaseReportExporter):
    def export(self, site_name: str, image_id: UUID, total_area_m2: float) -> ExportArtifact:
        geojson = (
            f'{{"type": "FeatureCollection", "properties": '
            f'{{"site": "{site_name}", "image_id": "{image_id}", "area_m2": {total_area_m2}}}, "features": []}}'
        )
        return ExportArtifact(
            filename=f"{image_id}.geojson",
            content_type="application/geo+json",
            payload=geojson.encode("utf-8"),
        )


class PdfReportExporter(BaseReportExporter):
    def export(self, site_name: str, image_id: UUID, total_area_m2: float) -> ExportArtifact:
        pdf_stub = f"%PDF-1.4\n% Отчёт по участку: {site_name}, площадь нарушений: {total_area_m2} м2".encode("utf-8")
        return ExportArtifact(
            filename=f"{image_id}.pdf",
            content_type="application/pdf",
            payload=pdf_stub,
        )