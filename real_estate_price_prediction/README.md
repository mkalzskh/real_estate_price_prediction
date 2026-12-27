# Прогнозирование стоимости недвижимости (Оренбург)

Учебный backend-сервис и pipeline для ориентировочного прогнозирования стоимости квартир в Оренбурге с использованием методов машинного обучения и пространственного анализа.

Пользователь передаёт характеристики объекта и сегмент рынка (вторичный / новостройка). Система формирует прогноз на основе признаков квартиры и географических признаков (расстояния до объектов инфраструктуры). Источники объявлений — Avito и Домклик (только законно полученные выгрузки/API). Геоданные — OpenStreetMap.

Декомпозиция проекта и статус лабораторных работ №1–5:  
[docs/decomposition.md](docs/decomposition.md)

---

## Возможности

- REST API на FastAPI (Swagger/OpenAPI);
- хранение объявлений и событий прогноза в PostgreSQL + PostGIS;
- миграции схемы через **Flyway**;
- асинхронные уведомления: API делает `NOTIFY prediction_events`, отдельный процесс `listener` делает `LISTEN`;
- pipeline подготовки данных и обучения регрессионных моделей;
- валидация входных данных через Pydantic;
- документация и схемы Mermaid в Markdown.

---

## Стек

| Слой | Технология |
|------|------------|
| Язык | Python 3.11+ |
| Web | FastAPI + Uvicorn |
| БД | PostgreSQL 16 + PostGIS |
| Миграции | Flyway |
| Драйвер | psycopg 3 |
| ML | scikit-learn, pandas, joblib |
| Валидация | Pydantic v2 |
| Уведомления | PostgreSQL LISTEN/NOTIFY |
| Контейнеризация | Docker Compose |

---

## Структура проекта

```
real_estate_price_prediction/
├── backend/
│   └── main.py              # FastAPI: /health, /predict + NOTIFY
├── listener/
│   └── worker.py            # отдельный процесс LISTEN prediction_events
├── data_pipeline/
│   ├── preprocessing.py     # очистка и нормализация объявлений
│   └── build_dataset.py     # сборка единого датасета
├── ml/
│   ├── train.py             # обучение и оценка моделей
│   └── make_demo_data.py    # искусственные данные для проверки кода
├── db/migration/
│   ├── V1__init_schema.sql  # PostGIS + listings
│   └── V2__add_prediction_events.sql
├── docs/
│   ├── decomposition.md     # декомпозиция + статус ЛР 1–5
│   ├── ARCHITECTURE.md      # архитектура и Mermaid
│   ├── DEPLOYMENT.md        # развёртывание
│   ├── USER_GUIDE.md        # руководство пользователя
│   └── GITLAB_ISSUES.csv    # экспорт задач для трекера
├── data/raw/avito/          # положите сюда CSV/XLSX (законно)
├── data/raw/domclick/
├── tests/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## Архитектура системы

```mermaid
flowchart LR
    U[Пользователь] --> WEB[Веб-интерфейс / Swagger]
    WEB --> API[FastAPI]
    API --> ML[ML-модель]
    API --> DB[(PostgreSQL + PostGIS)]
    API -->|NOTIFY| L[Listener: LISTEN]
    L --> DB
    F[Flyway migrations] --> DB
    D[Avito / Домклик exports] --> P[Python data pipeline]
    O[OpenStreetMap] --> P
    P --> DB
```

## Последовательность запроса на прогноз

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant Web as Web UI / Swagger
    participant API as FastAPI
    participant Model as ML-модель
    participant DB as PostgreSQL
    participant Worker as Listener
    User->>Web: Вводит параметры квартиры
    Web->>API: POST /predict
    API->>Model: Подготовка признаков и predict
    Model-->>API: Оценка стоимости
    API->>DB: Сохранение события
    API->>DB: NOTIFY prediction_events
    DB-->>Worker: Уведомление
    API-->>Web: Результат прогноза
    Worker->>DB: Обработка события / обновление статуса
```

## Схема базы данных

```mermaid
erDiagram
    LISTINGS {
        bigint id PK
        varchar source
        varchar source_listing_id
        numeric price
        numeric area
        smallint rooms
        smallint floor
        smallint total_floors
        numeric kitchen_area
        smallint year_built
        varchar market_segment
        geography location "Point 4326"
        timestamptz published_at
        timestamptz collected_at
        text listing_url
    }
    PREDICTION_EVENTS {
        bigint id PK
        uuid event_id UK
        jsonb payload
        varchar status
        timestamptz created_at
        timestamptz processed_at
    }
```

---

## Важно о данных

В репозитории **нет** выгрузок Avito или Домклик.  
Положите законно полученные CSV/XLSX в `data/raw/avito/` и `data/raw/domclick/`.  
Не обходите CAPTCHA, ограничения доступа и технические блокировки.

Заголовки исходных колонок могут отличаться — настройте `COLUMN_MAP` в `data_pipeline/preprocessing.py`.

Для проверки кода без реальных данных:

```bash
python -m ml.make_demo_data
```

Демонстрационные записи **искусственные** и не отражают реальные цены рынка.

---

## Развёртывание (Docker)

Требуется Docker Desktop / Docker Engine + Docker Compose.

```bash
cp .env.example .env
docker compose up --build -d
docker compose logs -f api listener
```

- API + Swagger: http://localhost:8000/docs  
- Health: http://localhost:8000/health  

Flyway применяется автоматически сервисом `migrate` при старте compose.

Остановка:

```bash
docker compose down
# с удалением томов БД (осторожно):
docker compose down -v
```

---

## Локальный запуск (без Docker для ML-части)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python -m ml.make_demo_data          # демо-данные
python -m data_pipeline.build_dataset
python -m ml.train                   # появится artifacts/price_model.joblib
```

Для полного стека (API + listener + БД) удобнее Docker.

---

## Руководство пользователя (кратко)

1. Откройте http://localhost:8000/docs  
2. Выберите `POST /predict`  
3. Укажите параметры:

```json
{
  "area": 52.4,
  "rooms": 2,
  "floor": 5,
  "total_floors": 9,
  "kitchen_area": 9.0,
  "year_built": 2005,
  "market_segment": "secondary",
  "latitude": 51.768,
  "longitude": 55.096
}
```

4. Отправьте запрос.  
5. API зарегистрирует событие и отправит `NOTIFY`. В логах `listener` появится событие.

Пока обученная на реальных данных модель не подключена, API возвращает статус `model_not_configured` — это сделано намеренно, чтобы не выдавать выдуманную цену.

---

## API

| Метод | Путь | Назначение |
|-------|------|------------|
| GET | `/health` | Проверка работоспособности |
| POST | `/predict` | Создать событие прогноза (и NOTIFY) |

---

## Как устроены уведомления

1. Backend сохраняет событие в таблицу `prediction_events` и вызывает `pg_notify('prediction_events', payload)`.
2. При `COMMIT` PostgreSQL рассылает уведомление всем активным `LISTEN`-подписчикам.
3. `listener/worker.py` работает в режиме `autocommit`, подписывается на канал и печатает события (с переподключением при обрыве).
4. `LISTEN/NOTIFY` — сигнал, а не надёжная очередь. Полные данные хранятся в таблице.

---

## Лабораторные работы

| № | Задание | Статус | Где смотреть |
|---|---------|--------|--------------|
| 1–2 | Декомпозиция проекта и оценка трудозатрат | ✅ | `docs/decomposition.md`, Word-отчёт, `GITLAB_ISSUES.csv` |
| 3 | Система миграции БД (Flyway) | ✅ | `db/migration/`, сервис `migrate` в compose |
| 4 | Асинхронное взаимодействие (PG LISTEN/NOTIFY) | ✅ | `backend/main.py`, `listener/worker.py` |
| 5 | Документация Markdown + ≥2 схемы Mermaid | ✅ | этот README, `docs/ARCHITECTURE.md` |
| 6 | Хранилище секретов (HashiCorp Vault) | ✅ | `backend/vault.py`, `vault/init.sh`, сервисы `vault` / `vault-init` |
| 7 | ABAC (≥3 роли, ≥3 атрибута, политики вне кода) | ✅ | `abac_app/` — отдельный стенд на порту 8001 |

Подробный разбор и доказательства: [docs/decomposition.md](docs/decomposition.md)

---

## Ограничения и этика

- Прогноз ориентировочный и не является рыночной оценкой для финансовых решений.
- Данные собираются только разрешёнными способами.
- Географический фильтр в pipeline — предварительный; для итогового исследования границы города лучше задавать полигоном.


---

## ЛР6. HashiCorp Vault

Параметры подключения к PostgreSQL **не** хранятся в `.env` приложения.  
При старте `api` и `listener` читают секрет `secret/data/realestate/db` из Vault (KV v2).

```bash
cp .env.example .env   # DB_PASSWORD и VAULT_DEV_TOKEN
docker compose up --build -d
docker compose logs -f api listener
```

- `vault` — dev-сервер;
- `vault-init` — кладёт секрет и выпускает токен с политикой только на чтение;
- токен монтируется в `/tokens/reader` (read-only).

Учебный режим: содержимое Vault теряется при перезапуске контейнера.  
Повторная инициализация: `docker compose down` и снова `up`.

---

## ЛР7. ABAC (отдельный стенд)

```bash
cd abac_app
docker compose up -d --build
```

UI: http://127.0.0.1:8001/  

Политики и атрибуты сотрудников/заявок — в `abac_app/app/catalog.json`  
(смена отдела без изменения Python-кода). Подробности: [abac_app/README.md](abac_app/README.md).
