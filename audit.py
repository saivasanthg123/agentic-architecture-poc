import json
from datetime import datetime, timezone
from pathlib import Path

LOG_FILE = Path(__file__).parent / "audit.jsonl"


def record_audit(event):
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **event
    }

    with LOG_FILE.open("a") as file:
        file.write(json.dumps(record) + "\n")
