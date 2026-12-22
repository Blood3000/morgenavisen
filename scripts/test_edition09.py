import unittest
from datetime import datetime, timezone
from edition09 import candidates, excerpt

class Edition(unittest.TestCase):
    def test_selection(self):
        s = dict(url='https://ing.dk/a', title='Danish offshore turbine', name='Ing',
                 published='Tue, 22 Dec 2026 03:00:00 GMT', description='A turbine')
        data = dict(articles=[dict(sources=[s,s,dict(s,url='https://ing.dk.example/b')])])
        self.assertEqual(candidates(data, datetime(2026,12,22,4,tzinfo=timezone.utc)), [s])
        self.assertFalse(candidates(data, datetime(2026,12,23,4,tzinfo=timezone.utc)))
        p = 'Danish offshore turbine ' + 'production '*7
        html = '<article><p>Sign up for our email</p>'+''.join(
            f'<p>{p}{i}.</p>' for i in range(30))+'</article>'
        self.assertEqual(excerpt(s,html),p+'0.')
        self.assertIsNone(excerpt(s,html.replace('Danish offshore','Other item')))
        self.assertIsNone(excerpt(s,html+' "isAccessibleForFree":false'))
