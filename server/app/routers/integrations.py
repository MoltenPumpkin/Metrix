import secrets
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlmodel import Session, SQLModel, delete, func, select

from ..activity_metrics import recompute_all
from ..config import settings
from ..db import get_session
from ..models import Activity, Integration
from ..providers import PROVIDERS

router = APIRouter(tags=["integrations"])

# In-memory OAuth state store; fine for a single-user, single-process server.
_pending_states: set[str] = set()


class IntegrationStatus(SQLModel):
    provider: str
    configured: bool
    connected: bool
    athlete_name: str = ""
    last_synced_at: str | None = None
    activity_count: int = 0


class ActivityIn(SQLModel):
    external_id: str
    day: date
    type: str
    name: str = ""
    distance_m: float = 0
    moving_time_s: float = 0
    elevation_m: float = 0


def _provider(name: str):
    if name not in PROVIDERS:
        raise HTTPException(404, f"Unknown provider {name}")
    return PROVIDERS[name]


@router.get("/integrations", response_model=list[IntegrationStatus])
def list_integrations(session: Session = Depends(get_session)):
    out = []
    for name, provider in PROVIDERS.items():
        integ = session.get(Integration, name)
        n = session.exec(
            select(func.count()).select_from(Activity).where(Activity.provider == name)
        ).one()
        out.append(
            IntegrationStatus(
                provider=name,
                configured=provider.is_configured(),
                connected=integ is not None,
                athlete_name=integ.athlete_name if integ else "",
                last_synced_at=integ.last_synced_at.isoformat()
                if integ and integ.last_synced_at
                else None,
                activity_count=n,
            )
        )
    return out


@router.get("/integrations/{name}/authorize")
def authorize(name: str):
    provider = _provider(name)
    if not provider.is_configured():
        raise HTTPException(400, f"{name} client id/secret are not set on the server")
    state = secrets.token_urlsafe(16)
    _pending_states.add(state)
    return {"url": provider.authorize_url(state)}


@router.get("/integrations/{name}/callback")
def callback(
    name: str,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    session: Session = Depends(get_session),
):
    provider = _provider(name)
    target = f"{settings.frontend_url}/integrations"
    if error or not code or state not in _pending_states:
        return RedirectResponse(f"{target}?error={error or 'invalid_state'}")
    _pending_states.discard(state)
    integration = provider.exchange_code(session, code)
    provider.sync(session, integration, full=True)
    recompute_all(session)
    return RedirectResponse(f"{target}?connected={name}")


@router.post("/integrations/{name}/sync")
def sync(name: str, full: bool = False, session: Session = Depends(get_session)):
    provider = _provider(name)
    integration = session.get(Integration, name)
    if not integration:
        raise HTTPException(400, f"{name} is not connected")
    n = provider.sync(session, integration, full=full)
    recompute_all(session)
    return {"synced": n}


@router.delete("/integrations/{name}", status_code=204)
def disconnect(name: str, delete_activities: bool = False, session: Session = Depends(get_session)):
    integration = session.get(Integration, name)
    if integration:
        session.delete(integration)
    if delete_activities:
        session.exec(delete(Activity).where(Activity.provider == name))  # type: ignore[arg-type]
    session.commit()
    if delete_activities:
        recompute_all(session)


@router.post("/activities/import/{provider}")
def import_activities(
    provider: str, activities: list[ActivityIn], session: Session = Depends(get_session)
):
    """Push activities from any source (e.g. a Garmin export script)."""
    for a in activities:
        act = session.exec(
            select(Activity).where(
                Activity.provider == provider, Activity.external_id == a.external_id
            )
        ).first() or Activity(provider=provider, **a.model_dump())
        act.sqlmodel_update(a.model_dump())
        session.add(act)
    session.commit()
    recompute_all(session)
    return {"imported": len(activities)}


@router.get("/activities/types", response_model=list[str])
def activity_types(session: Session = Depends(get_session)):
    return sorted(session.exec(select(Activity.type).distinct()).all())
