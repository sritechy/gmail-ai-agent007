import unittest
from pathlib import Path

from gmail_context_agent.config import Settings


class SettingsTests(unittest.TestCase):
    def test_uses_bounded_defaults(self) -> None:
        settings = Settings.from_env({})

        self.assertEqual(settings.oauth_client_file, Path("secrets/client_secret.json"))
        self.assertEqual(settings.oauth_token_file, Path("secrets/token.json"))
        self.assertEqual(settings.timezone, "UTC")
        self.assertEqual(settings.max_range_days, 90)
        self.assertEqual(settings.max_results, 100)
        self.assertEqual(settings.max_body_chars, 12000)

    def test_reads_timezone_and_expands_oauth_path(self) -> None:
        settings = Settings.from_env(
            {
                "GMAIL_TIMEZONE": "America/Los_Angeles",
                "GMAIL_OAUTH_CLIENT_FILE": "~/gmail/oauth.json",
                "GMAIL_OAUTH_TOKEN_FILE": "~/gmail/token.json",
                "GMAIL_MAX_RESULTS": "25",
            }
        )

        self.assertEqual(settings.timezone, "America/Los_Angeles")
        self.assertEqual(settings.oauth_client_file, Path.home() / "gmail/oauth.json")
        self.assertEqual(settings.oauth_token_file, Path.home() / "gmail/token.json")
        self.assertEqual(settings.max_results, 25)

    def test_rejects_invalid_timezone(self) -> None:
        with self.assertRaisesRegex(ValueError, "GMAIL_TIMEZONE"):
            Settings.from_env({"GMAIL_TIMEZONE": "Not/A-Timezone"})

    def test_rejects_out_of_range_limits(self) -> None:
        with self.assertRaisesRegex(ValueError, "GMAIL_MAX_RESULTS"):
            Settings.from_env({"GMAIL_MAX_RESULTS": "10000"})


if __name__ == "__main__":
    unittest.main()