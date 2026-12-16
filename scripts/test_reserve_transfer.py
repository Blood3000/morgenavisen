import unittest
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from reserve_transfer import freeze, receive


class TransferTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 16, 5, tzinfo=timezone.utc)
        self.context = dict(RUN_ID="1", RUN_ATTEMPT="1", SHA="abc")
        rows = [dict(name=str(i % 3), url=f"https://example.org/{i}", title=str(i),
                     published=format_datetime(self.now), description="omitted") for i in range(90)]
        self.data = dict(updated=self.now.isoformat(), articles=[dict(sources=rows)])
        self.raw, self.digest = freeze(self.data, self.context, self.now)

    def test_receive(self):
        rows, outlets = receive(self.raw, self.digest, self.context, self.now)
        self.assertEqual((len(rows), outlets, rows[-1]["index"]), (80, 3, 79))
        self.assertNotIn(b"omitted", self.raw)

    def test_other_valid_file(self):
        self.data["articles"][0]["sources"][0]["title"] = "new"
        other, _ = freeze(self.data, self.context, self.now)
        with self.assertRaisesRegex(ValueError, "digest"):
            receive(other, self.digest, self.context, self.now)

    def test_replay(self):
        for k in self.context:
            with self.assertRaisesRegex(ValueError, "run"):
                receive(self.raw, self.digest, {**self.context, k:"other"}, self.now)

    def test_age(self):
        for delta in [-1, 1801]:
            with self.assertRaisesRegex(ValueError, "time"):
                receive(self.raw, self.digest, self.context, self.now+timedelta(seconds=delta))

    def test_insufficient(self):
        self.data["articles"][0]["sources"] = self.data["articles"][0]["sources"][:4]
        with self.assertRaises(ValueError):
            freeze(self.data, self.context, self.now)
