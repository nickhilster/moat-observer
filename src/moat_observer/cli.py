from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from typing import Annotated

import typer
from pydantic import ValidationError

from .config import Settings
from .continuous.cli import capture, delta, snapshot, watch_app
from .dogfood.run import run_elevenlabs_dogfood
from .models import CompanyType, Depth, Lens
from .onboarding.cli import init, report
from .persistence import load_observation
from .persistence.paths import slugify
from .pipeline import create_dry_run
from .research.cli import research_app

app = typer.Typer(help="Evidence-backed competitive-intelligence research agent.")
app.add_typer(watch_app, name="watch")
app.add_typer(research_app, name="research")
app.command()(capture)
app.command()(delta)
app.command()(snapshot)
app.command()(init)
app.command()(report)


@app.command()
def observe(
    company: Annotated[str, typer.Argument(help="Company name to observe.")],
    website: Annotated[str | None, typer.Option(help="Official company website/domain.")] = None,
    company_type: Annotated[
        str, typer.Option("--type", help="Company type: public, private, or auto.")
    ] = "auto",
    ticker: Annotated[str | None, typer.Option(help="Public-company ticker.")] = None,
    lens: Annotated[Lens, typer.Option()] = Lens.GENERAL,
    depth: Annotated[Depth, typer.Option()] = Depth.DEEP,
    as_of: Annotated[str | None, typer.Option(help="Observation date (YYYY-MM-DD).")] = None,
    output: Annotated[Path | None, typer.Option(help="Observation output root.")] = None,
    model: Annotated[str | None, typer.Option("--model", help="Future model alias.")] = None,
    research_budget: Annotated[int, typer.Option(min=0)] = 100,
    no_pdf: Annotated[bool, typer.Option()] = False,
    no_one_pager: Annotated[bool, typer.Option()] = False,
    debug: Annotated[bool, typer.Option()] = False,
    dogfood: Annotated[
        bool, typer.Option(help="Compile the reviewed ElevenLabs E2E dogfood package.")
    ] = False,
    dry_run: Annotated[
        bool, typer.Option(help="Plan and persist locally without external calls.")
    ] = False,
) -> None:
    del debug  # accepted now; diagnostic output will be added with research execution
    settings = Settings.from_environment()
    if dogfood:
        if slugify(company) != "elevenlabs":
            typer.echo(
                "The reviewed V1 dogfood package is available only for ElevenLabs.", err=True
            )
            raise typer.Exit(code=2)
        if no_pdf or no_one_pager:
            typer.echo("The E2E dogfood gate requires both PDF artifacts.", err=True)
            raise typer.Exit(code=2)
        try:
            directory, warnings = run_elevenlabs_dogfood(output or settings.output_dir)
        except (OSError, ValidationError, ValueError) as exc:
            typer.echo(f"Dogfood run failed: {exc}", err=True)
            raise typer.Exit(code=1) from exc
        typer.echo(f"ElevenLabs E2E dogfood package: {directory.resolve()}")
        typer.echo("Citation and artifact validation: passed")
        if warnings:
            typer.echo("Warnings: " + "; ".join(warnings))
        return
    if not dry_run:
        typer.echo(
            "Research execution is not implemented in Phase 1. Re-run with --dry-run.",
            err=True,
        )
        raise typer.Exit(code=2)

    try:
        observation_date = (
            datetime.strptime(as_of, "%Y-%m-%d").date() if as_of is not None else date.today()
        )
        resolved_type = None if company_type == "auto" else CompanyType(company_type)
        observation, directory = create_dry_run(
            company_name=company,
            website=website,
            company_type=resolved_type,
            ticker=ticker,
            lens=lens,
            depth=depth,
            as_of=observation_date,
            output_root=output or settings.output_dir,
            model_alias=model or settings.default_model,
            research_budget=research_budget,
            include_pdf=not no_pdf,
            include_one_pager=not no_one_pager,
        )
    except (ValidationError, ValueError) as exc:
        typer.echo(f"Invalid observation input: {exc}", err=True)
        raise typer.Exit(code=2) from exc

    typer.echo(f"Dry run created: {observation.run_metadata.run_id}")
    typer.echo(f"Observation directory: {directory.resolve()}")
    typer.echo("Planned pipeline:")
    for index, stage in enumerate(observation.run_metadata.pipeline_stages, start=1):
        typer.echo(f"  {index:02d}. {stage}")
    typer.echo("External research calls: 0")


@app.command()
def inspect(path: Annotated[Path, typer.Argument(exists=True, readable=True)]) -> None:
    try:
        observation = load_observation(path)
    except (OSError, ValidationError, ValueError) as exc:
        typer.echo(f"Could not inspect observation: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Company: {observation.company.canonical_name}")
    typer.echo(f"As of: {observation.as_of}")
    typer.echo(f"Sources: {len(observation.sources)}")
    typer.echo(f"Evidence: {len(observation.evidence)}")
    typer.echo(f"Unknowns: {len(observation.unknowns)}")
    typer.echo(f"Artifacts: {len(observation.artifacts)}")


@app.command()
def validate(path: Annotated[Path, typer.Argument(exists=True, readable=True)]) -> None:
    try:
        observation = load_observation(path)
    except (OSError, ValidationError, ValueError) as exc:
        typer.echo(f"Invalid observation: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(
        f"Valid observation {observation.observation_id} (schema {observation.schema_version})."
    )


if __name__ == "__main__":
    app()
