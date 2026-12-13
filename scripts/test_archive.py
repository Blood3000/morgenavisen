import unittest
from archive import merge

def snapshot():
    return {'updated':'2026-12-13T12:00:00+00:00','articles':[{'title':'AI research','section':'Teknologi','sources':[{'url':'https://example.com/a','title':'AI research','published':'Sun, 13 Dec 2026 10:00:00 GMT','description':'Research'}]}]}

class ArchiveTests(unittest.TestCase):
    def test_repeat(self):
        a={}
        self.assertEqual(merge(snapshot(),a)['new'],1)
        r=a['articles'][0]
        identity=r['id']
        r['processing_status']='processed'
        self.assertEqual(merge(snapshot(),a)['new'],0)
        self.assertEqual(len(a['articles']),1)
        self.assertEqual(r['id'],identity)
        self.assertEqual(r['processing_status'],'processed')
        self.assertEqual(r['themes'],['Monday'])
    def test_old(self):
        s=snapshot()
        s['updated']='2026-12-20T12:00:00+00:00'
        self.assertEqual(merge(s,{})['old'],1)
    def test_changed_source(self):
        a={}
        s=snapshot()
        merge(s,a)
        a['articles'][0]['processing_status']='processed'
        s['articles'][0]['sources'][0]['description']='Updated'
        merge(s,a)
        self.assertEqual(a['articles'][0]['processing_status'],'pending')

if __name__=='__main__':
    unittest.main()
