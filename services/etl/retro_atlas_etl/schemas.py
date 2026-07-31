from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class RawIncident(BaseModel):
    """Adapter output — sources emit these; normalizer consumes them."""

    source_id: str = Field(description="Adapter identifier, e.g. 'danluu' or 'icco'")
    source_url: str
    source_label: str
    external_uid: str | None = None
    company: str
    title: str | None = None
    industry: str = "Tech"
    category: str = "General"
    impact: str = "medium"
    occurred_on: date | None = None
    summary: str = ""
    impact_details: list[str] = Field(default_factory=list)
    learnings: list[str] = Field(default_factory=list)


class NormalizedIncident(BaseModel):
    id: str
    source_id: str
    source_url: str
    source_label: str
    company: str
    title: str
    industry: str
    category: str
    impact: str
    occurred_on: date
    summary: str
    impact_details: list[str]
    learnings: list[str]
    quality_score: int | None = None
