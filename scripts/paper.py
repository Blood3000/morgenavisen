"""Offline build. Only approved releases go into the reader directory."""
import argparse
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
POLICY = json.loads((ROOT / 'data/editorial-policy.json').read_text())


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False, encoding='utf8') as f:
        f.write(content)
    os.replace(f.name, path)


def rank(text, profile):
    text = text.casefold()
    local = any(place.casefold() in text for place in profile['area'])
    broad = re.search(r'landsdækkende|hele landet|nationalt|hele danmark', text)
    if not local and not broad and re.search(r'elskabsbrand|brand i et elskab', text):
        return None
    return 5 * local + 3 * bool(broad) + sum(t.casefold() in text for t in profile['topics'])


def candidates(snapshot, archive, profile):
    now = datetime.fromisoformat(snapshot['updated'])
    found = {}
    for article in snapshot['articles']:
        for source in article['sources']:
            url = source['url']
            try:
                parsed = urlsplit(url)
                age = (now - parsedate_to_datetime(source['published'])).total_seconds()
            except (TypeError, KeyError, ValueError):
                continue
            if parsed.scheme not in ('http', 'https') or not parsed.hostname or not 0 <= age <= 86400:
                continue
            key = digest(url)
            version = digest([source['title'], source.get('description'), source['published']])
            entry = archive.setdefault(key, {})
            entry[version] = source
            text = source['title'] + ' ' + (source.get('description') or '')
            score = rank(text, profile)
            if score is not None:
                found[key] = dict(id=key, version=version, score=score,
                                  source={k: source[k] for k in ('url','name','published','title')})
    return sorted(found.values(), key=lambda x: -x['score'])


def choose(queue, reviews, maximum):
    available = []
    for item in queue:
        row = reviews.get(item['id'], {}).get(item['version'])
        if not row or row.get('approved') is not True:
            continue
        if not all(isinstance(row.get(k), str) and row[k].strip()
                   for k in ('title','summary','section','event')):
            continue
        available.append((item, row))
    available.sort(key=lambda pair: -(pair[0]['score'] + 2 * (pair[1].get('positive') is True)))
    selected, events, words = [], set(), 0
    for item, row in available:
        size = len((row['title'] + ' ' + row['summary']).split())
        if row['event'] in events or words + size > maximum * 200:
            continue
        events.add(row['event'])
        words += size
        selected.append(dict(id=item['id'], source=item['source'], title=row['title'],
                             summary=row['summary'], section=row['section'],
                             positive=row.get('positive') is True))
    return selected, words


def build(snapshot, state, out, profile, demo=False):
    archive = json.loads((state/'archive.json').read_text()) if (state/'archive.json').exists() else {}
    queue = candidates(snapshot, archive, profile)
    write(state/'archive.json', json.dumps(archive, ensure_ascii=False))
    write(state/'queue.json', json.dumps(queue, ensure_ascii=False, indent=2))
    reviews = json.loads((state/'reviews.json').read_text()) if (state/'reviews.json').exists() else {}
    low, high = POLICY['reading_minutes']
    rows, words = choose(queue, reviews, high)
    date = datetime.fromisoformat(snapshot['updated']).astimezone(ZoneInfo(POLICY['timezone']))
    print(f'{len(queue)} kandidater, {len(rows)} valgt, {words} ord')
    if len(rows) < 5 or len({r['source']['name'] for r in rows}) < 3:
        raise ValueError('For få historier eller kilder. Tidligere udgave bevaret.')
    if not demo and (words < low * 200 or not any(r['positive'] for r in rows)
                     or snapshot.get('errors') or abs((datetime.now(date.tzinfo)-date).total_seconds()) > 86400):
        raise ValueError('Kontrollér læsetid, positive historier, kilder og alder. Tidligere udgave bevaret.')
    stamp = date.strftime('%d.%m.%Y')
    label = ('Prøveudgave · ' if demo else '') + stamp
    note = f'{len(rows)} historier · ca. {round(words/200) or 1} min. · Korte resuméer fra RSS. Åbn kilderne for hele historien.'
    page = (ROOT/'reader/layout.html').read_text()
    page = page.replace('@@DATE@@', label).replace('@@NOTE@@', note)
    page = page.replace('@@ROWS@@', json.dumps(rows, ensure_ascii=False).replace('<', r'\u003c'))
    write(out/('demo.html' if demo else 'edition.html'), page)
    if demo:
        md = ['# Morgenavisen', '**'+label+'**', note]
        for r in rows:
            s = r['source']
            md.extend(['### '+r['section']+' · '+r['title'], r['summary'],
                       f"[Læs hos {s['name']}]({s['url']})"])
        write(out/'README.md', '\n\n'.join(md)+'\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for arg in ('snapshot','state','out','profile'):
        p.add_argument(arg, type=Path)
    p.add_argument('--demo', action='store_true')
    a = p.parse_args()
    build(json.loads(a.snapshot.read_text()), a.state, a.out, json.loads(a.profile.read_text()), a.demo)
