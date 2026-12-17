"""Safe, bounded extraction of plain-text Gmail thread content."""

from __future__ import annotations

import base64
import html
import re
from dataclasses import dataclass
from email.utils import parsedate_to_datetime

from googleapiclient.discovery import Resource

from .gmail_search import gmail_thread_url


@dataclass(frozen=True)
class ThreadMessage:
    message_id: str
    date: str
    sender: str
    subject: str
    text: str


@dataclass(frozen=True)
class ThreadResult:
    thread_id: str
    gmail_url: str
    messages: tuple[ThreadMessage, ...]
    truncated: bool


def decode_part(part: dict) -> str:
    body = part.get("body", {})
    data = body.get("data")
    if not data:
        return ""
    try:
        raw = base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))
    except (ValueError, TypeError):
        return ""
    return raw.decode("utf-8", errors="replace")


def plain_text_from_payload(payload: dict) -> str:
    mime_type = payload.get("mimeType", "")

    plain_parts: list[str] = []
    html_parts: list[str] = []

    def visit(node: dict) -> None:
        node_mime = node.get("mimeType", "")
        filename = node.get("filename", "")
        if filename:
            return
        if node_mime == "text/plain":
            value = decode_part(node)
            if value:
                plain_parts.append(value)
        elif node_mime == "text/html":
            value = decode_part(node)
            if value:
                html_parts.append(value)
        for child in node.get("parts", []):
            visit(child)

    visit(payload)

    if plain_parts:
        return "\n".join(plain_parts).strip()
    if html_parts:
        text = "\n".join(html_parts)
        text = re.sub(r"(?is)<(script|style).*?>.*?</\\1>", "", text)
        text = re.sub(r"(?s)<br\\s*/?>", "\n", text)
        text = re.sub(r"(?s)</(?:p|div|li|tr|h[1-6])>", "\n", text)
        text = re.sub(r"(?s)<[^>]+>", "", text)
        return html.unescape(text)
    if mime_type in ("text/plain", "text/html"):
        return decode_part(payload).strip()
    return ""


def _header(headers: list[dict], name: str) -> str:
    wanted = name.lower()
    for header in headers:
        if header.get("name", "").lower() == wanted:
            return header.get("value", "")
    return ""


def get_thread(
    service: Resource,
    *,
    thread_id: str,
    max_body_chars: int,
) -> ThreadResult:
    """Fetch one thread and return plain text only, with a global size cap."""
    if not thread_id.strip():
        raise ValueError("thread_id is required")
    if not 256 <= max_body_chars <= 100000:
        raise ValueError("max_body_chars must be between 256 and 100000")

    thread = (
        service.users()
        .threads()
        .get(userId="me", id=thread_id.strip(), format="full")
        .execute()
    )

    remaining = max_body_chars
    truncated = False
    messages: list[ThreadMessage] = []

    for message in thread.get("messages", []):
        payload = message.get("payload", {})
        headers = payload.get("headers", [])
        text = plain_text_from_payload(payload)

        if len(text) > remaining:
            text = text[:remaining].rstrip()
            truncated = True
        remaining -= len(text)

        raw_date = _header(headers, "Date")
        if raw_date:
            try:
                date = parsedate_to_datetime(raw_date).isoformat()
            except (TypeError, ValueError):
                date = raw_date
        else:
            date = ""

        messages.append(
            ThreadMessage(
                message_id=message["id"],
                date=date,
                sender=_header(headers, "From"),
                subject=_header(headers, "Subject") or "(No subject)",
                text=text,
            )
        )
        if remaining <= 0:
            break

    return ThreadResult(
        thread_id=thread_id,
        gmail_url=gmail_thread_url(thread_id),
        messages=tuple(messages),
        truncated=truncated,
    )
