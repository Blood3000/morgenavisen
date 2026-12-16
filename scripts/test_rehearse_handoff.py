import unittest
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from urllib.request import Request

from extract_article import extract
from morning_check import run
from rehearse_handoff import Cooldown, check, select


class HandoffTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 16, 4, 5, tzinfo=timezone.utc)
        self.rows = [dict(name=str(i % 3), url=f"https://example.org/{i}",
                          title=f"Test {i}", published=format_datetime(self.now))
                     for i in range(6)]
        self.data = self.snapshot(self.rows)

    def snapshot(self, rows):
        return dict(updated=self.now.isoformat(), articles=[dict(sources=rows)])

    def test_limit_after_filters(self):
        rows = [dict(self.rows[i % 3], url=f"https://example.org/{i}") for i in range(100)]
        bad = [dict(rows[0], published=format_datetime(self.now + timedelta(hours=h)))
               for h in [-25, 1]]
        sample = select(self.snapshot(bad + rows + rows), self.now, [rows[0]["url"]])
        self.assertEqual(len(set(s["url"] for s in sample)), 80)
        self.assertNotIn(rows[0]["url"], [s["url"] for s in sample])
        self.assertFalse(select(self.data, self.now, [s["url"] for s in self.rows[:2]]))

    def test_thin_reserve_stops(self):
        with TemporaryDirectory() as tmp:
            dst = Path(tmp)/"candidate"
            for rows in [self.rows[:4], [dict(s, name="BBC") for s in self.rows]]:
                retry = Mock(return_value=self.snapshot(rows))
                self.assertEqual(run(Path(tmp)/"missing", dst, lambda: self.now, retry), "blocked")
                retry.assert_called_once()
                self.assertFalse(dst.exists())

    def test_rate_limit(self):
        for header, seconds in [("120", 120), (format_datetime(self.now+timedelta(minutes=3)), 180),
                                ("invalid", 900), ("", 900)]:
            now = self.now
            err = HTTPError("https://a.example/rss", 429, "", {"Retry-After":header}, None)
            opener = Mock(side_effect=[err, "other", "ready"])
            gate = Cooldown(opener, lambda: now)
            with self.assertRaises(HTTPError):
                gate(Request(err.url))
            now += timedelta(seconds=seconds-1)
            with self.assertRaisesRegex(OSError, "rate limited"):
                gate(Request("https://a.example/another"))
            self.assertEqual(opener.call_count, 1)
            self.assertEqual(gate(Request("https://b.example/rss")), "other")
            now += timedelta(seconds=1)
            self.assertEqual(gate(Request(err.url)), "ready")

    def test_extraction_and_receiver(self):
        packet = select(self.data, self.now)
        raw = b"<article><p>" + b"word "*260 + b"</p></article>"
        def response(request, **kwargs):
            stream = BytesIO(raw)
            stream.headers = Mock()
            stream.headers.get_content_charset.return_value = "utf-8"
            stream.geturl = lambda: request.full_url
            return stream
        with patch("extract_article.urlopen", side_effect=response):
            results = [dict(extract(s), index=s["index"]) for s in packet]
        self.assertTrue(all(r["status"] == "review_required" for r in results))
        check(packet, results, self.data, self.now)
        for invalid in [results[:-1], results[::-1], [dict(results[0], title="changed")]+results[1:]]:
            with self.assertRaises(ValueError):
                check(packet, invalid, self.data, self.now)
        with self.assertRaises(ValueError):
            check(packet, results, self.snapshot(self.rows[:-1]), self.now)

    def test_partial_outage_end_to_end(self):
        import collect
        from contextlib import chdir
        from morning_check import read

        feeds = [(host, "https://"+host+"/rss", "Test")
                 for host in ["a.example", "a.example", "b.example", "c.example", "d.example"]]

        def feed(request, **kwargs):
            if request.host == "a.example":
                raise HTTPError(request.full_url, 429, "", {"Retry-After":"120"}, None)
            items = "".join(f"<item><title>Test {i}</title><link>https://{request.host}/{i}</link>"
                            f"<pubDate>{format_datetime(self.now)}</pubDate></item>" for i in range(2))
            return BytesIO(f"<rss><channel>{items}</channel></rss>".encode())

        opener = Mock(side_effect=feed)
        gate = Cooldown(opener, lambda: self.now)
        with TemporaryDirectory() as tmp, chdir(tmp):
            def reserve():
                with patch.object(collect, "FEEDS", feeds), patch.object(collect, "urlopen", gate), \
                     patch.object(collect, "collect_reports", return_value=[]), \
                     patch.object(collect, "collect_ritzau", return_value=[]), \
                     patch.object(collect, "datetime", wraps=datetime) as clock:
                    clock.now.return_value = self.now
                    collect.collect()
                return read(Path("data/news.json"))

            dst = Path(tmp)/"candidate"
            self.assertEqual(run(Path("missing"), dst, lambda: self.now, reserve), "reserve")
            self.assertEqual(opener.call_count, 4)
            frozen = read(dst)
            packet = select(frozen, self.now)
            self.assertEqual(len(packet), 6)
            with patch("extract_article.urlopen", side_effect=OSError("offline")):
                results = [dict(extract(s), index=s["index"]) for s in packet]
            check(packet, results, frozen, self.now)
            self.assertTrue(all(r["status"] == "search_needed" for r in results))
