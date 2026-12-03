from datetime import datetime
from typing import Literal
from pydantic import BaseModel

class EventIn(BaseModel):
    event_id : str
    host: str
    type: Literal["process_start", "network_connect", "file_write"]
    timestamp: datetime
    details: dict = {}

class EventOut(EventIn):
    id : int
    model_config = {"from_attributes": True}