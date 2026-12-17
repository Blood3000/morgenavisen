"""Isolated inbox for editorial review. No scheduler, network or publication."""
import json
import os
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from morning_check import LOCAL, ROOT, assess


def check_once(load, inbox, clock):
    """Call on arrival or from a bounded retry. One complete input per local day."""
    folder = Path(inbox).resolve()
    if folder.is_relative_to(ROOT):
        raise ValueError("use a separate inbox")
    now = clock()
    day = now.astimezone(LOCAL).date()
    target = folder / (day.isoformat() + ".json")
    if target.exists():
        return "duplicate"
    try:
        data = load()
    except (OSError, ValueError):
        return "unavailable"
    now = clock()
    if now.astimezone(LOCAL).date() != day:
        return "expired"
    state, _, _ = assess(data, now)
    if state != "ready":
        return state
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=folder, delete=False, mode="w") as f:
        path = Path(f.name)
        try:
            json.dump(data, f, ensure_ascii=False)
            f.close()
            try:
                os.link(path, target)
            except FileExistsError:
                return "duplicate"
        finally:
            path.unlink()
    return "queued"


def retry(load, inbox, clock=lambda: datetime.now(timezone.utc), sleep=time.sleep):
    """At most six reads over 25 minutes. Only reread the local snapshot."""
    start = clock()
    for attempt in range(6):
        now = clock()
        if now.astimezone(LOCAL).date() != start.astimezone(LOCAL).date():
            return "expired"
        result = check_once(load, inbox, clock)
        if result in ("queued", "duplicate", "expired"):
            return result
        if attempt == 5 or clock() - start >= timedelta(minutes=25):
            return "blocked"
        sleep(300)
