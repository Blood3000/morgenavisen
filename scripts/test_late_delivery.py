import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import Mock

from late_delivery import LOCAL, check_once, retry


class Delivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.now = datetime(2026, 12, 17, 5, 5, tzinfo=LOCAL)
        self.data = dict(updated="2026-12-17T05:23:05+01:00", articles=[
            dict(sources=[dict(name=str(i), url=f"https://example.org/{i}",
                               title="test", published="Thu, 17 Dec 2026 03:00:00 GMT")])
            for i in range(5)])

    def clock(self):
        return self.now

    def wait(self, seconds):
        self.now += timedelta(seconds=seconds)

    def test_late_then_repeated(self):
        self.assertEqual(retry(lambda: self.data, self.folder, self.clock, self.wait), "queued")
        self.assertEqual(self.now.minute, 25)
        self.assertEqual(check_once(lambda: self.data, self.folder, self.clock), "duplicate")
        self.assertEqual(json.loads((self.folder/"2026-12-17.json").read_text()), self.data)

    def test_timeout(self):
        load = Mock(side_effect=OSError)
        self.assertEqual(retry(load, self.folder, self.clock, self.wait), "blocked")
        self.assertEqual(load.call_count, 6)
        self.assertFalse(list(self.folder.iterdir()))

    def test_event_during_wait(self):
        def event(seconds):
            self.wait(seconds)
            if self.now.minute == 25:
                self.assertEqual(check_once(lambda: self.data, self.folder, self.clock), "queued")
        self.assertEqual(retry(lambda: None, self.folder, self.clock, event), "duplicate")

    def test_day_boundary(self):
        self.now = self.now.replace(hour=23, minute=59)
        self.assertEqual(retry(lambda: None, self.folder, self.clock, self.wait), "expired")
