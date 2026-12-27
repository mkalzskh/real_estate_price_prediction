# Лабораторная работа №6. Хранилище секретов (HashiCorp Vault)

## Цель
Подключить к приложению хранилище секретов и читать из него чувствительные параметры (учётки БД) при старте процессов.

## Что сделано
- В `docker-compose.yml` добавлены сервисы `vault` (dev) и `vault-init`.
- Скрипт `vault/init.sh` записывает в KV v2 путь `secret/realestate/db` поля `host`, `port`, `dbname`, `user`, `password` и создаёт политику `realestate-read` + токен на 24 часа.
- Модуль `backend/vault.py` читает секрет по токену из файла `/tokens/reader` и собирает `DATABASE_URL`.
- `backend/main.py` и `listener/worker.py` получают строку подключения **только** через Vault (fallback на `DATABASE_URL` — только если Vault не сконфигурирован, для локальных тестов).

## Проверка
```bash
docker compose up --build -d
docker compose logs vault-init
docker compose logs api | head
curl http://localhost:8000/health
# ожидается {"status":"ok","secrets":"vault"}
```

Без токена/секрета контейнеры API/listener падают при старте — это ожидаемое поведение.
