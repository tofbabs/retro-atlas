"""Load mock UI JSON fixtures into Postgres.

Usage: python -m app.scripts.seed <path-to-mock-ui/data>
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from sqlalchemy import delete

from app.db import SessionLocal
from app.models import Incident, ResolutionStep, Simulator


def _load_json(path: Path):
    with path.open() as fh:
        return json.load(fh)


def seed(data_dir: Path) -> None:
    incidents = _load_json(data_dir / "incidents.json")
    simulators = _load_json(data_dir / "simulators.json")

    with SessionLocal() as db:
        db.execute(delete(ResolutionStep))
        db.execute(delete(Simulator))
        db.execute(delete(Incident))

        for row in incidents:
            db.add(
                Incident(
                    id=row["id"],
                    title=row["title"],
                    company=row["company"],
                    industry=row["industry"],
                    category=row["category"],
                    impact=row["impact"],
                    occurred_on=date.fromisoformat(row["date"]),
                    summary=row["summary"],
                    impact_details=row.get("impactDetails", []),
                    learnings=row.get("learnings", []),
                    source_url=row["sourceUrl"],
                    source_label=row["sourceLabel"],
                    source_id="seed",
                    quality_score=None,
                )
            )
        db.flush()

        for sim_id, sim in simulators.items():
            db.add(
                Simulator(
                    id=sim_id,
                    incident_id=sim["incidentId"],
                    title=sim["title"],
                    opening_prompt=sim["openingPrompt"],
                    shortest_path=int(sim.get("shortestPath", 0)),
                    distractors=sim.get("distractors", []),
                )
            )
            db.flush()
            for order, step in enumerate(sim.get("canonicalResolution", []), start=1):
                db.add(
                    ResolutionStep(
                        simulator_id=sim_id,
                        step_order=order,
                        action=step["action"],
                        rationale=step["rationale"],
                        outcome=step["outcome"],
                    )
                )

        db.commit()
        incident_count = db.query(Incident).count()
        sim_count = db.query(Simulator).count()
        print(f"Seed complete — {incident_count} incidents, {sim_count} simulators")


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "mock-ui/data").resolve()
    if not target.exists():
        raise SystemExit(f"data dir not found: {target}")
    seed(target)
