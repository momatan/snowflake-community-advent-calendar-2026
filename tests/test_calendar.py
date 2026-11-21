import unittest
from datetime import date
from pathlib import Path

from calendar_data import load_entries, render_card


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.entry = {"name": "Test <person>", "title": "A story", "url": "https://example.com/secret-post", "country": "Japan", "language": "English", "format": "blog"}

    def test_future_url_is_not_sent_to_browser(self):
        html = render_card(2, self.entry, date(2026, 12, 1), 2026)
        self.assertNotIn(self.entry["url"], html)
        self.assertIn("Opens December 2", html)

    def test_url_opens_on_scheduled_date(self):
        html = render_card(2, self.entry, date(2026, 12, 2), 2026)
        self.assertIn(self.entry["url"], html)
        self.assertIn("Test &lt;person&gt;", html)

    def test_invalid_url_is_not_linked(self):
        self.entry["url"] = "javascript:alert(1)"
        html = render_card(2, self.entry, date(2026, 12, 2), 2026)
        self.assertNotIn("javascript:", html)
        self.assertIn("Link coming soon", html)

    def test_sample_has_25_unique_days(self):
        entries = load_entries(Path(__file__).parents[1] / "data/sample_posts.csv", 2026)
        self.assertEqual(set(entries), set(range(1, 26)))


if __name__ == "__main__":
    unittest.main()
