import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from paper import build, candidates, choose, rank

PROFILE = dict(area=['Helsingør'], topics=['energi'])


def sample():
    return dict(updated='2026-12-14T11:00:00+00:00', articles=[
        dict(sources=[dict(name='Kilde', title='Titel', description='Tekst',
                           published='Mon, 14 Dec 2026 10:00:00 GMT',
                           url=f'https://example.org/{i}')]) for i in range(2)])


class PaperTest(unittest.TestCase):
    def test_local(self):
        self.assertIsNone(rank('Elskabsbrand i Aarhus', PROFILE))
        self.assertGreater(rank('Elskabsbrand i Helsingør', PROFILE), 0)
        self.assertGreater(rank('Elskabsbrand i Aarhus med landsdækkende strømsvigt', PROFILE), 0)

    def test_cache(self):
        data, archive = sample(), {}
        old = candidates(data, archive, PROFILE)
        reviews = {x['id']:{x['version']:dict(approved=True,event=x['id'],section='A',
                   title='Titel',summary='Resume')} for x in old}
        data['articles'][0]['sources'][0]['description'] = 'Rettet'
        data['articles'].reverse()
        rows = candidates(data, archive, PROFILE)
        self.assertEqual(len(archive), 2)
        self.assertEqual(len(archive[old[0]['id']]), 2)
        selected, _ = choose(rows,reviews,20)
        self.assertEqual([x['id'] for x in selected], [old[1]['id']])
        self.assertNotIn('description',json.dumps(selected))

    def test_empty_preserves_release(self):
        with TemporaryDirectory() as d:
            path = Path(d)
            (path/'edition.html').write_text('sidste gode')
            with self.assertRaises(ValueError):
                build(sample(),path,path,PROFILE)
            self.assertEqual((path/'edition.html').read_text(),'sidste gode')

    def test_duplicate_and_budget(self):
        queue = candidates(sample(), {}, PROFILE)
        reviews = {x['id']:{x['version']:dict(approved=True,event='fælles',section='A',
                   title='Titel',summary='Resume')} for x in queue}
        self.assertEqual(len(choose(queue,reviews,20)[0]),1)
        self.assertFalse(choose(queue,reviews,0)[0])

    def test_freshness(self):
        data = sample()
        data['updated']='2026-12-16T11:00:00+00:00'
        self.assertFalse(candidates(data, {}, PROFILE))
