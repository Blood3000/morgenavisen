import unittest
from datetime import date
from edition import select

class EditionTest(unittest.TestCase):
    def test_theme_reserved(self):
        r = dict(id='a',first_seen='2026-12-13T10:00:00+00:00',themes=['Tuesday'],daily_candidate=True,published_editions=[])
        a = {'articles':[r]}
        p = {'timezone':'Europe/Copenhagen'}
        self.assertEqual(select(a,date(2026,12,13),p),[])
        self.assertEqual(select(a,date(2026,12,14),p),[])
        self.assertEqual(select(a,date(2026,12,15),p),[r])
        r['published_editions'].append('2026-12-15')
        self.assertEqual(select(a,date(2026,12,20),p),[])
    def test_daily(self):
        r = dict(first_seen='2026-12-13T10:00:00+00:00',themes=[],daily_candidate=True)
        self.assertEqual(select({'articles':[r]},date(2026,12,13),{'timezone':'Europe/Copenhagen'}),[r])
