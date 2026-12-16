import io
import json
import unittest
from contextlib import redirect_stdout

import holdout04
import second_read


class HoldoutTest(unittest.TestCase):
    def test_disjoint_urls(self):
        rows = json.loads(holdout04.CASES.read_text())
        old, _ = json.loads((second_read.ROOT/'tests/fresh_review.json').read_text())
        urls = {r[0] for r in rows}
        self.assertEqual(len(urls), 16)
        self.assertFalse(urls.intersection(old))

    def test_inputs(self):
        pairs = list(holdout04.pairs())
        self.assertEqual(len(pairs), 16)
        self.assertEqual(len({s for s, _, _ in pairs}), 16)
        self.assertEqual(len({t for _, g, b in pairs for t in (g, b)}), 32)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            holdout04.report('CHECK04 0 1 neutral')

    def test_counting(self):
        log = ''.join(f'CHECK04 {i} {j} neutral\n' for i in range(16) for j in (0, 1))
        out = io.StringIO()
        with redirect_stdout(out):
            holdout04.report(log)
        self.assertIn('combined misses [] false alarms ' + str(list(range(16))), out.getvalue())
        self.assertEqual(len(list(second_read.pairs())), 14)
