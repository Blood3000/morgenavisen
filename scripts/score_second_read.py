"""Score a saved second_read run without rerunning the model."""
import re
import sys
from pathlib import Path
from second_read import pairs
from summary_audit import NUMBER


def standalone(text):
    return {m.group() for m in NUMBER.finditer(text)
            if not (m.start() and text[m.start()-1].isalpha())}


def new_names(source, draft):
    # Exploratory: flag changed parts of a multi-word proper name.
    def parts(text):
        cleaned = re.sub(r'^Ifølge ', '', text)
        return {word for span in re.findall(r'\b[A-ZÆØÅ]\w*(?: [A-ZÆØÅ]\w*)+', cleaned)
                for word in span.casefold().split()}
    return parts(draft) - set(re.findall(r'\w+', source.casefold()))


def score(log):
    rows = list(pairs())
    parsed = {}
    for i, good, label in re.findall(r'CHECK04 (\d+) ([01]) (\w+)', log):
        key = (int(i), int(good))
        if key in parsed or label not in ('entailment', 'neutral', 'contradiction'):
            raise ValueError('bad or duplicate result')
        parsed[key] = label
    if set(parsed) != {(i, j) for i in range(len(rows)) for j in (0, 1)}:
        raise ValueError('incomplete run')
    for i, (source, good, bad) in enumerate(rows):
        for j, draft in enumerate((bad, good)):
            numbers = standalone(draft) - standalone(source)
            yield i, bool(j), parsed[i, j] == 'entailment', bool(numbers), bool(new_names(source, draft))


if __name__ == '__main__':
    results = list(score(Path(sys.argv[1]).read_text()))
    for group in (range(8), range(8, 14), range(14)):
        for mode in ("model", "numbers", "names+numbers"):
            misses, false_alarms = [], []
            for i, good, supported, extra, names in results:
                if i not in group:
                    continue
                accept = supported and not (mode != 'model' and extra or mode == 'names+numbers' and names)
                if good and not accept:
                    false_alarms.append(i)
                if not good and accept:
                    misses.append(i)
            print(group, mode, 'misses', misses, 'false alarms', false_alarms)
