from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import Field

from .common import Depth, Lens, StrictModel
from .company import Company
from .evidence import Evidence
from .source import Source
from .strategy import (
    Dependency,
    InternalBuild,
    Moat,
    Pressure,
    Scenario,
    Signal,
    Thesis,
    ValueChain,
)


class RunMetadata(StrictModel):
    run_id: str
    mode: Literal["observe"] = "observe"
    dry_run: bool
    created_at: datetime
    lens: Lens
    depth: Depth
    model_alias: str | None = None
    research_budget: int = Field(ge=0)
    external_calls: int = Field(default=0, ge=0)
    pipeline_stages: list[str]


class ResearchCoverage(StrictModel):
    required_domains: list[str]
    completed_domains: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)


class Artifact(StrictModel):
    type: str
    path: str
    status: Literal["planned", "complete", "failed"] = "planned"


class Observation(StrictModel):
    schema_version: str = "1.0"
    observation_id: str
    company: Company
    as_of: date
    generated_at: datetime
    run_metadata: RunMetadata
    research_coverage: ResearchCoverage
    executive_summary: dict[str, Any] = Field(default_factory=dict)
    business_model: dict[str, Any] = Field(default_factory=dict)
    market: dict[str, Any] = Field(default_factory=dict)
    value_chain: ValueChain = Field(default_factory=ValueChain)
    moats: list[Moat] = Field(default_factory=list)
    pressures: list[Pressure] = Field(default_factory=list)
    dependencies: list[Dependency] = Field(default_factory=list)
    substitutes: list[dict[str, Any]] = Field(default_factory=list)
    internal_build: list[InternalBuild] = Field(default_factory=list)
    management_adaptation: list[dict[str, Any]] = Field(default_factory=list)
    theses: list[Thesis] = Field(default_factory=list)
    contradiction_results: list[dict[str, Any]] = Field(default_factory=list)
    scenarios: list[Scenario] = Field(default_factory=list)
    signals: list[Signal] = Field(default_factory=list)
    unknowns: list[str] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    sources: list[Source] = Field(default_factory=list)
    artifacts: list[Artifact] = Field(default_factory=list)
