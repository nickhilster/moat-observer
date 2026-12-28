# Continuous intelligence audit and roadmap

## Scope and authority

The [mission](00-mission.md), [original whitepaper](01-whitepaper.md),
[design](02-design.md), [V1 specification](03-spec.md) and
[ElevenLabs review](04-elevenlabs-dogfood.md) remain the strategy-method foundation.
The [v0.1 discussion draft](05-continuous-intelligence-v0.1.md) is preserved as
supplied. Its status describes the proposal at authorship. This implementation
records the user's authorization for local development; it does not establish
portfolio approval, independent review, publication or deployment.

The checkout at 01f0b34 on main was clean, with origin/main at the same commit.
The separate origin/chore/trackerbuddy-init branch contained only initial tracker
files. The current repo-local tracker was initialized using the existing
TrackerBuddy CLI without adding a Node runtime dependency to this Python project.
Hangar's registry identifies this repo as incubating, keep, approved, with a
review date of 2026-11-15. That review is overdue. No Hangar state was changed.

## Baseline and gaps

| Area | Verified implementation | Boundary |
|---|---|---|
| Strategy | Pydantic company, source, evidence, value chain, moat, pressure, dependency, thesis, scenario and signal models | No live research engine; fact source references alone do not establish entailment |
| Observation | Non-overwriting dated directories, JSON, append log, HTML/PDF/Markdown and SVG renderers | Directory selection is not a concurrent transaction; dry-run artifacts are planned |
| Validation | Reference and artifact checks in dogfood pipeline | CLI validate parses schema only; no independent semantic review |
| ElevenLabs | Fixture compiles 19 sources, 18 evidence records, four theses and contradiction results | Historical reviewed fixture, no new research or fresh verification |
| Providers | Protocol definitions for planning, search, fetch and model | No working live search/model adapters |
| Tests | Eight pytest tests and Ruff pass on the original checkout | No live retrieval, scheduling, or independent claim verification coverage |

Baseline reproduced locally with `uv sync --locked`, `uv run --locked pytest -q`,
`uv run --locked ruff check .`, and the dry-run and `--dogfood` commands.
Dogfood validation passed with the full artifact set. Generated output was kept
outside the checkout. Historical visual review is documented in the baseline;
this audit did not repeat visual inspection.

## Ownership and reuse

* Moat Observer owns strategy observations, thesis changes and local capture
  references. Preserve existing epistemic types and contradiction methodology.
* [Claim Checker Standard](https://github.com/nickhilster/claim-checker/blob/main/docs/STANDARD.md)
  v1.1.1 owns public-claim assessments and its ledger schema. Its verdicts are
  Confirmed, Partially corroborated, Self-reported only, Unverifiable by design,
  and Contradicted. Not yet assessed is a working state. Thesis status is separate.
  The [output contract](https://github.com/nickhilster/claim-checker/blob/main/docs/OUTPUT-CONTRACT.md)
  requires counterevidence, limitations, corrections and review provenance in
  every view. A future adapter must reference the ledger version and hash.
* [DyKnow](https://github.com/nickhilster/DyKnow) provides patterns for
  source-aligned diff, proposals and human review. It operates on repository
  sources; it is not a public web crawler. No cloud prototype is required.
* [StoryTeller](https://github.com/nickhilster/StoryTeller) validates and renders
  cited graphs and timelines. Its optional future adapter consumes reviewed,
  publication-safe projections, preserving explicit and inferred edges.
* Hangar owns portfolio lifecycle. Teambotics is the global entry point and
  Hangar routes existing capabilities. The supplied draft also identifies
  AgentSurface and Provenance Lab as references. Neither is a required runtime
  dependency. Check current licensing before reuse.

Repository documents and schema were inspected through GitHub or the local
checkout. No external project was modified. The inspected Claim Checker schema
and output contract do not establish a callable integration.

## Gate reconciliation

| Gate | Relationship to original sequence | Acceptance |
|---|---|---|
| G0 | Existing skeleton, artifacts and dogfood | Reproduce baseline, document boundaries and owners |
| G1 | V2 persistence and update design | Two captures, immutable history, deterministic diff, failure and replay tests, source-linked digest |
| G2 | V1 research and contradiction phases plus V2 updates | Bounded approved live research, evidence review and one affected-thesis update with documented gaps |
| G3 | Epistemic control extended to Claim Checker | Versioned ledger reference preserves verdicts, limitations, corrections and editorial gate |
| G4 | V4 monitored signals | Durable jobs, cancellation, budget and retry ceilings, freshness and restart tests |
| G5 | V3 comparison and forecasting | Prospective hypothesis resolution, coverage and cross-company evidence tests; optional StoryTeller projection |

G1 is a narrow prerequisite to live research. The original V1 public-company
control and independent review remain open. No numerical forecast probabilities,
automatic publishing, or universal moat scores are introduced. G1 differences
are candidate changes in observed text, not verified product changes or strategic
conclusions. Human review and semantic qualification remain necessary.

## Decisions and limits

The initial implementation uses SQLite for local transactional records and stores
normalized text only when the operator declares permission. It keeps requested
URLs, timestamps, hashes, normalization versions and failure records. Raw bytes
are not retained. The initial HTTP adapter is opt-in and limited to explicitly
registered HTTPS URLs. Fixture runs require no network. Source rights and terms
remain the operator's responsibility. Scheduling, retention deletion and
correction propagation, independent editorial review, and ledger integration
remain future work. No paid providers are configured.

## Verification and source review

The G1 implementation passed 19 tests and Ruff. A temporary
coverage tool run measured 91% statement coverage across the package, including
74% for the retrieval module. At G1, the HTTPS transport had only mocked DNS and HTTP tests. G2 subsequently
completed an approved two-run live pilot, recorded locally under the ignored
`.moat-observer/pilots/typescript/` directory.
The source distribution and wheel built successfully. The original eight tests
passed before implementation. The ElevenLabs dogfood generated and validated
its complete package again.

The review inspected Claim Checker Standard and output contract and ledger
schema at GitHub blob IDs
`03b40e1a64d8831d26bce77ca62c60f769a71d55`,
`62aee33e35a010f49e32bdccaac125da5a6fbaf3` and
`eedecce2d1a681d246dd73267740817dd162cb64`, respectively.
StoryTeller's README, agent guidance, story schema and validator were inspected
at blobs `45f3003b1ebc23d476b44acb000d3d8cfebde8ea`,
`45d688774cdad9c2f9466b11c28a46a7561f3e01`,
`36392a53139c6ea806a54d24d6ca13ec2961dfca` and
`71ff493b6ff60f9f97515d99e8ddb756318e8584`.
DyKnow's README was inspected at blob
`da8f4e7ab4914a7d4cfb996c6f4533aa426e3c45`. Its local checkout's
`packages/core/src/repo-diff.ts` and `monitor.ts` illustrate source matching
and review boundaries. That checkout has local changes, so it is reference
material and was left untouched. No code from these projects was copied.

G1 delivers the [local capture loop](07-continuous-capture.md) with fixture
verification. G2 adds [bounded local research](08-bounded-research.md) and
reviewed thesis updates. The approved live pilot captured two unchanged
versions and reproduced the search dossier. Human semantic review remains
open. G3–G5 remain planned in the repo-local tracker.
