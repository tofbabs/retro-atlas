from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    JSON,
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db import Base


class Simulator(Base):
    __tablename__ = "simulators"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    incident_id: Mapped[str] = mapped_column(
        String(128),
        ForeignKey("incidents.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(Text, nullable=False)
    opening_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    shortest_path: Mapped[int] = mapped_column(Integer, nullable=False)
    distractors: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    incident: Mapped["Incident"] = relationship(  # noqa: F821
        "Incident", back_populates="simulator"
    )
    steps: Mapped[list["ResolutionStep"]] = relationship(
        "ResolutionStep",
        back_populates="simulator",
        cascade="all, delete-orphan",
        order_by="ResolutionStep.step_order",
    )
    runs: Mapped[list["SimulatorRun"]] = relationship(
        "SimulatorRun", back_populates="simulator", cascade="all, delete-orphan"
    )


class ResolutionStep(Base):
    __tablename__ = "resolution_steps"
    __table_args__ = (UniqueConstraint("simulator_id", "step_order", name="uq_step_order"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    simulator_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("simulators.id", ondelete="CASCADE"), nullable=False
    )
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)
    action: Mapped[str] = mapped_column(Text, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    outcome: Mapped[str] = mapped_column(Text, nullable=False)

    simulator: Mapped[Simulator] = relationship("Simulator", back_populates="steps")


class SimulatorRun(Base):
    __tablename__ = "simulator_runs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    simulator_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("simulators.id", ondelete="CASCADE"), nullable=False
    )
    user_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    chosen_steps: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    overlap_required: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_steps: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    distractors_taken: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    simulator: Mapped[Simulator] = relationship("Simulator", back_populates="runs")
