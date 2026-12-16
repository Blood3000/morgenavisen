"""Isolated A/B boundary rehearsal. Never publish or fetch article URLs."""
import contextlib
import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import collect
from morning_check import assess, read, run
from rehearse_handoff import Cooldown, select


def clock():
    return datetime.now(timezone.utc)


def identity():
    return {k: os.environ["GITHUB_" + k] for k in
            ("REPOSITORY", "REF", "SHA", "RUN_ID", "RUN_ATTEMPT", "WORKFLOW")}


def freeze(data, context, now):
    if assess(data, now)[0] != "ready":
        raise ValueError("insufficient input")
    rows = [{k: s[k] for k in ("name", "url", "title", "published")}
            for s in select(data, now)]
    if not rows:
        raise ValueError("empty selection")
    package = dict(context=context, updated=data["updated"], sources=rows)
    raw = json.dumps(package, ensure_ascii=False, sort_keys=True).encode()
    return raw, hashlib.sha256(raw).hexdigest()


def receive(raw, digest, context, now):
    # digest comes from a separate job output, never from the artifact itself.
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("digest")
    package = json.loads(raw)
    if package["context"] != context:
        raise ValueError("run")
    updated = datetime.fromisoformat(package["updated"])
    if not updated.tzinfo or not timedelta() <= now-updated <= timedelta(minutes=30):
        raise ValueError("time")
    rows = package["sources"]
    if not 5 <= len(rows) <= 80:
        raise ValueError("size")
    data = dict(updated=package["updated"], articles=[dict(sources=rows)])
    state, n, outlets = assess(data, now)
    if state != "ready" or n != len(rows):
        raise ValueError("invalid or duplicate source")
    return [dict(s, index=i) for i, s in enumerate(rows)], outlets


def reserve():
    # Keep all raw feed data temporary. No police pages in this sample.
    with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp), \
         patch.object(collect, "urlopen", Cooldown(collect.urlopen, clock)), \
         patch.object(collect, "collect_reports", return_value=[]), \
         patch.object(collect, "collect_ritzau", return_value=[]), \
         contextlib.redirect_stdout(None):
        collect.collect()
        return read(Path("data/news.json"))


def send(path):
    with tempfile.TemporaryDirectory() as tmp:
        candidate = Path(tmp)/"candidate"
        if run(Path("data/news.json").resolve(), candidate, clock, reserve) != "reserve":
            raise ValueError("no reserve selected")
        raw, digest = freeze(read(candidate), identity(), clock())
    with path.open("xb") as f:
        f.write(raw)
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        print("digest=" + digest, file=f)


def verify(path):
    raw = path.read_bytes()
    digest = os.environ["EXPECTED_DIGEST"]
    context = identity()
    now = clock()
    packet, outlets = receive(raw, digest, context, now)
    for payload, expected in [(raw + b" ", context), (raw, dict(context, RUN_ID="other"))]:
        try:
            receive(payload, digest, expected, now)
        except ValueError:
            continue
        raise RuntimeError("negative control failed")
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        print(f"stats={len(packet)} accepted from {outlets} outlets, 2 controls rejected", file=f)


if __name__ == "__main__":
    {"send": send, "verify": verify}[sys.argv[1]](Path(sys.argv[2]))
