"""Fixed follow-up cohort. Reuse the unchanged inference and scoring routines."""
import json
import sys
from pathlib import Path
from unittest.mock import patch

import second_read
import score_second_read

CASES = second_read.ROOT/'tests/holdout04.json'


def pairs():
    for _, publisher, excerpt, good, bad in json.loads(CASES.read_text()):
        yield publisher + ': ' + excerpt, good, bad


def report(log):
    with patch.object(score_second_read, 'pairs', pairs):
        results = list(score_second_read.score(log))
    for mode in ('model', 'numbers', 'combined'):
        misses, alarms = [], []
        for i, good, supported, extra, names in results:
            accept = supported and not (mode != 'model' and extra or mode == 'combined' and names)
            if good and not accept:
                alarms.append(i)
            if not good and accept:
                misses.append(i)
        print(mode, 'misses', misses, 'false alarms', alarms)


if __name__ == '__main__':
    if len(sys.argv) == 2:
        report(Path(sys.argv[1]).read_text())
    else:
        with patch.object(second_read, 'pairs', pairs):
            second_read.main()
