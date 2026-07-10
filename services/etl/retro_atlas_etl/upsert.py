from __future__ import annotations

from typing import Iterable

from sqlalchemy import create_engine, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from retro_atlas_etl.config import settings
from retro_atlas_etl.schemas import NormalizedIncident

# Raw table pending — for the skeleton we push directly into the API's schema.
# In production, split raw ingest and curated tables to preserve source fidelity.

_INSERT_INCIDENT = text("""
    INSERT INTO incidents (
        id, title, company, industry, category, impact,
        occurred_on, summary, impact_details, learnings,
        source_url, source_label, source_id, quality_score
    ) VALUES (
        :id, :title, :company, :industry, :category, :impact,
        :occurred_on, :summary, CAST(:impact_details AS JSON), CAST(:learnings AS JSON),
        :source_url, :source_label, :source_id, :quality_score
    )
    ON CONFLICT (source_url) DO UPDATE SET
        title = EXCLUDED.title,
        company = EXCLUDED.company,
        industry = EXCLUDED.industry,
        category = EXCLUDED.category,
        impact = EXCLUDED.impact,
        occurred_on = EXCLUDED.occurred_on,
        summary = EXCLUDED.summary,
        impact_details = EXCLUDED.impact_details,
        learnings = EXCLUDED.learnings,
        source_label = EXCLUDED.source_label,
        source_id = EXCLUDED.source_id,
        quality_score = EXCLUDED.quality_score,
        updated_at = now()
""")


def _engine():
    return create_engine(settings.database_url, pool_pre_ping=True, future=True)


def upsert_incidents(items: Iterable[NormalizedIncident]) -> int:
    engine = _engine()
    payload = [
        {
            "id": item.id,
            "title": item.title,
            "company": item.company,
            "industry": item.industry,
            "category": item.category,
            "impact": item.impact,
            "occurred_on": item.occurred_on,
            "summary": item.summary,
            "impact_details": _json(item.impact_details),
            "learnings": _json(item.learnings),
            "source_url": item.source_url,
            "source_label": item.source_label,
            "source_id": item.source_id,
            "quality_score": item.quality_score,
        }
        for item in items
    ]
    if not payload:
        return 0
    with Session(engine) as db:
        for row in payload:
            db.execute(_INSERT_INCIDENT, row)
        db.commit()
    return len(payload)


def _json(value) -> str:
    import json

    return json.dumps(value)
