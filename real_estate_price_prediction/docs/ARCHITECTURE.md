# Архитектура проекта

## Назначение
Система принимает характеристики квартиры и возвращает ориентировочную оценку стоимости. Модель должна обучаться на проверенных данных объявлений по Оренбургу; до этого API не выдаёт фиктивную цену.

## Компоненты
- Web-клиент — форма ввода параметров квартиры и отображение результата.
- FastAPI — валидация входных данных, обращение к модели и публикация события.
- ML-модуль — обработка признаков и регрессионная модель.
- PostgreSQL/PostGIS — хранение объявлений, координат и событий.
- Flyway — версионирование схемы БД.
- Listener — отдельный процесс, подписанный на уведомления PostgreSQL.

## Схема компонентов
```mermaid
flowchart LR
    U[Пользователь] --> WEB[Веб-интерфейс]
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

## Последовательность запроса
```mermaid
sequenceDiagram
    actor User as Пользователь
    participant Web as Web UI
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

## Ограничения
LISTEN/NOTIFY — механизм уведомлений, а не полноценная очередь. События сохраняются в таблице, а уведомление используется как сигнал. Географический прямоугольник в pipeline является предварительным фильтром и должен быть заменён полигоном границы города для итогового исследования.
