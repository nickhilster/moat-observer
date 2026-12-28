"""Render a local projection of recorded comparisons."""

from __future__ import annotations

import html
import re


def escape_text(text: str) -> str:
    text = html.escape(text, quote=False)
    return re.sub(r"([\\`*_{}\[\]()#+.!|>-])", r"\\\1", text)


def markdown(report: dict) -> str:
    lines = [
        f"# Source delta for {report['entity_id']}",
        "",
        f"Run: {escape_text(report['run_id'])}",
        "",
        "Observed text differences only. Strategic significance requires human review.",
        "",
    ]
    for entry in report["sources"]:
        capture, comparison = entry["capture"], entry["comparison"]
        lines.extend(
            [
                f"## {escape_text(capture['source_id'])}",
                "",
                f"Source: <{capture['requested_url']}>",
                f"Observed: {capture['fetched_at']} ({capture['transport']})",
                f"Status: {comparison['status']}",
                f"Capture: {capture['capture_id']}",
            ]
        )
        if comparison["prior_capture_id"]:
            lines.append(f"Prior capture: {comparison['prior_capture_id']}")
        if comparison["normalized_hash"]:
            lines.append(f"Normalized SHA-256: {comparison['normalized_hash']}")
        if capture["reason"]:
            lines.append(f"Retrieval note: {escape_text(capture['reason'])}")
        if comparison["status"] == "filtered":
            lines.append("Text change filtered by watch terms. Inspect JSON for the retained diff.")
            lines.append("")
            continue
        for change in comparison["changes"]:
            lines.append("")
            for side in ("before", "after"):
                part = change[side]
                label = (
                    f"lines {part['start']}–{part['end'] - 1}"
                    if part["lines"]
                    else f"at line {part['start']}"
                )
                lines.append(f"- {side.title()} {label}")
                lines.extend(f"  - {escape_text(value)}" for value in part["lines"])
                if not part["lines"]:
                    lines.append("  - (none)")
        if comparison["changes"]:
            lines.append("\nReview state: pending")
        lines.append("")
    lines.append("Inspect retained text with `moat snapshot CAPTURE_ID` using the same store.")
    return "\n".join(lines) + "\n"
