"""Offline evidence trace. Editorial judgements come from separate trusted records."""
from paper import digest
from summary_audit import words, usable


def review_key(title, summary, start, end, links, archive):
    # Bind context, claim boundaries, exact excerpts and source versions together.
    return digest([title, summary, start, end,
                   [[url, quote, digest(archive[url])] for url, quote in links]])


def audit(title, summary, claims, archive, decisions):
    """Cover the entire summary in order. Never infer support from word overlap."""
    if not words(summary) or not words(title) or words(summary) == words(title):
        raise ValueError('empty or headline')
    cursor = 0
    results = []
    for part, links in claims:
        if not words(part) or not summary.startswith(part, cursor):
            raise ValueError('claim gap or mismatch')
        end = cursor + len(part)
        for url, quote in links:
            source = archive.get(url)
            if not source or not usable(source) or source['url'] != url:
                raise ValueError('unavailable source')
            if not words(quote) or quote not in source['description']:
                raise ValueError('untraceable excerpt')
            if words(summary) == words(source['title']):
                raise ValueError('headline')
        verdict = 'missing'
        if links:
            key = review_key(title, summary, cursor, end, links, archive)
            verdict = decisions.get(key, 'unchecked')
            if verdict not in ('supported', 'partial', 'contradicted', 'unchecked'):
                raise ValueError('invalid review')
        results.append(verdict)
        cursor = end
    if cursor != len(summary):
        raise ValueError('uncovered text')
    return ('reviewed' if all(v == 'supported' for v in results) else 'hold', results)


def replay(earlier_snapshot):
    """Compare the archived five summaries with separately recorded editorial judgements."""
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]

    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))

    archive = {s['url']: s for path in (Path(earlier_snapshot), root/'data/news.json')
               for a in read(path)['articles'] for s in a['sources']}
    rows = read(root/'data/capacity-probe-5.json')['results']
    plans, decisions = read(root/'tests/claim_reviews.json')
    for row, plan in zip(rows, plans, strict=True):
        print(row['title'], audit(row['title'], row['summary_da'], plan, archive, decisions))


if __name__ == '__main__':
    import sys
    replay(sys.argv[1])
