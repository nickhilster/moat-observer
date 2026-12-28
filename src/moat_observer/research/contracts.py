"""Contracts for bounded research over a selected local evidence corpus."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Literal

from pydantic import Field, field_validator, model_validator

from moat_observer.models.common import Confidence, StrictModel, ThesisStatus


def aware(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("timestamp must include a timezone")
    return value.astimezone(UTC)


class Query(StrictModel):
    query_id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    thesis_id: str = Field(min_length=1)
    purpose: Literal["support", "contradiction"]
    question: str = Field(min_length=1)
    terms: list[str] = Field(min_length=1, max_length=10)

    @field_validator("terms")
    @classmethod
    def terms_present(cls, terms: list[str]) -> list[str]:
        if any(not term.strip() for term in terms):
            raise ValueError("search terms must be nonempty")
        return terms


class ResearchPlan(StrictModel):
    schema_version: Literal["research-plan/1"] = "research-plan/1"
    entity_id: str
    cutoff: datetime
    capture_ids: list[str] = Field(min_length=1, max_length=100)
    max_queries: int = Field(ge=1, le=100)
    max_hits_per_query: int = Field(ge=1, le=100)
    queries: list[Query] = Field(min_length=1)

    _aware_cutoff = field_validator("cutoff")(aware)

    @model_validator(mode="after")
    def bounded(self) -> ResearchPlan:
        if len(self.queries) > self.max_queries:
            raise ValueError("query budget exceeded")
        if len(set(self.capture_ids)) != len(self.capture_ids):
            raise ValueError("duplicate capture IDs")
        if len({q.query_id for q in self.queries}) != len(self.queries):
            raise ValueError("duplicate query IDs")
        return self


class Decision(StrictModel):
    candidate_id: str
    relation: Literal["support", "contrary", "irrelevant", "uncertain"]
    rationale: str = Field(min_length=1)
    confidence: Confidence | None = None

    @model_validator(mode="after")
    def require_assessment(self) -> Decision:
        if self.relation in {"support", "contrary"} and self.confidence is None:
            raise ValueError("accepted evidence requires reviewer-assessed confidence")
        return self


class ThesisDecision(StrictModel):
    thesis_id: str
    status: ThesisStatus
    confidence: Confidence
    rationale: str = Field(min_length=1)


class ResearchReview(StrictModel):
    schema_version: Literal["research-review/1"] = "research-review/1"
    dossier_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    reviewer: str = Field(min_length=1)
    reviewer_kind: Literal["human", "synthetic"]
    reviewed_at: datetime
    decisions: list[Decision] = Field(default_factory=list)
    thesis_decisions: list[ThesisDecision] = Field(default_factory=list)

    _aware_review = field_validator("reviewed_at")(aware)

    @model_validator(mode="after")
    def unique_decisions(self) -> ResearchReview:
        if len({d.candidate_id for d in self.decisions}) != len(self.decisions):
            raise ValueError("duplicate candidate decisions")
        if len({d.thesis_id for d in self.thesis_decisions}) != len(self.thesis_decisions):
            raise ValueError("duplicate thesis decisions")
        return self


class SeedThesis(StrictModel):
    thesis_id: str = Field(min_length=1)
    statement: str = Field(min_length=1)
    mechanism: str = Field(min_length=1)
    falsification_question: str = Field(min_length=1)


class ResearchSeed(StrictModel):
    schema_version: Literal["research-seed/1"] = "research-seed/1"
    entity_id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    company_name: str = Field(min_length=1)
    created_at: datetime
    theses: list[SeedThesis] = Field(min_length=1)

    _aware_created = field_validator("created_at")(aware)

    @model_validator(mode="after")
    def unique_theses(self) -> ResearchSeed:
        if len({t.thesis_id for t in self.theses}) != len(self.theses):
            raise ValueError("duplicate thesis IDs")
        return self
