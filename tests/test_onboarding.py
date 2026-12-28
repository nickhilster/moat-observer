"""Exercise the agent-facing workflow through the installed CLI interface."""

import json
from pathlib import Path

from pypdf import PdfReader
from typer.testing import CliRunner

from moat_observer.cli import app

FIXTURE = Path(__file__).parent / "fixtures/research/baseline.json"
runner = CliRunner()


def test_init_creates_local_agent_brief_without_overwriting(tmp_path):
    workspace = tmp_path / "acme"
    args = [
        "init",
        "Acme",
        "--workspace",
        str(workspace),
        "--focus",
        "Value capture",
        "--lens",
        "strategy",
        "--as-of",
        "2026-01-01",
    ]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    project = json.loads((workspace / "project.json").read_text())
    assert project["company_name"] == "Acme"
    assert project["focus"] == "Value capture"
    assert project["as_of"] == "2026-01-01"
    assert project["lens"] == "strategy"
    assert project["status"] == "awaiting_agent_research"
    assert (
        "sources" in json.loads((workspace / "observation.schema.json").read_text())["properties"]
    )
    assert "observation.json" in (workspace / "AGENT_TASK.md").read_text()
    before = (workspace / "project.json").read_bytes()
    assert runner.invoke(app, args).exit_code == 1
    assert (workspace / "project.json").read_bytes() == before


def test_init_invalid_input_does_not_create_workspace(tmp_path):
    workspace = tmp_path / "invalid"
    result = runner.invoke(app, ["init", "Acme", "--workspace", str(workspace), "--as-of", "bad"])
    assert result.exit_code == 1
    assert not workspace.exists()
    assert runner.invoke(app, ["init"]).exit_code == 2


def supported_fixture(tmp_path):
    data = json.loads(FIXTURE.read_text())
    data["theses"][0]["statement"] = "The Business plan is listed."
    data["theses"][0]["supporting_evidence_ids"] = ["ev_cedar_plan"]
    data["company"]["canonical_name"] = "Cedar <script>alert(1)</script>"
    path = tmp_path / "observation.json"
    path.write_text(json.dumps(data))
    return path, data


def test_report_package_is_source_linked_and_safe(tmp_path):
    path, _ = supported_fixture(tmp_path)
    output = tmp_path / "report"
    assert runner.invoke(app, ["validate", str(path)]).exit_code == 0
    result = runner.invoke(app, ["report", str(path), "--output", str(output)])
    assert result.exit_code == 0, (result.output, result.exception)
    assert {p.name for p in output.iterdir()} == {
        "report.md",
        "report.html",
        "report.pdf",
        "one-pager.pdf",
        "observation.json",
        "manifest.json",
    }
    html = (output / "report.html").read_text()
    assert "&lt;script&gt;" in html and "<script>" not in html
    assert "https://cedar.example/pricing" in html
    assert "href='#source-1'" in html
    assert "Cedar" in (output / "report.md").read_text()
    assert len(PdfReader(output / "report.pdf").pages) >= 1
    assert len(PdfReader(output / "one-pager.pdf").pages) == 1
    assert json.loads((output / "manifest.json").read_text())["review_state"] == "draft"
    assert runner.invoke(app, ["report", str(path), "--output", str(output)]).exit_code == 1


def test_report_rejects_missing_citations_before_creating_output(tmp_path):
    path, data = supported_fixture(tmp_path)
    data["theses"][0]["supporting_evidence_ids"] = ["ev_missing"]
    path.write_text(json.dumps(data))
    output = tmp_path / "report"
    result = runner.invoke(app, ["report", str(path), "--output", str(output)])
    assert result.exit_code == 1
    assert "missing evidence" in result.output
    assert not output.exists()


def test_report_rejects_unlinked_thesis(tmp_path):
    output = tmp_path / "report"
    result = runner.invoke(app, ["report", str(FIXTURE), "--output", str(output)])
    assert result.exit_code == 1
    assert "evidence linked" in result.output
    assert not output.exists()
