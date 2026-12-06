"""Derive daily Entry rows for activity-backed metrics from synced activities."""

from collections import defaultdict
from datetime import date

from sqlmodel import Session, delete, select

from .models import Activity, Aggregation, Entry, Metric, MetricSource


def _value(acts: list[Activity], aggregation: Aggregation) -> float:
    match aggregation:
        case Aggregation.count:
            return float(len(acts))
        case Aggregation.sum_distance_km:
            return round(sum(a.distance_m for a in acts) / 1000, 2)
        case Aggregation.sum_duration_min:
            return round(sum(a.moving_time_s for a in acts) / 60, 1)
        case Aggregation.sum_elevation_m:
            return round(sum(a.elevation_m for a in acts), 1)


def recompute_metric(session: Session, metric: Metric) -> int:
    """Rebuild all entries of one activity metric. Returns number of days."""
    if metric.source != MetricSource.activity or metric.id is None:
        return 0
    f = metric.activity_filter or {}
    query = select(Activity)
    if provider := f.get("provider"):
        query = query.where(Activity.provider == provider)
    if types := f.get("types"):
        query = query.where(Activity.type.in_(types))  # type: ignore[attr-defined]
    aggregation = Aggregation(f.get("aggregation", Aggregation.count))

    by_day: dict[date, list[Activity]] = defaultdict(list)
    for act in session.exec(query):
        by_day[act.day].append(act)

    session.exec(delete(Entry).where(Entry.metric_id == metric.id))  # type: ignore[arg-type]
    for day, acts in by_day.items():
        session.add(Entry(metric_id=metric.id, day=day, value=_value(acts, aggregation)))
    session.commit()
    session.refresh(metric)
    return len(by_day)


def recompute_all(session: Session) -> None:
    for metric in session.exec(select(Metric).where(Metric.source == MetricSource.activity)):
        recompute_metric(session, metric)
