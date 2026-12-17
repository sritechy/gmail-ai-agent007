"""Read-only Google OAuth authorization for the Gmail context agent."""

from __future__ import annotations

from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

READONLY_SCOPES = (
    "https://www.googleapis.com/auth/gmail.readonly",
)


def load_credentials(client_file: Path, token_file: Path) -> Credentials:
    """Load a token or run the one-time desktop OAuth consent flow."""
    credentials: Credentials | None = None

    if token_file.exists():
        credentials = Credentials.from_authorized_user_file(
            str(token_file), READONLY_SCOPES
        )

    if credentials and credentials.valid:
        return credentials

    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        token_file.parent.mkdir(parents=True, exist_ok=True)
        token_file.write_text(credentials.to_json(), encoding="utf-8")
        return credentials

    if not client_file.is_file():
        raise FileNotFoundError(
            f"OAuth client file not found: {client_file}. "
            "Set GMAIL_OAUTH_CLIENT_FILE to the downloaded desktop OAuth JSON."
        )

    flow = InstalledAppFlow.from_client_secrets_file(
        str(client_file), scopes=READONLY_SCOPES
    )
    credentials = flow.run_local_server(port=0, open_browser=True)

    token_file.parent.mkdir(parents=True, exist_ok=True)
    token_file.write_text(credentials.to_json(), encoding="utf-8")
    return credentials
