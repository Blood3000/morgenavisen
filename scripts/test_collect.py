import unittest
from collect import group

def article(title, url, date='Fri, 11 Dec 2026 10:00:00 GMT'):
    return {'section':'Verden','title':title,'sources':[{'name':url,'title':title,'url':url,'published':date}]}

class GroupTests(unittest.TestCase):
    def test_related(self):
        a = article('European leaders approve new climate agreement','https://a.example')
        b = article('European leaders approve new climate agreement today','https://b.example')
        result = group([a,b])
        self.assertEqual(len(result),1)
        self.assertEqual(len(result[0]['sources']),2)
    def test_unrelated(self):
        self.assertEqual(len(group([article('European leaders approve climate agreement','https://a.example'),article('NASA launches satellite into orbit','https://b.example')])),2)
    def test_distinct_police_reports(self):
        a = article('Nordsjællands Politi uddrag af døgnrapporten 10 11 december 2026','https://politi.dk/doegnrapporter/a','Fri, 11 Dec 2026 00:00:00 GMT')
        b = article('Nordsjællands Politi uddrag af døgnrapporten 9 10 december 2026','https://politi.dk/doegnrapporter/b','Thu, 10 Dec 2026 00:00:00 GMT')
        for x in (a,b):
            x['section'] = 'Lokalt'
            x['sources'][0]['name'] = 'Nordsjællands Politi (døgnrapport)'
        self.assertEqual(len(group([a,b])),2)
    def test_old(self):
        self.assertEqual(len(group([article('European leaders approve new climate agreement','https://a.example'),article('European leaders approve new climate agreement','https://b.example','Mon, 07 Dec 2026 10:00:00 GMT')])),2)

if __name__ == '__main__':
    unittest.main()
