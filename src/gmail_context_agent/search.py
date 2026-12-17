"""CLI for bounded Gmail thread metadata search."""

from __future__ import annotations

import argparse

from googleapiclient.discovery import build

from .config import Settings
from .gmail_auth import load_credentials
from .gmail_search import normalize_window, search_messages


def main() -> int:
    parser = argparse.ArgumentParser(description="Search Gmail thread metadata")
    parser.add_argument("--days", type=int, default=7, help="Relative duration in days")
    parser.add_argument("--direction", choices=("inbound", "outbound", "all"), default="all")
    parser.add_argument("--terms", default="", help="Optional Gmail search terms")
    args = parser.parse_args()

    settings = Settings.from_env()
    try:
        start, end = normalize_window(
            days=args.days,
            max_range_days=settings.max_range_days,
        )
        credentials = load_credentials(
            settings.oauth_client_file,
            settings.oauth_token_file,
        )
        service = build("gmail", "v1", credentials=credentials, cache_discovery=False)
        profile = service.users().getProfile(userId="me").execute()
        mailbox_email = profile.get("emailAddress", "")
        results = search_messages(
            service,
            start=start,
            end=end,
            direction=args.direction,
            terms=args.terms,
            max_results=settings.max_results,
            mailbox_email=mailbox_email,
        )
    except Exception as error:
        print(f"Search failed: {type(error).__name__}: {error}")
        return 1

    print(f"Window: {start.isoformat()} to {end.isoformat()} (UTC)")
    print(f"Direction: {args.direction}; Terms: {args.terms or '(none)'}")
    print(f"Matching threads: {len(results)}")
    for result in results:
        print(
            f"- {result.direction} | {result.date.isoformat()} | "
            f"{result.subject} | {result.gmail_url}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
