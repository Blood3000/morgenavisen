"""Offline regression for five historical rewrites. No publication or freshness grant."""
import json
from pathlib import Path
from claim_audit import audit
from summary_audit import words

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def compare(rows, archive, decisions):
    for row in rows:
        title, summary, claims = row['title'], row['summary'], row['claims']
        state, parts = audit(title, summary, claims, archive, decisions)
        if row.get('pending_source') or any(
                words(summary) == words(s['title']) for s in archive.values()):
            state = 'hold'
        yield title, state, parts


if __name__ == '__main__':
    import sys
    archive = {s['url']: s for path in [Path(sys.argv[1]), ROOT/'data/news.json']
               for group in read(path)['articles'] for s in group['sources']}
    rows = read(ROOT/'tests/rewrites.json')
    decisions = read(ROOT/'tests/rewrite_decisions.json')
    for title, state, parts in compare(rows, archive, decisions):
        print(title, state, parts)
