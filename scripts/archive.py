"""Offline archive prototype. Does not modify the live news feed."""
import json, hashlib, re
from pathlib import Path
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from collect import related, tokens

def possible_duplicate(a, b):
    x, y = tokens(a['title']), tokens(b['title'])
    shared = x & y
    title_match = len(shared) >= 3 and len(shared)/max(1,min(len(x),len(y))) >= .5
    def description_words(record):
        return tokens(' '.join(str(s.get('description') or '') for s in record['sources']))
    dx, dy = description_words(a), description_words(b)
    common = dx & dy
    description_match = len(common) >= 6 and len(common)/max(1,min(len(dx),len(dy))) >= .35
    combined_match = len(shared) >= 2 and len(common) >= 4 and len(common)/max(1,min(len(dx),len(dy))) >= .2
    if not (title_match or description_match or combined_match):
        return False
    try:
        return abs((parsedate_to_datetime(a['sources'][0]['published'])-parsedate_to_datetime(b['sources'][0]['published'])).total_seconds()) <= 172800
    except (ValueError, TypeError, KeyError):
        return False

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def recent(source, now, hours):
    try:
        dt = parsedate_to_datetime(source['published'])
        return 0 <= (now-dt).total_seconds() <= hours*3600
    except (ValueError, TypeError, KeyError):
        return False

RULES = {
    'Monday': r'\b(ai|artificial intelligence|kunstig intelligens|cyber\w*|nvidia|technology|teknologi|robot\w*)\b',
    'Tuesday': r'\b(adhd|psychology|psykologi|mental health|trauma|behaviour|behavior)\b',
    'Wednesday': r'\b(nasa|space telescope|meteor\w*|astronomy|physics|fysik|quantum|kvante\w*)\b',
    'Thursday': r'\b(health|sundhed|neuroscience|neurovidenskab|clinical trial|weight.loss|vægttab\w*)\b',
    'Friday': r'\b(philosophy|filosofi|consciousness|bevidsthed|existential)\b',
    'Saturday': r'\b(history|historie|archaeology|arkæologi|wildlife|nature|natur|culture|kultur|species)\b',
}
NOISE = re.compile(r'^(historical wind tunnel gallery|basic object motion|motion of free falling object|free fall without air resistance|falling object with air resistance|aircraft motion.*|aircraft translations|airplane parts and function)$', re.I)

def merge(snapshot, archive):
    now = datetime.fromisoformat(snapshot['updated'])
    records = archive.setdefault('articles', [])
    stats = dict(input=len(snapshot['articles']), old=0, noise=0, new=0, merged=0)
    for article in snapshot['articles']:
        sources = article['sources']
        if not any(recent(s, now, 48) for s in sources):
            stats['old'] += 1
            continue
        if NOISE.fullmatch(article['title']):
            stats['noise'] += 1
            continue
        urls = {s['url'] for s in sources}
        matches = [r for r in records if urls.intersection(s['url'] for s in r['sources'])]
        if not matches:
            matches = [r for r in records if related(r, article)]
        if len(matches) == 1:
            record = matches[0]
            stats['merged'] += 1
        else:
            record = dict(id=digest(sorted(urls)), title=article['title'], section=article['section'], sources=[], first_seen=snapshot['updated'], published_editions=[], processing_status='pending')
            records.append(record)
            stats['new'] += 1
        for source in sources:
            if source not in record['sources']:
                record['sources'].append(source)
        sha = digest(record['sources'])
        if record.get('content_sha') != sha:
            record['processing_status'] = 'pending'
        record['content_sha'] = sha
        body = ' '.join([record['title']] + [str(s.get('description') or '') for s in record['sources']])
        record['themes'] = [day for day, pattern in RULES.items() if re.search(pattern, body, re.I)]
        record['daily_candidate'] = record['section'] in ('Danmark','Verden','Teknologi')
    archive['possible_duplicates'] = [{'a':a['id'],'b':b['id']} for i,a in enumerate(records) for b in records[i+1:] if possible_duplicate(a,b)]
    stats['possible_duplicates'] = len(archive['possible_duplicates'])
    return stats

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default='data/news.json')
    parser.add_argument('--archive', default='data/archive-test.json')
    args = parser.parse_args()
    path = Path(args.archive)
    archive = json.loads(path.read_text()) if path.exists() else {'version':1,'articles':[]}
    stats = merge(json.loads(Path(args.input).read_text()), archive)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(archive, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)
    print(json.dumps(stats))
