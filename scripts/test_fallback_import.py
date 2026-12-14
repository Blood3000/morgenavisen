import unittest
from fallback_import import validate,snapshot_id

class TestFallback(unittest.TestCase):
    def setUp(self):
        self.s={'articles':[{'sources':[{'url':'https://example.com/a','title':'Example','name':'Example'}]}]}
        self.b={'input_sha256':snapshot_id(self.s),'results':[{'original_url':'https://example.com/a','status':'supported','summary':'Test summary','evidence':[{'url':'https://example.org/b','name':'Test source','finding':'Synthetic evidence'}]}]}
    def test_valid(self):
        self.assertEqual(validate(self.s,self.b)[0]['original_source']['title'],'Example')
    def test_stale(self):
        self.b['input_sha256']='wrong'
        with self.assertRaises(ValueError): validate(self.s,self.b)
    def test_no_evidence(self):
        self.b['results'][0]['evidence']=[]
        with self.assertRaises(ValueError): validate(self.s,self.b)
    def test_unknown_original(self):
        self.b['results'][0]['original_url']='https://example.com/unknown'
        with self.assertRaises(ValueError): validate(self.s,self.b)
