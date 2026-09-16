from __future__ import annotations

import re
import unicodedata
from datetime import date
from pathlib import Path


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")
    if not slug:
        raise ValueError("company name must contain at least one letter or number")
    return slug


def observation_directory(root: Path, company_slug: str, as_of: date) -> Path:
    """Return a non-overwriting observation path.

    The first observation on a date uses the concise documented path. Later
    runs receive a numeric suffix, preserving all prior observations.
    """
    base = root / company_slug / as_of.isoformat()
    if not base.exists():
        return base
    counter = 2
    while (candidate := base.with_name(f"{base.name}-{counter}")).exists():
        counter += 1
    return candidate
