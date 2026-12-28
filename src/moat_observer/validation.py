from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader

from .models import EpistemicType, Observation


def validate_citation_integrity(observation: Observation) -> list[str]:
    errors: list[str] = []
    source_ids = {source.source_id for source in observation.sources}
    evidence_ids = {item.evidence_id for item in observation.evidence}
    if len(source_ids) != len(observation.sources):
        errors.append("duplicate source IDs")
    if len(evidence_ids) != len(observation.evidence):
        errors.append("duplicate evidence IDs")
    for item in observation.evidence:
        missing = set(item.source_ids) - source_ids
        if missing:
            errors.append(f"{item.evidence_id} references missing sources: {sorted(missing)}")
        if item.epistemic_type == EpistemicType.FACT and not item.source_ids:
            errors.append(f"{item.evidence_id} is a fact without sources")
    references: list[tuple[str, list[str]]] = []
    for moat in observation.moats:
        references.append((moat.moat_id, moat.supporting_evidence_ids + moat.counter_evidence_ids))
    for pressure in observation.pressures:
        references.append((pressure.pressure_id, pressure.evidence_ids))
    for dependency in observation.dependencies:
        references.append((dependency.dependency_id, dependency.evidence_ids))
    for analysis in observation.internal_build:
        references.append((f"internal-build:{analysis.capability}", analysis.evidence_ids))
    for thesis in observation.theses:
        references.append(
            (thesis.thesis_id, thesis.supporting_evidence_ids + thesis.counter_evidence_ids)
        )
        if not thesis.contradiction_queries:
            errors.append(f"{thesis.thesis_id} has no falsification question")
        if not any(
            result.get("thesis_id") == thesis.thesis_id
            for result in observation.contradiction_results
        ):
            errors.append(f"{thesis.thesis_id} has no contradiction result")
    for scenario in observation.scenarios:
        references.append((scenario.scenario_id, scenario.starting_evidence_ids))
    for owner, ids in references:
        missing = set(ids) - evidence_ids
        if missing:
            errors.append(f"{owner} references missing evidence: {sorted(missing)}")
    return errors


def validate_artifacts(observation: Observation, directory: Path) -> list[str]:
    errors = []
    for artifact in observation.artifacts:
        path = directory / artifact.path
        if artifact.status == "complete" and not path.exists():
            errors.append(f"missing completed artifact: {artifact.path}")
    one_pager = directory / "one-pager.pdf"
    if one_pager.exists() and len(PdfReader(str(one_pager)).pages) != 1:
        errors.append("one-pager.pdf is not exactly one page")
    report = directory / "report.pdf"
    if report.exists() and len(PdfReader(str(report)).pages) < 2:
        errors.append("report.pdf is unexpectedly short")
    return errors
