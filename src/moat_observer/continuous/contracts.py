"""Versioned, additive contracts for local source observation."""

from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlsplit

from pydantic import Field, field_validator, model_validator

from moat_observer.models.common import StrictModel

NORMALIZER_VERSION = "text-sections/1"
CONTRACT_VERSION = "capture/1"


def public_url(value: str) -> str:
    """Require an unambiguous HTTPS target. DNS is checked again at fetch time."""
    parts = urlsplit(value)
    host = parts.hostname or ""
    if (
        parts.scheme != "https"
        or not re.fullmatch(r"[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?", host)
        or "." not in host
        or parts.netloc != host
        or parts.query
        or parts.fragment
        or "?" in value
        or "#" in value
        or any(ord(c) < 33 or ord(c) > 126 or c in '<>\\"' for c in value)
        or host.endswith((".localhost", ".local", ".internal"))
    ):
        raise ValueError("source must be an HTTPS hostname URL without credentials, port or query")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return value
    raise ValueError("IP literal sources are not allowed")


class WatchSource(StrictModel):
    source_id: str = Field(pattern=r"^src_[A-Za-z0-9_-]+$")
    url: str
    approved_by: str = Field(min_length=1)
    rights_note: str = Field(min_length=1)
    retention: str = Field(pattern=r"^normalized_text$")
    material_terms: list[str] = Field(default_factory=list)

    @field_validator("material_terms")
    @classmethod
    def nonempty_terms(cls, values: list[str]) -> list[str]:
        if any(not value.strip() for value in values):
            raise ValueError("material terms must be nonempty")
        return values

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        return public_url(value)


class WatchPolicy(StrictModel):
    schema_version: str = Field(default="watch/1", pattern=r"^watch/1$")
    entity_id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    company_name: str = Field(min_length=1)
    sources: list[WatchSource] = Field(min_length=1)

    @model_validator(mode="after")
    def unique_sources(self) -> WatchPolicy:
        if len({s.source_id for s in self.sources}) != len(self.sources):
            raise ValueError("duplicate source IDs")
        if len({s.url for s in self.sources}) != len(self.sources):
            raise ValueError("duplicate source URLs")
        return self
