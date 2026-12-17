import unittest
from datetime import datetime, timedelta, timezone

from gmail_context_agent.gmail_search import (
    gmail_search_query,
    gmail_thread_url,
    normalize_window,
)


class GmailSearchTests(unittest.TestCase):
    def test_relative_window_is_timezone_aware_and_bounded(self) -> None:
        now = datetime(2026, 12, 16, 12, tzinfo=timezone.utc)
        start, end = normalize_window(days=14, now=now, max_range_days=90)

        self.assertEqual(end, now)
        self.assertEqual(start, now - timedelta(days=14))

        with self.assertRaisesRegex(ValueError, "cannot exceed"):
            normalize_window(days=91, now=now, max_range_days=90)

    def test_gmail_query_separates_directions_and_terms(self) -> None:
        start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        end = datetime(2026, 12, 16, tzinfo=timezone.utc)

        inbound = gmail_search_query(start, end, "inbound", "Acme project")
        outbound = gmail_search_query(start, end, "outbound", "Acme project")

        self.assertIn("after:2026/12/01", inbound)
        self.assertIn("before:2026/12/16", inbound)
        self.assertIn("-from:me", inbound)
        self.assertIn("from:me", outbound)
        self.assertIn("Acme project", inbound)

    def test_gmail_thread_url_is_direct(self) -> None:
        self.assertEqual(
            gmail_thread_url("17abc123"),
            "https://mail.google.com/mail/u/0/#all/17abc123",
        )


if __name__ == "__main__":
    unittest.main()
