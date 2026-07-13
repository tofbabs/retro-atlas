from __future__ import annotations

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.auth import AuthUser, get_optional_user
from app.db import get_db
from app.models import Simulator, SimulatorRun
from app.schemas import RunCreate, RunOut, SimulatorDetail

router = APIRouter(prefix="/simulators", tags=["simulators"])


@router.get("/{simulator_id}", response_model=SimulatorDetail)
def get_simulator(simulator_id: str, db: Session = Depends(get_db)) -> SimulatorDetail:
    row = db.scalar(
        select(Simulator).options(selectinload(Simulator.steps)).where(Simulator.id == simulator_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="simulator not found")
    return SimulatorDetail.from_row(row)


@router.post("/{simulator_id}/runs", response_model=RunOut, status_code=201)
def create_run(
    simulator_id: str,
    body: RunCreate,
    db: Session = Depends(get_db),
    user: AuthUser | None = Depends(get_optional_user),
) -> RunOut:
    sim = db.scalar(
        select(Simulator).options(selectinload(Simulator.steps)).where(Simulator.id == simulator_id)
    )
    if not sim:
        raise HTTPException(status_code=404, detail="simulator not found")

    canonical_actions = {s.action.strip().lower(): s.step_order for s in sim.steps}
    total_steps = len(body.chosen_steps)
    matched_orders: set[int] = set()
    distractors_taken = 0

    for step in body.chosen_steps:
        action_key = step.action.strip().lower()
        if step.is_distractor:
            distractors_taken += 1
        elif action_key in canonical_actions:
            matched_orders.add(canonical_actions[action_key])

    overlap_required = len(matched_orders)

    # An authenticated identity always wins over a client-supplied user_ref, so a
    # caller can't attribute runs to someone else by spoofing the body field.
    user_ref = user.id if user else body.user_ref

    run = SimulatorRun(
        id=uuid.uuid4().hex,
        simulator_id=sim.id,
        user_ref=user_ref,
        chosen_steps=[s.model_dump() for s in body.chosen_steps],
        overlap_required=overlap_required,
        total_steps=total_steps,
        distractors_taken=distractors_taken,
        completed_at=datetime.now(UTC),
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return RunOut.model_validate(run)


@router.get("/{simulator_id}/runs/{run_id}", response_model=RunOut)
def get_run(simulator_id: str, run_id: str, db: Session = Depends(get_db)) -> RunOut:
    row = db.scalar(
        select(SimulatorRun).where(
            SimulatorRun.id == run_id, SimulatorRun.simulator_id == simulator_id
        )
    )
    if not row:
        raise HTTPException(status_code=404, detail="run not found")
    return RunOut.model_validate(row)
