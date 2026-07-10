from __future__ import annotations

import math
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import Select, case, extract, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.config import settings
from app.db import get_db
from app.models import Incident
from app.schemas import IncidentDetail, IncidentSummary, PaginatedIncidents

router = APIRouter(prefix="/incidents", tags=["incidents"])

SortBy = Literal["date_desc", "date_asc", "impact_desc"]
IMPACT_ORDER = {"high": 3, "medium": 2, "low": 1}


def _apply_filters(
    stmt: Select,
    *,
    q: str | None,
    industry: str | None,
    category: str | None,
    impact: str | None,
    year: int | None,
) -> Select:
    if q:
        ilike = f"%{q}%"
        stmt = stmt.where(
            or_(
                Incident.title.ilike(ilike),
                Incident.company.ilike(ilike),
                Incident.summary.ilike(ilike),
            )
        )
    if industry and industry != "all":
        stmt = stmt.where(Incident.industry == industry)
    if category and category != "all":
        stmt = stmt.where(Incident.category == category)
    if impact and impact != "all":
        stmt = stmt.where(Incident.impact == impact)
    if year:
        stmt = stmt.where(extract("year", Incident.occurred_on) == year)
    return stmt


@router.get("", response_model=PaginatedIncidents)
def list_incidents(
    db: Session = Depends(get_db),
    q: str | None = Query(default=None, description="Search term"),
    industry: str | None = None,
    category: str | None = None,
    impact: str | None = None,
    year: int | None = Query(default=None, ge=1990, le=2100),
    sort: SortBy = "date_desc",
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=settings.default_page_size, ge=1, le=settings.max_page_size),
) -> PaginatedIncidents:
    base = select(Incident).options(selectinload(Incident.simulator))
    base = _apply_filters(base, q=q, industry=industry, category=category, impact=impact, year=year)

    total = db.scalar(select(func.count()).select_from(base.subquery())) or 0

    if sort == "date_asc":
        base = base.order_by(Incident.occurred_on.asc())
    elif sort == "impact_desc":
        impact_rank = case(
            (Incident.impact == "high", 3),
            (Incident.impact == "medium", 2),
            (Incident.impact == "low", 1),
            else_=0,
        )
        base = base.order_by(impact_rank.desc(), Incident.occurred_on.desc())
    else:
        base = base.order_by(Incident.occurred_on.desc())

    rows = db.scalars(base.offset((page - 1) * page_size).limit(page_size)).all()
    items = [IncidentSummary.from_row(r) for r in rows]
    total_pages = max(1, math.ceil(total / page_size))
    return PaginatedIncidents(
        items=items, total=total, page=page, page_size=page_size, total_pages=total_pages
    )


@router.get("/facets")
def facets(db: Session = Depends(get_db)) -> dict[str, list]:
    industries = [r for (r,) in db.execute(select(Incident.industry).distinct()).all() if r]
    categories = [r for (r,) in db.execute(select(Incident.category).distinct()).all() if r]
    years_rows = db.execute(
        select(extract("year", Incident.occurred_on)).distinct()
    ).all()
    years = sorted({int(r) for (r,) in years_rows if r is not None}, reverse=True)
    return {
        "industries": sorted(industries),
        "categories": sorted(categories),
        "years": years,
        "impacts": ["low", "medium", "high"],
    }


@router.get("/{incident_id}", response_model=IncidentDetail)
def get_incident(incident_id: str, db: Session = Depends(get_db)) -> IncidentDetail:
    row = db.scalar(
        select(Incident)
        .options(selectinload(Incident.simulator))
        .where(Incident.id == incident_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="incident not found")
    return IncidentDetail.from_row(row)
