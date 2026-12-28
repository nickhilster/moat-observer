"""CLI commands for the additive capture loop."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Annotated

import typer
from pydantic import ValidationError

from .contracts import WatchPolicy
from .report import markdown
from .retrieval import fetch_fixture, fetch_live
from .store import CaptureStore

DEFAULT_STORE = Path(".moat-observer/captures.sqlite3")
watch_app = typer.Typer(help="Manage local watch policies.", no_args_is_help=True)
StoreOption = Annotated[Path, typer.Option("--store", help="Local SQLite capture store.")]


def fail(exc: Exception) -> None:
    typer.echo(f"Capture workflow failed: {exc}", err=True)
    raise typer.Exit(code=1) from exc


def check_run_id(run_id: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}", run_id):
        raise ValueError("run ID must be 1–100 letters, numbers, underscores or hyphens")


@watch_app.command("add")
def watch_add(
    policy: Annotated[Path, typer.Argument(help="Path to a watch/1 JSON policy.")],
    store: StoreOption = DEFAULT_STORE,
) -> None:
    try:
        parsed = WatchPolicy.model_validate_json(policy.read_text(encoding="utf-8"))
        with CaptureStore(store, create=True) as db:
            db.register(parsed)
        typer.echo(f"Registered {parsed.entity_id} in {store}")
    except (OSError, ValueError, sqlite3.Error, ValidationError) as exc:
        fail(exc)


def capture(
    entity: Annotated[str, typer.Option("--entity")],
    run_id: Annotated[str, typer.Option("--run-id", help="Stable idempotency key for this run.")],
    fixtures: Annotated[Path | None, typer.Option("--fixtures", help="Fixture directory.")] = None,
    live: Annotated[
        bool, typer.Option("--live", help="Allow requests to registered URLs.")
    ] = False,
    store: StoreOption = DEFAULT_STORE,
) -> None:
    try:
        check_run_id(run_id)
        if (fixtures is None) == (not live):
            raise ValueError("choose exactly one of --fixtures or --live")
        with CaptureStore(store) as db:
            policy = db.policy(entity)
            if not db.has_run(entity, run_id):
                results = {
                    source.source_id: (
                        fetch_fixture(source, fixtures)
                        if fixtures is not None
                        else fetch_live(source)
                    )
                    for source in policy.sources
                }
                db.record_run(entity, run_id, results)
            report = db.report(entity, run_id)
        typer.echo(json.dumps(report, indent=2, ensure_ascii=False))
        if any(s["capture"]["status"] != "ok" for s in report["sources"]):
            raise typer.Exit(code=1)
    except (OSError, ValueError, sqlite3.Error, KeyError, TypeError) as exc:
        fail(exc)


def delta(
    entity: Annotated[str, typer.Option("--entity")],
    run_id: Annotated[str, typer.Option("--run-id")],
    format: Annotated[str, typer.Option("--format", help="markdown or json.")] = "markdown",
    store: StoreOption = DEFAULT_STORE,
) -> None:
    try:
        if format not in {"markdown", "json"}:
            raise ValueError("format must be markdown or json")
        with CaptureStore(store) as db:
            report = db.report(entity, run_id)
        typer.echo(
            markdown(report)
            if format == "markdown"
            else json.dumps(report, indent=2, ensure_ascii=False)
        )
    except (OSError, ValueError, sqlite3.Error) as exc:
        fail(exc)


def snapshot(capture_id: str, store: StoreOption = DEFAULT_STORE) -> None:
    try:
        with CaptureStore(store) as db:
            record = db.snapshot(capture_id)
        typer.echo(json.dumps(record, indent=2, ensure_ascii=False))
    except (OSError, ValueError, sqlite3.Error) as exc:
        fail(exc)
