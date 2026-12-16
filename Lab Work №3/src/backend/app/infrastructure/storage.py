from uuid import UUID


class MinioStorageClient:
    """Реализация IStorageClient для объектного хранилища S3 / MinIO"""

    def __init__(self, endpoint_url: str, bucket_name: str = "aerial-imagery") -> None:
        self._endpoint_url = endpoint_url.rstrip("/")
        self._bucket_name = bucket_name

    async def generate_upload_url(self, site_id: UUID, filename: str) -> tuple[str, str]:
        s3_key = f"sites/{site_id}/{filename}"
        presigned_url = f"{self._endpoint_url}/{self._bucket_name}/{s3_key}?X-Amz-Signature=demo_token"
        return presigned_url, s3_key