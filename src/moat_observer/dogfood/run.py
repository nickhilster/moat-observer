from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from moat_observer.dogfood.elevenlabs import build_observation
from moat_observer.persistence.paths import observation_directory
from moat_observer.persistence.repository import ObservationRepository
from moat_observer.reports.html import render_html
from moat_observer.reports.markdown import render_markdown
from moat_observer.reports.pdf import render_full_pdf, render_one_pager
from moat_observer.reports.visuals import render_visuals
from moat_observer.validation import validate_artifacts, validate_citation_integrity


def _visual_briefs() -> str:
    return """# ElevenLabs visual mini-briefs

All figures use a local fresh specialist pass. They are static SVG assets embedded in HTML and PDF,
with adjacent text alternatives. Color is redundant with direct text labels.

| Visual | Story job | Data shape / encoding | Accessibility and fallback | QA |
| --- | --- | --- | --- | --- |
| Moat map | Compare direction and evidence strength across moat mechanisms | One row per moat; labeled trajectory, confidence, and evidence counts | Direct labels, long description, grayscale-safe text | Schema count and rendered SVG inspection |
| Value chain | Show where control and value capture differ | Ordered five-node chain; border color plus control label | Text outline and visible key | Edge/node count and clipping inspection |
| Capability matrix | Show differentiated breadth and exposed flanks | Qualitative matrix with labeled low/medium/high cells | Every color mark has a text value | Matrix dimensions and mobile overflow inspection |
| Dependency map | Show external actors constraining the moat | Hub-and-spoke graph; border color plus criticality label | Long description lists every node and status | Node count, edge count, and PDF export inspection |

Technical design: four simultaneous inline SVG instances; fewer than 50 marks each; no interaction,
animation, remote state, or persistence. SVG is owned by the report renderer and generated solely from
the observation model. Mobile uses horizontal figure scrolling to preserve label size. PDF uses vector
SVG imports. The fallback is the sidecar text description and surrounding analytical prose.
"""


def _evaluation() -> dict[str, Any]:
    scores = {
        "identity_resolution": 4,
        "primary_source_coverage": 3,
        "source_diversity": 3,
        "factual_accuracy": 3,
        "citation_integrity": 4,
        "market_understanding": 3,
        "value_chain_decomposition": 3,
        "moat_mechanism_quality": 3,
        "substitution_analysis": 4,
        "dependency_analysis": 3,
        "internal_build_reasoning": 2,
        "contradiction_quality": 4,
        "scenario_discipline": 3,
        "uncertainty_handling": 4,
        "visual_usefulness": 3,
        "one_pager_usefulness": 3,
        "report_coherence": 3,
        "reproducibility": 3,
    }
    return {
        "rubric_version": "v1-dogfood",
        "scale": "0-4 per dimension; evaluates the agent artifact, not ElevenLabs",
        "scores": scores,
        "mean": round(sum(scores.values()) / len(scores), 2),
        "review_notes": [
            "Strong provenance, contradiction discipline, and uncertainty visibility.",
            "Weakest area is internal-build estimation because numeric inputs were not defensible.",
            "Customer evidence is mostly company-provided; a future run needs interviews or independent architecture reports.",
            "Financial quality cannot be evaluated without audited statements or private data.",
        ],
    }


def run_elevenlabs_dogfood(output_root: Path) -> tuple[Path, list[str]]:
    observation, research_log = build_observation()
    citation_errors = validate_citation_integrity(observation)
    if citation_errors:
        raise ValueError("Citation validation failed: " + "; ".join(citation_errors))
    directory = observation_directory(output_root, observation.company.slug, observation.as_of)
    repository = ObservationRepository(directory)
    repository.initialize()
    visuals = render_visuals(observation, directory)
    render_html(observation, visuals, directory / "report.html")
    render_markdown(observation, directory / "executive-summary.md")
    render_full_pdf(observation, directory, directory / "report.pdf")
    render_one_pager(observation, directory / "one-pager.pdf")
    (directory / "visual-briefs.md").write_text(_visual_briefs(), encoding="utf-8")
    repository.write_json("evaluation.json", _evaluation())
    for artifact in observation.artifacts:
        artifact.status = "complete"
    repository.write_observation(observation)
    repository.write_json(
        "evidence.json", [item.model_dump(mode="json") for item in observation.evidence]
    )
    repository.write_json(
        "sources.json", [source.model_dump(mode="json") for source in observation.sources]
    )
    repository.write_json("run-metadata.json", observation.run_metadata.model_dump(mode="json"))
    with (directory / "research-log.jsonl").open("w", encoding="utf-8") as stream:
        for event in research_log:
            stream.write(json.dumps(event, default=str) + "\n")
    artifact_errors = validate_artifacts(observation, directory)
    validation = {
        "status": "passed" if not artifact_errors else "failed",
        "citation_errors": citation_errors,
        "artifact_errors": artifact_errors,
        "source_count": len(observation.sources),
        "evidence_count": len(observation.evidence),
        "thesis_count": len(observation.theses),
        "contradiction_result_count": len(observation.contradiction_results),
    }
    repository.write_json("validation.json", validation)
    if artifact_errors:
        raise ValueError("Artifact validation failed: " + "; ".join(artifact_errors))
    return directory, []
