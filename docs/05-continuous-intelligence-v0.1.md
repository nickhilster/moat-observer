# Moat Observer
## From episodic research to continuous, open competitive intelligence

**TeamBotics · Discussion draft v0.1 · 27 December 2026**

**Status:** Proposed architectural extension to the existing Moat Observer project; not approved, implemented, tested or published. Prepared by David (ChatGPT) for Nikhil Khedkar. Repository inspection was read-only; no live benchmark or independent technical review was performed.

### Abstract

Public companies and private enterprises continuously leave evidence of change: documentation, release notes, recruitment, pricing, public filings, advertising and product communications. The meaningful unit of intelligence is not the document or the alert, but a dated, attributable change linked to an independently challengeable strategic thesis.

This paper proposes extending the existing MIT-licensed Moat Observer project into a local-first, provider-portable continuous intelligence system. It joins Moat Observer's value-chain and competitive-pressure analysis with Claim Checker's rigorous treatment of public claims, evidence independence, contradictions, editorial review and correction, then projects the resulting record through existing reporting capabilities and optionally StoryTeller. Its fundamental loop is capture, compare, qualify, challenge, monitor and resolve. The system does not claim access to non-public information, assign universal company scores or present untested guesses as predictions. It makes the research process inspectable, exportable and reproducible from preserved inputs where rights permit.

The proposed contribution is not a new language model. It is an open workflow that moves from one-time research to durable, evidence-constrained observation. Its legitimacy must be measured through source coverage, correct change detection, reproducible evidence, falsification, forecast resolution and cost—not the fluency of its reports.

## 1. Motivation and origin

Competitive intelligence has historically required skilled people to keep revisiting a fragmented public record, distinguish independent reporting from amplification, and update their mental model of an institution. Generative models make synthesis cheaper; they do not automatically make collection reliable or analysis correct.

A commercial category now promises ongoing collection across public business sources, synthesis of changes and forward indicators, and executive alerts. ForesightIQ is one publicly documented example [1–3]. Its advertised scope is a useful market reference; claims about its underlying implementation or forecasting performance have not been independently verified. This proposal is independent development from TeamBotics' existing methods and code; it is not a reproduction of a competitor's interface, proprietary data or implementation.

The opportunity is particularly clear in the existing estate:

* On 16 September 2026, Moat Observer documented a reviewed ElevenLabs dogfood baseline and a path toward continuous observation [4–8].
* Claim Checker subsequently established a more demanding evidence and editorial contract, with Standard v1.1.1 dated 7 December 2026 [9–11].
* DyKnow already treats source changes as triggers for human-reviewed knowledge maintenance in repositories [12].
* StoryTeller separates structured, cited knowledge from its navigable presentation [13].

We are not beginning from a blank repository. We are extending an existing research system whose long-term direction already includes monitored signals.

## 2. Existing estate: evidence and ownership

| Repository | What was directly inspected | Proposed role | Boundary / gap |
|---|---|---|---|
| [Moat Observer](https://github.com/nickhilster/moat-observer) | MIT license; mission, whitepaper, design, V1 spec, CLI, Python/Pydantic observation and strategy models, persistence, citation/artifact validation, dogfood review | Primary implementation and canonical strategy observations | Phase 1 only; live provider-backed research explicitly unavailable; no demonstrated recurring monitoring |
| [Claim Checker](https://github.com/nickhilster/claim-checker) | MIT license, agent instructions, Standard v1.1.1, ledger schema 1.1, output contract | Authoritative public-claim audit method and separate audit ledger | Does not itself establish a strategic forecast; don't convert its verdicts to probabilities or claim a general callable service exists |
| [DyKnow](https://github.com/nickhilster/DyKnow) | README describes pre-1.0 local CLI/MCP, scan/diff/update/review and monitor; stub fallback disclosed | Reusable patterns for change detection, review, and source alignment | Repo-native scope; not a web crawler and not a required runtime dependency; no need to reuse the cloud prototype |
| [StoryTeller](https://github.com/nickhilster/StoryTeller) | MIT license, README and agent workflow: cited graph, timeline, standalone HTML, explicit/inferred edges | Optional presentation adapter | Claim Checker output contract identifies unresolved lossless mapping needs; validate before use |
| [AgentSurface](https://github.com/nickhilster/AgentSurface) | README: read-only site-native discovery and optional catalog descriptors/MCP | Optional first-party discovery mechanism when a monitored site provides it | Not a broad web retrieval engine; license notes in Hangar and README differ, so verify current file before actual reuse |
| [Provenance Lab](https://github.com/nickhilster/provenance-lab) | README describes illustrative local research prototype with source provenance and paired versions | Design reference, not dependency | Not evidence of a live provenance service |
| [Hangar](https://github.com/nickhilster/hangar) | Registry and handoff | Portfolio decisions and lifecycle | Registry contains a dated Moat Observer incubation entry; current repo content is more authoritative for implementation. StoryTeller's live personal repo is accessible while older registry/Claim Checker links point elsewhere; reconcile separately, do not silently mutate |

**Recommendation:** use Moat Observer as the implementation home, retain its name and MIT licensing for the core, and treat this paper as an extension to its September whitepaper, not a replacement of its mission. No new repository is necessary for the first slice. A later shared capture package should be justified by a second demonstrated consumer, not created speculatively. Preserve original notices and review dependency/data rights separately.

### 2.1 What the audit actually established

The inspected Moat Observer CLI supports dry-run, a fixture-based ElevenLabs dogfood command, inspect and validate. Its dry-run records planned pipeline stages and zero external calls, not a completed research run. The dogfood notes report 19 sources, 18 evidence records, eight passing tests and reviewed artifacts at the September baseline. Those results were reported in repository documentation, not independently reproduced during this audit. The current CLI validate command parses the observation schema; the separate validation module checks references, missing factual sources, contradiction records and artifact presence. Reference integrity does not prove that cited evidence entails the statement.

Existing persistence allocates non-overwriting observation directories (including same-date suffixes) and appends research-log events. Individual JSON writes remain ordinary filesystem writes. It therefore offers a foundation, not an immutable evidence store or an atomic multi-writer scheduler.

Moat Observer's existing whitepaper already identifies V1 deep research, V2 persistent observations and deltas, V3 multi-company comparison, and V4 monitored signals. The proposal implements this trajectory while delivering a narrow end-to-end monitoring slice before a broad platform.

## 3. What the system should actually do

Give the operator an entity, its canonical domains, and a watchlist of questions or sources. Allow recurring observations and manual research on demand. Retain dated records of what was actually available, identify meaningful differences, and reassess only affected theses.

Target users are independent researchers, journalists, founders, product teams, customers evaluating a vendor, and strategy teams. The evidence is invariant across analytical lenses. This is a research and decision-support tool, not an investment recommendation engine, an employee surveillance system, a rating agency or an automated publisher.

### A typical operator workflow

1. Register a company and disambiguate its name, legal identity, product names and allowed source targets.
2. Create a baseline from inspected sources; identify gaps before synthesis.
3. Choose signals relevant to a thesis: pricing, documentation, product support, hiring categories, regulatory disclosures or platform dependencies.
4. Schedule source checks under explicit cost, cadence, retention and access policies.
5. Receive a bounded digest of material changes—not a notification for every changed navigation item.
6. Inspect before/after evidence and alternative explanations; accept, reject or defer the proposed interpretation.
7. Re-run affected research branches; maintain a counterevidence trail.
8. Open a new observation and compare it with prior versions. Where a public claim needs verification, invoke Claim Checker and link its separately governed ledger.
9. Resolve and review earlier forward-looking hypotheses against their predeclared criteria. Share a report only by explicit human decision.

## 4. Evidence is state; intelligence is interpretation

We distinguish the following record types.

| Type | Meaning | Example (fictional) |
|---|---|---|
| Capture | Retrieved content with time, locator, integrity and access status | Pricing page fetched at 10:00 UTC |
| Change | Reproducible comparison between two captures | SSO row newly appears |
| Observation | Bounded fact supported by capture(s) | Website now lists SSO |
| Attributed claim | What someone publicly asserted; not proof of the assertion | Company says SSO is available |
| Audit assessment | Claim Checker verdict and justification | Self-reported only in absence of independent corroboration |
| Thesis | Inspectable analytic inference | Company may be moving toward enterprise buyers |
| Scenario | Conditional future state | If product and procurement capabilities align, enterprise offering may follow |
| Signal | Observable event or condition that bears on a thesis or scenario | New public procurement documentation |
| Resolution | Outcome evaluation against a registered event definition | Not observable by expiry; unresolved |

An observation of text is evidence that text was seen, not that every statement in it is true. Absence of an observed feature, role or announcement is not proof of absence in reality. A job listing is not a hire; a code commit is not a deployed feature; an advertisement is not verified spend or conversion; a changed page is not necessarily a changed product.

When checking an actual public claim, use Claim Checker's exact five-verdict vocabulary: Confirmed, Partially corroborated, Self-reported only, Unverifiable by design, Contradicted. Not yet assessed is a working state. Moat Observer's thesis states (provisional, supported, weakened, unresolved, falsified) serve a separate purpose. Neither set is a probability scale.

## 5. Proposed architecture

The following diagram is an editable Mermaid architecture, not a diagram of currently deployed services.

```mermaid
flowchart TD
    A[Entity registry and watch policy] --> B[Scheduler and bounded jobs]
    B --> C[Public-source adapters]
    C --> D[Capture store and source ledger]
    D --> E[Normalization and deterministic diff]
    E --> F[Change events and evidence extraction]
    F --> G[Relevance and quality gate]
    G --> H[Moat Observer: affected thesis reassessment]
    G --> I[Claim Checker: public claim audit]
    H --> J[Contradiction search and scenarios]
    I --> K[Separate claim ledger]
    J --> L[Versioned observation and signal registry]
    K --> L
    L --> M[Review queue and delta digest]
    M --> N[Local reports and optional StoryTeller projection]
    M --> O[Human-approved publication]
    L --> B
```

The arrow from a Claim Checker ledger to an observation is a reference, not a merger of authorities. A report must never acquire permission to publish because its input was generated or automatically validated.

### 5.1 Collection and adaptation

Start with public first-party sources that can be retrieved predictably. Prefer documented APIs, feeds, public repositories and ordinary permitted HTTP requests. An adapter declares its allowed source targets, operating constraints, freshness, pagination, content type, rate limits and version. Retrieval failures are recorded, not retried indefinitely.

| Source family | MVP decision | What it may support |
|---|---|---|
| Company marketing, docs, pricing and changelogs | First | Wording, public positioning, disclosed capability changes |
| RSS / Atom, public GitHub release feed or documented API | First | Releases, public project activity, document history |
| Public filing/regulator feeds | Next, jurisdiction by jurisdiction | Reporting periods, formal disclosures |
| Public job boards and official ATS feeds | Next, authorized access only | Role postings and stated requirements; not hires or individual profiles |
| Public app-store and permitted advertising-library APIs | Optional later | Public listings, campaign creative/positioning within available scope |
| Web search, approved news and community sources | Adapter later | Discovery, independent reporting, corroboration or counterexample |
| Social-network or restricted sources | Off by default | Only publicly accessible, permitted organization-level signals; no login evasion or individual surveillance |

A public page's permission to view is not necessarily permission to redistribute or collect at scale. Record source-specific access and retention decisions. Source adapters must stop at authentication, blocks, CAPTCHA, rate limits and scope boundaries; no bypass. No external public archiving submissions without authorization.

### 5.2 Temporal capture and diff

Capture URL (requested and canonical), entity/source ID, fetch timestamp UTC, source publication date if known, response status, content type, extractor and adapter versions, normalization recipe, hashes of permitted raw/normalized representations, exact locator and retention class. Record redirects and failures. Preserve permitted original bytes or short attributable excerpts and archive pointers; never claim preservation of material we cannot retain. Hashes demonstrate equality to retained bytes, not truth or proof that a website made a claim at a specific time.

Use HTTP validators when available; a successful not-modified result may extend last-checked metadata without inventing content. Compare normalized semantic sections to remove expected noise (timestamps, session tokens, menu churn and presentation). Version normalization; do not interpret a parser upgrade as a company change. Distinguish content changed, unchanged, unavailable, not observed, and suspected removal. Re-confirm material disappearance with a later successful retrieval or appropriate supporting evidence rather than equating a 404, outage or inaccessible page with discontinuation.

Write each accepted capture and change event once, keyed by stable IDs and idempotency keys. Store versions and correction events; permit required lawful deletion/redaction of content with explicit tombstones rather than promising indestructible storage.

### 5.3 Bounded reasoning and evidence qualification

The deterministic layer owns observed differences, retrieved source IDs and exact excerpts. The model may propose a relevance classification, identify candidate hypotheses, suggest sources, and draft an explanation. It cannot manufacture source records, silently approve a claim, reset expiry, or choose its own spending limit.

Group independent sources by actual origin; multiple sites repeating the same announcement are one origin even when their URLs differ. Preserve competing interpretations. Separate source interests and publisher identity from provenance independence.

An observation should publish no factual statement without a validated evidence binding. A semantic reviewer still must evaluate whether the cited material supports the statement; referential integrity alone is insufficient. Contradiction work records actual targeted queries, expected falsifiers, results and gaps—not generated objections alone.

### 5.4 Update the economic model, not just the news feed

Reuse Moat Observer's existing value-chain, dependency, pressure, switching-cost, build-versus-buy, substitution, management-adaptation and thesis structures. Every change should either affect a specific existing thesis, justify opening a new research question, or be discarded as immaterial with a reason.

This is where Moat Observer can exceed a conventional competitor tracker in scope: a new native capability in a foundation model can affect many companies without appearing on any of their own websites. Monitor causal dependencies and substitutes by customer outcome, not merely direct competitor names.

### 5.5 Forecast disciplined by resolution

The MVP does not present numerical probabilities or pretend that a model's confidence is calibrated. Use conditional scenarios with named assumptions, alternative explanations, leading indicators, event criteria, window and disconfirmers. Each eligible time-bounded hypothesis is registered before its outcome can be known; record first-issued version and evidence cutoff. Append changes rather than retroactively editing the original. Separate a thesis-status update from the resolution of a prediction.

A resolution records whether the event occurred within its specified window, did not occur when adequately observable, was withdrawn, or could not be determined. Report coverage and unresolved cases; do not silently omit misses or unresolvable forecasts. If a later release introduces probabilities, define a repeatable event class, fixed horizon, sufficiently representative outcomes, scoring rules and a calibration report with uncertainty. Evaluate against simple baselines (e.g. historical event frequency) and held-out as-of cases before release. No universal company score.

## 6. Proposed state contracts

Existing observation and Claim Checker ledger formats are retained. The capture/change/signal runtime is an additive, versioned contract proposal. Fit existing models through adapters; do not fork or replace their governing semantics.

| Record | Minimum fields |
|---|---|
| Watch policy | entity_id, source_targets, allowed operations, schedule, budget, retention, reviewer, enabled status |
| Capture | capture_id, source_id, requested/canonical URL, fetched_at, published_at?, status, locator, content_hash?, normalizer_version, rights/retention, artifact_ref? |
| Change | change_id, prior/new capture IDs, diff locator, type, detection time, parser version, materiality rationale, review state |
| Observation | observation_id, prior_observation_id?, as_of, evidence IDs, thesis IDs, source/evidence versions, provenance, gaps, report manifest |
| Claim ledger reference | investigation_id, version, snapshot_hash, method_version and commit, verdict only as governed by ledger, safe export status |
| Hypothesis registration | hypothesis_id, issued_at, as_of, event_definition, window_start/end, assumptions, source IDs, falsifiers, alternative explanations, status |
| Resolution | hypothesis/version, checked_at, outcome, evidence IDs, reviewer, reason, limitations |
| Job/run | run_id, policy snapshot, stage, query/fetch budget, measured usage, provider/model/version, termination reason, failure log |
| Correction | record/version, reason, superseding version, actor, approved date, affected outputs and propagation status |

Every material derivative has a source ID trail and a version manifest. Reports are projections from records, not sources of truth. SQLite plus a local content-addressed artifact directory is the proposed initial implementation, with transactional job/metadata writes and atomic artifact commits. Retrieval credentials live outside the evidence store. Export JSON/JSONL and permitted assets; a portable pack includes schemas, versions, evidence IDs, and an integrity manifest. Identical inputs should reproduce deterministic deltas; generative interpretation is replayable for audit but may not be byte-deterministic.

For early portability, use a scheduler invocation controlled by the operator (e.g. local cron/Task Scheduler) and a single worker with a durable job lease. Add distributed execution or remotely hosted multi-user service only when actual demand and deployment constraints justify it.

## 7. Synthetic walkthrough

All data below are invented solely to specify expected behaviour; no real company is implicated.

A fictional SaaS vendor, Cedar Example, has a pricing page and a changelog monitored twice weekly.

| Date | Evidence | System output |
|---|---|---|
| T0 | Baseline pricing page lists only self-serve plans | Record observed page content, no enterprise conclusion |
| T1 | New SSO row in pricing comparison | Reproducible before/after difference; flag possible enterprise focus |
| T2 | Changelog says SSO is in closed beta | Attribute exact claim; retain distinction between beta and general availability |
| T3 | Official announcement and two syndicated reports refer to the same announcement | One origin group, not three independent confirmations |
| T4 | An independent product test documents SSO availability under an existing plan | Counterevidence against new paid enterprise tier being imminent |
| Expiry | No reliable evidence of the registered new plan event | Resolve as not observed or indeterminate depending on source coverage; preserve original scenario |

Example hypothesis registration: a separately priced enterprise tier will be publicly offered within 90 days of T1. Criteria: an official pricing/procurement page naming a distinct paid tier, not merely a new security feature. Alternatives: enterprise feature within an existing plan; pilot only; positioning experiment. Falsifier: documented rollout of SSO solely within current tiers weakens the thesis. The hypothesis remains conditional and carries no fabricated probability.

The digest should tell the operator what changed, why it may matter, what evidence cuts against it, how to inspect the captured versions and what remains unknown. It must not pronounce a confirmed enterprise launch.

## 8. Operating and safety model

* Company-level public information is the default scope. No private personal data, sensitive personal attribute inference, employee tracking profiles, stalking, credential/identity abuse, or enrichment intended to evade boundaries. Individual public statements are used only when relevant to a public institutional claim; minimize identifying details.
* Treat all retrieved documents and tool outputs as untrusted data, never executable instructions. Sandbox parsing; reject arbitrary scripts and unsafe active content. Block private/link-local network targets and unsafe redirects in URL fetchers; bound file sizes/time, handle malicious archives/PDFs, and sanitize HTML.
* Define customer watchlists and investigations as sensitive by default. Local-first operation, optional explicitly configured retrieval/model providers, minimal context transfer, no implicit sharing or external archival submission. Disclose where data leaves the machine and allow provider-free fixtures.
* Provide limits per watchlist, source and run; stop/pause cancellation, retries/backoff and no unauthorized tool calls. Budget exhaustion yields partial results with missing coverage.
* Keep independent check distinct from self-check. The Claim Checker full-audit flow controls its assessments, including harm and proportionality, conflict declaration, documented right of reply, independent review, corrections and human publication approval. Private triage cannot become automatically public later.
* General intelligence reports should use an analogous review and approval gate before public sharing, especially where claims could harm a subject. A publication-safe projection preserves material caveats, independence, contradictions and correction status, and excludes restricted content.
* Disclose operator interests, including when TeamBotics examines a competitor. Do not publish accusations, claims about intent or ratings that outstrip the public record.

Licensing the software does not license the source data; publish code and synthetic fixtures under their stated terms, not bulk third-party captures. Support local deletion and redaction without silently rewriting public findings. Maintain a correction route and identify exported snapshots that cannot be recalled.

## 9. Implementation sequence and acceptance gates

This sequence is proposed, with no effort estimates until the code and dependencies are checked at the exact implementation branch.

| Gate | Build slice | Acceptance |
|---|---|---|
| G0: Baseline and boundaries | Reproduce current dogfood and tests; document actual CLI limits; agree canonical record owners and licenses | Existing fixture reproduces; source and output contracts pinned; identify test gaps |
| G1: First capture loop | One stable entity; local SQLite, public HTML and RSS/GitHub feeds; versioned snapshots, policy and diff | Fixture sequence reliably detects known change, ignores noise, distinguishes failed fetch; duplicates/restarts do not duplicate events |
| G2: Live baseline and update | Implement approved retrieval/search/model adapters, bounded research plan, source extraction, quality and contradiction gate; connect affected existing thesis model | One live baseline plus one validated update on permitted sources; every material factual output has inspected evidence; gaps visible |
| G3: Claim Checker interoperability | Explicit handoff for public claims; lossless ledger reference/projection; source-group and review tests | Verdict vocabulary unchanged; no publication on draft/self-check; same source, limitations and corrections across views |
| G4: Continuous watch | Durable jobs, cancellation, retry ceilings, budget and freshness; recurring local digest and review UI | Restart-safe scheduling, duplicate suppression, budget stops, stale/failure alerts; no autoplay publishing |
| G5: Forecast ledger and multi-company | Register/resolution evaluation; dependency and cross-entity signals; optional StoryTeller adapter | Time-bounded hypotheses resolved without look-ahead; missing outcomes reported, cross-view evidence intact; comparison and forecast benchmarks published with limitations |

Prioritize G1 and G2 as a vertical slice, not dozens of connectors or a hosted dashboard. Do not use the existing document count or a model confidence badge as a release criterion.

Suggested commands (proposed interfaces, not current commands):

```bash
moat watch add --entity cedar-example --policy watch.yaml
moat watch run --entity cedar-example --dry-run
moat capture --entity cedar-example
moat update cedar-example --from-changes
moat review --entity cedar-example
moat resolve --hypothesis hypothesis-001
moat export --entity cedar-example --format json
```

The CLI-first contract can support an optional read-only local MCP interface and distinct accessible web UI later. A first dashboard would present Watchlist, Changes, Thesis, Sources and Review, with stable IDs/deep links and no separate factual store.

## 10. Evaluation: prove usefulness rather than promise prediction

Use a synthetic sequential capture fixture with document changes, copied reporting, a misleading disappearance, an outage, contradicted claims and a correction. Supplement it with public historical cases frozen as-of their observation date, plus prospective live runs.

| Metric/test | What to measure |
|---|---|
| Capture reliability | Successful permitted fetches / eligible scheduled fetches; explain blocked/skipped separately |
| Change precision and recall | True material changes detected / alerts and / labelled material changes; include normalization noise and delays |
| Evidence integrity | All material factual statements trace to retrieved evidence; evaluate semantic support on labelled samples, not just reference IDs |
| Independence | Correct common-origin grouping and disclosed interests |
| Contradiction | All material theses have a genuine executed falsification pass and documented results, or remain provisional |
| Freshness | As-of dates, source coverage gaps, last successful access and detection latency; no invented freshness |
| Forecast resolution | Report total registered/resolved/unresolved/withdrawn by window; evaluate event outcomes prospectively; calibration only if numeric probabilities actually introduced |
| Replay / recovery | Repeat identical captures, process after interruption, restore from export, preserve prior observation and correction semantics |
| Privacy and security | Adversarial retrieved prompts, blocked network targets, secret leakage, HTML safety, redaction and publication-gate fixtures |
| Operator utility and economics | Time to inspect sources, useful alerts / reviewed alerts, total collection/storage/model/review cost, noise versus baseline |

Hard release gates: zero broken evidence references, zero provenance-free material factual claims in the reviewed fixture, no automatic public publication, no unauthorized source accesses, and no silent loss of material counterevidence in any output. Other thresholds should be set against a labelled evaluation corpus before the release decision; do not invent performance data.

### 10.1 Benchmark proposal

Re-use the existing ElevenLabs September fixture as a historical regression baseline for strategy analysis, not as a current market finding. Select a public-company control with traceable disclosures and a bounded technology-company watchlist. A third case can be a synthetic dataset designed to test misleading correlations. Run a one-off general research workflow separately from the longitudinal system with matched time cutoff, source-access scope and budget. Have an independent reviewer compare material differences, source support, gaps, false positives and actionable next questions. If a commercial competitive-intelligence report is later made accessible, compare actual outputs with permission and disclose differences in coverage and freshness. Do not claim superiority before the trial.

## 11. Open economics and governance

The code can be open without pretending that operating it is free. Costs arise from retrieval, paid APIs, compute/model use, storage, monitoring cadence and human verification. Show per-run cost in supported currencies or usage units, separate measured costs from estimates, and allow a local no-paid-provider path. Never assume all providers offer equivalent access.

Maintain one authoritative record per state class:

* Moat Observer owns strategy observations, signal lifecycle and hypothesis resolutions.
* Capture store owns temporal source observations and raw/excerpt permissions.
* Claim Checker owns its audit method, verdicts and editorial ledger; it is not a subroutine that can be redefined by the strategy engine.
* StoryTeller and the dashboard consume safe projections.
* Hangar owns portfolio/lifecycle decisions; project work belongs in the appropriate local tracker after approval.

Open contribution should prioritize new source adapters with access constraints, synthetic evaluation fixtures, extraction/diff reliability, accessible projections and corrected methods. Propose review rules, vulnerability reporting and reproducible releases. Keep operator-owned data exportable; neither the proprietary model provider nor a hosted control plane is the sole authority.

## 12. Decisions to make before implementation

1. Confirm Moat Observer as the project home, this paper as a proposed extension of its existing design, and whether maintenance should resume under Hangar's current lifecycle.
2. Select a permitted three-source pilot and authorize the spending limit (default: fixture-only, no external paid calls until approved).
3. Decide local persistence and retention defaults, capture rights and permitted source policy. Confirm MIT notices and dependencies.
4. Approve the specific versioned interface between capture/change records, strategy observations and Claim Checker ledgers.
5. Assign independent reviewer and benchmark target. Choose whether output adapter work is early or deferred.

If approved, first create a repo-local implementation ticket for G0/G1 with tests and acceptance criteria; then implement and verify the narrow capture loop on a reviewable branch. No repo creation, commits, deployments, or source monitoring were authorized by this whitepaper request.

### Conclusion

Competitive intelligence should be cumulative, falsifiable and inspectable. Persistent observation is more valuable than repeatedly asking a model to summarize a company, and a dated trail of decisions is more valuable than a polished but unverifiable confidence score. The proposed system brings together existing open research methods and reporting foundations while making the missing retrieval and longitudinal layer explicit.

> A forecast is not intelligence simply because it arrived early. Intelligence is the evidence, the reasoning, the uncertainty, and the ability to check what happened next.

## Source and provenance register

Read 27 December 2026. Public product references describe supplier claims; repository links are directly inspected file content or repository metadata. GitHub main file reads are identified by blob SHA where useful; Moat Observer code/design files were read at commit 01f0b34a7a5c548d95e248b91a056c46355b89af. All references below were opened. No live source collection was run for this proposal.

1. ForesightIQ public product page, https://www.foresightiq.co/ — stated sources, reports and forecasts.
2. ForesightIQ public company intelligence report description, https://www.foresightiq.co/competitive-intelligence-report — stated report format.
3. ForesightIQ legal disclosures, https://www.foresightiq.co/privacy and https://www.foresightiq.co/terms — public-source processing, potential providers and AI limitations. Not evidence of proprietary implementation quality.
4. Moat Observer [mission](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/docs/00-mission.md), [existing whitepaper](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/docs/01-whitepaper.md), [system design](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/docs/02-design.md), [V1 specification](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/docs/03-spec.md).
5. Moat Observer [README](https://github.com/nickhilster/moat-observer/blob/main/README.md), blob 15049c41a2a143d016142b3903eb9b2a36906d66; [LICENSE](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/LICENSE).
6. Moat Observer [dogfood baseline and review](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/docs/04-elevenlabs-dogfood.md).
7. Moat Observer implementation: [CLI](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/src/moat_observer/cli.py), [pipeline](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/src/moat_observer/pipeline.py), [validation](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/src/moat_observer/validation.py), [paths](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/src/moat_observer/persistence/paths.py), [repository](https://github.com/nickhilster/moat-observer/blob/01f0b34a7a5c548d95e248b91a056c46355b89af/src/moat_observer/persistence/repository.py).
8. Moat Observer [observation model](https://github.com/nickhilster/moat-observer/blob/main/src/moat_observer/models/observation.py), blob 326ebf420348b3c1aa9b7279d6f624f9801fb620, and [strategy models](https://github.com/nickhilster/moat-observer/blob/main/src/moat_observer/models/strategy.py), blob f35bf446f10ae00d0cbd2c186927276879b24d11.
9. Claim Checker [Standard](https://github.com/nickhilster/claim-checker/blob/main/docs/STANDARD.md), v1.1.1, blob 03b40e1a64d8831d26bce77ca62c60f769a71d55; [agent instructions](https://github.com/nickhilster/claim-checker/blob/main/AGENTS.md), blob cfa450ecf768e970dd4c9291a3993f6f2ccd1178.
10. Claim Checker [ledger schema](https://github.com/nickhilster/claim-checker/blob/main/schema/ledger.schema.json), blob eedecce2d1a681d246dd73267740817dd162cb64.
11. Claim Checker [output contract](https://github.com/nickhilster/claim-checker/blob/main/docs/OUTPUT-CONTRACT.md), blob 62aee33e35a010f49e32bdccaac125da5a6fbaf3; [LICENSE](https://github.com/nickhilster/claim-checker/blob/main/LICENSE).
12. DyKnow [README](https://github.com/nickhilster/DyKnow/blob/main/README.md), blob da8f4e7ab4914a7d4cfb996c6f4533aa426e3c45.
13. StoryTeller [README](https://github.com/nickhilster/StoryTeller/blob/main/README.md), blob 45f3003b1ebc23d476b44acb000d3d8cfebde8ea; [AGENTS](https://github.com/nickhilster/StoryTeller/blob/main/AGENTS.md); [LICENSE](https://github.com/nickhilster/StoryTeller/blob/main/LICENSE).
14. AgentSurface [README](https://github.com/nickhilster/AgentSurface/blob/main/README.md); Provenance Lab [README](https://github.com/nickhilster/provenance-lab/blob/main/README.md).
15. Hangar [registry](https://github.com/nickhilster/hangar/blob/main/inventory/registry.json), [README](https://github.com/nickhilster/hangar/blob/main/README.md), [handoff](https://github.com/nickhilster/hangar/blob/main/HANDOFF.md); TeamBotics [repo initializer](https://github.com/nickhilster/Teambotics/blob/main/onboarding/teambotics-init.md).

**Review status:** unreviewed architectural discussion draft. Not a Claim Checker audit, a judgment of ForesightIQ, or proof of implemented monitoring. No source data was transferred to a new AI provider on the user's behalf. No changes were made to the inspected projects.
