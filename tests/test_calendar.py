import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

import tempfile

from calendar_data import is_released, load_entries, render_card, render_day, truncate_title


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.entry = {"name": "Test <person>", "title": "A story", "url": "https://example.com/secret-post", "country": "Japan", "language": "English", "format": "blog"}

    def test_future_url_is_not_sent_to_browser(self):
        html = render_card(2, self.entry, datetime(2026, 12, 1, 10, tzinfo=timezone.utc), 2026)
        self.assertNotIn(self.entry["url"], html)
        self.assertIn("Opens December 2", html)

    def test_url_opens_on_scheduled_date(self):
        html = render_card(2, self.entry, datetime(2026, 12, 2, 10, tzinfo=timezone.utc), 2026)
        self.assertIn(self.entry["url"], html)
        self.assertIn("Test &lt;person&gt;", html)

    def test_invalid_url_is_not_linked(self):
        self.entry["url"] = "javascript:alert(1)"
        html = render_card(2, self.entry, datetime(2026, 12, 2, 10, tzinfo=timezone.utc), 2026)
        self.assertNotIn("javascript:", html)
        self.assertIn("Link coming soon", html)

    def test_hidden_until_exact_publication_time(self):
        for instant in [datetime(2026, 12, 2, 0, tzinfo=timezone.utc),
                        datetime(2026, 12, 2, 9, 59, 59, tzinfo=timezone.utc)]:
            self.assertFalse(is_released(2, 2026, instant))
            html = render_card(2, self.entry, instant, 2026, surprise_mode=True)
            self.assertNotIn(self.entry["url"], html)
            self.assertNotIn(self.entry["title"], html)
            self.assertIn("10:00 UTC", html)
        instant = datetime(2026, 12, 2, 10, tzinfo=timezone.utc)
        self.assertTrue(is_released(2, 2026, instant))
        html = render_card(2, self.entry, instant, 2026, surprise_mode=True)
        self.assertIn(self.entry["url"], html)
        self.assertIn(self.entry["title"], html)

    def test_timezone_conversion(self):
        jst = timezone(timedelta(hours=9))
        self.assertFalse(is_released(2, 2026, datetime(2026, 12, 2, 18, 59, tzinfo=jst)))
        self.assertTrue(is_released(2, 2026, datetime(2026, 12, 2, 19, tzinfo=jst)))
        with self.assertRaises(ValueError):
            is_released(2, 2026, datetime(2026, 12, 2, 10))

    def test_truncate_title(self):
        self.assertEqual(truncate_title("a" * 70), "a" * 70)
        short = truncate_title("word " * 30)
        self.assertLessEqual(len(short), 70)
        self.assertTrue(short.endswith("…"))
        self.assertNotIn(" …", short)
        self.assertEqual(len(truncate_title("x" * 200)), 70)

    def test_long_title_is_truncated_with_full_title_attribute(self):
        self.entry["title"] = "Tom & Jerry " * 20
        html = render_card(2, self.entry, datetime(2026, 12, 2, 10, tzinfo=timezone.utc), 2026)
        self.assertIn("…</a></h3>", html)
        self.assertIn('<h3 title="Tom &amp; Jerry ', html)

    def test_action_label_by_format(self):
        now = datetime(2026, 12, 2, 10, tzinfo=timezone.utc)
        for fmt, label in [("blog", "Read story"), ("video", "Watch video"), ("slide", "View slides"), ("Slide", "View slides"), ("", "Read story")]:
            self.entry["format"] = fmt
            self.assertIn(label, render_card(2, self.entry, now, 2026), fmt)

    def test_sample_has_25_unique_days(self):
        entries = load_entries(Path(__file__).parents[1] / "data/sample_posts.csv", 2026)
        self.assertEqual(set(entries), set(range(1, 26)))

    def test_double_day_renders_one_card_with_two_slots(self):
        now = datetime(2026, 12, 5, 10, tzinfo=timezone.utc)
        second = dict(self.entry, name="Other", url="https://example.com/second")
        html = render_day(5, [self.entry, second], now, 2026)
        self.assertEqual(html.count("<article"), 1)
        self.assertEqual(html.count('class="slot '), 2)
        self.assertIn("2/2 unwrapped", html)
        self.assertNotIn("Read story", html)
        self.assertIn(self.entry["url"], html)
        self.assertIn("https://example.com/second", html)

    def test_double_day_truncates_titles_at_60(self):
        now = datetime(2026, 12, 5, 10, tzinfo=timezone.utc)
        long = dict(self.entry, title="word " * 30)
        single = render_day(5, [long], now, 2026)
        double = render_day(5, [long, long], now, 2026)
        self.assertIn(truncate_title("word " * 30, 70), single)
        self.assertIn(truncate_title("word " * 30, 60), double)
        self.assertNotIn(truncate_title("word " * 30, 70), double)

    def test_double_day_hides_unreleased_urls(self):
        now = datetime(2026, 12, 5, 9, 59, tzinfo=timezone.utc)
        second = dict(self.entry, url="https://example.com/second")
        html = render_day(5, [self.entry, second], now, 2026, surprise_mode=True)
        self.assertNotIn("example.com", html)
        self.assertNotIn(self.entry["title"], html)
        self.assertIn("Double day", html)
        self.assertNotIn("10:00 UTC", html)

    def test_single_and_empty_days_use_normal_card(self):
        now = datetime(2026, 12, 5, 10, tzinfo=timezone.utc)
        self.assertEqual(render_day(5, [self.entry], now, 2026), render_card(5, self.entry, now, 2026))
        self.assertIn("day-card available", render_day(5, [], now, 2026))
        self.assertNotIn("double", render_day(5, [self.entry], now, 2026))

    def test_load_entries_allows_two_per_day_but_not_three(self):
        header = "day,name,country,title,url,format\n"
        row = "3,A,Japan,T,https://example.com,blog\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "posts.csv"
            path.write_text(header + row * 2, encoding="utf-8")
            self.assertEqual(len(load_entries(path, 2026)[3]), 2)
            path.write_text(header + row * 3, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_entries(path, 2026)


if __name__ == "__main__":
    unittest.main()
