"""API routes: /performance, /invocations."""
import time
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Invocations, Models, PortfolioSize

router = APIRouter()

# In-memory cache (mirrors backend.ts)
_timeseries_data: list[Any] = []
_last_updated: float | None = None
_invocations_cache: list[Any] = []
_invocations_last_updated: float | None = None
_invocations_refresh_in_flight = False


def _portfolio_size_to_dict(ps: PortfolioSize) -> dict:
    return {
        "id": ps.id,
        "modelId": ps.modelId,
        "netPortfolio": ps.netPortfolio,
        "createdAt": ps.createdAt.isoformat() if ps.createdAt else None,
        "updatedAt": ps.updatedAt.isoformat() if ps.updatedAt else None,
        "model": {"name": ps.model.name} if ps.model else None,
    }


def _invocation_to_dict(inv: Invocations) -> dict:
    return {
        "id": inv.id,
        "modelId": inv.modelId,
        "response": inv.response,
        "createdAt": inv.createdAt.isoformat() if inv.createdAt else None,
        "updatedAt": inv.updatedAt.isoformat() if inv.updatedAt else None,
        "model": {"name": inv.model.name} if inv.model else None,
        "toolCalls": [
            {
                "toolCallType": tc.toolCallType.value if hasattr(tc.toolCallType, "value") else str(tc.toolCallType),
                "metadata": tc.metadata,
                "createdAt": tc.createdAt.isoformat() if tc.createdAt else None,
            }
            for tc in sorted(inv.toolCalls or [], key=lambda x: x.createdAt or datetime.min)
        ],
    }


@router.get("/performance")
def performance(db: Session = Depends(get_db)):
    """Cached portfolio timeseries (5 min)."""
    global _timeseries_data, _last_updated
    now = time.time()
    if _last_updated and _last_updated + 60 * 5 > now:
        return {"data": _timeseries_data, "lastUpdated": datetime.fromtimestamp(_last_updated).isoformat() + "Z"}
    from sqlalchemy.orm import joinedload
    rows = (
        db.query(PortfolioSize)
        .order_by(PortfolioSize.createdAt.asc())
        .options(joinedload(PortfolioSize.model))
        .all()
    )
    _timeseries_data = [_portfolio_size_to_dict(r) for r in rows]
    _last_updated = now
    return {"data": _timeseries_data, "lastUpdated": datetime.fromtimestamp(_last_updated).isoformat() + "Z"}


def _refresh_invocations(db: Session, take: int):
    global _invocations_cache, _invocations_last_updated
    from sqlalchemy.orm import joinedload
    take = max(1, min(take or 30, 200))
    rows = (
        db.query(Invocations)
        .order_by(Invocations.createdAt.desc())
        .limit(take)
        .options(
            joinedload(Invocations.model),
            joinedload(Invocations.toolCalls),
        )
        .all()
    )
    _invocations_cache = [_invocation_to_dict(r) for r in rows]
    _invocations_last_updated = time.time()


def _invocations_last_updated_iso():
    if _invocations_last_updated is None:
        return None
    return datetime.fromtimestamp(_invocations_last_updated).isoformat() + "Z"


@router.get("/invocations")
def invocations(
    limit: int = Query(30, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """Cached invocations list (2 min refresh)."""
    global _invocations_cache, _invocations_last_updated, _invocations_refresh_in_flight
    now = time.time()
    is_fresh = _invocations_last_updated and _invocations_last_updated + 60 * 2 > now

    if not _invocations_cache:
        _invocations_refresh_in_flight = True
        try:
            _refresh_invocations(db, limit)
        finally:
            _invocations_refresh_in_flight = False
        return {
            "data": _invocations_cache[:limit],
            "lastUpdated": _invocations_last_updated_iso(),
        }

    result = {
        "data": _invocations_cache[:limit],
        "lastUpdated": _invocations_last_updated_iso(),
        "stale": not is_fresh,
    }
    if not is_fresh and not _invocations_refresh_in_flight:
        _invocations_refresh_in_flight = True
        try:
            _refresh_invocations(db, limit)
        finally:
            _invocations_refresh_in_flight = False
    return result
