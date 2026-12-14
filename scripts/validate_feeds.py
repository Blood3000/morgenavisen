"""Read-only feed validation; never modifies production data."""
import argparse
import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from pathlib import Path

ATOM = '{http://www.w3.org/2005/Atom}'

def inspect(raw):
    root = ET.fromstring(raw)
    if root.tag == 'rss':
        kind, items = 'RSS', root.findall('./channel/item')
    elif root.tag == ATOM + 'feed':
        kind, items = 'Atom', root.findall(ATOM + 'entry')
    else:
        raise ValueError('Not RSS or Atom')
    links = dates = descriptions = 0
    newest = None
    for item in items:
        if kind == 'RSS':
            link = item.findtext('link') or ''
            date = item.findtext('pubDate')
            desc = item.findtext('description')
        else:
            link = next((e.get('href','') for e in item.findall(ATOM+'link') if e.get('rel','alternate') == 'alternate'), '')
            date = item.findtext(ATOM+'published') or item.findtext(ATOM+'updated')
            desc = item.findtext(ATOM+'summary') or item.findtext(ATOM+'content')
        links += int(urlparse(link).scheme in ('http','https') and bool(urlparse(link).netloc))
        descriptions += int(bool(desc and desc.strip()))
        try:
            dt = parsedate_to_datetime(date) if kind == 'RSS' else datetime.fromisoformat(date.replace('Z','+00:00'))
            if dt.tzinfo is None:
                continue
            dates += 1
            newest = dt if newest is None or dt > newest else newest
        except (ValueError, TypeError, AttributeError, OverflowError):
            pass
    return dict(format=kind, items=len(items), valid_links=links, dated=dates, descriptions=descriptions, newest=newest.isoformat() if newest else None)

def candidates(path):
    if path.suffix.lower() == '.opml':
        return [{'name':e.get('title') or e.get('text'), 'url':e.get('xmlUrl')} for e in ET.parse(path).iter('outline') if e.get('xmlUrl')]
    return json.loads(path.read_text(encoding='utf-8'))

def validate(entry):
    result = dict(entry)
    try:
        with urlopen(Request(entry['url'], headers={'User-Agent':'Morgenavisen RSS validator/0.1'}), timeout=20) as response:
            result.update(http_status=response.status, final_url=response.geturl())
            result.update(inspect(response.read(5_000_000)))
    except Exception as exc:
        result.update(error=str(exc), http_status=getattr(exc,'code',result.get('http_status')))
    return result

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input', type=Path)
    args = parser.parse_args()
    print(json.dumps([validate(e) for e in candidates(args.input)], ensure_ascii=False, indent=2))
