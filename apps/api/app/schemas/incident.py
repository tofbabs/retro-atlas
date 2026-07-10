from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Impact = Literal["low", "medium", "high"]


class IncidentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    company: str
    industry: str
    category: str
    impact: Impact
    occurred_on: date = Field(alias="date")
    summary: str
    source_url: str
    source_label: str
    simulator_id: str | None = None

    @classmethod
    def from_row(cls, row) -> "IncidentSummary":
        return cls(
            id=row.id,
            title=row.title,
            company=row.company,
            industry=row.industry,
            category=row.category,
            impact=row.impact,
            date=row.occurred_on,
            summary=row.summary,
            source_url=row.source_url,
            source_label=row.source_label,
            simulator_id=row.simulator.id if row.simulator else None,
        )


class IncidentDetail(IncidentSummary):
    impact_details: list[str] = Field(default_factory=list)
    learnings: list[str] = Field(default_factory=list)
    quality_score: int | None = None

    @classmethod
    def from_row(cls, row) -> "IncidentDetail":
        return cls(
            id=row.id,
            title=row.title,
            company=row.company,
            industry=row.industry,
            category=row.category,
            impact=row.impact,
            date=row.occurred_on,
            summary=row.summary,
            source_url=row.source_url,
            source_label=row.source_label,
            simulator_id=row.simulator.id if row.simulator else None,
            impact_details=row.impact_details or [],
            learnings=row.learnings or [],
            quality_score=row.quality_score,
        )


class PaginatedIncidents(BaseModel):
    items: list[IncidentSummary]
    total: int
    page: int
    page_size: int
    total_pages: int
