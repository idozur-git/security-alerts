from datetime import datetime
from sqlalchemy import String, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base

class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True) #unique row for each event, access regardless of sensor format
    host: Mapped[str] = mapped_column(String(255), index=True) #host
    event_id: Mapped[str] = mapped_column(String(255), unique=True) #unique event id created by sensor
    type: Mapped[str] = mapped_column(String(255), index=True) 
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True) #adds timestamp
    details: Mapped[dict] = mapped_column(JSON) #details in JSON format