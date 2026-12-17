# Gmail Context Agent Runbook

This runbook records the exact setup and implementation completed in this workspace. Follow it one step at a time. Never commit, paste, or log the OAuth client secret or refresh token.

## Project location and state

- Project: `/Users/mymac/Documents/Srikanth/DevWork/gmail-context-agent`
- GitHub: `https://github.com/sritechy/gmail-ai-agent007`
- Branch: `dev`
- Latest baseline before current work: commit `16d2ea7`
- Current sandbox mailbox: `mysriailearn@gmail.com`
- OAuth scope: Gmail read-only only
- MCP server name: `gmail`
- MCP tools: `search_messages`, `get_thread`
- MCP transport: local stdio

## 1. Create the sandbox Gmail account

1. Create or designate a dedicated Gmail account for testing.
2. Do not use a personal or production mailbox for initial development.
3. Enable account security and 2-Step Verification if desired.
4. Record the sandbox Gmail address only in a secure local location.
5. Do not email the account password or OAuth secrets to anyone.

## 2. Create the Google Cloud project

1. Open <https://console.cloud.google.com/>.
2. Sign in with the sandbox account.
3. Open the project selector.
4. Select **New Project**.
5. Create the project `gmailaiagent-518007` or the same project name from the setup.
6. Confirm the project selector shows `gmailaiagent-518007`.

The project ID used during setup was:

`gmailaiagent-518007`

## 3. Enable the Gmail API

1. Open:

   <https://console.cloud.google.com/apis/library/gmail.googleapis.com?project=gmailaiagent-518007>

2. Confirm the project is `gmailaiagent-518007`.
3. Click **Enable**.
4. Confirm the Gmail API overview opens successfully.

## 4. Configure the OAuth consent screen

1. Open:

   <https://console.cloud.google.com/apis/credentials/consent?project=gmailaiagent-518007>

2. Set app name to `Gmail AI Agent007` or `Gmail Agent Local`.
3. Set the user support email to the sandbox Gmail address.
4. Set Audience to **External** for local testing.
5. Set the developer contact email to the sandbox Gmail address.
6. Save and continue.
7. Add the sandbox Gmail address as a test user.
8. Save.
9. Leave the app in **Testing**; do not publish it publicly for this MVP.

## 5. Add the Gmail read-only scope

1. Open:

   <https://console.cloud.google.com/auth/scopes?project=gmailaiagent-518007>

2. Add or remove scopes.
3. Add only:

   `https://www.googleapis.com/auth/gmail.readonly`

4. Save.
5. Do not add Gmail send, modify, compose, insert, delete, or label scopes.

## 6. Create Desktop OAuth credentials

1. Open:

   <https://console.cloud.google.com/auth/clients?project=gmailaiagent-518007>

2. Click **Create Client**.
3. Select application type **Desktop app**.
4. Name the client `Gmail Agent Local`.
5. Click **Create**.
6. Download the OAuth JSON file.
7. Do not display or paste the downloaded JSON into chat or source files.

## 7. Store the OAuth client file locally

1. Open a terminal.
2. Change to the project:

   ```sh
   cd /Users/mymac/Documents/Srikanth/DevWork/gmail-context-agent
   ```

3. Confirm the private secrets directory exists:

   ```sh
   mkdir -p secrets
   ls -la secrets
   ```

4. Move or copy the downloaded JSON to:

   `/Users/mymac/Documents/Srikanth/DevWork/gmail-context-agent/secrets/client_secret.json`

5. Confirm the file exists without printing it:

   ```sh
   test -f secrets/client_secret.json && echo "OAuth client file present"
   ```

6. Keep `secrets/` ignored by Git.

## 8. Verify the Python environment

1. Change to the project.
2. Confirm Python is 3.11 or newer:

   ```sh
   python3 --version
   ```

3. Create the virtual environment:

   ```sh
   python3 -m venv .venv
   ```

4. Upgrade pip:

   ```sh
   .venv/bin/python -m pip install --upgrade pip
   ```

5. Install the project:

   ```sh
   .venv/bin/python -m pip install .
   ```

## 9. Verify project dependencies

The project dependencies include:

- `google-api-python-client`
- `google-auth-httplib2`
- `google-auth-oauthlib`
- `mcp`

Confirm the package imports:

```sh
.venv/bin/python -c 'import googleapiclient, google_auth_oauthlib, mcp; print("Dependencies available")'
```

## 10. Run read-only OAuth authorization

1. From the project directory, run:

   ```sh
   GMAIL_OAUTH_CLIENT_FILE=secrets/client_secret.json \
   GMAIL_OAUTH_TOKEN_FILE=secrets/token.json \
   .venv/bin/gmail-context-authorize
   ```

2. A browser window will open.
3. Sign in with the sandbox Gmail account.
4. Confirm it is the test user.
5. Approve the Gmail read-only scope only.
6. Wait for the local callback to finish.
7. Confirm the terminal reports:

   - `Gmail read-only authorization succeeded.`
   - The sandbox mailbox address

8. Confirm the refresh token file exists without printing it:

   ```sh
   test -f secrets/token.json && echo "OAuth token file present"
   ```

The authorization step retrieves Gmail profile metadata only. It does not retrieve message bodies or modify Gmail.

## 11. Verify OAuth without email content

Run:

```sh
GMAIL_OAUTH_CLIENT_FILE=secrets/client_secret.json \
GMAIL_OAUTH_TOKEN_FILE=secrets/token.json \
.venv/bin/gmail-context-authorize
```

Expected result:

- Authorization succeeds.
- The sandbox mailbox address is shown.
- No email content is retrieved.

## 12. Run unit tests

Run:

```sh
.venv/bin/python -m unittest discover -s tests -v
```

Expected result:

- 10 tests pass.
- Configuration, date/query, Gmail links, MIME extraction, and attachment exclusion are covered.

## 13. Run bounded live Gmail search

Run a read-only 7-day search:

```sh
GMAIL_OAUTH_CLIENT_FILE=secrets/client_secret.json \
GMAIL_OAUTH_TOKEN_FILE=secrets/token.json \
.venv/bin/gmail-context-search --days 7 --direction all
```

This command:

- Searches an exact UTC window.
- Returns thread metadata and Gmail links.
- Does not retrieve full message bodies.
- Does not modify the mailbox.

If zero threads are found, send synthetic test email before retrying.

## 14. Send synthetic test email

1. Open Gmail with the sandbox account.
2. Send a test message to the same sandbox address.
3. Send a second test message with a clear subject such as `Gmail Agent Test 1`.
4. Optionally send from another test account.
5. Wait briefly for delivery.
6. Search again:

```sh
GMAIL_OAUTH_CLIENT_FILE=secrets/client_secret.json \
GMAIL_OAUTH_TOKEN_FILE=secrets/token.json \
.venv/bin/gmail-context-search --days 7 --direction all --terms "Gmail Agent Test"
```

## 15. Open the project in a dedicated VS Code window

1. Open VS Code.
2. Select **File → Open Folder**.
3. Open:

   `/Users/mymac/Documents/Srikanth/DevWork/gmail-context-agent`

4. Do not open only `DevWork` as the workspace if Gmail is the target server.
5. Confirm `.vscode/mcp.json` appears in the Explorer.

## 16. Confirm workspace MCP configuration

Open `.vscode/mcp.json`. The server should use workspace-relative paths:

```json
{
  "servers": {
    "gmail": {
      "type": "stdio",
      "command": "${workspaceFolder}/.venv/bin/gmail-context-mcp",
      "env": {
        "GMAIL_OAUTH_CLIENT_FILE": "${workspaceFolder}/secrets/client_secret.json",
        "GMAIL_OAUTH_TOKEN_FILE": "${workspaceFolder}/secrets/token.json"
      }
    }
  }
}
```

`secrets/` is ignored and does not need to exist inside Git after a fresh clone.

## 17. Reload MCP configuration

1. Press `Cmd+Shift+P`.
2. Start typing `Developer: Reload Window`.
3. Select **Developer: Reload Window**.
4. Wait for VS Code to reload.
5. Do not close unsaved editors before saving.

## 18. List MCP servers

1. Press `Cmd+Shift+P`.
2. Run **MCP: List Servers**.
3. Look for `gmail`.
4. If it appears, select it.
5. Choose **Start Server** if it is stopped.

Expected state:

- `gmail`: Running
- Discovered tools: 2
- `search_messages`
- `get_thread`

## 19. Verify MCP server logs

1. Open **Output** from the View menu or Command Palette.
2. Choose the Gmail/MCP server output channel if listed.
3. Confirm no credential or token content appears.
4. Confirm startup discovered 2 tools.

A successful log example is:

```text
Starting server gmail
Connection state: Running
Discovered 2 tools
```

## 20. Open Copilot Agent Chat

1. Open GitHub Copilot Chat in the Gmail workspace.
2. Select Agent mode if available.
3. Open the tools picker or MCP server view.
4. Confirm `gmail` tools are available.
5. Do not enable write-capable Gmail tools; none should exist.

## 21. Test MCP search

Submit one request:

```text
Search my Gmail inbound and outbound mail for the last 7 days. Summarize the matching threads and include Gmail links.
```

Expected tool sequence:

1. Agent calls `gmail/search_messages`.
2. The server applies direction and date limits.
3. The agent summarizes returned metadata only.
4. No thread body is fetched unless a result needs it.

## 22. Test MCP thread retrieval

After a real thread ID is returned:

1. Ask Copilot to retrieve that thread.
2. It should call `gmail/get_thread` with the thread ID.
3. The response should contain capped plain text.
4. Attachments should be excluded.
5. The response should include a Gmail thread link.

Do not ask the agent to send, reply, archive, delete, or label mail.

## 23. Verify Git state

Run:

```sh
cd /Users/mymac/Documents/Srikanth/DevWork/gmail-context-agent
git status --short --branch
git log -1 --oneline
git remote -v
```

Expected:

- Branch: `dev`
- Tracking: `origin/dev`
- Repository: `sritechy/gmail-ai-agent007`
- No credential or virtual environment files in status

## 24. Verify secrets are ignored

Run:

```sh
git check-ignore -v secrets/client_secret.json
git check-ignore -v secrets/token.json
```

Both files should match ignore rules.

Do not run commands that print these files.

## 25. Commit source changes

Before committing:

1. Review changed files.
2. Do not stage `secrets/` or `.venv/`.
3. Stage only source, tests, docs, and portable VS Code config.
4. Commit:

```sh
git add <specific-files>
git diff --cached --check
git commit -m "<clear change summary>"
```

## 26. Push the dev branch

```sh
git push origin dev
```

Verify:

```sh
git status --short --branch
git ls-remote --heads origin dev
```

## 27. Stop or restart the MCP server

To stop, use **MCP: List Servers**, select `gmail`, and choose **Stop Server**.

To restart:

1. Return to the Gmail project window.
2. Run **MCP: List Servers**.
3. Select `gmail`.
4. Choose **Start Server**.

Closing one VS Code window does not stop the project in another window and does not delete files.

## 28. Revoke OAuth access if needed

1. Open Google Account security: <https://myaccount.google.com/security>
2. Open **Third-party access**.
3. Find `Gmail AI Agent007` or `Gmail Agent Local`.
4. Remove the app to revoke access.
5. Delete the local `secrets/token.json` file when the project should lose its refresh token.

Do not delete `client_secret.json` unless the credential itself should be removed.

## Current implementation summary

Completed:

- Sandbox Gmail account
- Google Cloud project
- Gmail API enabled
- OAuth testing setup
- Read-only Gmail scope
- Desktop OAuth credentials
- Local secret storage
- Python virtual environment
- OAuth authorization
- Read-only profile verification
- 7-day live Gmail search
- Thread extraction helpers
- MIME plain-text extraction
- Attachment exclusion
- MCP server with two tools
- VS Code MCP configuration
- Unit tests
- GitHub `dev` branch
- Portable MCP configuration tracked on `dev`

Not yet completed:

- Scheduled tracking or polling
- Persistent indexing or storage
- Email summaries in a report or UI
- Production OAuth publication
- Multi-user authentication
- Send/reply/archive/delete operations

## Safe next milestone

The safe next milestone is an end-to-end VS Code Agent test:

1. Confirm `gmail` is Running in the Gmail project window.
2. Send synthetic inbound and outbound test email.
3. Call `search_messages` for both directions.
4. Call `get_thread` for one real thread.
5. Verify the summary includes Gmail links and no unsupported claims.
