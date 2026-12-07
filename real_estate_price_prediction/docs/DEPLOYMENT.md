# Инструкция по развёртыванию

## Требования
- Docker Desktop с Docker Compose;
- Python 3.11+ для локального запуска pipeline;
- законно полученные файлы CSV/XLSX для обучения на реальном рынке.

## Запуск
1. Скопируйте `.env.example` в `.env`.
2. Выполните `docker compose up --build -d`.
3. Посмотрите журналы: `docker compose logs -f api listener`.
4. Откройте `http://localhost:8000/docs`.
5. Проверьте `GET /health`.

Flyway запускается отдельным сервисом и применяет SQL-файлы из `db/migration`.

## Подготовка данных
Разместите файлы CSV/XLSX в `data/raw/avito/` и `data/raw/domclick/`. Проверьте заголовки и при необходимости измените `COLUMN_MAP` в `data_pipeline/preprocessing.py`. Запустите:
`python -m data_pipeline.build_dataset`

Для демонстрации pipeline без реальных выгрузок:
`python ml/make_demo_data.py`

Демонстрационные записи искусственные и не отражают фактические цены недвижимости.

## Обучение
`python -m ml.train`
После обучения появятся `artifacts/price_model.joblib` и `artifacts/metrics.csv`. Метрики имеют смысл только при использовании репрезентативного датасета и корректного разделения выборок.

## Остановка
`docker compose down`
Для удаления контейнеров и томов данных используйте `docker compose down -v` только если согласны потерять локальную БД.
