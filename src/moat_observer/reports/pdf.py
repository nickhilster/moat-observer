from __future__ import annotations

import html
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
)
from svglib.svglib import svg2rlg

from moat_observer.models import Observation

INK = colors.HexColor("#17202a")
MUTED = colors.HexColor("#64748b")
BLUE = colors.HexColor("#155eef")
PANEL = colors.HexColor("#f7f9fc")
LINE = colors.HexColor("#d7dee8")
TEAL = colors.HexColor("#087f5b")
AMBER = colors.HexColor("#b45309")
RED = colors.HexColor("#b42318")


def _safe(value: object) -> str:
    return (
        str(value)
        .replace("—", "-")
        .replace("–", "-")
        .replace("’", "'")
        .replace("“", '"')
        .replace("”", '"')
        .replace("→", "to")
    )


def _markup(value: object) -> str:
    return html.escape(_safe(value), quote=True)


def _page_number(canvas_: canvas.Canvas, document: SimpleDocTemplate) -> None:
    canvas_.saveState()
    canvas_.setFont("Helvetica", 8)
    canvas_.setFillColor(MUTED)
    canvas_.drawString(document.leftMargin, 0.42 * inch, "MOAT OBSERVER / ELEVENLABS")
    canvas_.drawRightString(letter[0] - document.rightMargin, 0.42 * inch, str(document.page))
    canvas_.restoreState()


def _drawing(path: Path, max_width: float, max_height: float):
    drawing = svg2rlg(str(path))
    scale = min(max_width / drawing.width, max_height / drawing.height)
    drawing.width *= scale
    drawing.height *= scale
    drawing.scale(scale, scale)
    return drawing


def render_full_pdf(observation: Observation, directory: Path, output_path: Path) -> None:
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        rightMargin=0.62 * inch,
        leftMargin=0.62 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="ElevenLabs Moat Observation",
        author="Moat Observer",
    )
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="CoverTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=34,
            leading=36,
            textColor=INK,
            alignment=TA_LEFT,
            spaceAfter=18,
        )
    )
    styles.add(
        ParagraphStyle(
            name="H1x",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=25,
            textColor=INK,
            spaceBefore=8,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="H2x",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=16,
            textColor=INK,
            spaceBefore=10,
            spaceAfter=5,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Bodyx",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13.1,
            textColor=INK,
            spaceAfter=7,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Smallx",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=7.8,
            leading=10.5,
            textColor=MUTED,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Eyebrow",
            parent=styles["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=BLUE,
            spaceAfter=5,
        )
    )
    body = styles["Bodyx"]
    small = styles["Smallx"]
    story = [
        Spacer(1, 0.65 * inch),
        Paragraph("MOAT OBSERVER / BASELINE 001", styles["Eyebrow"]),
        Paragraph("ElevenLabs", styles["CoverTitle"]),
        Paragraph(_markup(observation.executive_summary["headline"]), styles["Heading2"]),
        Spacer(1, 0.22 * inch),
        Paragraph(_markup(observation.executive_summary["summary"]), body),
        Spacer(1, 0.25 * inch),
        Table(
            [
                ["As of", _safe(observation.as_of)],
                [
                    "Evidence",
                    f"{len(observation.sources)} sources / {len(observation.evidence)} records",
                ],
                ["Company", "Private / financial disclosure incomplete"],
            ],
            colWidths=[1.15 * inch, 5.15 * inch],
            style=[
                ("BACKGROUND", (0, 0), (-1, -1), PANEL),
                ("TEXTCOLOR", (0, 0), (0, -1), MUTED),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.4, LINE),
                ("PADDING", (0, 0), (-1, -1), 8),
            ],
        ),
        PageBreak(),
        Paragraph("EXECUTIVE SUMMARY", styles["Eyebrow"]),
        Paragraph(
            "A strong company is not the same thing as an unassailable layer.", styles["H1x"]
        ),
        Paragraph(_markup(observation.executive_summary["summary"]), body),
        Paragraph("Decision question", styles["H2x"]),
        Paragraph(_markup(observation.executive_summary["decision_question"]), body),
        Paragraph("Key findings", styles["H2x"]),
    ]
    story.extend(
        Paragraph(f"<b>{index:02d}</b> &nbsp; {_markup(finding)}", body)
        for index, finding in enumerate(observation.executive_summary["key_findings"], 1)
    )
    story.extend(
        [
            PageBreak(),
            Paragraph("VALUE-CAPTURE SYSTEM", styles["Eyebrow"]),
            Paragraph(
                "The model is one layer. Operations are the strategic contest.", styles["H1x"]
            ),
            _drawing(directory / "diagrams/value-chain.svg", 6.9 * inch, 2.45 * inch),
            Spacer(1, 0.12 * inch),
            Paragraph(
                "The value-chain view distinguishes control from durable capture. Speech models are the "
                "most controlled layer; enterprise orchestration and deployment are where customer "
                "embedding may become more defensible.",
                body,
            ),
            _drawing(directory / "diagrams/dependency-map.svg", 6.9 * inch, 3.75 * inch),
            PageBreak(),
            Paragraph("MOAT INVENTORY", styles["Eyebrow"]),
            Paragraph("Durability differs sharply by mechanism.", styles["H1x"]),
            _drawing(directory / "charts/moat-map.svg", 6.9 * inch, 4.4 * inch),
        ]
    )
    for moat in observation.moats:
        story.append(
            KeepTogether(
                [
                    Paragraph(_markup(moat.name), styles["H2x"]),
                    Paragraph(
                        f"<b>{_markup(moat.trajectory).upper()} / {_markup(moat.confidence)} confidence.</b> "
                        f"{_markup(moat.description)} {_markup(moat.trajectory_reason)}",
                        body,
                    ),
                ]
            )
        )
    story.extend(
        [
            PageBreak(),
            Paragraph("COMPETITIVE PRESSURE", styles["Eyebrow"]),
            Paragraph("Breadth is the advantage; bundling is the exposure.", styles["H1x"]),
            _drawing(
                directory / "charts/competitive-capability-matrix.svg", 6.9 * inch, 3.85 * inch
            ),
            Spacer(1, 0.1 * inch),
        ]
    )
    pressure_data = [["Pressure", "Trajectory", "Mechanism"]]
    for pressure in observation.pressures:
        pressure_data.append(
            [
                Paragraph(_markup(pressure.name), small),
                Paragraph(_markup(pressure.trajectory), small),
                Paragraph(_markup(pressure.mechanism), small),
            ]
        )
    story.append(
        Table(
            pressure_data,
            colWidths=[1.4 * inch, 0.9 * inch, 4.05 * inch],
            repeatRows=1,
            style=[
                ("BACKGROUND", (0, 0), (-1, 0), INK),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ],
        )
    )
    story.extend(
        [
            PageBreak(),
            Paragraph("THESES & CONTRADICTION", styles["Eyebrow"]),
            Paragraph("Each core thesis changed after counter-research.", styles["H1x"]),
        ]
    )
    for thesis in observation.theses:
        result = next(
            item
            for item in observation.contradiction_results
            if item["thesis_id"] == thesis.thesis_id
        )
        story.append(
            KeepTogether(
                [
                    Paragraph(_markup(thesis.statement), styles["H2x"]),
                    Paragraph(
                        f"<b>Status:</b> {_markup(thesis.status)}; <b>confidence:</b> {_markup(thesis.confidence)}. "
                        f"{_markup(thesis.mechanism)}",
                        body,
                    ),
                    Paragraph(f"<b>Revision:</b> {_markup(result['revision'])}", body),
                    HRFlowable(width="100%", color=LINE, thickness=0.5, spaceAfter=6),
                ]
            )
        )
    story.extend(
        [
            PageBreak(),
            Paragraph("CONDITIONAL FUTURES", styles["Eyebrow"]),
            Paragraph("Watch mechanisms, not predictions.", styles["H1x"]),
        ]
    )
    for scenario in observation.scenarios:
        story.append(
            KeepTogether(
                [
                    Paragraph(_markup(scenario.title), styles["H2x"]),
                    Paragraph(
                        f"<b>Horizon:</b> {_markup(scenario.horizon)}; "
                        f"<b>mechanism confidence:</b> {_markup(scenario.confidence_in_mechanism)}.",
                        small,
                    ),
                    Paragraph(_markup(scenario.description), body),
                    Paragraph(f"<b>Mechanism:</b> {_markup(scenario.mechanism)}", body),
                    Paragraph(
                        "<b>Disconfirming evidence:</b> "
                        + _markup("; ".join(scenario.disconfirming_evidence)),
                        body,
                    ),
                ]
            )
        )
    story.extend(
        [
            PageBreak(),
            Paragraph("SIGNALS & UNKNOWNS", styles["Eyebrow"]),
            Paragraph("The next observation should test the missing economics.", styles["H1x"]),
        ]
    )
    signal_data = [["Signal", "What to watch", "Cadence"]]
    for signal in observation.signals:
        signal_data.append(
            [
                Paragraph(_markup(signal.name), small),
                Paragraph(_markup(signal.what_to_watch), small),
                Paragraph(_markup(signal.cadence_hint), small),
            ]
        )
    story.append(
        Table(
            signal_data,
            colWidths=[1.55 * inch, 4.2 * inch, 0.65 * inch],
            repeatRows=1,
            style=[
                ("BACKGROUND", (0, 0), (-1, 0), INK),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ],
        )
    )
    story.append(Paragraph("Material unknowns", styles["H2x"]))
    story.extend(Paragraph(f"- {_markup(unknown)}", body) for unknown in observation.unknowns)
    story.extend(
        [
            PageBreak(),
            Paragraph("EVIDENCE LEDGER", styles["Eyebrow"]),
            Paragraph("Claims retain provenance and epistemic type.", styles["H1x"]),
        ]
    )
    for item in observation.evidence:
        story.append(
            Paragraph(
                f"<b>{_markup(item.evidence_id)} / {_markup(item.epistemic_type)}</b> - "
                f"{_markup(item.statement)} <font color='#64748b'>Sources: "
                f"{_markup(', '.join(item.source_ids))}</font>",
                small,
            )
        )
    story.extend(
        [
            PageBreak(),
            Paragraph("SOURCES", styles["Eyebrow"]),
            Paragraph("Primary evidence first; company claims remain attributed.", styles["H1x"]),
        ]
    )
    for index, source in enumerate(observation.sources, 1):
        story.append(
            Paragraph(
                f"<b>{index}. {_markup(source.title)}</b><br/>"
                f"{_markup(source.publisher)} - {'primary' if source.primary else 'independent/secondary'}<br/>"
                f'<link href="{html.escape(str(source.url), quote=True)}" color="#155eef">{_markup(source.url)}</link>',
                small,
            )
        )
    doc.build(story, onFirstPage=_page_number, onLaterPages=_page_number)


def _wrapped_lines(text: str, font: str, size: float, max_width: float) -> list[str]:
    words = _safe(text).split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and stringWidth(candidate, font, size) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def _draw_wrapped(
    canvas_: canvas.Canvas,
    text: str,
    x: float,
    y: float,
    width: float,
    *,
    font: str = "Helvetica",
    size: float = 8.5,
    leading: float = 11,
    max_lines: int | None = None,
) -> float:
    lines = _wrapped_lines(text, font, size, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    canvas_.setFont(font, size)
    for line in lines:
        canvas_.drawString(x, y, line)
        y -= leading
    return y


def render_one_pager(observation: Observation, output_path: Path) -> None:
    canvas_ = canvas.Canvas(str(output_path), pagesize=letter, pageCompression=1)
    width, height = letter
    margin = 0.48 * inch
    canvas_.setTitle("ElevenLabs Moat Observer One-Page Brief")
    canvas_.setFillColor(INK)
    canvas_.rect(0, height - 1.48 * inch, width, 1.48 * inch, fill=1, stroke=0)
    canvas_.setFillColor(colors.HexColor("#93c5fd"))
    canvas_.setFont("Helvetica-Bold", 8)
    canvas_.drawString(margin, height - 0.42 * inch, "MOAT OBSERVER / ONE-PAGE BRIEF")
    canvas_.setFillColor(colors.white)
    canvas_.setFont("Helvetica-Bold", 28)
    canvas_.drawString(margin, height - 0.83 * inch, "ElevenLabs")
    _draw_wrapped(
        canvas_,
        observation.executive_summary["headline"],
        margin,
        height - 1.1 * inch,
        width - 2 * margin,
        font="Helvetica-Bold",
        size=11,
        leading=13,
        max_lines=2,
    )

    top = height - 1.7 * inch
    left_width = 3.75 * inch
    gap = 0.22 * inch
    right_x = margin + left_width + gap
    right_width = width - margin - right_x
    canvas_.setFillColor(INK)
    canvas_.setFont("Helvetica-Bold", 10)
    canvas_.drawString(margin, top, "CORE FINDINGS")
    y = top - 0.2 * inch
    for index, finding in enumerate(observation.executive_summary["key_findings"][:5], 1):
        canvas_.setFillColor(BLUE)
        canvas_.setFont("Helvetica-Bold", 8)
        canvas_.drawString(margin, y, f"{index:02d}")
        canvas_.setFillColor(INK)
        y = _draw_wrapped(
            canvas_,
            finding,
            margin + 0.32 * inch,
            y,
            left_width - 0.34 * inch,
            size=8.2,
            leading=10.3,
        )
        y -= 0.08 * inch

    canvas_.setFillColor(PANEL)
    canvas_.roundRect(right_x, top - 2.55 * inch, right_width, 2.62 * inch, 8, fill=1, stroke=0)
    canvas_.setFillColor(INK)
    canvas_.setFont("Helvetica-Bold", 10)
    canvas_.drawString(right_x + 0.15 * inch, top - 0.22 * inch, "MOAT MOVEMENT")
    my = top - 0.48 * inch
    color_by_trajectory = {
        "strengthening": TEAL,
        "stable": BLUE,
        "weakening": RED,
        "unclear": MUTED,
    }
    for moat in observation.moats:
        canvas_.setFillColor(color_by_trajectory[str(moat.trajectory)])
        canvas_.circle(right_x + 0.19 * inch, my + 2, 4, fill=1, stroke=0)
        canvas_.setFillColor(INK)
        name_lines = _wrapped_lines(
            moat.name,
            "Helvetica-Bold",
            7.2,
            right_width - 1.12 * inch,
        )[:2]
        canvas_.setFont("Helvetica-Bold", 7.2)
        for line_index, line in enumerate(name_lines):
            canvas_.drawString(right_x + 0.32 * inch, my + 4 - line_index * 8, line)
        canvas_.setFillColor(MUTED)
        canvas_.setFont("Helvetica", 7.2)
        canvas_.drawRightString(
            right_x + right_width - 0.14 * inch, my, str(moat.trajectory).upper()
        )
        my -= 0.42 * inch

    section_y = min(y, top - 2.78 * inch)
    canvas_.setFillColor(INK)
    canvas_.setFont("Helvetica-Bold", 10)
    canvas_.drawString(margin, section_y, "CORE THESIS")
    section_y = _draw_wrapped(
        canvas_,
        observation.theses[0].statement,
        margin,
        section_y - 0.2 * inch,
        width - 2 * margin,
        font="Helvetica-Bold",
        size=9.2,
        leading=11.5,
        max_lines=3,
    )
    section_y -= 0.08 * inch
    section_y = _draw_wrapped(
        canvas_,
        observation.theses[0].mechanism,
        margin,
        section_y,
        width - 2 * margin,
        size=8.1,
        leading=10,
        max_lines=3,
    )

    signals_y = section_y - 0.2 * inch
    canvas_.setFont("Helvetica-Bold", 10)
    canvas_.drawString(margin, signals_y, "SIGNALS THAT MATTER NEXT")
    sy = signals_y - 0.2 * inch
    for signal in observation.signals[:4]:
        canvas_.setFillColor(BLUE)
        canvas_.circle(margin + 3, sy + 2, 2.3, fill=1, stroke=0)
        canvas_.setFillColor(INK)
        canvas_.setFont("Helvetica-Bold", 7.8)
        canvas_.drawString(margin + 0.14 * inch, sy, _safe(signal.name))
        canvas_.setFillColor(MUTED)
        canvas_.setFont("Helvetica", 7.3)
        canvas_.drawRightString(width - margin, sy, str(signal.cadence_hint).upper())
        sy -= 0.23 * inch

    box_y = 0.72 * inch
    canvas_.setFillColor(colors.HexColor("#fff8eb"))
    canvas_.roundRect(margin, box_y, width - 2 * margin, 0.72 * inch, 7, fill=1, stroke=0)
    canvas_.setFillColor(AMBER)
    canvas_.setFont("Helvetica-Bold", 8)
    canvas_.drawString(margin + 0.13 * inch, box_y + 0.48 * inch, "KEY UNKNOWN")
    canvas_.setFillColor(INK)
    _draw_wrapped(
        canvas_,
        observation.unknowns[1],
        margin + 0.13 * inch,
        box_y + 0.29 * inch,
        width - 2 * margin - 0.26 * inch,
        size=7.8,
        leading=9,
        max_lines=2,
    )
    canvas_.setFillColor(MUTED)
    canvas_.setFont("Helvetica", 6.8)
    canvas_.drawString(
        margin,
        0.38 * inch,
        f"As of {observation.as_of} | {len(observation.sources)} sources | Company claims remain attributed",
    )
    canvas_.drawRightString(width - margin, 0.38 * inch, "See report.pdf for citations and method")
    canvas_.showPage()
    canvas_.save()
