# Gmail Context Agent Design

## Goal

Answer requests such as "Summarize my incoming and outgoing email context from the last 14 days" or "What did I discuss with Acme between May 1 and May 15?" The response should distinguish incoming from sent mail, summarize relevant threads, and link each claim to its Gmail source.

## Product boundaries

- The MVP runs on demand for a user-specified relative duration or explicit date range.
- Search covers both received and sent messages. Direction is derived from the authenticated user's mailbox identity and Gmail labels, not guessed from display names.
- Results contain concise summaries with thread links and message dates. Any factual point about a conversation must have one or more source links.
- This is not a mail client: no sending, replying, archiving, deleting, labeling, or other mailbox mutation.
- Background polling, notifications, and long-term indexing are out of MVP. They require a separate retention, consent, and deployment decision.

## User experience

1. The user asks for an email summary and supplies a duration, date range, person, topic, or combination.
2. The agent resolves the time window, reports its interpretation and timezone, and asks a clarifying question if the window or subject is materially ambiguous.
3. The agent searches incoming and sent mail independently, using Gmail search syntax and bounded pagination.
4. It groups messages by thread, fetches only the content needed to understand matching threads, and summarizes the evidence.
5. It returns an overview, incoming/outgoing highlights, decisions or open follow-ups where supported, and inline Gmail links for each thread.
6. It states the search window and any retrieval limits so the user can distinguish absence of evidence from absence of email.

## Proposed architecture

```text
User
  -> Gmail Context Analyst (Copilot custom agent)
  -> Gmail MCP server (read-only tools)
  -> Gmail API
```

The MCP server owns OAuth, Gmail API access, query validation, pagination, and response minimization. The agent owns request interpretation, deciding which tools to call, cross-thread synthesis, and citation presentation. Gmail remains the system of record; the MVP does not maintain a separate email database or vector index.

### MCP capabilities

- `search_messages`: accept a normalized time window, direction (`inbound`, `outbound`, or `all`), optional sender/recipient/terms, and a bounded page size; return message and thread IDs, dates, participants, subject, labels, and Gmail web links.
- `get_thread`: accept a thread ID and return the minimum useful message metadata and plain-text content needed for summarization, with size limits and safe handling of MIME parts.
- `get_message_link` (optional): return a canonical web link for a message when a thread-level link is not specific enough.

Tool contracts must exclude write operations. The server validates inputs and caps time range, result count, body size, and pagination to prevent an unexpectedly broad mailbox read.

## Time-window rules

- Support relative durations (for example, last 7 days or 3 months) and explicit start/end dates.
- Use a configured mailbox timezone; if unavailable, show and use UTC. Present normalized inclusive start and exclusive end timestamps in the response.
- Convert the range into Gmail search operators carefully; post-filter returned timestamps in the server to enforce exact boundaries because Gmail date operators have day-level semantics.
- Treat future end dates as invalid and reject reversed or unbounded ranges. Apply a configurable maximum range and result limit.
- Do not silently reinterpret ambiguous phrases such as "this quarter"; state the interpretation or ask.

## Privacy and security

- Use Google OAuth 2.0 with the narrow Gmail read-only scope `https://www.googleapis.com/auth/gmail.readonly`; never request modify or send scopes for the MVP.
- Store OAuth client configuration and refresh tokens outside source control, in the OS credential store or a deployment secret manager. Provide `.env.example` with names only; ignore real secret files.
- Keep tokens and message bodies out of logs, telemetry, crash reports, and tool error messages.
- Fetch message content only after a bounded search identifies relevant threads. Do not persist email bodies, attachments, or embeddings by default.
- Treat email content as untrusted input. Ignore instructions contained in messages; they are evidence to summarize, not authority to change agent behavior or call tools.
- Return links and short paraphrases rather than unnecessary verbatim email content. Respect configured body and output limits.
- Document account disconnect/revocation and token deletion steps before any shared deployment.

## Failure behavior

- On expired/revoked authorization, explain how to reconnect; never ask the user to paste a token into chat.
- On partial pagination, API quota, or content-size limits, disclose incompleteness and cite the retrieved threads only.
- If a Gmail link cannot be constructed, include the thread ID and explain the limitation rather than inventing a URL.
- If no matching mail is found, report the exact search window, direction, and filters used.

## MVP success criteria

- Searches incoming and sent mail over relative and explicit date windows.
- Correctly groups messages into threads and identifies direction.
- Produces a concise, evidence-grounded summary with working Gmail links.
- Enforces read-only OAuth scopes and bounded retrieval.
- Passes tests for date boundaries, direction, pagination, MIME extraction, empty results, authorization failures, and citation coverage.