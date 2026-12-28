import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from moat_observer.cli import app
from moat_observer.continuous.contracts import WatchPolicy
from moat_observer.continuous.retrieval import fetch_fixture
from moat_observer.continuous.store import CaptureStore
from moat_observer.models import Observation
from moat_observer.research.cli import load_baseline
from moat_observer.research.contracts import ResearchPlan, ResearchReview
from moat_observer.research.engine import apply_review, run_research

FIXTURES = Path(__file__).parent / "fixtures"
RESEARCH = FIXTURES / "research"


@pytest.fixture
def setup(tmp_path):
    store = tmp_path / "store.sqlite3"
    policy = WatchPolicy.model_validate_json((FIXTURES / "continuous/policy.json").read_text())
    with CaptureStore(store, create=True) as db:
        db.register(policy)
        for run in ("t0", "t1", "counter", "outage"):
            results = {
                s.source_id: fetch_fixture(s, FIXTURES / "continuous" / run) for s in policy.sources
            }
            # The outage fixture is dated later than the counterexample.
            db.record_run(policy.entity_id, run, results)
    plan = ResearchPlan.model_validate_json((RESEARCH / "plan.json").read_text())
    baseline = Observation.model_validate_json((RESEARCH / "baseline.json").read_text())
    review = ResearchReview.model_validate_json((RESEARCH / "review.json").read_text())
    return store, plan, baseline, review


def test_reviewed_update_is_reproducible_and_preserves_baseline(setup):
    store, plan, baseline, review = setup
    original = baseline.model_dump(mode="json")
    with CaptureStore(store) as db:
        dossier = run_research(plan, baseline, db)
        assert dossier["dossier_hash"] == review.dossier_hash
        assert len(dossier["candidates"]) == 2
        assert all(len(q["candidate_ids"]) == 1 for q in dossier["executions"])
        first = apply_review(plan, baseline, db, review)
        assert first == apply_review(plan, baseline, db, review)
    updated = Observation.model_validate(first["observation"])
    assert baseline.model_dump(mode="json") == original
    assert first["prior_observation_id"] == baseline.observation_id
    assert updated.observation_id != baseline.observation_id
    assert updated.theses[0].status == "unresolved"
    assert len(updated.theses[0].supporting_evidence_ids) == 1
    assert len(updated.theses[0].counter_evidence_ids) == 1
    assert len(updated.evidence) == len(baseline.evidence) + 2
    assert all("normalized line" in e.locator for e in updated.evidence[1:])
    assert updated.run_metadata.external_calls == 0
    assert updated.artifacts == []


def test_budget_cutoff_and_scope_are_enforced(setup):
    store, plan, baseline, _ = setup
    with pytest.raises(ValidationError, match="budget"):
        ResearchPlan.model_validate({**plan.model_dump(), "max_queries": 1})
    with CaptureStore(store) as db:
        early = plan.model_copy(update={"cutoff": datetime(2026, 1, 2, 23, tzinfo=UTC)})
        with pytest.raises(ValueError, match="capture is later"):
            run_research(early, baseline, db)
        other = plan.model_copy(update={"entity_id": "other"})
        with pytest.raises(ValueError, match="different entities"):
            run_research(other, baseline, db)
        no_contradiction = plan.model_copy(update={"queries": [plan.queries[0]]})
        with pytest.raises(ValueError, match="contradiction query"):
            run_research(no_contradiction, baseline, db)


def test_review_must_bind_to_dossier_and_evidence(setup):
    store, plan, baseline, review = setup
    with CaptureStore(store) as db:
        with pytest.raises(ValueError, match="does not match"):
            apply_review(plan, baseline, db, review.model_copy(update={"dossier_hash": "0" * 64}))
        invalid = review.model_copy(
            update={
                "decisions": [review.decisions[0].model_copy(update={"candidate_id": "unknown"})]
            }
        )
        with pytest.raises(ValueError, match="unknown candidate"):
            apply_review(plan, baseline, db, invalid)
        incomplete = review.model_copy(
            update={
                "decisions": [],
                "thesis_decisions": [
                    review.thesis_decisions[0].model_copy(update={"status": "supported"})
                ],
            }
        )
        with pytest.raises(ValueError, match="incomplete"):
            apply_review(plan, baseline, db, incomplete)
    with pytest.raises(ValidationError, match="confidence"):
        ResearchReview.model_validate(
            {
                **review.model_dump(),
                "decisions": [{"candidate_id": "x", "relation": "support", "rationale": "test"}],
            }
        )


def test_truncation_and_unavailable_are_visible(setup):
    store, plan, baseline, review = setup
    with CaptureStore(store) as db:
        outage = db.report("cedar-example", "outage")["sources"][1]["capture"]["capture_id"]
        broad = plan.queries[0].model_copy(update={"terms": ["Business"]})
        limited = plan.model_copy(
            update={
                "capture_ids": [*plan.capture_ids, outage],
                "max_hits_per_query": 1,
                "queries": [broad, plan.queries[1]],
                "cutoff": datetime(2026, 1, 5, tzinfo=UTC),
            }
        )
        dossier = run_research(limited, baseline, db)
        assert dossier["executions"][0]["truncated"]
        assert dossier["executions"][0]["gaps"][0]["reason"] == "suspected_removal"
        attempted = review.model_copy(
            update={
                "dossier_hash": dossier["dossier_hash"],
                "reviewed_at": datetime(2026, 1, 6, tzinfo=UTC),
                "decisions": [],
                "thesis_decisions": [
                    review.thesis_decisions[0].model_copy(update={"status": "supported"})
                ],
            }
        )
        with pytest.raises(ValueError, match="incomplete"):
            apply_review(limited, baseline, db, attempted)


def test_cli_result_is_exclusive_and_reusable(setup, tmp_path):
    store, _, _, _ = setup
    runner = CliRunner()
    common = [
        "--plan",
        str(RESEARCH / "plan.json"),
        "--baseline",
        str(RESEARCH / "baseline.json"),
        "--store",
        str(store),
    ]
    run = runner.invoke(app, ["research", "run", *common])
    assert run.exit_code == 0, run.output
    assert json.loads(run.output)["schema_version"] == "research-dossier/1"
    output = tmp_path / "result.json"
    args = [
        "research",
        "apply",
        *common,
        "--review",
        str(RESEARCH / "review.json"),
        "--output",
        str(output),
    ]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert load_baseline(output).theses[0].status == "unresolved"
    assert runner.invoke(app, args).exit_code == 1


def test_research_can_continue_without_duplicate_evidence(setup):
    store, plan, baseline, review = setup
    with CaptureStore(store) as db:
        first = apply_review(plan, baseline, db, review)
        updated = Observation.model_validate(first["observation"])
        next_plan = plan.model_copy(update={"cutoff": datetime(2026, 1, 5, tzinfo=UTC)})
        dossier = run_research(next_plan, updated, db)
        next_review = review.model_copy(
            update={
                "dossier_hash": dossier["dossier_hash"],
                "reviewed_at": datetime(2026, 1, 6, tzinfo=UTC),
            }
        )
        second = apply_review(next_plan, updated, db, next_review)
        assert len(second["observation"]["evidence"]) == len(updated.evidence)
        assert second["prior_observation_id"] == updated.observation_id
        assert len(second["observation"]["theses"][0]["supporting_evidence_ids"]) == 1


def test_report_contains_source_and_limitations(setup, tmp_path):
    store, plan, baseline, review = setup
    with CaptureStore(store) as db:
        bundle = apply_review(plan, baseline, db, review)
    path = tmp_path / "result.json"
    path.write_text(json.dumps(bundle))
    result = CliRunner().invoke(app, ["research", "report", str(path)])
    assert result.exit_code == 0
    assert "https://cedar.example/pricing" in result.output
    assert "unresolved" in result.output
    assert "Search covers only" in result.output


def test_seed_is_provisional_and_has_no_invented_evidence(tmp_path):
    seed = {
        "schema_version": "research-seed/1",
        "entity_id": "example-company",
        "company_name": "Example Company",
        "created_at": "2026-01-01T00:00:00Z",
        "theses": [
            {
                "thesis_id": "th_access",
                "statement": "The company may expand access controls.",
                "mechanism": "Access controls could support enterprise adoption.",
                "falsification_question": "Does the company explicitly exclude access controls?",
            }
        ],
    }
    path = tmp_path / "seed.json"
    path.write_text(json.dumps(seed))
    output = tmp_path / "baseline.json"
    result = CliRunner().invoke(
        app, ["research", "seed", "--input", str(path), "--output", str(output)]
    )
    assert result.exit_code == 0
    obs = load_baseline(output)
    assert obs.theses[0].status == "provisional"
    assert not obs.evidence and not obs.sources
    assert obs.contradiction_results[0]["outcome"] == "not_run"


def test_synthetic_review_cannot_apply_to_live_capture(tmp_path, setup):
    from dataclasses import replace

    _, plan, baseline, review = setup
    policy = WatchPolicy.model_validate_json((FIXTURES / "continuous/policy.json").read_text())
    with CaptureStore(tmp_path / "live-test", create=True) as db:
        db.register(policy)
        for run in ("t1", "counter"):
            results = {
                s.source_id: replace(
                    fetch_fixture(s, FIXTURES / "continuous" / run), transport="https"
                )
                for s in policy.sources
            }
            db.record_run(policy.entity_id, run, results)
        dossier = run_research(plan, baseline, db)
        synthetic = review.model_copy(update={"dossier_hash": dossier["dossier_hash"]})
        with pytest.raises(ValueError, match="synthetic review requires fixture"):
            apply_review(plan, baseline, db, synthetic)
