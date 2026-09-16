import json
import re

from pypdf import PdfReader

from moat_observer.dogfood.elevenlabs import build_observation
from moat_observer.dogfood.run import run_elevenlabs_dogfood
from moat_observer.validation import validate_citation_integrity


def test_elevenlabs_observation_passes_citation_integrity() -> None:
    observation, research_log = build_observation()
    assert validate_citation_integrity(observation) == []
    assert len(observation.sources) == 19
    assert len(observation.evidence) == 18
    assert len(observation.theses) == len(observation.contradiction_results) == 4
    assert any(event["event"] == "contradiction_query" for event in research_log)


def test_elevenlabs_dogfood_generates_valid_artifacts(tmp_path) -> None:
    directory, warnings = run_elevenlabs_dogfood(tmp_path)
    validation = json.loads((directory / "validation.json").read_text(encoding="utf-8"))
    report_reader = PdfReader(str(directory / "report.pdf"))
    one_pager_reader = PdfReader(str(directory / "one-pager.pdf"))
    html = (directory / "report.html").read_text(encoding="utf-8")
    svg_ids = re.findall(r'<(?:title|desc) id="([^"]+)"', html)

    assert warnings == []
    assert validation["status"] == "passed"
    assert len(report_reader.pages) >= 2
    assert len(one_pager_reader.pages) == 1
    assert "ElevenLabs" in (report_reader.pages[0].extract_text() or "")
    one_pager_text = one_pager_reader.pages[0].extract_text() or ""
    assert "Enterprise trust and deployment controls" in one_pager_text
    assert len(svg_ids) == len(set(svg_ids))
    assert "horizontal overflow" not in html.lower()
