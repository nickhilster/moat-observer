from __future__ import annotations

import html
import textwrap
from pathlib import Path

from moat_observer.models import Observation

COLORS = {
    "ink": "#17202a",
    "muted": "#64748b",
    "line": "#cbd5e1",
    "paper": "#ffffff",
    "panel": "#f8fafc",
    "focus": "#155eef",
    "positive": "#087f5b",
    "warning": "#b45309",
    "risk": "#b42318",
    "unknown": "#667085",
}


def _text(value: str) -> str:
    return html.escape(value, quote=True)


def _lines(value: str, width: int) -> list[str]:
    return textwrap.wrap(value, width=width, break_long_words=False) or [""]


def _label(x: int, y: int, value: str, *, size: int = 15, weight: int = 500) -> str:
    return (
        f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" '
        f'font-weight="{weight}" fill="{COLORS["ink"]}">{_text(value)}</text>'
    )


def moat_map(observation: Observation) -> tuple[str, str]:
    width, height = 1120, 150 + len(observation.moats) * 92
    trajectory = {
        "strengthening": (COLORS["positive"], "UP"),
        "stable": (COLORS["focus"], "FLAT"),
        "weakening": (COLORS["risk"], "DOWN"),
        "unclear": (COLORS["unknown"], "?"),
    }
    rows = []
    for index, moat in enumerate(observation.moats):
        y = 116 + index * 92
        color, marker = trajectory[str(moat.trajectory)]
        evidence_count = len(moat.supporting_evidence_ids)
        counter_count = len(moat.counter_evidence_ids)
        rows.extend(
            [
                f'<rect x="30" y="{y - 34}" width="1060" height="72" rx="12" '
                f'fill="{COLORS["panel"]}" stroke="{COLORS["line"]}"/>',
                f'<rect x="30" y="{y - 34}" width="8" height="72" rx="4" fill="{color}"/>',
                _label(58, y - 6, moat.name, size=17, weight=700),
                _label(58, y + 19, moat.mechanism.replace("_", " ").title(), size=13),
                _label(
                    460, y + 6, f"{marker}  {str(moat.trajectory).upper()}", size=14, weight=700
                ),
                _label(700, y + 6, f"Confidence: {str(moat.confidence).title()}", size=14),
                _label(
                    900,
                    y + 6,
                    f"Evidence {evidence_count} / counter {counter_count}",
                    size=13,
                ),
            ]
        )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="moat-title moat-desc">
<title id="moat-title">Moat movement is mixed: workflow and distribution strengthen while model advantage weakens</title>
<desc id="moat-desc">Five candidate moat mechanisms with qualitative trajectory, confidence, and evidence counts.</desc>
<rect width="{width}" height="{height}" fill="white"/>
{_label(30, 42, "Moat movement is mixed", size=25, weight=700)}
{_label(30, 70, "Workflow and distribution strengthen; standalone model advantage faces compression.", size=15)}
{"".join(rows)}
</svg>'''
    alt = (
        "Moat map. Enterprise agent operations, licensed voice supply, and brand/distribution are "
        "marked strengthening; speech research is marked weakening; enterprise trust is unclear. "
        "All assessments are qualitative and display confidence plus support/counterevidence counts."
    )
    return svg, alt


def value_chain(observation: Observation) -> tuple[str, str]:
    width, height = 1180, 390
    control_color = {
        "high": COLORS["focus"],
        "medium": COLORS["warning"],
        "low": COLORS["unknown"],
        "unknown": COLORS["unknown"],
    }
    parts = []
    box_width, gap = 190, 42
    for index, layer in enumerate(observation.value_chain.layers):
        x = 28 + index * (box_width + gap)
        color = control_color[layer.company_control]
        if index:
            parts.append(
                f'<path d="M {x - gap + 8} 190 L {x - 9} 190" stroke="{COLORS["line"]}" '
                'stroke-width="4" marker-end="url(#arrow)"/>'
            )
        parts.append(
            f'<rect x="{x}" y="112" width="{box_width}" height="156" rx="14" '
            f'fill="{COLORS["panel"]}" stroke="{color}" stroke-width="3"/>'
        )
        parts.append(_label(x + 14, 145, layer.name, size=16, weight=700))
        parts.append(_label(x + 14, 169, f"Control: {layer.company_control}", size=13, weight=700))
        for line_index, line in enumerate(_lines(layer.description, 24)[:4]):
            parts.append(_label(x + 14, 200 + line_index * 18, line, size=12))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="chain-title chain-desc">
<title id="chain-title">Value capture is migrating from speech models toward agent operations</title>
<desc id="chain-desc">Five-layer value chain from rights and data through customer outcomes, with company control labels.</desc>
<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="{COLORS["line"]}"/></marker></defs>
<rect width="{width}" height="{height}" fill="white"/>
{_label(28, 42, "Value capture is migrating upward", size=25, weight=700)}
{_label(28, 70, "Model control is high; deployment and workflow embedding are the strategic contest.", size=15)}
{"".join(parts)}
{_label(28, 318, "Color key: blue = high control; amber = medium; gray = low or unknown. Labels duplicate color meaning.", size=13)}
{_label(28, 348, "Caveat: control does not equal durable value capture.", size=13, weight=700)}
</svg>'''
    alt = (
        "Value chain from rights and data to speech models, agent orchestration, deployment and "
        "operations, and customer outcome. ElevenLabs has high control over speech models, medium "
        "control over rights, orchestration, and deployment, and low control over customer outcomes."
    )
    return svg, alt


def capability_matrix(observation: Observation) -> tuple[str, str]:
    matrix = observation.market["capability_matrix"]
    columns: list[str] = matrix["columns"]
    rows: list[dict[str, object]] = matrix["rows"]
    width, height = 1120, 175 + len(rows) * 62
    left, col_width = 280, 195
    value_color = {
        "high": COLORS["positive"],
        "medium": COLORS["warning"],
        "low": COLORS["unknown"],
        "unknown": COLORS["unknown"],
    }
    parts = []
    for index, column in enumerate(columns):
        parts.append(_label(left + index * col_width + 12, 112, column, size=13, weight=700))
    for row_index, row in enumerate(rows):
        y = 136 + row_index * 62
        parts.append(f'<rect x="24" y="{y}" width="1068" height="54" fill="{COLORS["panel"]}"/>')
        parts.append(_label(38, y + 33, str(row["capability"]), size=14, weight=700))
        for col_index, value in enumerate(row["values"]):
            x = left + col_index * col_width + 12
            color = value_color[str(value)]
            parts.append(f'<circle cx="{x + 15}" cy="{y + 27}" r="11" fill="{color}"/>')
            parts.append(_label(x + 36, y + 33, str(value).title(), size=13, weight=700))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="matrix-title matrix-desc">
<title id="matrix-title">ElevenLabs is broad, but hyperscalers own the bundle and open stacks own self-hosting</title>
<desc id="matrix-desc">Qualitative capability matrix across ElevenLabs, hyperscalers, voice specialists, and open or self-hosted stacks.</desc>
<rect width="{width}" height="{height}" fill="white"/>
{_label(24, 42, "Breadth is the advantage; bundling is the exposure", size=25, weight=700)}
{_label(24, 70, matrix["caveat"], size=14)}
{"".join(parts)}
</svg>'''
    alt_rows = "; ".join(
        f"{row['capability']}: "
        + ", ".join(f"{c} {v}" for c, v in zip(columns, row["values"], strict=True))
        for row in rows
    )
    return svg, f"Qualitative capability matrix. {alt_rows}. {matrix['caveat']}"


def dependency_map(observation: Observation) -> tuple[str, str]:
    width, height = 1120, 620
    center_x, center_y = 560, 315
    positions = [(170, 155), (560, 120), (930, 175), (250, 485), (850, 480)]
    risk_color = {"high": COLORS["risk"], "medium": COLORS["warning"], "low": COLORS["positive"]}
    parts = [
        f'<circle cx="{center_x}" cy="{center_y}" r="92" fill="{COLORS["focus"]}"/>',
        f'<text x="{center_x}" y="{center_y - 3}" text-anchor="middle" font-family="Arial" '
        'font-size="23" font-weight="700" fill="white">ElevenLabs</text>',
        f'<text x="{center_x}" y="{center_y + 26}" text-anchor="middle" font-family="Arial" '
        'font-size="14" fill="white">value-capture system</text>',
    ]
    for dependency, (x, y) in zip(observation.dependencies, positions, strict=True):
        color = risk_color[dependency.criticality]
        parts.append(
            f'<path d="M {center_x} {center_y} L {x} {y}" stroke="{COLORS["line"]}" '
            'stroke-width="4"/>'
        )
        parts.append(
            f'<rect x="{x - 135}" y="{y - 55}" width="270" height="110" rx="14" fill="white" stroke="{color}" stroke-width="3"/>'
        )
        parts.append(_label(x - 118, y - 18, dependency.name, size=15, weight=700))
        parts.append(
            _label(x - 118, y + 7, f"Criticality: {dependency.criticality}", size=13, weight=700)
        )
        parts.append(
            _label(x - 118, y + 31, f"Substitutability: {dependency.substitutability}", size=13)
        )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="dependency-title dependency-desc">
<title id="dependency-title">The operating moat depends on actors ElevenLabs does not control</title>
<desc id="dependency-desc">Dependency graph connecting ElevenLabs to compute, language models, telephony, voice rights, and regulation.</desc>
<rect width="{width}" height="{height}" fill="white"/>
{_label(24, 42, "The operating moat depends on external actors", size=25, weight=700)}
{_label(24, 70, "Criticality is labeled and redundantly encoded by border color.", size=14)}
{"".join(parts)}
</svg>'''
    alt = "Dependency map. High-criticality dependencies are compute, language models, and regulation; medium-criticality dependencies are telephony and voice rights. Language models are highly substitutable, regulation is not, and compute substitutability is unknown."
    return svg, alt


def render_visuals(observation: Observation, directory: Path) -> dict[str, str]:
    visual_specs = {
        "charts/moat-map.svg": moat_map(observation),
        "diagrams/value-chain.svg": value_chain(observation),
        "charts/competitive-capability-matrix.svg": capability_matrix(observation),
        "diagrams/dependency-map.svg": dependency_map(observation),
    }
    rendered: dict[str, str] = {}
    for relative_path, (svg, alt) in visual_specs.items():
        path = directory / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(svg, encoding="utf-8")
        path.with_suffix(".txt").write_text(alt + "\n", encoding="utf-8")
        rendered[relative_path] = svg
    return rendered
