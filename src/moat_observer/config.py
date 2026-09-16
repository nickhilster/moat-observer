from __future__ import annotations

import os
from pathlib import Path

from pydantic import Field

from .models.common import StrictModel


class Settings(StrictModel):
    llm_provider: str | None = None
    search_provider: str | None = None
    default_model: str | None = None
    output_dir: Path = Field(default=Path("output"))

    @classmethod
    def from_environment(cls) -> Settings:
        return cls(
            llm_provider=os.getenv("MOAT_LLM_PROVIDER") or None,
            search_provider=os.getenv("MOAT_SEARCH_PROVIDER") or None,
            default_model=os.getenv("MOAT_DEFAULT_MODEL") or None,
            output_dir=Path(os.getenv("MOAT_OUTPUT_DIR", "output")),
        )
