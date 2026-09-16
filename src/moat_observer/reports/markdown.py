from __future__ import annotations

from pathlib import Path

from moat_observer.models import Observation


def render_markdown(observation: Observation, output_path: Path) -> None:
    source_numbers = {
        source.source_id: index for index, source in enumerate(observation.sources, 1)
    }
    sources = {source.source_id: source for source in observation.sources}

    def refs(evidence_ids: list[str]) -> str:
        source_ids: list[str] = []
        evidence_by_id = {item.evidence_id: item for item in observation.evidence}
        for evidence_id in evidence_ids:
            for source_id in evidence_by_id[evidence_id].source_ids:
                if source_id not in source_ids:
                    source_ids.append(source_id)
        return " ".join(f"[{source_numbers[source_id]}]" for source_id in source_ids)

    lines = [
        "# ElevenLabs — Moat Observer Executive Summary",
        "",
        f"**As of:** {observation.as_of}  ",
        f"**Observation:** `{observation.observation_id}`  ",
        "**Company type:** Private",
        "",
        f"## {observation.executive_summary['headline']}",
        "",
        observation.executive_summary["summary"],
        "",
        "## Key findings",
        "",
    ]
    lines.extend(f"- {finding}" for finding in observation.executive_summary["key_findings"])
    lines.extend(["", "## Core theses", ""])
    for thesis in observation.theses:
        lines.extend(
            [
                f"### {thesis.statement}",
                "",
                f"**Status:** {thesis.status}; **confidence:** {thesis.confidence}. {refs(thesis.supporting_evidence_ids + thesis.counter_evidence_ids)}",
                "",
                thesis.mechanism,
                "",
            ]
        )
    lines.extend(
        ["## Decision question", "", observation.executive_summary["decision_question"], ""]
    )
    lines.extend(["## Material unknowns", ""])
    lines.extend(f"- {unknown}" for unknown in observation.unknowns)
    lines.extend(
        [
            "",
            "## Artifacts",
            "",
            "- [Full HTML report](report.html)",
            "- [Full PDF report](report.pdf)",
            "- [One-page brief](one-pager.pdf)",
            "- [Canonical observation](observation.json)",
            "",
            "## Sources",
            "",
        ]
    )
    for source_id, number in source_numbers.items():
        source = sources[source_id]
        lines.append(f"{number}. [{source.title}]({source.url}) — {source.publisher}")
    lines.append("")
    output_path.write_text("\n".join(lines), encoding="utf-8")
