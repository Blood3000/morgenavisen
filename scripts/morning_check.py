"""Isolated rehearsal. Never writes to the source file or publishes an edition."""
import argparse
import json
import subprocess
import sys
import tempfile
from datetime import datetime, time, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

LOCAL = ZoneInfo("Europe/Copenhagen")
ROOT = Path(__file__).resolve().parents[1]


def assess(data, now):
    if not isinstance(data, dict) or not isinstance(data.get("articles"), list):
        return "invalid", 0, 0
    try:
        updated = datetime.fromisoformat(data["updated"])
    except (KeyError, ValueError, TypeError):
        return "invalid", 0, 0
    local = now.astimezone(LOCAL)
    cutoff = datetime.combine(local.date(), time(4, 30), LOCAL)
    if updated.tzinfo is None or updated > now:
        return "invalid", 0, 0
    if updated < cutoff:
        return "early", 0, 0
    urls, outlets = set(), set()
    for article in data["articles"]:
        if not isinstance(article, dict) or not isinstance(article.get("sources"), list):
            return "invalid", 0, 0
        for source in article["sources"]:
            try:
                name, url = source["name"], source["url"]
                if not all(isinstance(s, str) and s.strip() for s in (name, url, source["title"])):
                    continue
                link = urlsplit(url)
                if link.scheme not in ("http", "https") or not link.hostname:
                    continue
                if name.startswith("Nordsjællands Politi") or url in urls:
                    continue
                age = now - parsedate_to_datetime(source["published"])
            except (TypeError, KeyError, ValueError, OverflowError, AttributeError):
                continue
            if timedelta() <= age <= timedelta(days=1):
                urls.add(url)
                outlets.add({"BBC Technology":"BBC", "BBC Science":"BBC", "DR Politik":"DR"}.get(name, name))
    state = "ready" if len(urls) >= 5 and len(outlets) >= 3 else "thin"
    return state, len(urls), len(outlets)


def read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def collect_once():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, "-B", str(ROOT/"scripts/collect.py")],
                       cwd=tmp, timeout=300, check=True, stdout=subprocess.DEVNULL)
        return read(Path(tmp)/"data/news.json")


def run(source, output, clock, retry=None):
    if output.resolve().is_relative_to(ROOT) or output.exists():
        raise ValueError("Vælg en ny fil uden for projektet")
    now = clock()
    if now.astimezone(LOCAL).time() < time(4, 30):
        return "wait"
    for attempt in ("primary", "reserve"):
        if attempt == "primary":
            data = read(source)
        elif retry is None:
            break
        else:
            try:
                data = retry()
            except (OSError, subprocess.SubprocessError):
                return "collection_failed"
        state, count, outlets = assess(data, clock())
        print(attempt, state, count, outlets)
        if state == "ready":
            with output.open("x", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            return attempt
    return "blocked"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--retry", action="store_true", help="Hent RSS én gang ved behov")
    args = parser.parse_args()
    result = run(args.source, args.output, lambda: datetime.now(timezone.utc),
                 collect_once if args.retry else None)
    print(result)
    sys.exit(0 if result in ("primary", "reserve") else 1)
