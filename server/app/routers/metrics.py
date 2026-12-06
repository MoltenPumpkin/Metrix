from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from ..activity_metrics import recompute_metric
from ..db import get_session
from ..models import Entry, Metric, MetricSource, utcnow
from ..schemas import EntryRead, EntryUpsert, MetricCreate, MetricStats, MetricUpdate
from ..stats import compute_stats

router = APIRouter(prefix="/metrics", tags=["metrics"])


def _get(session: Session, metric_id: int) -> Metric:
    metric = session.get(Metric, metric_id)
    if not metric:
        raise HTTPException(404, "Metric not found")
    return metric


def _range(start: date | None, end: date | None) -> tuple[date, date]:
    end = end or date.today()
    start = start or end - timedelta(days=364)
    if start > end:
        raise HTTPException(400, "start must be before end")
    return start, end


@router.get("", response_model=list[Metric])
def list_metrics(include_archived: bool = False, session: Session = Depends(get_session)):
    query = select(Metric).order_by(Metric.id)  # type: ignore[arg-type]
    if not include_archived:
        query = query.where(Metric.archived == False)  # noqa: E712
    return session.exec(query).all()


@router.post("", response_model=Metric, status_code=201)
def create_metric(body: MetricCreate, session: Session = Depends(get_session)):
    metric = Metric.model_validate(body)
    session.add(metric)
    session.commit()
    session.refresh(metric)
    recompute_metric(session, metric)
    return metric


@router.get("/{metric_id}", response_model=Metric)
def get_metric(metric_id: int, session: Session = Depends(get_session)):
    return _get(session, metric_id)


@router.patch("/{metric_id}", response_model=Metric)
def update_metric(metric_id: int, body: MetricUpdate, session: Session = Depends(get_session)):
    metric = _get(session, metric_id)
    metric.sqlmodel_update(body.model_dump(exclude_unset=True))
    session.add(metric)
    session.commit()
    session.refresh(metric)
    if "activity_filter" in body.model_fields_set:
        recompute_metric(session, metric)
    return metric


@router.delete("/{metric_id}", status_code=204)
def delete_metric(metric_id: int, session: Session = Depends(get_session)):
    metric = _get(session, metric_id)
    for entry in session.exec(select(Entry).where(Entry.metric_id == metric_id)):
        session.delete(entry)
    session.delete(metric)
    session.commit()


@router.get("/{metric_id}/entries", response_model=list[EntryRead])
def list_entries(
    metric_id: int,
    start: date | None = Query(None),
    end: date | None = Query(None),
    session: Session = Depends(get_session),
):
    _get(session, metric_id)
    start, end = _range(start, end)
    return session.exec(
        select(Entry)
        .where(Entry.metric_id == metric_id, Entry.day >= start, Entry.day <= end)
        .order_by(Entry.day)  # type: ignore[arg-type]
    ).all()


@router.put("/{metric_id}/entries/{day}", response_model=EntryRead)
def upsert_entry(
    metric_id: int, day: date, body: EntryUpsert, session: Session = Depends(get_session)
):
    metric = _get(session, metric_id)
    if metric.source != MetricSource.manual:
        raise HTTPException(400, "Entries of synced metrics are read-only")
    entry = session.exec(
        select(Entry).where(Entry.metric_id == metric_id, Entry.day == day)
    ).first() or Entry(metric_id=metric_id, day=day)
    entry.value, entry.note, entry.updated_at = body.value, body.note, utcnow()
    session.add(entry)
    session.commit()
    session.refresh(entry)
    return entry


@router.delete("/{metric_id}/entries/{day}", status_code=204)
def delete_entry(metric_id: int, day: date, session: Session = Depends(get_session)):
    metric = _get(session, metric_id)
    if metric.source != MetricSource.manual:
        raise HTTPException(400, "Entries of synced metrics are read-only")
    entry = session.exec(
        select(Entry).where(Entry.metric_id == metric_id, Entry.day == day)
    ).first()
    if entry:
        session.delete(entry)
        session.commit()


@router.get("/{metric_id}/stats", response_model=MetricStats)
def metric_stats(
    metric_id: int,
    start: date | None = Query(None),
    end: date | None = Query(None),
    session: Session = Depends(get_session),
):
    metric = _get(session, metric_id)
    start, end = _range(start, end)
    values = {
        e.day: e.value for e in session.exec(select(Entry).where(Entry.metric_id == metric_id))
    }
    return compute_stats(values, metric.goal, start, end, today=date.today())
