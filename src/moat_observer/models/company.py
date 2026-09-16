from __future__ import annotations

from pydantic import Field, model_validator

from .common import CompanyType, Confidence, StrictModel


class Company(StrictModel):
    canonical_name: str = Field(min_length=1)
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    official_domain: str | None = None
    company_type: CompanyType | None = None
    ticker: str | None = None
    exchange: str | None = None
    aliases: list[str] = Field(default_factory=list)
    resolution_confidence: Confidence = Confidence.LOW

    @model_validator(mode="after")
    def public_identity_is_consistent(self) -> Company:
        if self.company_type == CompanyType.PRIVATE and (self.ticker or self.exchange):
            raise ValueError("private companies cannot have a ticker or exchange")
        return self
