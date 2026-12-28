"""CLI for reviewing bounded local research."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Annotated

import typer

from moat_observer.continuous.cli import DEFAULT_STORE, StoreOption
from moat_observer.continuous.store import CaptureStore
from moat_observer.models import Observation
from moat_observer.persistence import load_observation

from .contracts import ResearchPlan, ResearchReview
from .engine import apply_review, run_research

research_app = typer.Typer(
    help="Search selected captures and review thesis evidence.", no_args_is_help=True
)
PlanOption = Annotated[Path, typer.Option("--plan", help="Research plan JSON.")]
BaselineOption = Annotated[
    Path, typer.Option("--baseline", help="Prior observation JSON or directory.")
]


def load_baseline(path: Path) -> Observation:
    if path.is_dir():
        return load_observation(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") == "reviewed-research/1":
        return Observation.model_validate(data["observation"])
    return Observation.model_validate(data)


def emit(value: dict, output: Path | None) -> None:
    encoded = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    if output is None:
        typer.echo(encoded, nl=False)
    else:
        with output.open("x", encoding="utf-8") as stream:
            stream.write(encoded)
        typer.echo(f"Wrote {output}")


@research_app.command("run")
def run(
    plan: PlanOption,
    baseline: BaselineOption,
    store: StoreOption = DEFAULT_STORE,
    output: Annotated[Path | None, typer.Option("--output")] = None,
) -> None:
    try:
        parsed = ResearchPlan.model_validate_json(plan.read_text(encoding="utf-8"))
        observation = load_baseline(baseline)
        with CaptureStore(store) as db:
            dossier = run_research(parsed, observation, db)
        emit(dossier, output)
    except (OSError, ValueError, sqlite3.Error) as exc:
        typer.echo(f"Research failed: {exc}", err=True)
        raise typer.Exit(1) from exc


@research_app.command("apply")
def apply(
    plan: PlanOption,
    baseline: BaselineOption,
    review: Annotated[Path, typer.Option("--review", help="Explicit review decisions JSON.")],
    output: Annotated[Path, typer.Option("--output", help="New result file, never overwritten.")],
    store: StoreOption = DEFAULT_STORE,
) -> None:
    try:
        parsed = ResearchPlan.model_validate_json(plan.read_text(encoding="utf-8"))
        decisions = ResearchReview.model_validate_json(review.read_text(encoding="utf-8"))
        observation = load_baseline(baseline)
        with CaptureStore(store) as db:
            result = apply_review(parsed, observation, db, decisions)
        emit(result, output)
    except (OSError, ValueError, sqlite3.Error) as exc:
        typer.echo(f"Research review failed: {exc}", err=True)
        raise typer.Exit(1) from exc


@research_app.command("report")
def report(
    result: Annotated[Path, typer.Argument(help="Reviewed research bundle JSON.")],
) -> None:
    try:
        from .report import render

        bundle = json.loads(result.read_text(encoding="utf-8"))
        typer.echo(render(bundle), nl=False)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        typer.echo(f"Research report failed: {exc}", err=True)
        raise typer.Exit(1) from exc


@research_app.command("seed")
def seed(
    input: Annotated[Path, typer.Option("--input", help="Operator-authored research-seed/1 JSON.")],
    output: Annotated[Path, typer.Option("--output", help="New observation file.")],
) -> None:
    try:
        from .contracts import ResearchSeed
        from .engine import seed_observation

        parsed = ResearchSeed.model_validate_json(input.read_text(encoding="utf-8"))
        emit(seed_observation(parsed).model_dump(mode="json"), output)
    except (OSError, ValueError) as exc:
        typer.echo(f"Research seed failed: {exc}", err=True)
        raise typer.Exit(1) from exc
