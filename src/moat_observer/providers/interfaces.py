from __future__ import annotations

from typing import Any, Protocol


class PlannerProvider(Protocol):
    async def plan(self, company: dict[str, Any]) -> dict[str, Any]: ...


class SearchProvider(Protocol):
    async def search(self, query: str) -> list[dict[str, Any]]: ...


class FetchProvider(Protocol):
    async def fetch(self, url: str) -> str: ...


class LanguageModelProvider(Protocol):
    async def complete(self, task: str, context: dict[str, Any]) -> dict[str, Any]: ...
