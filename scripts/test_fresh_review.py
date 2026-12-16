import unittest
from datetime import timedelta
from email.utils import format_datetime
from fresh_review import CHECK, copies, fresh, screen
from claim_audit import review_key


class FreshReviewTest(unittest.TestCase):
    def setUp(self):
        self.s = dict(name='Test', url='https://example.org/a', title='Togtrafik',
                      published=format_datetime(CHECK-timedelta(hours=23)),
                      description='Toget kører uden stop.')
        self.case = dict(title='Tog', summary='Toget kører uden stop.', quote='uden stop')
        key = review_key('Tog', self.case['summary'], 0, len(self.case['summary']),
                         [(self.s['url'], 'uden stop')], {self.s['url']: self.s})
        self.decisions = {key: 'supported'}

    def test_expiry_after_review(self):
        self.assertEqual(screen(self.s, self.case, self.decisions, CHECK), 'candidate')
        self.assertTrue(fresh(self.s, CHECK+timedelta(hours=1)))
        self.assertEqual(screen(self.s, self.case, self.decisions,
                                CHECK+timedelta(hours=1, seconds=1)), 'stale')

    def test_invalid_times(self):
        for date in (None, '', 'not a date', format_datetime(CHECK+timedelta(seconds=1))):
            self.assertFalse(fresh(dict(self.s, published=date), CHECK))

    def test_edited_meaning(self):
        changed = dict(self.case, summary='Toget kører med stop.')
        self.assertEqual(screen(self.s, changed, self.decisions, CHECK), 'hold')

    def test_no_prior_review(self):
        self.assertEqual(screen(self.s, self.case, {}, CHECK), 'hold')

    def test_headline_without_excerpt(self):
        self.assertEqual(screen(dict(self.s, description=None),
                                dict(self.case, summary='Togtrafik'), {}, CHECK), 'headline')
        self.assertEqual(screen(dict(self.s, description=None),
                                self.case, {}, CHECK), 'missing_evidence')

    def test_identical_feeds(self):
        other = dict(self.s, name='Copy', description='Toget kører uden stop!')
        self.assertEqual(copies(self.s, [self.s, other]), {'Test', 'Copy'})
        self.assertEqual(copies({}, [{}, {}]), set())
