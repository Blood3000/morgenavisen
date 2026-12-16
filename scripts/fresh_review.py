"""Offline publication-time rehearsal. A candidate is never a release."""
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from hashlib import sha256
import json
from pathlib import Path
from claim_audit import audit
from summary_audit import differences, inspect, words

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = '762b03b9d52b4eac1af24dd3c37d33a9b88f36bcae9e2afca06afe2298c3b3ea'
CHECK = datetime.fromisoformat('2026-12-16T16:58:20+00:00')


def fresh(source, now):
    try:
        age = now - parsedate_to_datetime(source['published'])
        return timedelta() <= age <= timedelta(days=1)
    except (KeyError, AttributeError, ValueError, TypeError, OverflowError):
        return False


def sources(snapshot):
    return [s for a in snapshot['articles'] for s in a['sources']]


def sample(snapshot, previous):
    known = {s['url'] for s in sources(previous)}
    selected = {}
    collected = datetime.fromisoformat(snapshot['updated'])
    for s in sources(snapshot):
        if (s['url'] not in known and not s['name'].startswith('Nordsjællands')
                and fresh(s, collected)):
            selected.setdefault(s['name'], s)
    return list(selected.values())


def copies(source, pool):
    # Exact text overlap is a warning. Different text cannot prove independence.
    excerpt = words(source.get('description') or '')
    return {s['name'] for s in pool if excerpt and words(s.get('description') or '') == excerpt}


def screen(source, case, decisions, now):
    if not fresh(source, now):
        return 'stale'
    title, summary = case['title'], case['summary']
    state, hints = inspect(title, summary, source)
    if state == 'stop':
        return hints[0]
    links = [(source['url'], case['quote'])]
    result, _ = audit(title, summary, [(summary, links)], {source['url']: source}, decisions)
    return 'candidate' if result == 'reviewed' else 'hold'


def replay(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != SNAPSHOT:
        raise ValueError('wrong snapshot')
    snapshot = json.loads(raw)
    previous = json.loads((ROOT/'data/news.json').read_text())
    cases, decisions = json.loads((ROOT/'tests/fresh_review.json').read_text())
    for source in sample(snapshot, previous):
        case = cases[source['url']]
        state = screen(source, case, decisions, CHECK)
        print(source['name'], state, 'same text:', sorted(copies(source, sources(snapshot))))
        if not case.get('change'):
            continue
        before, after = case['change']
        if case['summary'].count(before) != 1:
            raise ValueError('ambiguous edit')
        changed = dict(case, summary=case['summary'].replace(before, after))
        def flags(row):
            return set(differences(row['title'], row['summary'], source))
        print('  new hints:', sorted(flags(changed)-flags(case)),
              'review:', screen(source, changed, decisions, datetime.fromisoformat(snapshot['updated'])))


if __name__ == '__main__':
    import sys
    replay(sys.argv[1])
