import unittest
from summary_audit import inspect, digest


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.title = 'Nye tog i Aarhus'
        self.summary = 'DSB sender 12 tog til Aarhus og 4 til Odense mandag kl. 08.15.'
        self.source = dict(name='DSB', url='https://example.org/a',
                           published='Mon, 14 Dec 2026 06:00:00 GMT',
                           title='Nye tog på vej', description=self.summary)
        self.reviewed = {digest([self.title, self.summary, self.source])}

    def audit(self, summary, **changes):
        return inspect(self.title, summary, {**self.source, **changes}, self.reviewed)

    def test_exact_review(self):
        self.assertEqual(self.audit(self.summary), ('reviewed', []))
        self.assertEqual(inspect(self.title, self.summary, self.source)[0], 'hold')

    def test_headlines(self):
        for text in ['NYE  tog i Aarhus!', 'Nye tog på vej…', '']:
            self.assertEqual(self.audit(text)[0], 'stop')

    def test_no_evidence(self):
        for args in [dict(description=None), dict(description='Nye tog på vej'),
                     dict(url='javascript:bad'), dict(published='bad')]:
            self.assertEqual(self.audit(self.summary, **args)[0], 'stop')

    def test_changed_facts(self):
        for old, new, kind in [('12', '120', 'number'), ('08.15', '08.51', 'number'),
                               ('Aarhus', 'Viborg', 'name'), ('DSB', 'SAS', 'name'),
                               ('mandag', 'tirsdag', 'time')]:
            state, hints = self.audit(self.summary.replace(old, new))
            self.assertEqual(state, 'hold')
            self.assertIn(kind, hints)

    def test_meaning_changes_require_review_even_with_same_tokens(self):
        for text in [self.summary.replace('sender', 'sender ikke'),
                     'DSB sender 4 tog til Aarhus og 12 til Odense mandag kl. 08.15.',
                     self.summary + ' Det skyldes strejke.']:
            self.assertEqual(self.audit(text), ('hold', ['meaning_unchecked']))

    def test_source_revision(self):
        self.assertEqual(self.audit(self.summary, description=self.summary+' Rettet.')[0], 'hold')

    def test_background(self):
        self.assertEqual(self.audit(self.summary+' Redaktionel baggrund: test')[0], 'stop')
