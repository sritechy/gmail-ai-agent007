# Gmail Context Agent

A privacy-first, request-driven agent for summarizing incoming and outgoing Gmail context over a requested time window, with direct links back to the source threads.

## Project documents

- [Design](DESIGN.md): architecture, behavior, security, and MVP boundaries.
- [Implementation plan](PLAN.md): prerequisites, ordered build steps, and acceptance checks.
- [Gmail Context Analyst](.github/agents/gmail-context-analyst.agent.md): project-specific Copilot custom agent.

The design assumes a read-only Gmail MCP server named `gmail`. Local read-only OAuth authorization and MCP tools are now available.

## Local Gmail authorization

1. Keep the downloaded Desktop OAuth JSON at `secrets/client_secret.json`.
2. Activate the environment: `source .venv/bin/activate`.
3. Reinstall the local package after dependency changes: `pip install -e .`.
4. Run:

   ```sh
   GMAIL_OAUTH_CLIENT_FILE=secrets/client_secret.json \
   GMAIL_OAUTH_TOKEN_FILE=secrets/token.json \
   gmail-context-authorize
   ```

5. Complete Google consent in the browser for the Gmail read-only scope.

The refresh token is stored in `secrets/token.json`, which is ignored by Git. Authorization retrieves mailbox metadata only; it does not read message bodies or modify Gmail.

## MCP server

The VS Code MCP registration is at `.vscode/mcp.json`. It starts the server under the name `gmail` using the local stdio command.

Available read-only tools:

- `search_messages`: searches a 1–90 day window in inbound, outbound, or all mail and returns thread metadata plus Gmail links.
- `get_thread`: retrieves one thread as capped plain text, excluding attachments.

No Gmail send, reply, delete, archive, label, or modify tools are exposed.