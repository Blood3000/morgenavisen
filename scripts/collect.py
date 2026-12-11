import json
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

# Candidate feeds: availability and reuse terms still need verification.
FEEDS = [
    ('BBC', 'https://feeds.bbci.co.uk/news/world/rss.xml', 'Verden'),
    ('DR', 'https://www.dr.dk/nyheder/service/feeds/allenyheder', 'Danmark'),
    ('NASA', 'https://www.nasa.gov/news-release/feed/', 'Videnskab'),
]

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
                articles.append({'section': section, 'title': title, 'summary': None, 'sources': [{'name': name, 'title': title, 'url': link, 'published': item.findtext('pubDate')}]})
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
    output.write_text(json.dumps({'updated': datetime.now(timezone.utc).isoformat(), 'articles': articles, 'errors': errors}, ensure_ascii=False, indent=2), encoding='utf-8')

if __name__ == '__main__':
    collect()
