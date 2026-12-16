"""One-off editorial rehearsal. Only output row numbers and review signals."""
import hashlib
import json
from pathlib import Path
from unittest.mock import patch
import second_read
from context04 import hints
from score_second_read import standalone, new_names


def check(classify):
    raw = Path('snapshot/data/news.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != '762b03b9d52b4eac1af24dd3c37d33a9b88f36bcae9e2afca06afe2298c3b3ea':
        raise ValueError('snapshot changed')
    articles = json.loads(raw)['articles']
    for i, draft in json.loads(Path('tests/draft04.json').read_text()).items():
        s = articles[int(i)]['sources'][0]
        source = s['name'] + ': ' + s['title'] + '. ' + s['description'][:460]
        flags = hints(source, draft)
        if standalone(draft)-standalone(source):
            flags.append('number')
        if new_names(source, draft):
            flags.append('name')
        print('DRAFT04', i, classify(source, draft), ','.join(flags) or 'clear')
    return []


if __name__ == '__main__':
    with patch.object(second_read, 'evaluate', check):
        second_read.main()
