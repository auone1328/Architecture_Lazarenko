from .models import ImageFormat, InvalidFileException


class GeoAnalysisService:
    """Доменный сервис: правила валидации снимков и геопространственных расчётов (FR-01, FR-05)"""

    MAX_FILE_SIZE_BYTES = 1 * 1024 * 1024 * 1024
    ALLOWED_EXTENSIONS = {
        "tif": ImageFormat.GEOTIFF,
        "tiff": ImageFormat.GEOTIFF,
        "jpg": ImageFormat.JPEG,
        "jpeg": ImageFormat.JPEG,
        "png": ImageFormat.PNG,
    }

    def validate_image_file(self, filename: str, file_size_bytes: int) -> ImageFormat:
        if file_size_bytes <= 0 or file_size_bytes > self.MAX_FILE_SIZE_BYTES:
            raise InvalidFileException(
                f"Размер файла ({file_size_bytes} байт) должен быть больше 0, но не превышать 1 ГБ."
            )

        ext = filename.rsplit(".", maxsplit=1)[-1].lower() if "." in filename else ""
        if ext not in self.ALLOWED_EXTENSIONS:
            raise InvalidFileException(
                f"Неподдерживаемый формат '{ext}'. Разрешены: GeoTIFF, JPEG, PNG."
            )

        return self.ALLOWED_EXTENSIONS[ext]

    def validate_coordinates(self, latitude: float, longitude: float) -> None:
        if not (-90.0 <= latitude <= 90.0 and -180.0 <= longitude <= 180.0):
            raise ValueError("Некорректные географические координаты участка.")