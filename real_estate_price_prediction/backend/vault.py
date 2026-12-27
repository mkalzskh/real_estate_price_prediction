"""Чтение параметров PostgreSQL из HashiCorp Vault KV v2 при старте процесса."""

from __future__ import annotations

import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


def database_url() -> str:
    """Собирает DATABASE_URL из секрета Vault. Без секрета процесс не стартует."""
    token_file = os.environ.get("VAULT_TOKEN_FILE")
    vault_addr = os.environ.get("VAULT_ADDR")
    secret_path = os.environ.get("VAULT_SECRET_PATH", "secret/data/realestate/db")

    # Локальный fallback только если явно разрешён (для тестов без Vault).
    if not token_file or not vault_addr:
        fallback = os.environ.get("DATABASE_URL")
        if fallback:
            return fallback
        raise RuntimeError(
            "Не заданы VAULT_ADDR / VAULT_TOKEN_FILE и нет DATABASE_URL для fallback"
        )

    token = Path(token_file).read_text(encoding="utf-8").strip()
    url = vault_addr.rstrip("/") + "/v1/" + secret_path.lstrip("/")
    request = Request(url, headers={"X-Vault-Token": token})
    try:
        with urlopen(request, timeout=8) as response:
            data = json.load(response)["data"]["data"]
        fields = ("host", "port", "dbname", "user", "password")
        if not all(isinstance(data.get(k), str) and data[k] for k in fields):
            raise ValueError("в секрете отсутствуют обязательные поля")
        host = data["host"]
        port = data["port"]
        dbname = data["dbname"]
        user = data["user"]
        password = data["password"]
        return f"postgresql://{user}:{password}@{host}:{port}/{dbname}"
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            f"Не удалось прочитать параметры БД из Vault ({secret_path}): {exc}"
        ) from None
