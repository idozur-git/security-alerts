from sqlalchemy.exc import IntegrityError

from app.db import SessionLocal
from app.models import Event
from app.schemas import EventIn
from app.queue_client import redis_client, QUEUE_NAME


def process(raw):
    event = EventIn.model_validate_json(raw)
    db = SessionLocal()
    try:
        db.add(Event(**event.model_dump()))
        db.commit()
        print(f"saved {event.event_id}")
    except IntegrityError:
        db.rollback()
        print(f"duplicate, skipped {event.event_id}")
    finally:
        db.close()


def main():
    print("worker started, waiting for events...")
    while True:
        _, raw = redis_client.brpop(QUEUE_NAME)
        process(raw)


if __name__ == "__main__":
    main()