from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class EpistemicType(StrEnum):
    FACT = "fact"
    INFERENCE = "inference"
    SCENARIO = "scenario"
    UNKNOWN = "unknown"


class Confidence(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Trajectory(StrEnum):
    STRENGTHENING = "strengthening"
    STABLE = "stable"
    WEAKENING = "weakening"
    UNCLEAR = "unclear"


class ThesisStatus(StrEnum):
    PROVISIONAL = "provisional"
    SUPPORTED = "supported"
    WEAKENED = "weakened"
    UNRESOLVED = "unresolved"
    FALSIFIED = "falsified"


class CompanyType(StrEnum):
    PUBLIC = "public"
    PRIVATE = "private"


class FreshnessClass(StrEnum):
    SHORT = "short"
    MEDIUM = "medium"
    DURABLE = "durable"
    VARIABLE = "variable"


class Lens(StrEnum):
    GENERAL = "general"
    INVESTOR = "investor"
    STRATEGY = "strategy"
    FOUNDER = "founder"
    EMPLOYEE = "employee"
    CUSTOMER = "customer"


class Depth(StrEnum):
    STANDARD = "standard"
    DEEP = "deep"
