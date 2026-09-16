from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from moat_observer.models.observation import Observation


class ObservationRepository:
    def __init__(self, directory: Path) -> None:
        self.directory = directory

    def initialize(self) -> None:
        self.directory.mkdir(parents=True, exist_ok=False)

    def write_json(self, name: str, value: Any) -> Path:
        path = self.directory / name
        path.write_text(json.dumps(value, indent=2, default=str) + "\n", encoding="utf-8")
        return path

    def write_observation(self, observation: Observation) -> Path:
        return self.write_json("observation.json", observation.model_dump(mode="json"))

    def append_event(self, event: dict[str, Any]) -> Path:
        path = self.directory / "research-log.jsonl"
        with path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, default=str) + "\n")
        return path


def load_observation(path: Path) -> Observation:
    candidate = path / "observation.json" if path.is_dir() else path
    return Observation.model_validate_json(candidate.read_text(encoding="utf-8"))
