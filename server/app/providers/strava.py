"""Strava OAuth + activity sync. Docs: https://developers.strava.com/docs/"""

import time
from datetime import date, datetime, timezone
from urllib.parse import urlencode

import httpx
from sqlmodel import Session, select

from ..config import settings
from ..models import Activity, Integration

AUTH_URL = "https://www.strava.com/oauth/authorize"
TOKEN_URL = "https://www.strava.com/oauth/token"
API_URL = "https://www.strava.com/api/v3"


class StravaProvider:
    name = "strava"

    def is_configured(self) -> bool:
        return bool(settings.strava_client_id and settings.strava_client_secret)

    def authorize_url(self, state: str) -> str:
        return f"{AUTH_URL}?" + urlencode(
            {
                "client_id": settings.strava_client_id,
                "redirect_uri": settings.strava_redirect_uri,
                "response_type": "code",
                "approval_prompt": "auto",
                "scope": "read,activity:read_all",
                "state": state,
            }
        )

    def _token_request(self, **params: str) -> dict:
        resp = httpx.post(
            TOKEN_URL,
            data={
                "client_id": settings.strava_client_id,
                "client_secret": settings.strava_client_secret,
                **params,
            },
            timeout=20,
        )
        resp.raise_for_status()
        return resp.json()

    def exchange_code(self, session: Session, code: str) -> Integration:
        data = self._token_request(code=code, grant_type="authorization_code")
        athlete = data.get("athlete") or {}
        integration = session.get(Integration, self.name) or Integration(
            provider=self.name, access_token="", refresh_token="", expires_at=0
        )
        integration.access_token = data["access_token"]
        integration.refresh_token = data["refresh_token"]
        integration.expires_at = data["expires_at"]
        integration.athlete_name = (
            f"{athlete.get('firstname', '')} {athlete.get('lastname', '')}".strip()
        )
        session.add(integration)
        session.commit()
        session.refresh(integration)
        return integration

    def _access_token(self, session: Session, integration: Integration) -> str:
        if integration.expires_at - 60 < time.time():
            data = self._token_request(
                refresh_token=integration.refresh_token, grant_type="refresh_token"
            )
            integration.access_token = data["access_token"]
            integration.refresh_token = data["refresh_token"]
            integration.expires_at = data["expires_at"]
            session.add(integration)
            session.commit()
        return integration.access_token

    def sync(self, session: Session, integration: Integration, full: bool = False) -> int:
        token = self._access_token(session, integration)
        after = 0
        if not full and integration.last_synced_at:
            # Re-fetch the last 2 days to catch edits / late uploads.
            after = int(integration.last_synced_at.timestamp()) - 2 * 86400

        count = 0
        page = 1
        with httpx.Client(
            base_url=API_URL, headers={"Authorization": f"Bearer {token}"}, timeout=30
        ) as client:
            while True:
                resp = client.get(
                    "/athlete/activities",
                    params={"after": after, "page": page, "per_page": 200},
                )
                resp.raise_for_status()
                batch = resp.json()
                if not batch:
                    break
                for raw in batch:
                    self._upsert(session, raw)
                    count += 1
                page += 1

        integration.last_synced_at = datetime.now(timezone.utc)
        session.add(integration)
        session.commit()
        return count

    def _upsert(self, session: Session, raw: dict) -> None:
        external_id = str(raw["id"])
        act = session.exec(
            select(Activity).where(
                Activity.provider == self.name, Activity.external_id == external_id
            )
        ).first() or Activity(provider=self.name, external_id=external_id, day=date.today(), type="")
        # start_date_local is the athlete's wall-clock time, encoded with a "Z".
        act.day = date.fromisoformat(raw["start_date_local"][:10])
        act.type = raw.get("sport_type") or raw.get("type") or "Workout"
        act.name = raw.get("name", "")
        act.distance_m = raw.get("distance") or 0
        act.moving_time_s = raw.get("moving_time") or 0
        act.elevation_m = raw.get("total_elevation_gain") or 0
        session.add(act)


strava = StravaProvider()
