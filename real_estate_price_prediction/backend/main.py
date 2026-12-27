import json
import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import psycopg
from psycopg.types.json import Jsonb

from backend.vault import database_url

app = FastAPI(title="Real Estate Price Prediction API", version="0.2.0")
DB = database_url()


class Apartment(BaseModel):
    area: float = Field(gt=0, le=500)
    rooms: int = Field(ge=0, le=20)
    floor: int = Field(ge=1)
    total_floors: int = Field(ge=1)
    kitchen_area: float | None = Field(default=None, gt=0)
    year_built: int | None = None
    market_segment: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


@app.get("/health")
def health():
    return {"status": "ok", "secrets": "vault"}


@app.post("/predict")
def predict(item: Apartment):
    if item.floor > item.total_floors:
        raise HTTPException(422, "Этаж не может быть выше этажности здания")
    event_id = str(uuid.uuid4())
    payload = {
        "event_id": event_id,
        "status": "model_not_configured",
        "message": "Обучите модель на реальных данных для получения прогноза.",
        "input": item.model_dump(),
    }
    try:
        with psycopg.connect(DB) as conn:
            conn.execute(
                "INSERT INTO prediction_events(event_id, payload, status) VALUES (%s, %s, %s)",
                (event_id, Jsonb(payload), "queued"),
            )
            conn.execute(
                "SELECT pg_notify('prediction_events', %s)",
                (json.dumps(payload, ensure_ascii=False),),
            )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(503, f"База данных недоступна: {exc.__class__.__name__}") from exc
    return payload
