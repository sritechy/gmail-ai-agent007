"""Environment-based configuration with conservative retrieval limits."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def _bounded_int(
    values: Mapping[str, str],
    name: str,
    default: int,
    minimum: int,
    maximum: int,
) -> int:
    raw_value = values.get(name, str(default))
    try:
        value = int(raw_value)
    except ValueError as error:
        raise ValueError(f"{name} must be an integer") from error

    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")
    return value


@dataclass(frozen=True)
class Settings:
    oauth_client_file: Path
    oauth_token_file: Path
    timezone: str
    max_range_days: int
    max_results: int
    max_body_chars: int

    @classmethod
    def from_env(cls, values: Mapping[str, str] | None = None) -> Settings:
        environment = os.environ if values is None else values
        timezone = environment.get("GMAIL_TIMEZONE", "UTC")
        try:
            ZoneInfo(timezone)
        except (ZoneInfoNotFoundError, ValueError) as error:
            raise ValueError("GMAIL_TIMEZONE must be a valid IANA timezone") from error

        oauth_client_file = Path(
            environment.get(
                "GMAIL_OAUTH_CLIENT_FILE",
                "secrets/client_secret.json",
            )
        ).expanduser()
        oauth_token_file = Path(
            environment.get(
                "GMAIL_OAUTH_TOKEN_FILE",
                "secrets/token.json",
            )
        ).expanduser()

        return cls(
            oauth_client_file=oauth_client_file,
            oauth_token_file=oauth_token_file,
            timezone=timezone,
            max_range_days=_bounded_int(
                environment, "GMAIL_MAX_RANGE_DAYS", 90, 1, 366
            ),
            max_results=_bounded_int(environment, "GMAIL_MAX_RESULTS", 100, 1, 500),
            max_body_chars=_bounded_int(
                environment, "GMAIL_MAX_BODY_CHARS", 12000, 256, 100000
            ),
        )