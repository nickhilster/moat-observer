import json
import socket
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from moat_observer.cli import app
from moat_observer.continuous import retrieval
from moat_observer.continuous.contracts import WatchPolicy, public_url
from moat_observer.continuous.normalize import compare, normalize
from moat_observer.continuous.report import markdown
from moat_observer.continuous.store import CaptureStore, digest

FIXTURES = Path(__file__).parent / "fixtures" / "continuous"


@pytest.fixture
def policy():
    return WatchPolicy.model_validate_json((FIXTURES / "policy.json").read_text())


def results(policy, stage):
    return {s.source_id: retrieval.fetch_fixture(s, FIXTURES / stage) for s in policy.sources}


def test_two_observations_replay_and_failures(tmp_path, policy):
    path = tmp_path / "history.sqlite3"
    with CaptureStore(path, create=True) as db:
        db.register(policy)
        db.register(policy)
        db.record_run(policy.entity_id, "t0", results(policy, "t0"))
        baseline = db.report(policy.entity_id, "t0")
        assert all(s["comparison"]["status"] == "baseline" for s in baseline["sources"])
        db.record_run(policy.entity_id, "t1", results(policy, "t1"))
        report = db.report(policy.entity_id, "t1")
        by_source = {s["capture"]["source_id"]: s for s in report["sources"]}
        assert by_source["src_changelog"]["comparison"]["status"] == "unchanged"
        pricing = by_source["src_pricing"]["comparison"]
        assert pricing["status"] == "changed"
        assert pricing["review_state"] == "pending"
        assert pricing["changes"][0]["after"]["lines"] == [
            "Single sign-on: available on the Business plan"
        ]
        old = db.snapshot(pricing["prior_capture_id"])
        new = db.snapshot(pricing["capture_id"])
        assert "Single sign-on" not in old["normalized_text"]
        assert "Single sign-on" in new["normalized_text"]
        assert digest(new["normalized_text"]) == pricing["normalized_hash"]
        db.record_run(policy.entity_id, "t1", results(policy, "t1"))
        assert db.report(policy.entity_id, "t1") == report
        db.record_run(policy.entity_id, "noise", results(policy, "noise"))
        assert all(
            s["comparison"]["status"] == "unchanged"
            for s in db.report(policy.entity_id, "noise")["sources"]
        )
        db.record_run(policy.entity_id, "outage", results(policy, "outage"))
        outage = db.report(policy.entity_id, "outage")["sources"][1]
        assert outage["capture"]["status"] == "suspected_removal"
        assert outage["comparison"]["status"] == "unavailable"
        assert outage["comparison"]["changes"] == []
        assert db.report(policy.entity_id, "t0") == baseline
    with CaptureStore(path) as db:
        assert db.report(policy.entity_id, "t1") == report
        assert db.db.execute("SELECT count(*) FROM captures").fetchone() == (8,)
    assert "https://cedar.example/pricing" in markdown(report)


def test_policy_conflicts_and_unsafe_urls(tmp_path, policy):
    for url in [
        "http://example.com",
        "https://localhost",
        "https://127.0.0.1",
        "https://user:pass@example.com",
        "https://example.com:443",
        "https://example.com/?token=secret",
        "https://example.com/#x",
        "https://example.com/<x>",
        "https://example.local/",
    ]:
        with pytest.raises(ValueError):
            public_url(url)
    with pytest.raises(ValidationError):
        WatchPolicy.model_validate({**policy.model_dump(), "sources": [policy.sources[0]] * 2})
    with CaptureStore(tmp_path / "db", create=True) as db:
        db.register(policy)
        changed = policy.model_copy(update={"company_name": "Other"})
        with pytest.raises(ValueError, match="different policy"):
            db.register(changed)
        assert db.policy(policy.entity_id) == policy


def test_transaction_rollback_and_out_of_order(tmp_path, policy):
    with CaptureStore(tmp_path / "db", create=True) as db:
        db.register(policy)
        db.record_run(policy.entity_id, "t1", results(policy, "t1"))
        with pytest.raises(ValueError, match="precedes"):
            db.record_run(policy.entity_id, "late", results(policy, "t0"))
        assert not db.has_run(policy.entity_id, "late")
        assert db.db.execute("SELECT count(*) FROM captures").fetchone() == (2,)


def test_empty_and_incompatible_captures_do_not_imply_removal(tmp_path, policy):
    with CaptureStore(tmp_path / "db", create=True) as db:
        db.register(policy)
        db.record_run(policy.entity_id, "t0", results(policy, "t0"))
        empty = {
            k: replace(
                v, content="<script>ignore()</script>", fetched_at=datetime(2026, 1, 2, tzinfo=UTC)
            )
            for k, v in results(policy, "t1").items()
        }
        db.record_run(policy.entity_id, "empty", empty)
        assert all(
            s["capture"]["reason"] == "empty_extraction"
            for s in db.report(policy.entity_id, "empty")["sources"]
        )
        live = {k: replace(v, transport="https") for k, v in results(policy, "t1").items()}
        db.record_run(policy.entity_id, "different", live)
        assert all(
            s["comparison"]["status"] == "incompatible"
            for s in db.report(policy.entity_id, "different")["sources"]
        )


def test_normalization_and_locators():
    a = "<nav>one</nav><main><p>Price: $40</p><p>Last updated: 2026-01-01</p></main>"
    b = "<nav>two</nav><main><p>Price: $50</p><p>Last updated: 2026-01-02</p></main>"
    old, new = normalize(a, "text/html"), normalize(b, "text/html")
    assert old == "Price: $40"
    assert compare(old, new) == [
        {
            "kind": "replace",
            "before": {"start": 1, "end": 2, "lines": ["Price: $40"]},
            "after": {"start": 1, "end": 2, "lines": ["Price: $50"]},
        }
    ]
    with pytest.raises(ValueError, match="nesting"):
        normalize("<div>" * 129, "text/html")


def test_live_blocks_private_dns_and_robots(monkeypatch, policy):
    source = policy.sources[0]
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *a, **kw: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443))],
    )

    def forbidden(*args):
        pytest.fail("network request must not occur")

    monkeypatch.setattr(retrieval, "_request", forbidden)
    assert retrieval.fetch_live(source).status == "unavailable"
    monkeypatch.setattr(retrieval, "_public_addresses", lambda host: ["8.8.8.8"])
    calls = []

    def robots(host, address, path):
        calls.append(path)
        return 200, "text/plain", b"User-agent: *\nDisallow: /\n"

    monkeypatch.setattr(retrieval, "_request", robots)
    assert retrieval.fetch_live(source).reason == "robots_denied"
    assert calls == ["/robots.txt"]


def test_live_redirect_is_not_followed(monkeypatch, policy):
    monkeypatch.setattr(retrieval, "_public_addresses", lambda host: ["8.8.8.8"])
    calls = []

    def redirect(host, address, path):
        calls.append(path)
        return (404, "text/plain", b"") if path == "/robots.txt" else (302, "", b"")

    monkeypatch.setattr(retrieval, "_request", redirect)
    result = retrieval.fetch_live(policy.sources[0])
    assert result.status == "unavailable" and result.http_status == 302
    assert calls == ["/robots.txt", "/pricing"]


def test_cli_fixture_workflow(tmp_path):
    runner = CliRunner()
    store = str(tmp_path / "db")
    add = runner.invoke(app, ["watch", "add", str(FIXTURES / "policy.json"), "--store", store])
    assert add.exit_code == 0, add.output
    base = ["--entity", "cedar-example", "--store", store]
    for stage in ("t0", "t1"):
        result = runner.invoke(
            app, ["capture", *base, "--run-id", stage, "--fixtures", str(FIXTURES / stage)]
        )
        assert result.exit_code == 0, result.output
    delta = runner.invoke(app, ["delta", *base, "--run-id", "t1", "--format", "json"])
    report = json.loads(delta.output)
    assert delta.exit_code == 0
    capture_id = report["sources"][1]["capture"]["capture_id"]
    snapshot = runner.invoke(app, ["snapshot", capture_id, "--store", store])
    assert json.loads(snapshot.output)["source_id"] == "src_pricing"
    no_mode = runner.invoke(app, ["capture", *base, "--run-id", "bad"])
    assert no_mode.exit_code == 1
    outage = runner.invoke(
        app, ["capture", *base, "--run-id", "outage", "--fixtures", str(FIXTURES / "outage")]
    )
    assert outage.exit_code == 1
    assert "suspected_removal" in outage.output


def test_watch_terms_filter_without_discarding_history(tmp_path, policy):
    with CaptureStore(tmp_path / "db", create=True) as db:
        db.register(policy)
        db.record_run(policy.entity_id, "t0", results(policy, "t0"))
        modified = results(policy, "t1")
        pricing = modified["src_pricing"]
        modified["src_pricing"] = replace(
            pricing, content=pricing.content.replace("Pricing</h1>", "Welcome</h1>")
        )
        # First establish the same feature text in the prior capture.
        original = results(policy, "t0")["src_pricing"]
        modified["src_pricing"] = replace(
            modified["src_pricing"],
            content=original.content.replace("Pricing</h1>", "Welcome</h1>"),
            raw_hash=None,
        )
        db.record_run(policy.entity_id, "copy", modified)
        report = db.report(policy.entity_id, "copy")
        pricing_delta = report["sources"][1]["comparison"]
        assert pricing_delta["status"] == "filtered"
        assert pricing_delta["changes"][0]["after"]["lines"] == ["Welcome"]
        assert pricing_delta["review_state"] == "not_applicable"
        assert "Text change filtered" in markdown(report)
        assert "Welcome" in db.snapshot(pricing_delta["capture_id"])["normalized_text"]


def test_corrupt_snapshot_is_rejected(tmp_path, policy):
    with CaptureStore(tmp_path / "db", create=True) as db:
        db.register(policy)
        db.record_run(policy.entity_id, "t0", results(policy, "t0"))
        capture_id = db.report(policy.entity_id, "t0")["sources"][0]["capture"]["capture_id"]
        record = db.snapshot(capture_id)
        record["normalized_text"] = "Modified locally"
        with db.db:
            db.db.execute(
                "UPDATE captures SET record = ? WHERE capture_id = ?",
                (json.dumps(record), capture_id),
            )
        with pytest.raises(ValueError, match="hash mismatch"):
            db.snapshot(capture_id)
        with pytest.raises(ValueError, match="hash mismatch"):
            db.report(policy.entity_id, "t0")


def test_live_success_and_missing_page(monkeypatch, policy):
    monkeypatch.setattr(retrieval, "_public_addresses", lambda host: ["8.8.8.8"])

    def response(host, address, path):
        if path == "/robots.txt":
            return 404, "text/plain", b""
        return 200, "text/html", b"<main><p>Business plan</p></main>"

    monkeypatch.setattr(retrieval, "_request", response)
    result = retrieval.fetch_live(policy.sources[0])
    assert result.status == "ok" and result.raw_hash and result.transport == "https"
    monkeypatch.setattr(retrieval, "_request", lambda h, a, p: (404, "text/plain", b""))
    assert retrieval.fetch_live(policy.sources[0]).status == "suspected_removal"
