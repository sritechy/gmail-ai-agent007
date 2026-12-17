"""Local read-only MCP server for Gmail context tools."""

from __future__ import annotations

from googleapiclient.discovery import build
from mcp.server.fastmcp import FastMCP

from .config import Settings
from .gmail_auth import load_credentials
from .gmail_search import normalize_window, search_messages as search_gmail_messages
from .gmail_thread import get_thread as get_gmail_thread

mcp = FastMCP("gmail")


def _service():
    settings = Settings.from_env()
    credentials = load_credentials(
        settings.oauth_client_file,
        settings.oauth_token_file,
    )
    return settings, build("gmail", "v1", credentials=credentials, cache_discovery=False)


@mcp.tool()
def search_messages(
    days: int = 7,
    direction: str = "all",
    terms: str = "",
) -> dict:
    """Search bounded Gmail metadata. Returns thread links, subjects, dates, and direction."""
    if direction not in ("inbound", "outbound", "all"):
        raise ValueError("direction must be inbound, outbound, or all")

    settings, service = _service()
    start, end = normalize_window(
        days=days,
        max_range_days=settings.max_range_days,
    )
    profile = service.users().getProfile(userId="me").execute()
    results = search_gmail_messages(
        service,
        start=start,
        end=end,
        direction=direction,
        terms=terms,
        max_results=settings.max_results,
        mailbox_email=profile.get("emailAddress", ""),
    )

    return {
        "window_start": start.isoformat(),
        "window_end": end.isoformat(),
        "timezone": settings.timezone,
        "direction": direction,
        "terms": terms,
        "threads": [
            {
                "thread_id": result.thread_id,
                "message_id": result.message_id,
                "direction": result.direction,
                "date": result.date.isoformat(),
                "subject": result.subject,
                "sender": result.sender,
                "recipients": list(result.recipients),
                "labels": list(result.labels),
                "gmail_url": result.gmail_url,
            }
            for result in results
        ],
    }


@mcp.tool()
def get_thread(thread_id: str) -> dict:
    """Retrieve one Gmail thread as capped plain text. Attachments are excluded."""
    settings, service = _service()
    result = get_gmail_thread(
        service,
        thread_id=thread_id,
        max_body_chars=settings.max_body_chars,
    )
    return {
        "thread_id": result.thread_id,
        "gmail_url": result.gmail_url,
        "truncated": result.truncated,
        "messages": [
            {
                "message_id": message.message_id,
                "date": message.date,
                "sender": message.sender,
                "subject": message.subject,
                "text": message.text,
            }
            for message in result.messages
        ],
    }


def main() -> int:
    mcp.run(transport="stdio")
    return 0


if __name__ == "__main":
    raise SystemExit(main())
