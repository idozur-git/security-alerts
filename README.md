# Security Alerts Engine

A small backend that ingests runtime security events from sensors, runs detection rules on them, and exposes the resulting alerts through a REST API. A scaled-down version of how cloud runtime security platforms process sensor data. Uses docker for redis (queue) and postgres (database) in a container. Makes use of threading to run checks concurrently.

## Architecture

```mermaid
flowchart LR
    S[Sensor<br/>simulate.py] -->|POST /events| A[API server<br/>FastAPI]
    A -->|LPUSH| Q[(Redis queue)]
    Q -->|BRPOP| W[Worker<br/>8 threads + rules]
    W -->|events + alerts| D[(Postgres)]
    D -->|GET /events, /alerts| A
```

- **API server** validates incoming events and pushes them to a queue. It answers `202 Accepted` immediately and never processes events itself.
- **Redis queue** absorbs bursts, so ingestion stays fast even when processing is slow.
- **Worker** pulls events from the queue and processes them in a thread pool. For each event it saves the event, runs the detection rules, and saves any alerts, all in one transaction.
- **Postgres** stores events and alerts.

## Running locally

Requires Docker and Python 3.

```bash
docker compose up -d                 # Postgres + Redis
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.create_tables

uvicorn app.main:app --reload        # terminal 1: API server
python -m worker.worker              # terminal 2: worker
python sensor/simulate.py            # terminal 3: send simulated events
```

Interactive API docs: http://localhost:8000/docs

## API

| Method | Path | Description |
|---|---|---|
| POST | `/events` | Ingest an event. Returns 202. |
| GET | `/events` | List events. Filters: `host`, `type`, `limit` |
| GET | `/events/{id}` | Get one event. 404 if missing. |
| GET | `/alerts` | List alerts, newest first. Filters: `host`, `severity`, `limit` |
| GET | `/health` | Checks the API and the database connection. 503 if the DB is down. |

## Detection rules

| Rule | Triggers on | Severity |
|---|---|---|
| `shell_in_container` | `bash`/`sh` started inside a container | high |
| `suspicious_port` | Outbound connection to port 4444 | medium |
| `sensitive_file` | Write to a path under `/etc/` | high |

Each rule is a plain function that takes an event and returns an alert or `None`. Adding a rule means writing one function and adding it to the `RULES` list.

## Design decisions

- **Duplicate events are ignored, not errors.** Sensors may retry. A unique constraint on `event_id` lets the database reject duplicates only after adding, which stays correct with any number of workers or threads.
- **Surrogate primary key.** Events have an internal auto-increment `id` in addition to the sensor's `event_id`. Alerts reference the internal id, since event_id may be duplicated / manipulated.
- **Threads in the worker.** Processing is mostly waiting on the database, so threads help despite Python's inability to split threads to different cores. Each thread uses its own DB session.
- **Locked dependencies.** `requirements.in` lists direct dependencies; `requirements.txt` pins every package, including transitive ones.

## Known limitations and next steps

- An event is removed from Redis as soon as the worker pulls it. If the worker crashes before finishing, the event is lost. A system that removes from Redis only when a thread is available would diminish this.
- The API cannot report processing failures to the client, since it answers ('202') before processing.
- No authentication, rate limiting, automatic testing