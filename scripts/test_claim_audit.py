import unittest
from claim_audit import audit, review_key
from summary_audit import find_source


class Claims(unittest.TestCase):
    def setUp(self):
        self.title = 'Togtrafik'
        self.parts = ['DSB sender 12 tog til Aarhus. ', 'Der er 4 tog til Odense.']
        self.summary = ''.join(self.parts)
        self.archive = {}
        self.claims = []
        self.decisions = {}
        cursor = 0
        for i, part in enumerate(self.parts):
            url = f'https://example.org/{i}'
            links = [(url, part.strip())]
            self.archive[url] = dict(name='DSB', title='Køreplan', url=url,
                                     published='Mon, 14 Dec 2026 06:00:00 GMT',
                                     description='Mandag. '+part.strip())
            self.claims.append((part, links))
            key = review_key(self.title, self.summary, cursor, cursor+len(part), links, self.archive)
            self.decisions[key] = 'supported'
            cursor += len(part)

    def check(self):
        return audit(self.title, self.summary, self.claims, self.archive, self.decisions)

    def test_two_sources(self):
        self.assertEqual(self.check(), ('reviewed', ['supported', 'supported']))

    def test_missing_claim(self):
        self.claims.pop()
        with self.assertRaises(ValueError):
            self.check()

    def test_empty_evidence(self):
        self.claims[1][1].clear()
        self.assertEqual(self.check(), ('hold', ['supported', 'missing']))

    def test_fabricated_quote(self):
        self.claims[0][1][0] = ('https://example.org/0', 'DSB sender 13 tog')
        with self.assertRaises(ValueError):
            self.check()

    def test_context_changes(self):
        self.archive['https://example.org/0']['description'] += ' Rettelse.'
        self.assertEqual(self.check(), ('hold', ['unchecked', 'supported']))

    def test_meaning(self):
        for part in ['DSB sender ikke 12 tog til Aarhus. ', 'DSB sender 4 tog til Aarhus. ']:
            self.summary = part+self.parts[1]
            self.claims[0] = (part, self.claims[0][1])
            self.assertEqual(self.check()[0], 'hold')

    def test_unrelated_real_quote(self):
        self.claims[0] = (self.parts[0], self.claims[1][1])
        self.assertEqual(self.check()[0], 'hold')

    def test_partial_or_contradicted(self):
        for verdict in ['partial', 'contradicted']:
            self.decisions[next(iter(self.decisions))] = verdict
            self.assertEqual(self.check()[0], 'hold')

    def test_bbc_tracking_only(self):
        url = 'https://www.bbc.co.uk/news/articles/a'
        sources = {url+'?at_medium=RSS&at_campaign=rss': 'match'}
        self.assertEqual(find_source(sources, url), 'match')
        for suffix in ('?id=2', '#other', 'b'):
            self.assertIsNone(find_source(sources, url+suffix))
