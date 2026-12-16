import logging
from uuid import UUID

logger = logging.getLogger("gis.broker")


class RabbitMQTaskPublisher:
    """Реализация ITaskQueuePublisher для публикации задач сегментации по AMQP"""

    def __init__(self, routing_key: str = "segmentation_tasks") -> None:
        self._routing_key = routing_key

    async def publish_segmentation_task(self, image_id: UUID, s3_key: str) -> None:
        # Вместо aio_pika channel.default_exchange.publish(...)
        logger.info(
            "AMQP [%s] -> Отправлена задача сегментации: image_id=%s, s3_key=%s",
            self._routing_key,
            image_id,
            s3_key,
        )