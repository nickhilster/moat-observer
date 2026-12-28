"""Workspace initialization and generic report commands."""

from __future__ import annotations

from datetime import UTC, date, datetime
from pathlib import Path
from typing import Annotated

import typer

from moat_observer.models import Lens
from moat_observer.persistence import load_observation

from .project import initialize
from .report import render_report


def init(
    company: Annotated[str | None, typer.Argument(help="Company to investigate.")] = None,
    workspace: Annotated[
        Path | None, typer.Option("--workspace", help="New workspace directory.")
    ] = None,
    focus: Annotated[
        str, typer.Option("--focus", help="Research question or scope.")
    ] = "Competitive position and durability of value capture",
    lens: Annotated[Lens, typer.Option("--lens")] = Lens.GENERAL,
    as_of: Annotated[str | None, typer.Option("--as-of", help="Cutoff date YYYY-MM-DD.")] = None,
) -> None:
    if company is None:
        if not typer.get_text_stream("stdin").isatty():
            typer.echo("Supply a company name for non-interactive use.", err=True)
            raise typer.Exit(2)
        company = typer.prompt("Company name")
    try:
        if not company.strip() or not focus.strip():
            raise ValueError("company and focus must be nonempty")
        cutoff = date.fromisoformat(as_of) if as_of else datetime.now(UTC).date()
        directory = initialize(company, workspace, focus, lens, cutoff)
    except (OSError, ValueError) as exc:
        typer.echo(f"Could not initialize workspace: {exc}", err=True)
        raise typer.Exit(1) from exc
    typer.echo(f"Workspace: {directory}")
    typer.echo(f"Agent brief: {directory / 'AGENT_TASK.md'}")
    typer.echo("No research or external calls were made.")


def report(
    observation: Annotated[Path, typer.Argument(help="Observation JSON or directory.")],
    output: Annotated[Path, typer.Option("--output", help="New report directory.")],
) -> None:
    try:
        parsed = load_observation(observation)
        directory = render_report(parsed, output)
    except (OSError, ValueError) as exc:
        typer.echo(f"Could not render report: {exc}", err=True)
        raise typer.Exit(1) from exc
    typer.echo(f"Report package: {directory}")
