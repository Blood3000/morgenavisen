"""Offline screening. No network, publication or implicit editorial approval."""
import json
import re
import sys
import unicodedata
from collections import Counter
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit

from paper import digest

NUMBER = re.compile(r'(?<!\d)\d+(?:[.,:/-]\d+)*(?:\s*%)?')
NAME = re.compile(r"\b[A-ZÆØÅ][\w'-]*")
TIME = re.compile(r'\b(?:i går|i dag|i morgen|(?:man|tirs|ons|tors|fre|lør|søn)dag|'
                  r'januar|februar|marts|april|maj|juni|juli|august|september|oktober|november|december)\b', re.I)


def words(s):
    return re.findall(r'\w+', unicodedata.normalize("NFKC", s).casefold())


def signals(s):
    values = {('number', x.replace(' ', '')) for x in NUMBER.findall(s)}
    values.update(('time', x.casefold()) for x in TIME.findall(s))
    for m in NAME.finditer(s):
        if m.group().casefold() not in {'en', 'et', 'den', 'det', 'i', 'ifølge', 'de', 'der', 'på', 'efter'}:
            values.add(('name', m.group().casefold()))
    return values


def usable(s):
    try:
        u = urlsplit(s['url'])
        return (u.scheme in ('http', 'https') and u.hostname and
                parsedate_to_datetime(s['published']).tzinfo is not None and
                all(isinstance(s.get(k), str) and words(s[k])
                    for k in ('title', 'description', 'name')) and
                words(s['title']) != words(s['description']))
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
        return False


def differences(title, summary, source):
    """Expose the actual terms a reviewer should compare with the original."""
    evidence = ' '.join(source[k] for k in ('title', 'description', 'name'))
    new = signals(title + '. ' + summary) - signals(evidence)
    return sorted((kind, value) for kind, value in new
                  if kind != 'name' or value not in words(evidence))


def inspect(title, summary, source, reviewed=frozenset()):
    """Source comes from a frozen archive. reviewed is supplied separately by the reviewer."""
    if not all(isinstance(x, str) and words(x) for x in (title, summary)):
        return 'stop', ['empty']
    if words(summary) == words(title) or (isinstance(source, dict) and isinstance(source.get('title'), str)
                                         and words(summary) == words(source['title'])):
        return 'stop', ['headline']
    if not isinstance(source, dict) or not usable(source):
        return 'stop', ['missing_evidence']
    if re.search(r'\b(redaktionel baggrund|ai-forklaring)\b', summary, re.I):
        return 'stop', ['mixed_background']
    hints = sorted({kind for kind, _ in differences(title, summary, source)})
    if digest([title, summary, source]) not in reviewed:
        return 'hold', hints + ['meaning_unchecked']
    return 'reviewed', hints


def find_source(sources, url):
    if url in sources:
        return sources[url]
    # Only the observed BBC campaign suffix. Preserve identifiers and fragments.
    if url.startswith('https://www.bbc.co.uk/') and not any(c in url for c in '?#'):
        return sources.get(url + '?at_medium=RSS&at_campaign=rss')
    return None


def report(snapshot, probe=None):
    rows = json.loads(Path(snapshot).read_text())['articles']
    sources = {s['url']:s for a in rows for s in a['sources']}
    checks = [inspect(a['title'], a.get('summary'), next(iter(a['sources']), None))
              for a in rows]
    print('snapshot', len(rows), Counter(reason[0] if state == 'stop' else state
                                        for state, reason in checks))
    if probe:
        for r in json.loads(Path(probe).read_text())['results']:
            source = find_source(sources, r['original_url'])
            state, hints = inspect(r['title'], r['summary_da'], source)
            print(r['title'], state, hints)
            if state == 'hold':
                print(differences(r['title'], r['summary_da'], source))


if __name__ == '__main__':
    report(*sys.argv[1:])
