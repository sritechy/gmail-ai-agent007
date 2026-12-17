"""Authorize the Gmail context agent and verify read-only access."""

from __future__ import annotations

from googleapiclient.discovery import build

from .config import Settings
from .gmail_auth import load_credentials


def main() -> int:
    settings = Settings.from_env()

    try:
        credentials = load_credentials(
            settings.oauth_client_file,
            settings.oauth_token_file,
        )
        service = build("gmail", "v1", credentials=credentials, cache_discovery=False)
        profile = service.users().getProfile(userId="me").execute()
    except Exception as error:
        print(f"Authorization failed: {type(error).__name__}: {error}")
        return 1

    email_address = profile.get("emailAddress")
    print("Gmail read-only authorization succeeded.")
    print(f"Authorized mailbox: {email_address or 'not returned'}")
    print("No email content was retrieved.")
    return 0


if __name__ == "__main":
    raise SystemExit(main())
