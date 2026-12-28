"""Transactional local capture history. No remote services are required."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import replace
from pathlib import Path
from typing import Any

from .contracts import CONTRACT_VERSION, NORMALIZER_VERSION, WatchPolicy
from .normalize import compare, normalize
from .retrieval import FetchResult

SCHEMA = """
CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS policies (entity_id TEXT PRIMARY KEY, policy TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS runs (
    entity_id TEXT NOT NULL REFERENCES policies(entity_id),
    run_id TEXT NOT NULL, PRIMARY KEY(entity_id, run_id)
);
CREATE TABLE IF NOT EXISTS captures (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    capture_id TEXT UNIQUE NOT NULL, entity_id TEXT NOT NULL, source_id TEXT NOT NULL,
    run_id TEXT NOT NULL, record TEXT NOT NULL,
    UNIQUE(entity_id, source_id, run_id),
    FOREIGN KEY(entity_id, run_id) REFERENCES runs(entity_id, run_id)
);
CREATE INDEX IF NOT EXISTS capture_source ON captures(entity_id, source_id, seq);
CREATE TABLE IF NOT EXISTS comparisons (
    capture_id TEXT PRIMARY KEY REFERENCES captures(capture_id), record TEXT NOT NULL
);
"""


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def record_id(prefix: str, *parts: str) -> str:
    return prefix + digest(canonical(parts))


def checked_capture(encoded: str) -> dict:
    record = json.loads(encoded)
    content = record["normalized_text"]
    if content is not None and digest(content) != record["normalized_hash"]:
        raise ValueError("stored capture hash mismatch")
    if record["status"] == "ok" and content is None:
        raise ValueError("successful capture has no retained text")
    return record


class CaptureStore:
    def __init__(self, path: Path, *, create: bool = False) -> None:
        if not create and not path.is_file():
            raise ValueError("capture store does not exist")
        if create:
            path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, timeout=10)
        self.db.execute("PRAGMA foreign_keys = ON")
        try:
            if create:
                self.db.executescript(SCHEMA)
                with self.db:
                    self.db.execute(
                        "INSERT OR IGNORE INTO metadata VALUES ('schema_version', ?)",
                        (CONTRACT_VERSION,),
                    )
            row = self.db.execute(
                "SELECT value FROM metadata WHERE key = 'schema_version'"
            ).fetchone()
            if row != (CONTRACT_VERSION,):
                raise ValueError("unsupported capture store version")
        except BaseException:
            self.db.close()
            raise

    def __enter__(self) -> CaptureStore:
        return self

    def __exit__(self, *args: object) -> None:
        self.db.close()

    def register(self, policy: WatchPolicy) -> None:
        encoded = canonical(policy.model_dump(mode="json"))
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO policies VALUES (?, ?)", (policy.entity_id, encoded)
            )
            existing = self.db.execute(
                "SELECT policy FROM policies WHERE entity_id = ?", (policy.entity_id,)
            ).fetchone()
            if existing != (encoded,):
                raise ValueError("entity already registered with a different policy")

    def policy(self, entity_id: str) -> WatchPolicy:
        row = self.db.execute(
            "SELECT policy FROM policies WHERE entity_id = ?", (entity_id,)
        ).fetchone()
        if row is None:
            raise ValueError("entity is not registered")
        return WatchPolicy.model_validate_json(row[0])

    def has_run(self, entity_id: str, run_id: str) -> bool:
        return (
            self.db.execute(
                "SELECT 1 FROM runs WHERE entity_id = ? AND run_id = ?", (entity_id, run_id)
            ).fetchone()
            is not None
        )

    def record_run(self, entity_id: str, run_id: str, results: dict[str, FetchResult]) -> None:
        policy = self.policy(entity_id)
        if set(results) != {source.source_id for source in policy.sources}:
            raise ValueError("run must include exactly the registered sources")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.has_run(entity_id, run_id):
                return
            self.db.execute("INSERT INTO runs VALUES (?, ?)", (entity_id, run_id))
            for source in policy.sources:
                result = results[source.source_id]
                previous = None
                rows = self.db.execute(
                    "SELECT record FROM captures WHERE entity_id = ? AND source_id = ? "
                    "ORDER BY seq DESC",
                    (entity_id, source.source_id),
                )
                for (encoded,) in rows:
                    candidate = checked_capture(encoded)
                    if candidate["fetched_at"] > result.fetched_at.isoformat():
                        raise ValueError("capture time precedes existing history")
                    if candidate["status"] == "ok":
                        previous = candidate
                        break
                capture_id = record_id("cap_", entity_id, source.source_id, run_id)
                normalized = None
                if result.status == "ok":
                    if result.content is None or result.content_type is None:
                        raise ValueError("successful capture requires content")
                    try:
                        normalized = normalize(result.content, result.content_type)
                    except ValueError:
                        result = replace(result, status="unavailable", reason="extraction_failed")
                    if normalized == "":
                        normalized = None
                        result = replace(result, status="unavailable", reason="empty_extraction")
                capture = {
                    "schema_version": CONTRACT_VERSION,
                    "capture_id": capture_id,
                    "entity_id": entity_id,
                    "source_id": source.source_id,
                    "run_id": run_id,
                    "requested_url": source.url,
                    "canonical_url": source.url,
                    "fetched_at": result.fetched_at.isoformat(),
                    "status": result.status,
                    "transport": result.transport,
                    "http_status": result.http_status,
                    "reason": result.reason,
                    "content_type": result.content_type,
                    "raw_hash": result.raw_hash,
                    "normalized_hash": digest(normalized) if normalized is not None else None,
                    "normalizer_version": NORMALIZER_VERSION,
                    "retention": source.retention,
                    "rights_note": source.rights_note,
                    "approved_by": source.approved_by,
                    "normalized_text": normalized,
                }
                if result.status != "ok":
                    status, changes = "unavailable", []
                elif previous is None:
                    status, changes = "baseline", []
                elif (
                    previous["normalizer_version"] != NORMALIZER_VERSION
                    or previous["transport"] != result.transport
                ):
                    status, changes = "incompatible", []
                else:
                    changes = compare(previous["normalized_text"], normalized or "")
                    status = "changed" if changes else "unchanged"
                changed_lines = [
                    line.casefold()
                    for change in changes
                    for side in ("before", "after")
                    for line in change[side]["lines"]
                ]
                matches = [
                    term
                    for term in source.material_terms
                    if any(term.casefold() in line for line in changed_lines)
                ]
                if changes and source.material_terms and not matches:
                    status = "filtered"
                rationale = (
                    "No configured watch terms in changed lines."
                    if status == "filtered"
                    else "Watch terms matched; significance requires review."
                    if matches
                    else "All text changes require review."
                    if changes
                    else "No comparable text change."
                )
                change = {
                    "schema_version": "delta/1",
                    "change_id": record_id("chg_", previous["capture_id"], capture_id)
                    if changes and previous
                    else None,
                    "source_id": source.source_id,
                    "url": source.url,
                    "prior_capture_id": previous["capture_id"] if previous else None,
                    "capture_id": capture_id,
                    "status": status,
                    "normalizer_version": NORMALIZER_VERSION,
                    "prior_normalized_hash": previous["normalized_hash"] if previous else None,
                    "normalized_hash": capture["normalized_hash"],
                    "materiality": {"matched_terms": matches, "rationale": rationale},
                    "review_state": "pending" if status == "changed" else "not_applicable",
                    "changes": changes,
                }
                self.db.execute(
                    "INSERT INTO captures(capture_id, entity_id, source_id, run_id, record) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (capture_id, entity_id, source.source_id, run_id, canonical(capture)),
                )
                self.db.execute(
                    "INSERT INTO comparisons VALUES (?, ?)", (capture_id, canonical(change))
                )

    def snapshot(self, capture_id: str) -> dict:
        row = self.db.execute(
            "SELECT record FROM captures WHERE capture_id = ?", (capture_id,)
        ).fetchone()
        if row is None:
            raise ValueError("capture not found")
        return checked_capture(row[0])

    def report(self, entity_id: str, run_id: str) -> dict:
        self.policy(entity_id)
        if not self.has_run(entity_id, run_id):
            raise ValueError("run not found")
        rows = self.db.execute(
            "SELECT c.record, d.record FROM captures c JOIN comparisons d "
            "ON c.capture_id = d.capture_id WHERE c.entity_id = ? AND c.run_id = ? "
            "ORDER BY c.source_id",
            (entity_id, run_id),
        )
        entries = []
        for capture, comparison in rows:
            metadata = checked_capture(capture)
            del metadata["normalized_text"]
            entries.append({"capture": metadata, "comparison": json.loads(comparison)})
        return {
            "schema_version": "delta-report/1",
            "entity_id": entity_id,
            "run_id": run_id,
            "scope": "Observed text differences; strategic meaning requires review.",
            "sources": entries,
        }
