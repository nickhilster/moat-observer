from __future__ import annotations

from datetime import datetime

from pydantic import Field, model_validator

from .common import Confidence, EpistemicType, FreshnessClass, StrictModel


class Evidence(StrictModel):
    evidence_id: str = Field(pattern=r"^ev_[A-Za-z0-9_-]+$")
    statement: str = Field(min_length=1)
    source_ids: list[str] = Field(default_factory=list)
    locator: str | None = None
    observed_at: datetime
    epistemic_type: EpistemicType
    confidence: Confidence
    freshness_class: FreshnessClass
    tags: list[str] = Field(default_factory=list)
    notes: str | None = None

    @model_validator(mode="after")
    def facts_require_sources(self) -> Evidence:
        if self.epistemic_type == EpistemicType.FACT and not self.source_ids:
            raise ValueError("fact evidence must cite at least one source")
        return self
