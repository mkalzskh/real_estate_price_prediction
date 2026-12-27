from __future__ import annotations

from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from .policy import evaluate, load_catalog

app = FastAPI(title="ABAC · Заявки на работы (недвижимость)", version="1.0.0")
history: deque[dict[str, Any]] = deque(maxlen=50)


class CheckRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    employee: str = Field(..., description="id сотрудника из catalog.json")
    request_id: str = Field(..., description="id заявки из catalog.json")
    action: str = Field(..., description="view | change_status | confirm")


@app.get("/api/catalog")
def catalog():
    """Справочники из файла — можно править catalog.json без пересборки."""
    return load_catalog()


@app.get("/api/history")
def journal():
    return list(history)


@app.post("/api/check")
def check(body: CheckRequest, response: Response):
    cat = load_catalog()
    if body.employee not in cat["employees"]:
        raise HTTPException(400, "Неизвестный сотрудник")
    if body.request_id not in cat["requests"]:
        raise HTTPException(400, "Неизвестная заявка")
    if body.action not in ("view", "change_status", "confirm"):
        raise HTTPException(400, "Неизвестное действие")

    checks = evaluate(body.employee, body.request_id, body.action)
    allowed = all(c["ok"] for c in checks)
    person = cat["employees"][body.employee]
    req = cat["requests"][body.request_id]
    result = {
        "employee": body.employee,
        "employee_name": person["name"],
        "role": person["role"],
        "request_id": body.request_id,
        "request_title": req["title"],
        "action": body.action,
        "time": datetime.now(timezone.utc).isoformat(),
        "allowed": allowed,
        "checks": checks,
    }
    history.appendleft(result)
    if not allowed:
        response.status_code = 403
    return result


@app.post("/api/admin/reload")
def reload_catalog():
    """Явная перезагрузка (файл и так читается на каждый запрос)."""
    data = load_catalog()
    return {
        "employees": len(data["employees"]),
        "requests": len(data["requests"]),
        "roles": list(data["roles"].keys()),
    }


app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True))
