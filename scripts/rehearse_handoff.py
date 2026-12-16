"""Offline diagnostic only. Replay saved snapshots, never publish or open a PR."""
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from urllib.parse import urlsplit
from email.utils import parsedate_to_datetime
from itertools import zip_longest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from extract_article import extract
from morning_check import assess, read, run


class Cooldown:
    """One rehearsal, sequential requests only. Never sleep or retry a 429."""
    def __init__(self, opener, clock):
        self.open = opener
        self.clock = clock
        self.until = {}

    def __call__(self, request, **kwargs):
        host = urlsplit(request.full_url).hostname
        now = self.clock()
        if host in self.until and now < self.until[host]:
            raise OSError("rate limited")
        try:
            return self.open(request, **kwargs)
        except HTTPError as exc:
            if exc.code == 429:
                now = self.clock()
                wait = (exc.headers or {}).get("Retry-After", "")
                deadline = now + timedelta(minutes=15)
                try:
                    if wait.isdecimal():
                        deadline = now + timedelta(seconds=int(wait))
                    else:
                        deadline = parsedate_to_datetime(wait)
                    deadline = max(now + timedelta(minutes=1), deadline)
                except (ValueError, TypeError, OverflowError):
                    deadline = now + timedelta(minutes=15)
                self.until[host] = deadline
            raise


def sources(data):
    for group in data["articles"]:
        yield from group["sources"]


def select(data, now, excluded=()):
    # Use the same single-source checks as the morning gate.
    groups = defaultdict(list)
    seen = set(excluded)
    aliases = {"BBC Technology": "BBC", "BBC Science": "BBC", "DR Politik": "DR"}
    for s in sources(data):
        one = dict(updated=data["updated"], articles=[dict(sources=[s])])
        if assess(one, now)[1] != 1 or s["url"] in seen:
            continue
        seen.add(s["url"])
        groups[aliases.get(s["name"], s["name"])].append(s)
    if len(groups) < 3 or sum(map(len, groups.values())) < 5:
        return []
    ordered = [s for row in zip_longest(*groups.values()) for s in row if s]
    return [dict(s, index=i) for i, s in enumerate(ordered[:80])]


def key(s):
    return s["name"], s["title"], s["url"], parsedate_to_datetime(s["published"])


def check(packet, results, frozen, now):
    # Model only B's content checks. GitHub provenance is a separate requirement.
    if not 5 <= len(packet) <= 80 or len(packet) != len(results):
        raise ValueError("size")
    if len({s["url"] for s in packet}) != len(packet):
        raise ValueError("duplicate")
    known = {key(s) for s in sources(frozen) if s.get("published")}
    for i, (s, r) in enumerate(zip(packet, results)):
        if key(s) not in known or not timedelta() <= now-key(s)[3] <= timedelta(days=1):
            raise ValueError("origin or age")
        if (r["index"], r["source"], r["title"], r["url"]) != (i, *key(s)[:3]) or s["index"] != i:
            raise ValueError("order or identity")


def replay(old, new):
    now = datetime.fromisoformat(new["updated"])
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp)/"candidate"
        if run(old, dst, lambda: now, lambda: new) != "reserve":
            raise ValueError("expected delayed primary and acceptable reserve")
        packet = select(read(dst), now)
    # No network. Simulate an unavailable article body for every extraction.
    with patch("extract_article.urlopen", side_effect=OSError("offline")):
        results = [dict(extract(s), index=s["index"]) for s in packet]
    print("sample", len(packet), Counter(r["status"] for r in results))
    for label, frozen in [("primary", read(old)), ("reserve", new)]:
        keys = {key(s) for s in sources(frozen) if s.get("published")}
        print(label, "matched", sum(key(s) in keys for s in packet))
        try:
            check(packet, results, frozen, now)
        except ValueError as exc:
            print(label, "reject", exc)
        else:
            print(label, "metadata OK")


if __name__ == "__main__":
    replay(Path(sys.argv[1]), read(Path(sys.argv[2])))
