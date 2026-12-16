"""One-off probe of public references, only short context for the editor."""
import hashlib
import re
from html.parser import HTMLParser
from urllib.error import HTTPError
from urllib.request import Request, urlopen

REFERENCES = [
    ('https://www.fda.gov/vaccines-blood-biologics/safety-availability-biologics/fda-investigating-serious-risk-malignancy-linked-zolgensma-gene-therapy', r'molecular|6,000|benefits outweigh'),
    ('https://www.nature.com/articles/s41587-026-03413-9', r'6,000|6000'),
    ('https://politi.dk/oestjyllands-politi/doegnrapporter/doegnrapport14122026/2026/12/14', 'pirattaxa|pirattaxi'),
    ('https://www.nasa.gov/blogs/watch-the-skies/2026/12/08/dark-skies-dazzling-streaks-your-guide-to-the-2026-geminids/', r'\b50\b|December 17'),
    ('https://www.nasa.gov/news-release/kazakhstan-joins-artemis-accords-as-nasa-reaches-record-signing-year/', '79th'),
    ('https://www.bbc.co.uk/news/articles/ckedq7xpxql7o', 'cyber|technical'),
    ('https://www.reuters.com/technology/metas-instagram-facebook-whatsapp-down-thousands-us-users-downdetector-shows-2026-12-14/', 'cyber|technical'),
]


class Paragraphs(HTMLParser):
    active = False

    def handle_starttag(self, tag, attrs):
        if tag == 'p':
            self.active = True

    def handle_endtag(self, tag):
        if tag == 'p':
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.parts.append(data)


def probe(url, pattern):
    with urlopen(Request(url, headers={'User-Agent':'Morgenavisen source check/1.0'}), timeout=15) as response:
        raw = response.read(3000000).decode('utf-8', 'replace')
        if response.geturl().rstrip('/') != url.rstrip('/') or re.search(
                r'"isAccessibleForFree"\s*:\s*"?false', raw, re.I):
            return 'redirect or restricted'
    parser = Paragraphs()
    parser.parts = []
    parser.feed(raw)
    text = ' '.join(' '.join(parser.parts).split())
    match = re.search(pattern, text, re.I)
    if not match:
        return 'no match'
    first = len(text[:match.start()].split())
    context = ' '.join(text.split()[max(0, first-9):first+14])
    return hashlib.sha256(text.encode()).hexdigest() + ' ' + context.replace('::', ' ')


if __name__ == '__main__':
    for i, (url, pattern) in enumerate(REFERENCES):
        try:
            print('Source', i, probe(url, pattern))
        except HTTPError as exc:
            print('Source', i, exc.code)
        except Exception as exc:
            print('Source', i, type(exc).__name__)
