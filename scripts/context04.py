"""Conservative bilingual review hints. No publishing or automatic factual verdict."""
from decimal import Decimal
import json
from pathlib import Path
import re
import sys
from unittest.mock import patch

import holdout04
import score_second_read
import second_read

UNITS = {
    'GBP': '£ gbp pund pounds pound', 'USD': '$ usd dollar dollars',
    'EUR': '€ eur euro euros', 'DKK': 'kr kroner dkk',
    'percent': '% procent percent', 'km': 'km kilometer kilometers',
    'minutes': 'minutter minutes', 'people': 'personer people',
}
DIRECTIONS = {'north': 'north northern nord nordlig nordlige',
              'south': 'south southern syd sydlig sydlige',
              'east': 'east eastern øst østlig østlige',
              'west': 'west western vest vestlig vestlige'}
ORDER = {'before': 'before før inden', 'after': 'after efter'}
SCALE = {'million': 10**6, 'millioner': 10**6, 'mio': 10**6,
         'billion': 10**9, 'milliarder': 10**9, 'mia': 10**9}
UNIT = {w: key for key, terms in UNITS.items() for w in terms.split()}


def quantities(text):
    tokens = re.findall(r'\d+(?:[.,]\d+)?|[^\W\d_]+|[£€$%]', text.casefold())
    for i, t in enumerate(tokens):
        if not t[0].isdigit():
            continue
        if re.search(r'[.,]\d{3}$', t):
            continue  # ambiguous locale, do not infer a conversion
        prefix = tokens[i-1] if i else ''
        following = tokens[i+1:i+3] + ['', '']
        factor = SCALE.get(following[0], 1)
        suffix = following[int(factor != 1)]
        unit = UNIT.get(prefix if prefix in ('£', '$', '€') else suffix)
        if unit:
            yield unit, Decimal(t.replace(',', '.')) * factor


def concepts(text, mapping):
    tokens = set(re.findall(r'\w+', text.casefold()))
    return {key for key, values in mapping.items() if tokens.intersection(values.split())}


def hints(source, draft):
    flags = []
    if set(quantities(draft)) - set(quantities(source)):
        flags.append('quantity')
    for key, mapping in [('time', ORDER), ('direction', DIRECTIONS)]:
        original, revised = concepts(source, mapping), concepts(draft, mapping)
        if original and revised - original:
            flags.append(key)
    return flags


def pairs():
    path = second_read.ROOT/'tests/context04.json'
    yield from json.loads(path.read_text())


def report(dataset, log):
    rows = list(dataset())
    with patch.object(score_second_read, 'pairs', dataset):
        scores = list(score_second_read.score(log))
    for mode in ('baseline', 'extended'):
        misses, alarms = [], []
        for i, good, supported, extra, names in scores:
            source, correct, wrong = rows[i]
            flags = hints(source, correct if good else wrong)
            accepted = supported and not extra and not names and not (mode == 'extended' and flags)
            if good and not accepted:
                alarms.append(i)
            if not good and accepted:
                misses.append(i)
        print(mode, 'misses', misses, 'false alarms', alarms)


if __name__ == '__main__':
    if len(sys.argv) == 1:
        with patch.object(second_read, 'pairs', pairs):
            second_read.main()
    else:
        report(holdout04.pairs, (second_read.ROOT/'tests/holdout04.txt').read_text())
        report(pairs, Path(sys.argv[1]).read_text())
