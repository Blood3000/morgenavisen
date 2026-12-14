import json
import re
from html import unescape
from html.parser import HTMLParser
from email.utils import parsedate_to_datetime
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

# Candidate feeds: availability and reuse terms still need verification.
FEEDS = [
    ('BBC Technology', 'https://feeds.bbci.co.uk/news/technology/rss.xml', 'Teknologi'),
    ('BBC Science', 'https://feeds.bbci.co.uk/news/science_and_environment/rss.xml', 'Videnskab'),
    ('The Guardian', 'https://www.theguardian.com/world/rss', 'Verden'),
    ('DR Politik', 'https://www.dr.dk/nyheder/service/feeds/politik', 'Danmark'),
    ('BBC', 'https://feeds.bbci.co.uk/news/world/rss.xml', 'Verden'),
    ('DR', 'https://www.dr.dk/nyheder/service/feeds/allenyheder', 'Danmark'),
    ('Ingeniøren', 'https://ing.dk/rss/nyheder', 'Teknologi'),
    ('Version2', 'https://www.version2.dk/rss', 'Teknologi'),
    ('NASA', 'https://www.nasa.gov/news-release/feed/', 'Videnskab'),
]

class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)

def description(item, title):
    parser = PlainText()
    parser.feed(item.findtext('description') or '')
    value = ' '.join(' '.join(parser.parts).split())
    return value if value and value.casefold() != title.casefold() else None

def tokens(title):
    return set(re.findall(r"[^\W_]+", title.casefold())) - set("the a an of in on to for and is as at by from with det en et og i på af til med er for".split())

def related(a, b):
    x, y = tokens(a['title']), tokens(b['title'])
    if len(x & y) < 4 or len(x & y) / max(1, len(x | y)) < .65:
        return False
    try:
        return abs((parsedate_to_datetime(a['sources'][0]['published']) - parsedate_to_datetime(b['sources'][0]['published'])).total_seconds()) <= 86400
    except (TypeError, ValueError):
        return False

def group(articles):
    groups = []
    for article in articles:
        match = next((g for g in groups if g['section'] == article['section'] and all(related(member, article) for member in g['members'])), None)
        if match is None:
            match = {'section': article['section'], 'title': article['title'], 'members': []}
            groups.append(match)
        match['members'].append(article)
    for g in groups:
        members = g.pop('members')
        g['sources'] = [s for a in members for s in a['sources']]
        # Headline-based digest only; no invented synthesis or article body reuse.
        g['summary'] = ' / '.join(dict.fromkeys(a['title'] for a in members))
        g['summary_type'] = 'headline_digest'
        # Descriptions are retained as input for factual paraphrasing, not displayed verbatim.
    return groups

def collect():
    articles, errors, seen = [], [], set()
    for name, url, section in FEEDS:
        try:
            with urlopen(Request(url, headers={'User-Agent': 'Morgenavisen RSS prototype/0.1'}), timeout=20) as response:
                root = ET.fromstring(response.read(5_000_000))
            count = 0
            for item in root.findall('./channel/item'):
                title = (item.findtext('title') or '').strip()
                link = (item.findtext('link') or '').strip()
                if not title or urlparse(link).scheme not in ('http', 'https') or not urlparse(link).netloc:
                    continue
                count += 1
                if link in seen:
                    continue
                seen.add(link)
                articles.append({'section': section, 'title': title, 'summary': None, 'sources': [{'name': name, 'title': title, 'url': link, 'published': item.findtext('pubDate'), 'description': description(item, title)}]})
            if not count:
                raise ValueError('No valid RSS items')
            print(f'{name}: {count} valid items')
        except Exception as exc:
            errors.append({'source': name, 'error': str(exc)})
            print(f'{name}: {exc}')
    if not articles:
        raise SystemExit('No articles collected; previous output preserved')
    output = Path('data/news.json')
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps({'updated': datetime.now(timezone.utc).isoformat(), 'articles': group(articles), 'errors': errors}, ensure_ascii=False, indent=2), encoding='utf-8')

if __name__ == '__main__':
    collect()
