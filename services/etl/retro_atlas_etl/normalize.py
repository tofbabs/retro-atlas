from __future__ import annotations

import hashlib
from datetime import date

from slugify import slugify

from retro_atlas_etl.schemas import NormalizedIncident, RawIncident

_DEFAULT_DATE = date(2000, 1, 1)


def _stable_id(source_id: str, company: str, source_url: str, external_uid: str | None) -> str:
    slug = slugify(company)[:32] or "incident"
    seed = external_uid or source_url or f"{source_id}:{company}"
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:8]
    return f"{source_id}-{slug}-{digest}"


def normalize(raw: RawIncident) -> NormalizedIncident:
    occurred = raw.occurred_on or _DEFAULT_DATE
    title = raw.title or f"{raw.company} incident"
    return NormalizedIncident(
        id=_stable_id(raw.source_id, raw.company, raw.source_url, raw.external_uid),
        source_id=raw.source_id,
        source_url=raw.source_url,
        source_label=raw.source_label,
        company=raw.company or "Unknown",
        title=title,
        industry=raw.industry or "Tech",
        category=raw.category or "General",
        impact=raw.impact if raw.impact in {"low", "medium", "high"} else "medium",
        occurred_on=occurred,
        summary=raw.summary or "Summary unavailable",
        impact_details=list(raw.impact_details),
        learnings=list(raw.learnings),
        quality_score=_quality_score(raw),
    )


def _quality_score(raw: RawIncident) -> int:
    """Very naive heuristic — replace with a curator-facing signal later."""
    score = 0
    if raw.occurred_on:
        score += 30
    if raw.summary and len(raw.summary) > 400:
        score += 30
    if raw.learnings:
        score += 20
    if raw.impact_details:
        score += 10
    if raw.source_url:
        score += 10
    return min(100, score)
