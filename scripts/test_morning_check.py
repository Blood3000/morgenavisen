import json
import subprocess
import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from morning_check import assess, run


class MorningTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src, self.dst = (Path(tmp.name)/n for n in ('snapshot','candidate'))
        self.now = datetime.fromisoformat('2026-12-16T04:05:44+00:00')
        self.data = dict(updated='2026-12-16T03:30:00+00:00',articles=[
            dict(sources=[dict(url=f'https://example.org/{i}',title='Titel',name=str(i%3),
                 published='Tue, 15 Dec 2026 22:00:00 GMT')]) for i in range(5)])

    def test_primary(self):
        self.src.write_text(json.dumps(self.data))
        retry = Mock()
        self.assertEqual(run(self.src,self.dst,lambda:self.now,retry),'primary')
        retry.assert_not_called()

    def test_delay(self):
        old = json.dumps(dict(self.data,updated='2026-12-15T23:41:02+00:00'))
        self.src.write_text(old)
        retry = Mock(return_value=self.data)
        self.assertEqual(run(self.src,self.dst,lambda:self.now,retry),'reserve')
        retry.assert_called_once()
        self.assertEqual(self.src.read_text(),old)
        self.assertEqual(json.loads(self.dst.read_text()),self.data)

    def test_no_overwrite(self):
        self.dst.write_text('bevar')
        with self.assertRaises(ValueError):
            run(self.src,self.dst,lambda:self.now)
        self.assertEqual(self.dst.read_text(),'bevar')

    def test_no_repeat_on_timeout(self):
        retry = Mock(side_effect=subprocess.TimeoutExpired('collect',300))
        self.assertEqual(run(self.src,self.dst,lambda:self.now,retry),'collection_failed')
        retry.assert_called_once()
        self.assertFalse(self.dst.exists())

    def test_duplicate_urls(self):
        self.data['articles']=[self.data['articles'][0]]*10
        self.assertEqual(assess(self.data,self.now),('thin',1,1))

    def test_future(self):
        self.data['updated']='2026-12-16T05:30:00+00:00'
        self.assertEqual(assess(self.data,self.now)[0],'invalid')

    def test_summer(self):
        then=datetime.fromisoformat('2026-07-14T03:00:00+00:00')
        self.data['updated']='2026-07-14T02:30:00+00:00'
        self.assertEqual(assess(self.data,then),('thin',0,0))

    def test_before_cutoff(self):
        retry=Mock()
        self.assertEqual(run(self.src,self.dst,lambda:self.now.replace(hour=3),retry),'wait')
        retry.assert_not_called()
