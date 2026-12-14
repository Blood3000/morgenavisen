import unittest
from extract_article import extract_html, extract
from unittest.mock import patch

class TestExtract(unittest.TestCase):
    def test_long(self):
        r=extract_html('<nav><p>ignore</p></nav><article><p>'+('word '*260)+'</p></article>')
        self.assertEqual(r['status'],'review_required')
        self.assertEqual(r['words'],260)
        self.assertNotIn('ignore',r['text'])
    def test_short(self):
        self.assertEqual(extract_html('<article><p>short</p></article>')['status'],'search_needed')
    def test_paywall(self):
        self.assertEqual(extract_html('<script>{"isAccessibleForFree":false}</script><article><p>'+('word '*300)+'</p></article>')['reason'],'paywall_signal')

    def test_dr_rolling_feed_requires_fallback(self):
        with patch('extract_article.urlopen') as request:
            r=extract({'name':'DR','url':'https://www.dr.dk/nyheder/seneste/test','title':'Test'})
            self.assertEqual(r['reason'],'dr_live_feed_unverified')
            self.assertEqual(r['status'],'search_needed')
            request.assert_not_called()
