"""Company-neutral projections of a supplied, citation-checked observation."""

from __future__ import annotations

import html
import json
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

from moat_observer.continuous.report import escape_text
from moat_observer.models import Observation
from moat_observer.validation import validate_citation_integrity


@dataclass
class Block:
    text: str
    evidence_ids: list[str] = field(default_factory=list)


@dataclass
class Section:
    title: str
    blocks: list[Block] = field(default_factory=list)


def sections_for(obs: Observation) -> list[Section]:
    sections = []
    for title, context in (
        ("Executive summary (working synthesis)", obs.executive_summary),
        ("Business model (working synthesis)", obs.business_model),
        ("Market context (working synthesis)", obs.market),
    ):
        blocks = []
        for key, value in context.items():
            if isinstance(value, str):
                blocks.append(Block(f"{key.replace('_', ' ').capitalize()} · {value}"))
            elif isinstance(value, list) and all(isinstance(item, str) for item in value):
                blocks.extend(
                    Block(f"{key.replace('_', ' ').capitalize()} · {item}") for item in value
                )
        if blocks:
            sections.append(Section(title, blocks))
    if obs.theses:
        blocks = []
        for thesis in obs.theses:
            blocks.append(
                Block(
                    f"{thesis.statement} — {thesis.status}. Mechanism: {thesis.mechanism}",
                    thesis.supporting_evidence_ids,
                )
            )
            if thesis.counter_evidence_ids:
                blocks.append(Block("Counterevidence", thesis.counter_evidence_ids))
            if thesis.assumptions:
                blocks.append(Block("Assumptions · " + ", ".join(thesis.assumptions)))
            if thesis.contradiction_queries:
                blocks.append(
                    Block("Falsification questions · " + " / ".join(thesis.contradiction_queries))
                )
        sections.append(Section("Working theses", blocks))
    if obs.value_chain.layers:
        sections.append(
            Section(
                "Value chain",
                [
                    Block(
                        f"{layer.name} · control {layer.company_control}. "
                        f"{layer.description} Value-capture role: {layer.value_capture_role}"
                    )
                    for layer in obs.value_chain.layers
                ],
            )
        )
    if obs.moats:
        sections.append(
            Section(
                "Moat mechanisms",
                [
                    Block(
                        f"{m.name} · {m.trajectory}. {m.mechanism}. {m.description}",
                        m.supporting_evidence_ids + m.counter_evidence_ids,
                    )
                    for m in obs.moats
                ],
            )
        )
    if obs.pressures:
        sections.append(
            Section(
                "Competitive pressures",
                [
                    Block(f"{p.name} · {p.trajectory}. {p.mechanism}", p.evidence_ids)
                    for p in obs.pressures
                ],
            )
        )
    if obs.dependencies:
        sections.append(
            Section(
                "Dependencies",
                [
                    Block(
                        f"{d.name} · {d.criticality} criticality. {d.strategic_risk}",
                        d.evidence_ids,
                    )
                    for d in obs.dependencies
                ],
            )
        )
    if obs.internal_build:
        sections.append(
            Section(
                "Build versus buy",
                [
                    Block(
                        f"{b.capability} · {b.target_level}. {b.maintenance_burden} "
                        f"Remaining gap: {b.remaining_gap}",
                        b.evidence_ids,
                    )
                    for b in obs.internal_build
                ],
            )
        )
    if obs.scenarios:
        sections.append(
            Section(
                "Conditional scenarios",
                [
                    Block(
                        f"{s.title} · {s.horizon}. {s.description} Mechanism: {s.mechanism}. "
                        f"Assumptions: {'; '.join(s.assumptions) or 'not specified'}. "
                        f"Disconfirmers: {'; '.join(s.disconfirming_evidence) or 'not specified'}",
                        s.starting_evidence_ids,
                    )
                    for s in obs.scenarios
                ],
            )
        )
    if obs.signals:
        sections.append(
            Section(
                "Signals to watch",
                [
                    Block(f"{s.name} · {s.cadence_hint}. {s.what_to_watch} Why: {s.why_it_matters}")
                    for s in obs.signals
                ],
            )
        )
    if obs.contradiction_results:
        sections.append(
            Section(
                "Contradiction work",
                [
                    Block(
                        " · ".join(
                            str(r[k])
                            for k in (
                                "thesis_id",
                                "result",
                                "outcome",
                                "revision",
                                "notes",
                                "limitations",
                            )
                            if k in r
                        )
                    )
                    for r in obs.contradiction_results
                ],
            )
        )
    if obs.unknowns or obs.research_coverage.gaps:
        sections.append(
            Section(
                "Unknowns and coverage gaps",
                [Block(x) for x in dict.fromkeys(obs.unknowns + obs.research_coverage.gaps)],
            )
        )
    sections.append(
        Section(
            "Evidence ledger",
            [
                Block(
                    f"{e.evidence_id} · {e.epistemic_type} · {e.statement} "
                    f"({e.locator or 'locator unspecified'}, {e.observed_at.date()})",
                    [e.evidence_id],
                )
                for e in obs.evidence
            ],
        )
    )
    return sections


def render_report(obs: Observation, output: Path) -> Path:
    errors = validate_citation_integrity(obs)
    if errors:
        raise ValueError("citation integrity failed: " + "; ".join(errors))
    if not obs.sources or not obs.evidence or not obs.theses:
        raise ValueError("report requires sources, evidence and at least one working thesis")
    if not any(t.supporting_evidence_ids or t.counter_evidence_ids for t in obs.theses):
        raise ValueError("report requires evidence linked to at least one working thesis")
    output = output.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=False)
    sections = sections_for(obs)
    evidence = {e.evidence_id: e for e in obs.evidence}
    numbers = {s.source_id: i for i, s in enumerate(obs.sources, 1)}

    def refs(ids: list[str]) -> list[int]:
        return list(dict.fromkeys(numbers[s] for eid in ids for s in evidence[eid].source_ids))

    title = f"{obs.company.canonical_name} — Moat Observer"
    meta = f"As of {obs.as_of} · Observation {obs.observation_id}"
    notice = (
        "Research draft. Source links establish provenance. Strategic judgments and "
        "source independence require review."
    )
    md = [f"# {escape_text(title)}", "", escape_text(meta), "", notice, ""]
    web = [
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width, initial-scale=1'>",
        f"<title>{html.escape(title)}</title>",
        "<style>body{font:16px/1.6 system-ui,sans-serif;color:#17202a;background:#f1f5f9;"
        "margin:0}main{max-width:900px;margin:auto;background:white;"
        "padding:0 clamp(1rem,5vw,4rem) 3rem}"
        "header{background:#102238;color:white;padding:clamp(1.5rem,5vw,4rem)}"
        "h1,h2{line-height:1.2}h1{font-size:clamp(2rem,5vw,3.5rem);margin:.5rem 0}"
        "section{border-top:1px solid #ccd5df;margin-top:2rem;scroll-margin-top:1rem}"
        "li{margin:.65rem 0}a{color:#165ab6}nav{display:flex;flex-wrap:wrap;gap:.8rem;"
        "padding:1rem 0;font-size:.85rem} .brand{letter-spacing:.14em;font-weight:700;"
        "color:#a9caff;font-size:.8rem}.notice{background:#fff4dc;padding:1rem}"
        "@media print{nav{display:none}body,main{background:white}section{break-inside:auto}}"
        "</style></head><body><header><div class='brand'>MOAT OBSERVER</div>",
        f"<h1>{html.escape(title)}</h1><p>{html.escape(meta)}</p></header><main>"
        f"<p class='notice'>{html.escape(notice)}</p>",
    ]
    web.append(
        "<nav aria-label='Report sections'>"
        + "".join(
            f"<a href='#section-{i}'>{html.escape(section.title)}</a>"
            for i, section in enumerate(sections)
        )
        + "<a href='#sources'>Sources</a></nav>"
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph(escape(title), styles["Title"]),
        Paragraph(escape(meta), styles["Normal"]),
        Spacer(1, 12),
        Paragraph(escape(notice), styles["Normal"]),
    ]
    for index, section in enumerate(sections):
        md.extend([f"## {escape_text(section.title)}", ""])
        web.append(f"<section id='section-{index}'><h2>{html.escape(section.title)}</h2><ul>")
        if section.title == "Evidence ledger":
            story.append(PageBreak())
        story.append(Paragraph(escape(section.title), styles["Heading2"]))
        for block in section.blocks:
            citations = refs(block.evidence_ids)
            md_refs = " ".join(f"[{n}](#source-{n})" for n in citations)
            web_refs = " ".join(f"<a href='#source-{n}'>[{n}]</a>" for n in citations)
            md.append(f"- {escape_text(block.text)} {md_refs}".rstrip())
            web.append(f"<li>{html.escape(block.text)} {web_refs}</li>")
            pdf_refs = " ".join(f"[{n}]" for n in citations)
            story.append(Paragraph(escape(block.text) + " " + pdf_refs, styles["BodyText"]))
            story.append(Spacer(1, 6))
        md.append("")
        web.append("</ul></section>")
    md.extend(["## Sources", ""])
    web.append("<section id='sources'><h2>Sources</h2><ol>")
    story.append(Paragraph("Sources", styles["Heading2"]))
    for n, source in enumerate(obs.sources, 1):
        label = (
            f"{source.title} · {source.publisher} · accessed {source.accessed_at.date()} · "
            f"{source.status} · group {source.independence_group}"
        )
        url = str(source.url)
        md.append(f'<a id="source-{n}"></a>\n{n}. {escape_text(label)} — <{url}>')
        web.append(
            f"<li id='source-{n}'><a href='{html.escape(url, quote=True)}'>"
            f"{html.escape(label)}</a></li>"
        )
        story.append(
            Paragraph(
                f"{n}. {escape(label)} <link href={quoteattr(url)}>Open source</link>",
                styles["BodyText"],
            )
        )
        story.append(Spacer(1, 6))
    web.append("</ol></section></main></body></html>")
    (output / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (output / "report.html").write_text("".join(web), encoding="utf-8")
    (output / "observation.json").write_text(obs.model_dump_json(indent=2) + "\n", encoding="utf-8")
    SimpleDocTemplate(
        str(output / "report.pdf"),
        pagesize=letter,
        rightMargin=50,
        leftMargin=50,
        topMargin=45,
        bottomMargin=45,
    ).build(story)
    _one_pager(obs, output / "one-pager.pdf", notice, refs)
    (output / "manifest.json").write_text(
        json.dumps(
            {
                "schema_version": "report-package/1",
                "observation_id": obs.observation_id,
                "review_state": "draft",
                "artifacts": [
                    "report.md",
                    "report.html",
                    "report.pdf",
                    "one-pager.pdf",
                    "observation.json",
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return output


def _one_pager(obs: Observation, path: Path, notice: str, refs) -> None:
    canvas = Canvas(str(path), pagesize=letter)
    width, height = letter
    styles = getSampleStyleSheet()
    y = height - 0.65 * inch

    def place(text: str, style: str, max_height: float) -> None:
        nonlocal y
        paragraph = Paragraph(escape(text), styles[style])
        _, h = paragraph.wrap(width - inch * 1.3, max_height)
        if h > max_height or y - h < 0.65 * inch:
            return
        paragraph.drawOn(canvas, 0.65 * inch, y - h)
        y -= h + 10

    canvas.setFillColor(colors.HexColor("#17202a"))
    place(f"{obs.company.canonical_name} — Research brief", "Title", 65)
    place(f"As of {obs.as_of}. {notice}", "Normal", 65)
    headline = obs.executive_summary.get("headline")
    if isinstance(headline, str) and headline:
        place(headline[:180], "Heading3", 60)
    place("Working theses", "Heading2", 35)
    for thesis in obs.theses[:3]:
        statement = thesis.statement
        if len(statement) > 300:
            statement = statement[:297].rsplit(" ", 1)[0] + "…"
        text = f"{statement} ({thesis.status})"
        citations = refs(thesis.supporting_evidence_ids + thesis.counter_evidence_ids)
        if citations:
            text += " " + " ".join(f"[{n}]" for n in citations)
        place(text, "BodyText", 75)
    cited = set(
        refs(
            [
                eid
                for thesis in obs.theses[:3]
                for eid in thesis.supporting_evidence_ids + thesis.counter_evidence_ids
            ]
        )
    )
    shown = 0
    for number, source in enumerate(obs.sources, 1):
        if number not in cited:
            continue
        if shown == 4:
            break
        label = f"[{number}] {source.publisher} — {source.title}"
        if len(label) > 85:
            label = label[:82] + "…"
        before = y
        place(label, "Italic", 30)
        if y != before:
            canvas.linkURL(str(source.url), (0.65 * inch, y, width - 0.65 * inch, before))
            shown += 1
    place(
        "See report.html or report.pdf for sources, limitations and remaining analysis.",
        "Italic",
        45,
    )
    canvas.showPage()
    canvas.save()
