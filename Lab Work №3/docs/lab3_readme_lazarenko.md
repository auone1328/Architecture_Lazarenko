# Лабораторная работа №3. Принципы проектирования на уровне методов и классов

## Титульный блок

| Поле | Значение |
|---|---|
| **Учащийся** | Лазаренко Александр Сергеевич |
| **Группа** | РИС-23-2 |
| **Вариант** | Диплом. Разработка приложения для выявления участков механогенеза и нафтогалогенеза на месторождении углеводородов в карстовом районе Пермской области по аэрофотоснимкам |
| **Ссылка на работу №1** | [Отчёт по ЛР №1](<../../Lab%20Work%20№1/docs/lab1_readme_lazarenko.md>) |
| **Ссылка на работу №2** | [Отчёт по ЛР №2](<../../Lab%20Work%20№2/docs/lab2_readme_lazarenko.md>) |
| **Хранилище** | https://github.com/auone1328/Architecture_Lazarenko |
| **Выбранный вариант использования** | UC-01 [FR-01] Создание карточки места и загрузка аэрофотоснимка |

**Тема:** Использование принципов проектирования на уровне методов и классов.

**Цель:** Получить опыт проектирования и реализации модулей с использованием принципов KISS, YAGNI, DRY, SOLID и др.

---

## Краткое описание выбранного варианта использования

Для проектирования и программной реализации выбран сценарий **UC-01 [FR-01] "Создание карточки места и загрузка аэрофотоснимка"** (включающий подтребование `FR-01.1` по ведению истории съёмок и инициирующий асинхронную автосегментацию `UC-02 [FR-02]`). Данный сценарий является центральной точкой входа данных в систему и затрагивает все архитектурные слои контейнера `Backend API`: приём и валидацию метаданных снимка (форматы GeoTIFF, JPEG, PNG до 1 ГБ), генерацию временной ссылки для прямой загрузки растра в объектное хранилище MinIO (S3), сохранение записи об участке и снимке в пространственную БД, а также постановку задачи в брокер сообщений RabbitMQ для фоновой нейросетевой обработки.

---

## Оглавление

1. [Диаграмма контейнеров](#1-диаграмма-контейнеров)
2. [Диаграмма компонентов](#2-диаграмма-компонентов)
3. [Диаграмма последовательности](#3-диаграмма-последовательности)
4. [Модель базы данных](#4-модель-базы-данных)
5. [Применение основных принципов разработки](#5-применение-основных-принципов-разработки)
6. [Дополнительные принципы разработки](#6-дополнительные-принципы-разработки)

---

## 1. Диаграмма контейнеров

На диаграмме контейнеров (уровень C4-L2 из ЛР №2) представлена общая контейнерная архитектура ГИС. Для детализации на уровне классов и программного кода выделен контейнер **`Backend API` (Python 3.12 + FastAPI)**, взаимодействующий с клиентским веб-приложением (`Web Application`), базой данных (`Spatial Database`), объектным хранилищем (`Object Storage / MinIO`) и брокером сообщений (`Message Broker / RabbitMQ`).

![Диаграмма контейнеров](./02-containers.png)

**Детализируемый контейнер:** `Backend API` (`Container: Web API / Python 3.12, FastAPI`).

---

## 2. Диаграмма компонентов

На диаграмме компонентов (уровень C4-L3 из ЛР №2) представлена внутренняя структура контейнера `Backend API`. В реализации сквозного среза сценария `UC-01` задействованы компоненты всех слоёв: API-контроллер, прикладной сервис, доменный сервис, репозиторий БД и интеграционные адаптеры для S3 и брокера сообщений.

![Диаграмма компонентов](./03-components-api.png)

| № | Компонент | Роль | Функциональное требование | Файл с кодом |
|---|---|---|---|---|
| 1 | `Site & Imagery Controller` | Controller (API Layer) | FR-01, FR-01.1 | `src/backend/app/api/site_controller.py` |
| 2 | `MonitoringService` | Application Service | FR-01, FR-01.1, FR-02 | `src/backend/app/application/monitoring_service.py` |
| 3 | `GeoAnalysisService` | Domain Service | FR-01, FR-05 | `src/backend/app/domain/geo_service.py` |
| 4 | `ReportExporter` (`GeoJson` / `Pdf`) | Domain / Export | FR-07 | `src/backend/app/domain/exporters.py` |
| 5 | `SpatialRepository` | Repository | FR-01, FR-01.1 | `src/backend/app/infrastructure/repository.py` |
| 6 | `MinioStorageClient` (`StorageClient`) | Integration Adapter (S3) | FR-01 | `src/backend/app/infrastructure/storage.py` |
| 7 | `RabbitMQTaskPublisher` (`TaskQueuePublisher`) | Event Publisher (AMQP) | FR-02 | `src/backend/app/infrastructure/broker.py` |

---

## 3. Диаграмма последовательности

На диаграмме последовательности (исходный код зафиксирован в [`/src/sequence.puml`](../src/sequence.puml)) показан полный жизненный цикл выполнения запроса по сценарию **UC-01 [FR-01]** с использованием действительных компонентов модели C4.

![Диаграмма последовательности](./sequence.png)

**Пояснения к сценарию:**

1. Пользователь (`SH-01` или `SH-03`) заполняет карточку участка и выбирает аэрофотоснимок в `Web Application`, после чего фронтенд отправляет метаданные снимка на `Site & Imagery Controller` (`POST /api/v1/sites/images`).
2. Контроллер передаёт управление в `MonitoringService`, который обращается к доменному сервису `GeoAnalysisService` для проверки формата файла (GeoTIFF, JPEG, PNG) и размера (<= 1 ГБ). В точке ветвления **`alt`** при нарушении ограничений выбрасывается ошибка `InvalidFileException`, и клиенту возвращается `HTTP 400 Bad Request`.
3. При успешной валидации `MonitoringService` запрашивает через `StorageClient` временную подписанную ссылку (`presigned_url`) в `MinIO S3`, сохраняет метаданные участка и снимка в `PostgreSQL + PostGIS` через `SpatialRepository` и публикует событие `SegmentationTaskEvent` в `RabbitMQ` через `TaskQueuePublisher`.
4. Клиенту возвращается ответ `HTTP 201 Created` с `presigned_url`, по которому `Web Application` потоково загружает бинарный файл снимка напрямую в `MinIO S3` (`HTTPS PUT`), не нагружая оперативную память `Backend API`. В соответствии с асинхронной архитектурой из ЛР №2, после публикации события в `RabbitMQ` фоновый контейнер `ML Segmentation Worker` независимо считывает задачу и выполняет нейросетевую сегментацию (`FR-02`).

---

## 4. Модель базы данных

Модель базы данных спроектирована в виде ER-диаграммы в нотации **Crow's Foot** (исходный код зафиксирован в [`src/db-classes.puml`](../src/db-classes.puml)) и включает 6 сущностей, обеспечивающих хранение всех данных предметной области.

![Базы данных](./db-classes.png)

**Пояснения:**

База данных состоит из шести связанных сущностей: `users` (учётные записи и роли доступа `FR-08`), `sites` (карточки исследуемых участков с географическими координатами и агрегированными флагами наличия нарушений для быстрой фильтрации по `FR-06.2`), `aerial_images` (хронологический архив снимков участка `FR-01.1` с уникальным объектным ключом `s3_key` в MinIO), `violation_polygons` (векторные контуры провалов и засолений с площадью в м2 по `FR-02`, `FR-04`, `FR-05`), `contour_notes` (полевые заметки экологов `FR-09`) и `export_reports` (реестр выгруженных отчётов `FR-07`). Один участок (`sites`) связан со снимками (`aerial_images`) кратностью `1..*`, поскольку карточка места создаётся вместе с первым снимком. Снимок связан с контурами нарушений (`violation_polygons`) кратностью `0..*`, что позволяет хранить снимки со статусом "Нарушений не выявлено" (`0` контуров).

---

## 5. Применение основных принципов разработки

Сквозной срез реализации сценария `UC-01` размещён в каталоге [`src/backend/`](../src/backend/) (стек: Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2).

### 5.1 KISS — «делай проще»

**Где:** `src/backend/app/domain/geo_service.py` (`GeoAnalysisService.validate_image_file`).

```python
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
            f"Размер файла ({file_size_bytes} байт) должен быть больше 0 и не превышать 1 ГБ."
        )
    ext = filename.rsplit(".", maxsplit=1)[-1].lower() if "." in filename else ""
    if ext not in self.ALLOWED_EXTENSIONS:
        raise InvalidFileException(f"Неподдерживаемый формат '{ext}'.")
    return self.ALLOWED_EXTENSIONS[ext]
```

**Что даёт:** Первичная валидация файла выполняется простым поиском по словарю и проверкой размера без подключения тяжёлых библиотек (`GDAL`/`Rasterio`) в `Backend API` - глубокий анализ растра делегирован фоновому `ML Segmentation Worker`.

### 5.2 YAGNI — «не понадобится — не делай»

**Где:** `src/backend/app/domain/models.py` (`Site`, `AerialImage`) и `src/backend/app/api/site_controller.py`.

```python
@dataclass
class Site:
    name: str
    latitude: float
    longitude: float
    created_by: UUID  # Передаём ID автора вместо реализации полной подсистемы пользователей
```

**Что даёт:** При реализации сквозного среза сценария `UC-01` сознательно не создавались модели ролей, хеширование паролей и генерация JWT-токенов (относящиеся к отдельному сценарию `UC-08`), а также не добавлялась мультиязычность (согласно допущению `A-01`), что избавило проект от преждевременного усложнения.

### 5.3 DRY — «не повторяйся»

**Где:** `src/backend/app/infrastructure/db_models.py` (`TimestampMixin`).

```python
class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

class SiteORM(Base, TimestampMixin):
    __tablename__ = "sites"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    # ...
```

**Что даёт:** Единое описание служебных полей временных меток вынесено в базовую примесь `TimestampMixin`, что устраняет дублирование конфигураций колонок в ORM-моделях и упрощает их изменение.

### 5.4 SRP — принцип единственной ответственности

**Где:** `src/backend/app/api/site_controller.py`, `src/backend/app/application/monitoring_service.py`, `src/backend/app/domain/geo_service.py`, `src/backend/app/infrastructure/repository.py`.

```python
# MonitoringService отвечает только за координацию шагов сценария UC-01
self._geo_service.validate_coordinates(latitude, longitude)
image_format = self._geo_service.validate_image_file(filename, file_size_bytes)
presigned_url, s3_key = await self._storage_client.generate_upload_url(site.id, filename)
saved_image = await self._repository.save_site_and_image(site, image)
await self._queue_publisher.publish_segmentation_task(saved_image.id, saved_image.s3_key)
```

**Что даёт:** Каждый класс имеет ровно одну причину для изменения: контроллер отвечает только за HTTP и статус-коды, `GeoAnalysisService` - за правила предметной области, `SpatialRepository` - за SQL-запросы, а `MonitoringService` - за порядок выполнения шагов бизнес-сценария.

### 5.5 OCP — принцип открытости/закрытости

**Где:** `src/backend/app/domain/exporters.py` (`BaseReportExporter`, `GeoJsonExporter`, `PdfReportExporter`).

```python
class BaseReportExporter(ABC):
    @abstractmethod
    def export(self, site_name: str, image_id: UUID, total_area_m2: float) -> ExportArtifact:
        pass

class GeoJsonExporter(BaseReportExporter):
    def export(self, site_name: str, image_id: UUID, total_area_m2: float) -> ExportArtifact: ...

class PdfReportExporter(BaseReportExporter):
    def export(self, site_name: str, image_id: UUID, total_area_m2: float) -> ExportArtifact: ...
```

**Что даёт:** Модуль экспорта отчётов (`FR-07`) открыт для расширения (можно добавить экспорт в `Shapefile` или `KML` путём создания нового подкласса), но закрыт для модификации существующих классов и клиентского кода выгрузки.

### 5.6 LSP — принцип подстановки Барбары Лисков

**Где:** `src/backend/app/domain/exporters.py` (`BaseReportExporter` и его наследники).

```python
def build_export_file(exporter: BaseReportExporter, site_name: str, image_id: UUID, area: float) -> ExportArtifact:
    # Функция работает с базовым типом и корректно принимает любого наследника
    return exporter.export(site_name, image_id, area)
```

**Что даёт:** Наследники `GeoJsonExporter` и `PdfReportExporter` не сужают входные условия и не нарушают тип возвращаемого значения (`ExportArtifact`), поэтому любой из них может безопасно подставляться вместо `BaseReportExporter` без проверки конкретного типа объекта.

### 5.7 ISP — принцип разделения интерфейсов

**Где:** `src/backend/app/application/interfaces.py` (`ISpatialRepository`, `IStorageClient`, `ITaskQueuePublisher`).

```python
class ISpatialRepository(Protocol):
    async def save_site_and_image(self, site: Site, image: AerialImage) -> AerialImage: ...

class IStorageClient(Protocol):
    async def generate_upload_url(self, site_id: UUID, filename: str) -> tuple[str, str]: ...

class ITaskQueuePublisher(Protocol):
    async def publish_segmentation_task(self, image_id: UUID, s3_key: str) -> None: ...
```

**Что даёт:** Инфраструктурные контракты разделены на три узких интерфейса по ролям (БД, объектное хранилище, брокер очередей). Компоненты зависят только от нужных им методов, что облегчает поддержку и написание изолированных unit-тестов.

### 5.8 DIP — принцип инверсии зависимостей

**Где:** `src/backend/app/application/monitoring_service.py` и `src/backend/main.py` (`build_monitoring_service`).

```python
class MonitoringService:
    def __init__(
        self,
        geo_service: GeoAnalysisService,
        repository: ISpatialRepository,
        storage_client: IStorageClient,
        queue_publisher: ITaskQueuePublisher,
    ) -> None:
        self._repository = repository
        self._storage_client = storage_client
        self._queue_publisher = queue_publisher
```

**Что даёт:** Слой бизнес-логики (`MonitoringService`) не зависит от конкретных библиотек хранения данных и очередей (`SQLAlchemy`, `MinIO`, `RabbitMQ`), а зависит только от абстракций (`Protocol`). Конкретные реализации связываются в точке сборки `main.py` через механизм внедрения зависимостей (`Depends`).

---

## 6. Дополнительные принципы разработки

### 6.1 BDUF — масштабное проектирование прежде всего

**Что это:** Подход, при котором архитектура, схемы данных и все интерфейсы системы детально проектируются и фиксируются до написания первой строчки рабочего кода.
**Применимость в проекте:** В проекте выполнены базовое проектирование требований (ЛР №1), архитектуры C4 (ЛР №2) и модели данных, однако полное следование BDUF нецелесообразно, так как алгоритмы предобработки растров и постобработки масок U-Net требуют уточнения в ходе экспериментов на реальных снимках месторождений Пермского края.
**Заключение:** **отклоняется** (в строгом виде), потому что жёсткая фиксация всех деталей до начала разработки затормозила бы выполнение ВКР при уточнении требований со стороны экологов ПГНИУ, применяется итеративное проектирование.

### 6.2 SoC — разделение ответственности

**Что это:** Принцип декомпозиции программной системы на независимые модули и слои, каждый из которых решает отдельную задачу и минимально пересекается с остальными.
**Применимость в проекте:** Является ключевым принципом архитектуры системы как на уровне контейнеров (выделение `Web Application`, `Backend API` и фонового `ML Segmentation Worker`), так и на уровне классов внутри `Backend API` (разделение на слои `API`, `Application`, `Domain` и `Infrastructure`).
**Заключение:** **применяется**, так как это позволяет независимо разрабатывать, масштабировать и тестировать нейросетевой модуль сегментации (PyTorch/GDAL) и клиент-серверную веб-часть (FastAPI/React).

### 6.3 MVP — минимально жизнеспособный продукт

**Что это:** Версия продукта с минимальным набором ключевых функций, достаточным для решения основной задачи пользователя и проверки востребованности системы.
**Применимость в проекте:** Требования приоритета **Must** из ЛР №1 определяют границы MVP: загрузка снимка (`FR-01`), автоматическая сегментация (`FR-02`), просмотр на карте (`FR-03`, `FR-06`), ручная правка контуров (`FR-04`), расчёт площади (`FR-05`) и выгрузка отчёта (`FR-07`), тогда как сравнение снимков за разные даты (`FR-01.2`, Should) и полевые заметки (`FR-09`, Could) отложены на последующие итерации.
**Заключение:** **применяется**, потому что выпуск базового конвейера "снимок -> сегментация -> площадь -> PDF/GeoJSON" позволяет как можно раньше передать систему экологам ПГНИУ для тестирования в рамках дипломного проекта.

### 6.4 PoC — доказательство концепции

**Что это:** Небольшой прототип или эксперимент, создаваемый для проверки технической реализуемости ключевой идеи или алгоритма до построения полноценной системы.
**Применимость в проекте:** Основной технический риск проекта - достижение требуемой точности сегментации участков механогенеза и нафтогалогенеза (`IoU >= 0.70` согласно `NFR-03`) на реальных аэрофотоснимках карстовых районов Пермского края. Проверка модели U-Net на тестовой выборке бесснежного периода (май-сентябрь) выполняется в виде отдельного исследовательского прототипа до интеграции нейросети в `ML Segmentation Worker`.
**Заключение:** **применяется**, так как без экспериментального подтверждения качества распознавания на реальных снимках с БПЛА разработка остальной инфраструктуры ГИС не имеет практического смысла.