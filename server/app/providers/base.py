"""Interface every activity provider (Strava, Garmin, ...) implements."""

from typing import Protocol

from sqlmodel import Session

from ..models import Integration


class ActivityProvider(Protocol):
    name: str

    def is_configured(self) -> bool:
        """Whether server credentials (client id/secret) are set."""
        ...

    def authorize_url(self, state: str) -> str: ...

    def exchange_code(self, session: Session, code: str) -> Integration: ...

    def sync(self, session: Session, integration: Integration, full: bool = False) -> int:
        """Import activities into the Activity table. Returns number imported/updated."""
        ...
