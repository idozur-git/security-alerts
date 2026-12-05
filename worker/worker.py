from sqlalchemy.exc import IntegrityError

from app.db import SessionLocal
from app.models import Event, Alert
from app.schemas import EventIn
from app.queue_client import redis_client, QUEUE_NAME
from worker.rules import evaluate
import threading
from concurrent.futures import ThreadPoolExecutor


def process(raw):
    event = EventIn.model_validate_json(raw)
    db = SessionLocal()
    try:
        row = Event(**event.model_dump())
        db.add(row)
        db.flush()

        alerts = evaluate(event)
        for alert in alerts:
            db.add(Alert(event_id=row.id, host=event.host, **alert))

        db.commit()
        print(f"[{threading.current_thread().name}] saved {event.event_id}, alerts: {len(alerts)}")
    except IntegrityError:
        db.rollback()
        print(f"duplicate, skipped {event.event_id}")
    finally:
        db.close()


def main():
    print("worker started, waiting for events...")
    with ThreadPoolExecutor(max_workers=8) as pool:
        while True:
            result = redis_client.brpop(QUEUE_NAME, timeout=5)
            if result is None:
                continue
            _, raw = result
            pool.submit(process, raw)

if __name__ == "__main__":
    main()