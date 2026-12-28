"""Human-readable projection of a reviewed local research bundle."""

from __future__ import annotations

from moat_observer.continuous.report import escape_text


def render(bundle: dict) -> str:
    if bundle.get("schema_version") != "reviewed-research/1":
        raise ValueError("expected a reviewed-research/1 bundle")
    dossier, review = bundle["dossier"], bundle["review"]
    lines = [
        f"# Research review for {escape_text(dossier['plan']['entity_id'])}",
        "",
        f"Prior observation: {escape_text(bundle['prior_observation_id'])}",
        f"New observation: {escape_text(bundle['observation']['observation_id'])}",
        f"Cutoff: {dossier['plan']['cutoff']}",
        f"Reviewer: {escape_text(review['reviewer'])} ({review['reviewed_at']})",
        f"Dossier SHA-256: {dossier['dossier_hash']}",
        "",
        "Local review only. Publication requires separate approval.",
        "",
        "## Search coverage",
    ]
    for query in dossier["executions"]:
        lines.extend(
            [
                f"- {escape_text(query['query_id'])} ({query['purpose']})",
                f"  - Question: {escape_text(query['question'])}",
                f"  - Matches: {len(query['candidate_ids'])}; "
                f"truncated: {query['truncated']}; unavailable captures: {len(query['gaps'])}",
            ]
        )
    decisions = {d["candidate_id"]: d for d in review["decisions"]}
    lines.extend(["", "## Captured evidence"])
    for candidate in dossier["candidates"]:
        decision = decisions.get(candidate["candidate_id"])
        lines.extend(
            [
                "",
                f"- Thesis: {escape_text(candidate['thesis_id'])}",
                f"  - Source: <{candidate['url']}>",
                f"  - Capture: {candidate['capture_id']}, line {candidate['line']}",
                f"  - Text: {escape_text(candidate['text'])}",
                f"  - Review: {decision['relation'] if decision else 'pending'}",
            ]
        )
        if decision:
            lines.append(f"  - Rationale: {escape_text(decision['rationale'])}")
    lines.extend(["", "## Thesis decisions"])
    for decision in review["thesis_decisions"]:
        lines.append(f"- {escape_text(decision['thesis_id'])} · {decision['status']}")
        lines.append(f"  - {escape_text(decision['rationale'])}")
    if not review["thesis_decisions"]:
        lines.append("No thesis status changes were requested.")
    lines.extend(["", "## Limitations"])
    lines.extend(f"- {escape_text(item)}" for item in bundle["limitations"])
    lines.append("- Search covers only the selected retained snapshots.")
    return "\n".join(lines) + "\n"
