import json
from datetime import date

from typer.testing import CliRunner

from moat_observer.cli import app
from moat_observer.models import CompanyType, Depth, Lens, Observation
from moat_observer.pipeline import create_dry_run


def test_dry_run_persists_valid_placeholder_without_external_calls(tmp_path) -> None:
    observation, directory = create_dry_run(
        company_name="ElevenLabs",
        website="elevenlabs.io",
        company_type=CompanyType.PRIVATE,
        ticker=None,
        lens=Lens.GENERAL,
        depth=Depth.DEEP,
        as_of=date(2026, 9, 16),
        output_root=tmp_path,
        model_alias=None,
        research_budget=100,
    )

    persisted = Observation.model_validate_json(
        (directory / "observation.json").read_text(encoding="utf-8")
    )
    metadata = json.loads((directory / "run-metadata.json").read_text(encoding="utf-8"))
    log = (directory / "research-log.jsonl").read_text(encoding="utf-8")

    assert observation.company.slug == "elevenlabs"
    assert persisted.run_metadata.dry_run is True
    assert persisted.run_metadata.external_calls == 0
    assert metadata["external_calls"] == 0
    assert "dry_run_initialized" in log
    assert (directory / "config.json").exists()
    assert (directory / "evidence.json").read_text(encoding="utf-8").strip() == "[]"
    assert (directory / "sources.json").read_text(encoding="utf-8").strip() == "[]"
    assert not (directory / "report.html").exists()


def test_dry_runs_do_not_overwrite_each_other(tmp_path) -> None:
    kwargs = dict(
        company_name="ElevenLabs",
        website=None,
        company_type=None,
        ticker=None,
        lens=Lens.GENERAL,
        depth=Depth.DEEP,
        as_of=date(2026, 9, 16),
        output_root=tmp_path,
        model_alias=None,
        research_budget=0,
    )
    _, first = create_dry_run(**kwargs)
    _, second = create_dry_run(**kwargs)
    assert first != second
    assert first.exists() and second.exists()


def test_cli_accepts_documented_auto_type_and_artifact_flags(tmp_path) -> None:
    result = CliRunner().invoke(
        app,
        [
            "observe",
            "ElevenLabs",
            "--dry-run",
            "--type",
            "auto",
            "--no-pdf",
            "--no-one-pager",
            "--output",
            str(tmp_path),
            "--as-of",
            "2026-09-16",
        ],
    )
    assert result.exit_code == 0, result.output
    observation = Observation.model_validate_json(
        (tmp_path / "elevenlabs" / "2026-09-16" / "observation.json").read_text(encoding="utf-8")
    )
    assert [artifact.type for artifact in observation.artifacts] == ["html", "markdown"]
