from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import Field, HttpUrl

from .common import StrictModel


class SourceType(StrEnum):
    FILING = "filing"
    OFFICIAL = "official"
    TECHNICAL_DOCS = "technical_docs"
    NEWS = "news"
    RESEARCH = "research"
    COMMUNITY = "community"
    OTHER = "other"


class SourceStatus(StrEnum):
    OK = "ok"
    BLOCKED = "blocked"
    FAILED = "failed"


class Source(StrictModel):
    source_id: str = Field(pattern=r"^src_[A-Za-z0-9_-]+$")
    url: HttpUrl
    title: str = Field(min_length=1)
    publisher: str = Field(min_length=1)
    published_at: datetime | None = None
    accessed_at: datetime
    source_type: SourceType
    primary: bool
    independence_group: str = Field(min_length=1)
    content_hash: str = Field(min_length=1)
    retrieval_method: str = Field(min_length=1)
    status: SourceStatus = SourceStatus.OK
    notes: str | None = None
