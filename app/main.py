from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db import SessionLocal
from app.models import Event
from app.schemas import EventIn, EventOut
from sqlalchemy.exc import IntegrityError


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


@app.post("/events", status_code=201, response_model=EventOut)
def create_event(event: EventIn, db: Session = Depends(get_db)):
    row = Event(**event.model_dump())
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="event already exists")
    db.refresh(row)
    return row

@app.get("/events/{id}", response_model=EventOut)
def get_event(id: int, db: Session = Depends(get_db)):
    row = db.get(Event, id)
    if row is None:
        raise HTTPException(status_code=404, detail="event not found")
    return row