from __future__ import annotations

import html
from pathlib import Path

from moat_observer.models import Observation


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def _citations(source_ids: list[str], source_numbers: dict[str, int]) -> str:
    links = [
        f'<a class="citation" href="#source-{_esc(source_id)}">[{source_numbers[source_id]}]</a>'
        for source_id in source_ids
    ]
    return " ".join(links)


def _list(items: list[str]) -> str:
    return "<ul>" + "".join(f"<li>{_esc(item)}</li>" for item in items) + "</ul>"


def render_html(observation: Observation, visuals: dict[str, str], output_path: Path) -> None:
    source_numbers = {
        source.source_id: index for index, source in enumerate(observation.sources, 1)
    }
    evidence_by_id = {item.evidence_id: item for item in observation.evidence}

    def evidence_cites(evidence_ids: list[str]) -> str:
        source_ids: list[str] = []
        for evidence_id in evidence_ids:
            for source_id in evidence_by_id[evidence_id].source_ids:
                if source_id not in source_ids:
                    source_ids.append(source_id)
        return _citations(source_ids, source_numbers)

    key_findings = "".join(
        f'<li><span class="finding-number">{index:02d}</span><span>{_esc(finding)}</span></li>'
        for index, finding in enumerate(observation.executive_summary["key_findings"], 1)
    )
    moat_cards = "".join(
        f"""<article class="card moat-card">
<div class="card-head"><h3>{_esc(moat.name)}</h3><span class="trajectory {moat.trajectory}">{_esc(moat.trajectory)}</span></div>
<p>{_esc(moat.description)}</p>
<dl><div><dt>Mechanism</dt><dd>{_esc(moat.mechanism)}</dd></div><div><dt>Confidence</dt><dd>{_esc(moat.confidence)}</dd></div></dl>
<p class="reason"><strong>Trajectory basis:</strong> {_esc(moat.trajectory_reason)} {evidence_cites(moat.supporting_evidence_ids + moat.counter_evidence_ids)}</p>
{_list(moat.unknowns) if moat.unknowns else ""}
</article>"""
        for moat in observation.moats
    )
    pressure_rows = "".join(
        f"""<tr><th scope="row">{_esc(pressure.name)}</th><td>{_esc(pressure.type)}</td>
<td>{_esc(pressure.mechanism)} {evidence_cites(pressure.evidence_ids)}</td>
<td><span class="trajectory {pressure.trajectory}">{_esc(pressure.trajectory)}</span></td></tr>"""
        for pressure in observation.pressures
    )
    thesis_cards = "".join(
        f"""<article class="thesis">
<div class="card-head"><h3>{_esc(thesis.statement)}</h3><span class="status">{_esc(thesis.status)}</span></div>
<p><strong>Mechanism:</strong> {_esc(thesis.mechanism)}</p>
<p><strong>Assessment:</strong> {_esc(thesis.confidence)} confidence. {evidence_cites(thesis.supporting_evidence_ids + thesis.counter_evidence_ids)}</p>
<details><summary>Falsification questions</summary>{_list(thesis.contradiction_queries)}</details>
</article>"""
        for thesis in observation.theses
    )
    contradiction_rows = "".join(
        f"""<tr><th scope="row">{_esc(result["thesis_id"])}</th><td>{_esc(result["result"])}</td>
<td>{_esc(result["revision"])}</td></tr>"""
        for result in observation.contradiction_results
    )
    scenario_cards = "".join(
        f"""<article class="scenario"><p class="eyebrow">SCENARIO · {_esc(scenario.horizon)}</p>
<h3>{_esc(scenario.title)}</h3><p>{_esc(scenario.description)}</p>
<p><strong>Mechanism:</strong> {_esc(scenario.mechanism)}</p>
<div class="two-col"><div><h4>Assumptions</h4>{_list(scenario.assumptions)}</div>
<div><h4>Disconfirming evidence</h4>{_list(scenario.disconfirming_evidence)}</div></div>
<p class="confidence">Confidence in mechanism: {_esc(scenario.confidence_in_mechanism)} {evidence_cites(scenario.starting_evidence_ids)}</p>
</article>"""
        for scenario in observation.scenarios
    )
    signal_rows = "".join(
        f"""<tr><th scope="row">{_esc(signal.name)}</th><td>{_esc(signal.what_to_watch)}</td>
<td>{_esc(signal.why_it_matters)}</td><td>{_esc(signal.cadence_hint)}</td></tr>"""
        for signal in observation.signals
    )
    evidence_rows = "".join(
        f'''<article class="evidence-item" id="{_esc(item.evidence_id)}">
<div><span class="epistemic {item.epistemic_type}">{_esc(item.epistemic_type)}</span>
<span class="confidence">{_esc(item.confidence)} confidence · {_esc(item.freshness_class)} freshness</span></div>
<p>{_esc(item.statement)} {_citations(item.source_ids, source_numbers)}</p>
</article>'''
        for item in observation.evidence
    )
    source_rows = "".join(
        f'''<li id="source-{_esc(source.source_id)}"><span class="source-number">{source_numbers[source.source_id]}</span>
<div><a href="{_esc(source.url)}">{_esc(source.title)}</a><br>
<span>{_esc(source.publisher)} · {"Primary" if source.primary else "Independent/secondary"} · accessed {_esc(source.accessed_at.date())}</span></div></li>'''
        for source in observation.sources
    )
    visual_blocks = {
        path: f"<figure>{svg}<figcaption>{_esc((output_path.parent / path).with_suffix('.txt').read_text(encoding='utf-8'))}</figcaption></figure>"
        for path, svg in visuals.items()
    }

    document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<title>ElevenLabs Moat Observation — {_esc(observation.as_of)}</title>
<style>
:root {{ --ink:#17202a; --muted:#64748b; --line:#d7dee8; --paper:#fff; --panel:#f7f9fc; --blue:#155eef; --teal:#087f5b; --amber:#b45309; --red:#b42318; }}
* {{ box-sizing:border-box; }} html {{ scroll-behavior:smooth; }} body {{ margin:0; background:#edf1f7; color:var(--ink); font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif; line-height:1.58; }}
a {{ color:#0b57d0; }} .page {{ width:min(1180px,100%); margin:0 auto; background:var(--paper); min-height:100vh; box-shadow:0 0 40px rgba(31,41,55,.08); }}
header {{ padding:72px clamp(24px,6vw,84px) 60px; background:#0d1b2a; color:white; }}
.brand {{ letter-spacing:.16em; font-size:.76rem; font-weight:800; color:#93c5fd; }} h1 {{ max-width:900px; margin:.5rem 0 1rem; font-size:clamp(2.5rem,7vw,5.7rem); line-height:.94; letter-spacing:-.055em; }}
.dek {{ max-width:780px; font-size:clamp(1.08rem,2.3vw,1.45rem); color:#d7e3f2; }} .meta {{ display:flex; gap:22px; flex-wrap:wrap; margin-top:34px; color:#b7c6d9; font-size:.9rem; }}
nav {{ position:sticky; top:0; z-index:5; display:flex; gap:7px; overflow:auto; padding:10px 18px; background:rgba(255,255,255,.96); border-bottom:1px solid var(--line); }} nav a {{ white-space:nowrap; padding:7px 10px; color:var(--ink); text-decoration:none; font-size:.82rem; font-weight:700; }}
main {{ padding:0 clamp(22px,6vw,84px) 80px; }} section {{ padding:64px 0 20px; scroll-margin-top:55px; }}
.eyebrow {{ margin:0 0 8px; color:var(--blue); font-weight:800; letter-spacing:.1em; font-size:.76rem; }} h2 {{ margin:.1rem 0 1rem; font-size:clamp(2rem,4vw,3.25rem); line-height:1.06; letter-spacing:-.035em; }} h3 {{ line-height:1.25; }}
.lede {{ max-width:850px; font-size:1.22rem; }} .callout {{ border-left:5px solid var(--blue); background:#edf4ff; padding:22px 25px; margin:28px 0; font-size:1.12rem; }}
.findings {{ padding:0; list-style:none; display:grid; gap:10px; }} .findings li {{ display:grid; grid-template-columns:48px 1fr; align-items:start; padding:16px; background:var(--panel); border:1px solid var(--line); border-radius:12px; }} .finding-number {{ font-weight:800; color:var(--blue); }}
.grid {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:18px; }} .card,.thesis,.scenario {{ padding:22px; border:1px solid var(--line); border-radius:15px; background:white; }} .card-head {{ display:flex; gap:14px; justify-content:space-between; align-items:flex-start; }} .card-head h3 {{ margin:0; }}
.trajectory,.status,.epistemic {{ display:inline-block; border-radius:99px; padding:4px 9px; font-size:.72rem; font-weight:800; text-transform:uppercase; letter-spacing:.04em; }} .strengthening {{ color:#066446; background:#d7f6e9; }} .weakening {{ color:#8f1d15; background:#fee4e2; }} .unclear {{ color:#475467; background:#eaecf0; }} .stable,.status {{ color:#174ea6; background:#e7f0ff; }}
dl {{ display:flex; gap:28px; }} dt {{ color:var(--muted); font-size:.72rem; text-transform:uppercase; font-weight:800; }} dd {{ margin:0; font-weight:700; }} .reason {{ color:#344054; }}
figure {{ margin:28px 0; border:1px solid var(--line); border-radius:14px; overflow:hidden; background:white; }} figure svg {{ display:block; width:100%; height:auto; }} figcaption {{ padding:12px 16px; border-top:1px solid var(--line); color:var(--muted); font-size:.84rem; }}
table {{ width:100%; border-collapse:collapse; font-size:.91rem; }} th,td {{ text-align:left; vertical-align:top; padding:13px 10px; border-bottom:1px solid var(--line); }} thead th {{ color:var(--muted); text-transform:uppercase; letter-spacing:.04em; font-size:.72rem; }}
.two-col {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; }} .scenario {{ margin-bottom:16px; }} .evidence-item {{ border-bottom:1px solid var(--line); padding:17px 0; }} .epistemic.fact {{ background:#e7f0ff; color:#174ea6; }} .epistemic.inference {{ background:#fff0d8; color:#8a4b08; }} .confidence {{ color:var(--muted); font-size:.8rem; }} .citation {{ text-decoration:none; font-size:.78em; font-weight:800; }}
.sources {{ list-style:none; padding:0; }} .sources li {{ display:grid; grid-template-columns:36px 1fr; gap:10px; margin:13px 0; }} .source-number {{ color:var(--blue); font-weight:800; }} .sources span {{ color:var(--muted); font-size:.84rem; }}
.limitations {{ background:#fff8eb; border:1px solid #f6d89e; border-radius:14px; padding:22px; }} footer {{ padding:35px clamp(22px,6vw,84px); background:#f4f6f9; color:var(--muted); font-size:.85rem; }}
@media (max-width:720px) {{ header {{ padding-top:46px; }} nav {{ position:static; }} main {{ padding-bottom:48px; }} section {{ padding-top:45px; }} .grid,.two-col {{ grid-template-columns:1fr; }} .card-head {{ display:block; }} .card-head .trajectory,.card-head .status {{ margin-top:9px; }} table {{ display:block; overflow-x:auto; }} figure {{ margin-inline:-10px; }} figure svg {{ min-width:680px; }} figure {{ overflow-x:auto; }} }}
@media print {{ @page {{ size:Letter; margin:15mm; }} body {{ background:white; font-size:9.5pt; }} .page {{ width:auto; box-shadow:none; }} nav {{ display:none; }} header {{ padding:24px; break-after:page; }} h1 {{ font-size:40pt; }} main {{ padding:0; }} section {{ break-before:page; padding-top:0; }} figure,.card,.thesis,.scenario {{ break-inside:avoid; }} a {{ color:inherit; text-decoration:none; }} footer {{ padding:12px 0; }} }}
</style>
</head>
<body><div class="page">
<header><div class="brand">MOAT OBSERVER / BASELINE 001</div><h1>ElevenLabs</h1>
<p class="dek">{_esc(observation.executive_summary["headline"])}</p>
<div class="meta"><span>As of {_esc(observation.as_of)}</span><span>Generated {_esc(observation.generated_at.date())}</span><span>Private company</span><span>{len(observation.sources)} sources / {len(observation.evidence)} evidence records</span></div></header>
<nav aria-label="Report sections"><a href="#summary">Summary</a><a href="#system">System</a><a href="#moats">Moats</a><a href="#pressures">Pressures</a><a href="#theses">Theses</a><a href="#scenarios">Scenarios</a><a href="#signals">Signals</a><a href="#evidence">Evidence</a><a href="#sources">Sources</a></nav>
<main>
<section id="summary"><p class="eyebrow">EXECUTIVE SUMMARY</p><h2>A strong company is not the same thing as an unassailable layer.</h2>
<p class="lede">{_esc(observation.executive_summary["summary"])}</p>
<div class="callout"><strong>Decision question:</strong> {_esc(observation.executive_summary["decision_question"])}</div>
<ol class="findings">{key_findings}</ol>
<p>Funding and reported ARR context: {evidence_cites(["ev_funding", "ev_arr"])}. Product and competitive context: {evidence_cites(["ev_agents_stack", "ev_benchmark", "ev_platform_competition"])}.</p></section>
<section id="system"><p class="eyebrow">VALUE-CAPTURE SYSTEM</p><h2>The model is one layer. The operating system around it is the strategic bet.</h2>
{visual_blocks["diagrams/value-chain.svg"]}
{visual_blocks["diagrams/dependency-map.svg"]}
<div class="limitations"><strong>Internal-build finding:</strong> a commercially adequate TTS endpoint is increasingly reproducible, but a governed full-duplex enterprise agent remains operationally difficult. Numeric team/time estimates are withheld because this research did not find defensible inputs.</div></section>
<section id="moats"><p class="eyebrow">MOAT INVENTORY</p><h2>Durability differs sharply by mechanism.</h2>{visual_blocks["charts/moat-map.svg"]}<div class="grid">{moat_cards}</div></section>
<section id="pressures"><p class="eyebrow">COMPETITIVE PRESSURE</p><h2>Bundling and open capability attack the lowest layer first.</h2>
{visual_blocks["charts/competitive-capability-matrix.svg"]}
<table><thead><tr><th>Pressure</th><th>Class</th><th>Mechanism</th><th>Trajectory</th></tr></thead><tbody>{pressure_rows}</tbody></table></section>
<section id="theses"><p class="eyebrow">THESES & CONTRADICTION</p><h2>Every core thesis was revised after targeted counter-research.</h2><div class="grid">{thesis_cards}</div>
<h3>Contradiction results</h3><table><thead><tr><th>Thesis</th><th>Result</th><th>Revision after new research</th></tr></thead><tbody>{contradiction_rows}</tbody></table></section>
<section id="scenarios"><p class="eyebrow">CONDITIONAL FUTURES</p><h2>Watch mechanisms, not predictions.</h2>{scenario_cards}</section>
<section id="signals"><p class="eyebrow">SIGNALS TO WATCH</p><h2>The next observation should test retention, operations, and marketplace liquidity.</h2>
<table><thead><tr><th>Signal</th><th>What to watch</th><th>Why</th><th>Cadence</th></tr></thead><tbody>{signal_rows}</tbody></table></section>
<section id="evidence"><p class="eyebrow">EVIDENCE LEDGER</p><h2>Facts, inferences, confidence, and freshness remain visible.</h2>{evidence_rows}
<div class="limitations"><h3>Material unknowns</h3>{_list(observation.unknowns)}</div></section>
<section id="sources"><p class="eyebrow">SOURCES & METHOD</p><h2>Primary sources establish product facts; independent sources test the narrative.</h2>
<p>Source IDs originate in the acquisition ledger. Company-provided ARR, customer, benchmark, and marketplace metrics remain attributed company claims unless independently verified. Different URLs repeating the same announcement share an independence group and are not counted as separate corroboration.</p>
<ol class="sources">{source_rows}</ol></section>
</main><footer>Moat Observer · observation {_esc(observation.observation_id)} · schema {_esc(observation.schema_version)} · This is research, not investment advice.</footer>
</div></body></html>"""
    output_path.write_text(document, encoding="utf-8")
