from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ResolutionStepOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order: int = Field(alias="step_order")
    action: str
    rationale: str
    outcome: str


class SimulatorDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    incident_id: str
    title: str
    opening_prompt: str
    shortest_path: int
    canonical_resolution: list[ResolutionStepOut] = Field(default_factory=list)
    distractors: list[str] = Field(default_factory=list)

    @classmethod
    def from_row(cls, row) -> "SimulatorDetail":
        return cls(
            id=row.id,
            incident_id=row.incident_id,
            title=row.title,
            opening_prompt=row.opening_prompt,
            shortest_path=row.shortest_path,
            canonical_resolution=[
                ResolutionStepOut.model_validate(s) for s in row.steps
            ],
            distractors=row.distractors or [],
        )


class ChosenStep(BaseModel):
    action: str
    is_distractor: bool = False
    matched_step_order: int | None = None


class RunCreate(BaseModel):
    user_ref: str | None = None
    chosen_steps: list[ChosenStep] = Field(default_factory=list)


class RunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    simulator_id: str
    user_ref: str | None = None
    chosen_steps: list[dict]
    overlap_required: int
    total_steps: int
    distractors_taken: int
    started_at: datetime
    completed_at: datetime | None = None
