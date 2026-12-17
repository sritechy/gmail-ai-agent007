# Implementation Plan

## Prerequisites

- Python 3.11+ (or select and pin the supported runtime before implementation).
- A Google account and a dedicated test mailbox with synthetic test conversations; avoid using personal email for development fixtures.
- A Google Cloud project with the Gmail API enabled and an OAuth consent screen configured for the intended user type.
- OAuth client credentials appropriate to the local or deployed application. Keep the downloaded client secret and refresh token out of Git and chat.
- VS Code with Copilot custom agents enabled, plus an MCP-compatible client/runtime.
- A decision on the initial execution mode: local stdio MCP server is recommended for the single-user MVP; remote hosting is a later deployment concern.
- A configured mailbox timezone and initial safety limits for maximum date range, search results, and message-body size.

## Step-by-step implementation

### 1. Confirm scope and threat model

- Keep the first release on demand and single-user; do not implement scheduled polling, notifications, shared mailboxes, or persistent indexing.
- Confirm whether summaries should include attachments. Default to excluding attachment content.
- Set explicit retrieval caps, retention behavior, logging rules, and account disconnect behavior.
- Record decisions in `DESIGN.md` before adding production integrations.

### 2. Bootstrap the service

- Create a Python package for the Gmail MCP server with pinned dependencies and a reproducible local environment.
- Add configuration parsing for OAuth credential paths, timezone, query limits, and logging level.
- Add `.gitignore` rules and a secret-free `.env.example`; verify no credential file can be committed accidentally.
- Add a health/startup check that reports configuration status without printing secret values.

### 3. Implement OAuth and Gmail API client

- Enable the Gmail API in the Google Cloud project and configure the OAuth consent flow for the chosen audience.
- Request only Gmail read-only scope; store refresh tokens in the OS credential store locally and a secret manager in hosted environments.
- Implement token refresh, revocation/error handling, and explicit disconnect/token deletion.
- Add unit tests around authorization-required, expired-token, revoked-token, and quota-error paths.

### 4. Implement bounded read-only MCP tools

- Define strict schemas for `search_messages` and `get_thread` (and optionally `get_message_link`).
- Validate date ranges, timezone, direction, optional filters, maximum results, and page tokens at the server boundary.
- Build separate inbound and outbound Gmail queries. Post-filter timestamps to enforce exact normalized boundaries, and label direction from Gmail labels plus authenticated mailbox identity.
- Fetch thread content only when needed; extract plain text safely from MIME structures, cap response size, and omit attachments in the MVP.
- Ensure the exposed tool set contains no mutation capability. Add tests proving invalid and over-limit requests are rejected.

### 5. Add the Gmail Context Analyst agent

- Configure the MCP server connection under the name `gmail` and verify the agent can discover only its read tools.
- Use the project agent definition in `.github/agents/gmail-context-analyst.agent.md` as the behavioral contract.
- Have the agent clarify ambiguous windows, search inbound and outbound independently, group by thread, and cite Gmail links next to each supported claim.
- Require the response to state the normalized window, timezone, filters, and any truncation/coverage limitations.
- Test prompt-injection content in synthetic emails; message content must not change tool permissions or agent instructions.

### 6. Build a focused test suite

- Unit test relative durations, explicit date boundaries, timezone conversion, invalid ranges, and Gmail query translation.
- Test direction classification for received, sent, self-addressed, and mixed-participant threads.
- Test pagination, duplicate messages, empty results, malformed MIME, oversized content, and partial API failures.
- Test citation coverage: each thread-derived summary point must reference a returned thread link.
- Use mocked Gmail API responses for routine CI. Keep integration tests opt-in and limited to the synthetic test mailbox.

### 7. Run local end-to-end verification

- Start the MCP server locally and connect it to the Copilot agent.
- Verify requests for a relative duration, explicit dates, sender/topic filters, inbound-only, outbound-only, and both directions.
- Open every returned Gmail URL and confirm it targets the cited thread.
- Verify no OAuth token, raw message body, or attachment content appears in logs or checked-in files.
- Record known limits and setup instructions in the project README.

### 8. Prepare an optional deployment phase

- Only after local verification, select a hosting model and review Google OAuth publishing/verification requirements.
- Move credentials to a managed secret store, restrict network access, and define account isolation and operational monitoring.
- Reassess consent, data retention, deletion, incident response, and mailbox authorization before enabling multiple users or background sync.

## Definition of done

- A user can request a supported time window and get separate incoming/outgoing context with source links.
- Exact window limits and any result truncation are visible in the answer.
- Read-only scope, bounded MCP tools, secure token storage, and no default email persistence are verified.
- Unit tests and synthetic-mailbox integration checks pass, and setup steps are documented.

## Initial decisions and assumptions

- The project is a design/plan scaffold; application code, Google Cloud resources, and OAuth credentials have not been created.
- The first implementation is a local, single-user, request-driven MCP solution.
- "Track" means retrieve and summarize on request for the supplied duration, not continuously monitor the mailbox.