"""Bounded, read-only Gmail search and thread metadata helpers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from typing import Iterable, Literal

from googleapiclient.discovery import Resource

Direction = Literal["inbound", "outbound", "all"]


@dataclass(frozen=True)
class SearchResult:
    thread_id: str
    message_id: str
    direction: Direction
    date: datetime
    subject: str
    sender: str
    recipients: tuple[str, ...]
    labels: tuple[str, ...]
    gmail_url: str


def normalize_window(
    *,
    days: int,
    now: datetime | None = None,
    max_range_days: int,
) -> tuple[datetime, datetime]:
    """Convert a relative duration into an exact UTC start/end window."""
    if days < 1:
        raise ValueError("days must be at least 1")
    if days > max_range_days:
        raise ValueError(f"days cannot exceed GMAIL_MAX_RANGE_DAYS ({max_range_days})")

    end = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    start = end - timedelta(days=days)
    return start, end


def gmail_thread_url(thread_id: str) -> str:
    return f"https://mail.google.com/mail/u/0/#all/{thread_id}"


def gmail_search_query(
    start: datetime,
    end: datetime,
    direction: Direction,
    terms: str = "",
) -> str:
    """Build a bounded Gmail query; timestamps are post-filtered by caller."""
    after = start.strftime("%Y/%m/%d")
    before = end.strftime("%Y/%m/%d")
    parts = [f"after:{after}", f"before:{before}"]

    if direction == "inbound":
        parts.append("-from:me")
    elif direction == "outbound":
        parts.append("from:me")

    cleaned_terms = " ".join(terms.strip().split())
    if cleaned_terms:
        parts.append(cleaned_terms)
    return " ".join(parts)


def _header(headers: Iterable[dict[str, str]], name: str) -> str:
    wanted = name.lower()
    for header in headers:
        if header.get("name", "").lower() == wanted:
            return header.get("value", "")
    return ""


def _parse_message_date(raw: str) -> datetime:
    parsed = parsedate_to_datetime(raw)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def search_messages(
    service: Resource,
    *,
    start: datetime,
    end: datetime,
    direction: Direction,
    terms: str,
    max_results: int,
    mailbox_email: str,
) -> list[SearchResult]:
    """Search Gmail and return exact-window metadata only, no message bodies."""
    if direction not in ("inbound", "outbound", "all"):
        raise ValueError("direction must be inbound, outbound, or all")
    if not 1 <= max_results <= 500:
        raise ValueError("max_results must be between 1 and 500")
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("start and end must be timezone-aware")

    start = start.astimezone(timezone.utc)
    end = end.astimezone(timezone.utc)
    if end <= start:
        raise ValueError("end must be after start")

    query = gmail_search_query(start, end, direction, terms)
    response = (
        service.users()
        .messages()
        .list(userId="me", q=query, maxResults=max_results)
        .execute()
    )

    found: list[SearchResult] = []
    seen_threads: set[str] = set()

    for item in response.get("messages", []):
        message = (
            service.users()
            .messages()
            .get(
                userId="me",
                id=item["id"],
                format="metadata",
                metadataHeaders=("Date", "From", "To", "Cc", "Subject"),
            )
            .execute()
        )

        payload = message.get("payload", {})
        headers = payload.get("headers", [])
        date = _parse_message_date(_header(headers, "Date"))
        if not start <= date < end:
            continue

        sender = _header(headers, "From")
        to_values = tuple(
            value.strip()
            for value in (_header(headers, "To") + "," + _header(headers, "Cc")).split(",")
            if value.strip()
        )
        thread_id = message["threadId"]

        sender_address = sender.lower()
        is_outbound = mailbox_email.lower() in sender_address
        classified: Direction = "outbound" if is_outbound else "inbound"

        if direction != "all" and classified != direction:
            continue
        if thread_id in seen_threads:
            continue
        seen_threads.add(thread_id)

        found.append(
            SearchResult(
                thread_id=thread_id,
                message_id=message["id"],
                direction=classified,
                date=date,
                subject=_header(headers, "Subject") or "(No subject)",
                sender=sender,
                recipients=to_values,
                labels=tuple(message.get("labelIds", [])),
                gmail_url=gmail_thread_url(thread_id),
            )
        )

    return found
