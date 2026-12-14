"""Offline edition selection; never writes the live newspaper."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from archive import merge
import json
from pathlib import Path

def select(archive, day, policy):
    weekday = ('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday')[day.weekday()]
    selected = []
    for r in archive['articles']:
        if r.get('published_editions'):
            continue
        age = (day - datetime.fromisoformat(r['first_seen']).astimezone(ZoneInfo(policy['timezone'])).date()).days
        if age < 0:
            continue
        daily = r.get('daily_candidate') and not r.get('themes') and age <= 1
        themed = weekday in r.get('themes', []) and age <= 7
        overview = weekday == 'Sunday' and bool(r.get('themes')) and 6 <= age <= 7
        if daily or themed or overview:
            selected.append(r)
    return selected

def simulate(snapshot, policy):
    archive = {}
    merge(snapshot, archive)
    start = datetime.fromisoformat(snapshot['updated']).astimezone(ZoneInfo(policy['timezone'])).date()
    by_id = {r['id']:r for r in archive['articles']}
    pairs = [(by_id[p['a']]['title'],by_id[p['b']]['title']) for p in archive['possible_duplicates']]
    print(json.dumps({'duplicate_candidates':pairs},ensure_ascii=False))
    seen = set()
    for offset in range(7):
        day = start + timedelta(days=offset)
        edition = select(archive,day,policy)
        for r in edition:
            assert r['id'] not in seen
            seen.add(r['id'])
            r['published_editions'].append(day.isoformat())
        print(json.dumps({'date':day.isoformat(),'count':len(edition),'titles':[r['title'] for r in edition]},ensure_ascii=False))
    print(json.dumps({'selected':len(seen),'remaining':len(archive['articles'])-len(seen)}))

if __name__ == '__main__':
    simulate(json.loads(Path('data/news.json').read_text()),json.loads(Path('data/editorial-policy.json').read_text()))
