"""
ABAC-политики для заявок на работы по недвижимости.

Правила и атрибуты загружаются из catalog.json — без перекомпиляции.
Смена отдела/района у сотрудника или правка политик = правка JSON.

Бизнес-логика (по заданию ЛР7):
- Руководитель отдела: просматривает все заявки своего вида работ (по всему городу).
- Исполнитель: просматривает и меняет статус заявок своего вида работ и своего района.
- Проверяющий: просматривает и подтверждает только выполненные заявки любых видов
  работ по своему району.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

CATALOG_PATH = Path(__file__).with_name("catalog.json")


def load_catalog() -> dict[str, Any]:
    """Читает справочники при каждом вызове — изменения файла видны без рестарта
    (для учебного стенда; в проде обычно кэш + hot-reload)."""
    with CATALOG_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def evaluate(employee_id: str, request_id: str, action: str) -> list[dict[str, Any]]:
    """
    Возвращает список проверок. Доступ разрешён только если все ok=True.

    Атрибуты субъекта: role, work_type, district
    Атрибуты объекта: work_type, district, status
    Действия: view, change_status, confirm
    """
    cat = load_catalog()
    employees = cat["employees"]
    requests = cat["requests"]
    roles = cat["roles"]

    person = employees.get(employee_id)
    req = requests.get(request_id)
    if not person or not req:
        return [
            {
                "rule": "Существование",
                "ok": False,
                "detail": "Неизвестный сотрудник или заявка",
            }
        ]

    role_key = person["role"]
    role_meta = roles.get(role_key, {})
    allowed_actions = set(role_meta.get("actions", []))

    checks: list[dict[str, Any]] = []

    # 1) Полномочия роли на действие
    checks.append(
        {
            "rule": "Полномочия роли",
            "ok": action in allowed_actions,
            "detail": f"{role_meta.get('title', role_key)} · действие «{action}»",
        }
    )

    # 2) Вид работ (отдел)
    # head / executor: свой work_type; reviewer: любой (NULL/*)
    person_wt = person.get("work_type")
    req_wt = req.get("work_type")
    if person_wt is None:
        wt_ok = True
        wt_detail = f"роль без привязки к виду работ · заявка «{req_wt}»"
    else:
        wt_ok = person_wt == req_wt
        wt_detail = f"сотрудник «{person_wt}» · заявка «{req_wt}»"
    checks.append({"rule": "Вид работ (отдел)", "ok": wt_ok, "detail": wt_detail})

    # 3) Район
    # head: любой район; executor/reviewer: свой район
    person_dist = person.get("district")
    req_dist = req.get("district")
    if person_dist is None:
        dist_ok = True
        dist_detail = f"роль без привязки к району · заявка «{req_dist}»"
    else:
        dist_ok = person_dist == req_dist
        dist_detail = f"сотрудник «{person_dist}» · заявка «{req_dist}»"
    checks.append({"rule": "Район", "ok": dist_ok, "detail": dist_detail})

    # 4) Статус (для confirm — только done; для change_status — не confirmed)
    status = req.get("status")
    if action == "confirm":
        st_ok = status == "done"
        st_detail = f"нужен статус «done», сейчас «{status}»"
    elif action == "change_status":
        st_ok = status != "confirmed"
        st_detail = f"нельзя менять подтверждённую заявку, сейчас «{status}»"
    else:
        st_ok = True
        st_detail = f"статус «{status}» (для просмотра без ограничений)"
    checks.append({"rule": "Статус заявки", "ok": st_ok, "detail": st_detail})

    return checks
