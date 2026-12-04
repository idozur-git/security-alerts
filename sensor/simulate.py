import random
import uuid
from datetime import datetime, timezone

import httpx

URL = "http://localhost:8000/events"
HOSTS = ["web-1", "web-2", "web-3", "db-1"]
NORMAL_PROCESSES = ["nginx", "python", "node", "cron"]
SUSPICIOUS_PROCESSES = ["bash", "sh", "nc"]


def make_event():
    event_type = random.choice(["process_start", "network_connect", "file_write"])

    if event_type == "process_start":
        if random.random() < 0.07:
            process = random.choice(SUSPICIOUS_PROCESSES)
        else:
            process = random.choice(NORMAL_PROCESSES)
        details = {"process": process, "in_container": random.random() < 0.7}

    elif event_type == "network_connect":
        if random.random() < 0.02:
            port = 4444
        else:
            port = random.choice([80, 443, 5432])
        details = {"ip": f"10.0.0.{random.randint(1, 254)}", "port": port}

    else:
        if random.random() < 0.05:
            path = "/etc/passwd"
        else:
            path = "/tmp/output.log"
        details = {"path": path}

    return {
        "event_id": str(uuid.uuid4()),
        "host": random.choice(HOSTS),
        "type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "details": details,
    }


def main():
    counts = {}
    for _ in range(200):
        response = httpx.post(URL, json=make_event())
        code = response.status_code
        counts[code] = counts.get(code, 0) + 1
    print(counts)


if __name__ == "__main__":
    main()