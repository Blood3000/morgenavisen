import unittest
from extract_article import extract_html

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
