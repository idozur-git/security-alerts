from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text, select
from app.db import SessionLocal
from app.models import Event, Alert
from app.schemas import EventIn, EventOut, AlertOut
from app.queue_client import redis_client, QUEUE_NAME
from typing import Literal


app = FastAPI() #the web application object; endpoints register on it

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(status_code=503, detail="database unavailable")
    return {"status": "ok"}

@app.post("/events", status_code=202)
def create_event(event: EventIn):
    redis_client.lpush(QUEUE_NAME, event.model_dump_json())
    return {"status": "queued", "event_id": event.event_id}

@app.get("/events/{id}", response_model=EventOut)
def get_event(id: int, db: Session = Depends(get_db)):
    row = db.get(Event, id)
    if not row:
        raise HTTPException(status_code=404, detail="event not found")
    return row

@app.get("/events", response_model=list[EventOut])
def list_events(
    host: str | None = None,
    type: str | None = None,
    limit: int = Query(default=50, le=500),
    db: Session = Depends(get_db),
):
    query = select(Event)
    if host is not None:
        query = query.where(Event.host == host)
    if type is not None:
        query = query.where(Event.type == type)
    query = query.order_by(Event.id).limit(limit)
    return db.scalars(query).all()

@app.get("/alerts", response_model = list[AlertOut])
def list_alerts(
    host: str | None = None,
    severity: Literal["low", "medium", "high"] | None = None,
    limit: int = Query(default=50, le=500),
    db: Session = Depends(get_db),
):
    query = select(Alert)
    if host is not None:
        query = query.where(Alert.host == host)
    if severity is not None:
        query = query.where(Alert.severity == severity)
    query = query.order_by(Alert.id.desc()).limit(limit)
    return db.scalars(query).all()