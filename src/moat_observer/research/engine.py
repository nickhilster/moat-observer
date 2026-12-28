"""Bounded local retrieval, followed by explicit review of candidate evidence."""

from __future__ import annotations

from datetime import datetime
from urllib.parse import urlsplit

from moat_observer.continuous.store import CaptureStore, canonical, digest, record_id
from moat_observer.models import (
    Company,
    Confidence,
    Depth,
    EpistemicType,
    Evidence,
    FreshnessClass,
    Lens,
    Observation,
    ResearchCoverage,
    RunMetadata,
    Source,
    SourceType,
    ThesisStatus,
)
from moat_observer.models.strategy import Thesis
from moat_observer.validation import validate_citation_integrity

from .contracts import ResearchPlan, ResearchReview, ResearchSeed


def fingerprint(value: object) -> str:
    return digest(canonical(value))


def run_research(plan: ResearchPlan, baseline: Observation, store: CaptureStore) -> dict:
    if baseline.company.slug != plan.entity_id:
        raise ValueError("baseline and plan refer to different entities")
    if baseline.as_of > plan.cutoff.date():
        raise ValueError("baseline is later than the research cutoff")
    timestamps = [
        baseline.generated_at,
        *(s.accessed_at for s in baseline.sources),
        *(e.observed_at for e in baseline.evidence),
    ]
    if any(t.tzinfo is None or t.utcoffset() is None for t in timestamps):
        raise ValueError("baseline timestamps must include timezones")
    if any(t > plan.cutoff for t in timestamps):
        raise ValueError("baseline contains records after the cutoff")
    errors = validate_citation_integrity(baseline)
    if errors:
        raise ValueError("invalid baseline: " + "; ".join(errors))
    theses = {t.thesis_id: t for t in baseline.theses}
    if len(theses) != len(baseline.theses):
        raise ValueError("duplicate thesis IDs")
    targets = {q.thesis_id for q in plan.queries}
    if targets - theses.keys():
        raise ValueError("query references an unknown thesis")
    for target in targets:
        if not any(q.thesis_id == target and q.purpose == "contradiction" for q in plan.queries):
            raise ValueError("each target thesis needs a contradiction query")

    captures = []
    for capture_id in plan.capture_ids:
        capture = store.snapshot(capture_id)
        if capture["entity_id"] != plan.entity_id:
            raise ValueError("capture belongs to another entity")
        if datetime.fromisoformat(capture["fetched_at"]) > plan.cutoff:
            raise ValueError("capture is later than the research cutoff")
        captures.append(capture)

    candidates: dict[str, dict] = {}
    executions = []
    for query in plan.queries:
        found = []
        gaps = []
        scanned = []
        truncated = False
        for capture in captures:
            if capture["status"] != "ok":
                gaps.append({"capture_id": capture["capture_id"], "reason": capture["status"]})
                continue
            if truncated:
                continue
            scanned.append(capture["capture_id"])
            for line_no, line in enumerate(capture["normalized_text"].splitlines(), 1):
                if not all(term.casefold() in line.casefold() for term in query.terms):
                    continue
                if len(found) >= plan.max_hits_per_query:
                    truncated = True
                    break
                candidate_id = record_id(
                    "cand_", query.thesis_id, capture["capture_id"], str(line_no)
                )
                if candidate_id not in candidates:
                    candidates[candidate_id] = {
                        "candidate_id": candidate_id,
                        "thesis_id": query.thesis_id,
                        "capture_id": capture["capture_id"],
                        "line": line_no,
                        "text": line,
                        "url": capture["requested_url"],
                        "normalized_hash": capture["normalized_hash"],
                        "observed_at": capture["fetched_at"],
                        "query_ids": [],
                    }
                candidates[candidate_id]["query_ids"].append(query.query_id)
                found.append(candidate_id)
        executions.append(
            {
                **query.model_dump(mode="json"),
                "candidate_ids": found,
                "scanned_capture_ids": scanned,
                "gaps": gaps,
                "truncated": truncated,
            }
        )

    dossier = {
        "schema_version": "research-dossier/1",
        "plan": plan.model_dump(mode="json"),
        "baseline_id": baseline.observation_id,
        "baseline_hash": fingerprint(baseline.model_dump(mode="json")),
        "executions": executions,
        "candidates": list(candidates.values()),
        "scope": "Literal search of selected retained captures; no web search or semantic verdict.",
    }
    return {**dossier, "dossier_hash": fingerprint(dossier)}


def apply_review(
    plan: ResearchPlan, baseline: Observation, store: CaptureStore, review: ResearchReview
) -> dict:
    dossier = run_research(plan, baseline, store)
    if review.dossier_hash != dossier["dossier_hash"]:
        raise ValueError("review does not match the reproduced dossier")
    if review.reviewed_at < plan.cutoff:
        raise ValueError("review predates the research cutoff")
    if review.reviewer_kind == "synthetic" and any(
        store.snapshot(capture_id)["transport"] != "fixture" for capture_id in plan.capture_ids
    ):
        raise ValueError("synthetic review requires fixture captures")
    candidates = {c["candidate_id"]: c for c in dossier["candidates"]}
    decisions = {d.candidate_id: d for d in review.decisions}
    if decisions.keys() - candidates.keys():
        raise ValueError("review references an unknown candidate")
    targets = {q.thesis_id for q in plan.queries}
    thesis_decisions = {d.thesis_id: d for d in review.thesis_decisions}
    if thesis_decisions.keys() - targets:
        raise ValueError("review references an untargeted thesis")

    updated = baseline.model_copy(deep=True)
    by_thesis = {t.thesis_id: t for t in updated.theses}
    sources = {s.source_id: s for s in updated.sources}
    evidence = {e.evidence_id: e for e in updated.evidence}
    accepted: dict[str, list[dict]] = {target: [] for target in targets}
    for candidate_id, decision in decisions.items():
        if decision.relation not in {"support", "contrary"}:
            continue
        candidate = candidates[candidate_id]
        source_id = "src_cap_" + candidate["capture_id"].removeprefix("cap_")
        evidence_id = "ev_cap_" + candidate_id.removeprefix("cand_")
        if source_id not in sources:
            host = urlsplit(candidate["url"]).hostname or "unknown"
            updated.sources.append(
                Source(
                    source_id=source_id,
                    url=candidate["url"],
                    title="Retained source snapshot",
                    publisher=host,
                    accessed_at=datetime.fromisoformat(candidate["observed_at"]),
                    source_type=SourceType.OTHER,
                    primary=False,
                    independence_group=f"unassessed:{host}",
                    content_hash=candidate["normalized_hash"],
                    retrieval_method="capture/1",
                    notes=f"Capture {candidate['capture_id']}; publisher independence unassessed.",
                )
            )
            sources[source_id] = updated.sources[-1]
        elif (
            sources[source_id].content_hash != candidate["normalized_hash"]
            or str(sources[source_id].url).rstrip("/") != candidate["url"].rstrip("/")
            or candidate["capture_id"] not in (sources[source_id].notes or "")
        ):
            raise ValueError("capture source ID collides with baseline")
        statement = f"Retained source text states: {candidate['text']}"
        locator = f"{candidate['capture_id']} normalized line {candidate['line']}"
        if evidence_id in evidence:
            existing = evidence[evidence_id]
            if (
                existing.statement != statement
                or existing.locator != locator
                or existing.source_ids != [source_id]
            ):
                raise ValueError("evidence ID collides with baseline")
        else:
            item = Evidence(
                evidence_id=evidence_id,
                statement=statement,
                source_ids=[source_id],
                locator=locator,
                observed_at=datetime.fromisoformat(candidate["observed_at"]),
                epistemic_type=EpistemicType.FACT,
                confidence=decision.confidence,
                freshness_class=FreshnessClass.VARIABLE,
                notes=f"Reviewer {review.reviewer}: {decision.relation}. {decision.rationale}",
            )
            updated.evidence.append(item)
            evidence[evidence_id] = item
        thesis = by_thesis[candidate["thesis_id"]]
        opposite = (
            thesis.counter_evidence_ids
            if decision.relation == "support"
            else thesis.supporting_evidence_ids
        )
        if evidence_id in opposite:
            raise ValueError("changing an existing evidence relation requires a correction")
        destination = (
            thesis.supporting_evidence_ids
            if decision.relation == "support"
            else thesis.counter_evidence_ids
        )
        if evidence_id not in destination:
            destination.append(evidence_id)
        accepted[thesis.thesis_id].append(
            {
                "evidence_id": evidence_id,
                "candidate_id": candidate_id,
                "relation": decision.relation,
            }
        )

    for target in sorted(targets):
        thesis = by_thesis[target]
        executions = [e for e in dossier["executions"] if e["thesis_id"] == target]
        for execution in executions:
            if (
                execution["purpose"] == "contradiction"
                and execution["question"] not in thesis.contradiction_queries
            ):
                thesis.contradiction_queries.append(execution["question"])
        decision = thesis_decisions.get(target)
        if decision:
            pending = [
                c
                for c in candidates.values()
                if c["thesis_id"] == target and c["candidate_id"] not in decisions
            ]
            incomplete = pending or any(e["gaps"] or e["truncated"] for e in executions)
            if incomplete and decision.status != ThesisStatus.UNRESOLVED:
                raise ValueError("cannot change thesis status with incomplete review or coverage")
            relation = (
                "support"
                if decision.status == ThesisStatus.SUPPORTED
                else "contrary"
                if decision.status in {ThesisStatus.WEAKENED, ThesisStatus.FALSIFIED}
                else None
            )
            if relation and not any(a["relation"] == relation for a in accepted[target]):
                raise ValueError(f"{decision.status} requires reviewed {relation} evidence")
            thesis.status = decision.status
            thesis.confidence = decision.confidence
        updated.contradiction_results.append(
            {
                "thesis_id": target,
                "event": "bounded_local_research",
                "dossier_hash": dossier["dossier_hash"],
                "executions": executions,
                "accepted_evidence": accepted[target],
                "candidate_reviews": [
                    d.model_dump(mode="json")
                    for cid, d in decisions.items()
                    if candidates[cid]["thesis_id"] == target
                ],
                "pending_candidate_ids": [
                    cid
                    for cid, c in candidates.items()
                    if c["thesis_id"] == target and cid not in decisions
                ],
                "reviewer": review.reviewer,
                "reviewed_at": review.reviewed_at.isoformat(),
                "thesis_decision": decision.model_dump(mode="json") if decision else None,
                "limitations": "Search covers selected snapshots only; absence is not disproof.",
            }
        )

    identity = fingerprint(
        {"dossier": dossier["dossier_hash"], "review": review.model_dump(mode="json")}
    )
    updated.observation_id = "obs_" + identity
    updated.as_of = plan.cutoff.date()
    updated.generated_at = review.reviewed_at
    updated.artifacts = []
    updated.executive_summary = {}
    updated.run_metadata.run_id = "run_" + identity
    updated.run_metadata.created_at = review.reviewed_at
    updated.run_metadata.dry_run = False
    updated.run_metadata.external_calls = 0
    updated.run_metadata.research_budget = plan.max_queries
    updated.run_metadata.pipeline_stages = [
        "bounded_local_search",
        f"{review.reviewer_kind}_review",
        "compile_observation",
    ]
    updated.research_coverage.gaps.append(
        "Targeted local snapshot research only. Other inherited analysis was not refreshed."
    )
    errors = validate_citation_integrity(updated)
    if errors:
        raise ValueError("invalid updated observation: " + "; ".join(errors))
    return {
        "schema_version": "reviewed-research/1",
        "prior_observation_id": baseline.observation_id,
        "prior_observation_hash": dossier["baseline_hash"],
        "dossier": dossier,
        "review": review.model_dump(mode="json"),
        "limitations": [
            "Reviewer identity and semantic judgments are operator assertions.",
            "Inherited analysis was not refreshed. Publication requires separate review.",
        ],
        "observation": updated.model_dump(mode="json"),
    }


def seed_observation(seed: ResearchSeed) -> Observation:
    """Create a provisional starting point from operator-supplied hypotheses."""
    identity = fingerprint(seed.model_dump(mode="json"))
    return Observation(
        observation_id="obs_" + identity,
        company=Company(canonical_name=seed.company_name, slug=seed.entity_id),
        as_of=seed.created_at.date(),
        generated_at=seed.created_at,
        run_metadata=RunMetadata(
            run_id="run_" + identity,
            dry_run=False,
            created_at=seed.created_at,
            lens=Lens.GENERAL,
            depth=Depth.STANDARD,
            research_budget=0,
            external_calls=0,
            pipeline_stages=["operator_seed"],
        ),
        research_coverage=ResearchCoverage(
            required_domains=[],
            gaps=["Operator-supplied hypotheses. No research or verification has been performed."],
        ),
        theses=[
            Thesis(
                thesis_id=t.thesis_id,
                statement=t.statement,
                mechanism=t.mechanism,
                contradiction_queries=[t.falsification_question],
                status=ThesisStatus.PROVISIONAL,
                confidence=Confidence.LOW,
            )
            for t in seed.theses
        ],
        contradiction_results=[
            {"thesis_id": t.thesis_id, "outcome": "not_run", "notes": "Operator seed only."}
            for t in seed.theses
        ],
        unknowns=["All seeded theses require evidence and contradiction research."],
    )
