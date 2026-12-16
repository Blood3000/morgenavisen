import unittest
from replay_rewrites import ROOT, compare, read


class RewriteTest(unittest.TestCase):
    def setUp(self):
        self.rows = read(ROOT/'tests/rewrites.json')
        self.archive = {s['url']: s for group in read(ROOT/'data/news.json')['articles']
                        for s in group['sources']}
        self.reviews = read(ROOT/'tests/rewrite_decisions.json')

    def result(self, i, decisions=None):
        return next(compare([self.rows[i]], self.archive,
                            self.reviews if decisions is None else decisions))[1]

    def test_primary_archive(self):
        self.assertEqual(len(self.rows), 5)
        self.assertEqual([self.result(i) for i in range(1, 5)],
                         ['reviewed', 'reviewed', 'hold', 'reviewed'])
        # Simulate the missing earlier snapshot even if a future RSS file includes it.
        self.archive.pop(self.rows[0]['claims'][1][1][0][0], None)
        with self.assertRaisesRegex(ValueError, 'unavailable source'):
            self.result(0)

    def test_old_judgements_do_not_transfer(self):
        _, old = read(ROOT/'tests/claim_reviews.json')
        for i in range(1, 5):
            self.assertEqual(self.result(i, old), 'hold')

    def test_forecast_does_not_become_observation(self):
        row = self.rows[1]
        row['summary'] = row['claims'][0][0] = 'Geminiderne toppede den 14. december.'
        self.assertEqual(self.result(1), 'hold')

    def test_changed_title(self):
        self.rows[4]['title'] = 'Genterapi er bevist årsag til kræft'
        self.assertEqual(self.result(4), 'hold')

    def test_missing_publication_time(self):
        self.assertIsNone(self.rows[3]['pending_source']['published'])
        self.assertEqual(self.result(3), 'hold')
