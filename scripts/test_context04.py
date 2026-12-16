import unittest
from context04 import hints, pairs, quantities
from holdout04 import pairs as previous


class ContextTest(unittest.TestCase):
    def test_previous_failures(self):
        for i, flag in [(4, 'time'), (6, 'quantity'), (14, 'direction')]:
            source, correct, wrong = list(previous())[i]
            self.assertEqual(hints(source, correct), [])
            self.assertIn(flag, hints(source, wrong))

    def test_values(self):
        self.assertEqual(list(quantities('£30 og €5 million')), [('GBP', 30), ('EUR', 5000000)])
        self.assertFalse(hints('8.8 percent', '8,8 procent'))
        self.assertTrue(hints('4 kroner', '4 euro'))

    def test_preserve_scale(self):
        self.assertFalse(hints('€3 million', '3 millioner euro'))
        self.assertTrue(hints('€3 million', '3 euro'))

    def test_time_and_place(self):
        self.assertFalse(hints('after sunset in northern India', 'efter solnedgang i det nordlige Indien'))
        self.assertEqual(hints('north after', 'syd før'), ['time', 'direction'])

    def test_ambiguous_roles(self):
        # Both values are present. No binding to the individual recipient.
        self.assertFalse(hints('A fik 5 kr og B fik 10 kr', 'B fik 5 kr'))

    def test_examples(self):
        self.assertEqual(len(list(pairs())), 15)
        self.assertEqual(len({t for _, a, b in pairs() for t in (a, b)}), 30)
