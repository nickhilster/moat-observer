from __future__ import annotations

from typing import Literal

from pydantic import Field

from .common import Confidence, StrictModel, ThesisStatus, Trajectory


class ValueChainLayer(StrictModel):
    id: str
    name: str
    description: str
    company_control: Literal["low", "medium", "high", "unknown"] = "unknown"
    value_capture_role: str
    dependencies: list[str] = Field(default_factory=list)
    substitutes: list[str] = Field(default_factory=list)
    pressures: list[str] = Field(default_factory=list)


class ValueChain(StrictModel):
    layers: list[ValueChainLayer] = Field(default_factory=list)
    edges: list[tuple[str, str]] = Field(default_factory=list)


class Moat(StrictModel):
    moat_id: str
    name: str
    mechanism: str
    description: str
    supporting_evidence_ids: list[str] = Field(default_factory=list)
    counter_evidence_ids: list[str] = Field(default_factory=list)
    affected_value_chain_layers: list[str] = Field(default_factory=list)
    trajectory: Trajectory = Trajectory.UNCLEAR
    trajectory_reason: str = ""
    confidence: Confidence = Confidence.LOW
    unknowns: list[str] = Field(default_factory=list)


class Pressure(StrictModel):
    pressure_id: str
    name: str
    type: str
    mechanism: str
    affected_moat_ids: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    trajectory: Trajectory = Trajectory.UNCLEAR
    confidence: Confidence = Confidence.LOW


class Dependency(StrictModel):
    dependency_id: str
    name: str
    category: str
    provider_or_actor: str
    criticality: Literal["low", "medium", "high"]
    substitutability: Literal["low", "medium", "high", "unknown"]
    evidence_ids: list[str] = Field(default_factory=list)
    strategic_risk: str


class Range(StrictModel):
    min: float
    max: float


class InternalBuild(StrictModel):
    capability: str
    target_level: Literal["minimum_viable", "commercially_adequate", "parity"]
    team_range: Range | None = None
    time_months_range: Range | None = None
    capital_notes: str
    infrastructure: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    maintenance_burden: str
    remaining_gap: str
    assumptions: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    confidence: Confidence = Confidence.LOW


class Thesis(StrictModel):
    thesis_id: str
    statement: str
    mechanism: str
    supporting_evidence_ids: list[str] = Field(default_factory=list)
    counter_evidence_ids: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    affected_moat_ids: list[str] = Field(default_factory=list)
    status: ThesisStatus = ThesisStatus.PROVISIONAL
    confidence: Confidence = Confidence.LOW
    contradiction_queries: list[str] = Field(default_factory=list)


class Scenario(StrictModel):
    scenario_id: str
    title: str
    horizon: str
    description: str
    starting_evidence_ids: list[str] = Field(default_factory=list)
    mechanism: str
    assumptions: list[str] = Field(default_factory=list)
    company_response_options: list[str] = Field(default_factory=list)
    implications: list[str] = Field(default_factory=list)
    leading_indicator_ids: list[str] = Field(default_factory=list)
    disconfirming_evidence: list[str] = Field(default_factory=list)
    unknowns: list[str] = Field(default_factory=list)
    confidence_in_mechanism: Confidence = Confidence.LOW


class Signal(StrictModel):
    signal_id: str
    name: str
    why_it_matters: str
    what_to_watch: str
    source_targets: list[str] = Field(default_factory=list)
    related_thesis_ids: list[str] = Field(default_factory=list)
    cadence_hint: Literal["event", "weekly", "monthly", "quarterly", "annual"]
