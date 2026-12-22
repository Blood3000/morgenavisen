"""Add short, untrusted editorial leads to an isolated RSS snapshot."""
import concurrent.futures as cf
import json
import re
import sys
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

from extract_article import extract_html
from quality09 import clean, evaluate

HOSTS = {'www.dr.dk','www.bbc.com','www.bbc.co.uk','www.theguardian.com',
         'ing.dk','www.version2.dk','www.nasa.gov','science.nasa.gov'}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def candidates(data, now):
    groups = {}
    seen = set()
    for item in data['articles']:
        for s in item['sources']:
            try:
                u = urlsplit(s['url'])
                age = (now - parsedate_to_datetime(s['published'])).total_seconds()
                key = (u.netloc, u.path)
                if (u.scheme != 'https' or u.netloc not in HOSTS or key in seen
                        or not 0 <= age < 86400 or not s.get('description')
                        or '/nyheder/seneste/' in u.path or '/live/' in u.path):
                    continue
                seen.add(key)
                groups.setdefault(s['name'], []).append(s)
            except (KeyError, TypeError, ValueError, OverflowError):
                continue
    return [g[i] for i in range(12) for g in groups.values() if len(g)>i][:42]


def excerpt(s, html):
    text = extract_html(html).get('text')
    if not text or evaluate(s['title'], s['description'], text)['status'] != 'review':
        return None
    rss = (s['title'] + ' ' + s['description']).casefold()
    for paragraph in clean(text).splitlines()[:7]:
        if re.search(r'http|subscribe|newsletter|sign up|log ind|abonnement|læs også|gavelink|annonc|read more|sign in', paragraph, re.I):
            continue
        if 85 <= len(paragraph) <= 340 and paragraph.casefold() not in rss:
            return paragraph
    return None


def read(s):
    try:
        req = Request(s['url'], headers={'User-Agent':'Morgenavisen article prototype/0.1'})
        with build_opener(NoRedirect).open(req, timeout=7) as r:
            if r.headers.get_content_type() != 'text/html' or r.geturl() != s['url']:
                return None
            raw = r.read(2_000_001)
            if len(raw) <= 2_000_000:
                return excerpt(s, raw.decode(r.headers.get_content_charset() or 'utf-8', 'replace'))
    except Exception:
        return None


def enrich(path):
    data = json.loads(path.read_bytes())
    selection = candidates(data, datetime.now(timezone.utc))
    with cf.ThreadPoolExecutor(4) as pool:
        jobs = {pool.submit(read, s): s for s in selection}
        done, pending = cf.wait(jobs, timeout=40)
        for job in pending:
            job.cancel()
        for job in done:
            if job.result():
                jobs[job]['excerpt09'] = job.result()
        tmp = path.with_suffix('.tmp')
        tmp.write_text(json.dumps(data, ensure_ascii=False))
        tmp.replace(path)
        print('EXCERPT09', len(selection), sum('excerpt09' in s for s in selection), flush=True)


if __name__ == '__main__':
    enrich(Path(sys.argv[1]))
