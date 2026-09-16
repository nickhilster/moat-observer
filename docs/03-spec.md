# Moat Observer — V1 Specification

## 1. Objective

Implement a CLI-first open-source agent that accepts a company and generates a complete, sourced competitive-intelligence research package.

Primary command:

```bash
moat observe "ElevenLabs"
```

Expected output:

```text
output/
  elevenlabs/
    2026-09-16/
      report.html
      report.pdf
      one-pager.pdf
      executive-summary.md
      observation.json
      evidence.json
      sources.json
      research-log.jsonl
      charts/
      diagrams/
```

## 2. Recommended Implementation Shape

Language: Python 3.12+

Suggested categories of dependencies, with exact libraries left to implementation choice:

- typed schemas / validation;
- async HTTP;
- search/provider adapters;
- HTML parsing;
- LLM provider SDKs;
- templating;
- chart generation;
- diagram generation;
- HTML-to-PDF rendering;
- CLI framework;
- testing.

Do not make the core domain model depend on a particular LLM provider.

## 3. Proposed Repository Structure

```text
moat-observer/
├── README.md
├── LICENSE
├── pyproject.toml
├── .env.example
├── docs/
│   ├── 00-mission.md
│   ├── 01-whitepaper.md
│   ├── 02-design.md
│   └── 03-spec.md
├── src/moat_observer/
│   ├── cli.py
│   ├── config.py
│   ├── models/
│   │   ├── company.py
│   │   ├── source.py
│   │   ├── evidence.py
│   │   ├── moat.py
│   │   ├── pressure.py
│   │   ├── dependency.py
│   │   ├── thesis.py
│   │   ├── scenario.py
│   │   └── observation.py
│   ├── providers/
│   │   ├── llm/
│   │   ├── search/
│   │   └── fetch/
│   ├── research/
│   │   ├── resolver.py
│   │   ├── planner.py
│   │   ├── orchestrator.py
│   │   ├── company.py
│   │   ├── market.py
│   │   ├── technology.py
│   │   ├── public_markets.py
│   │   ├── private_markets.py
│   │   ├── dependencies.py
│   │   └── build_vs_buy.py
│   ├── evidence/
│   │   ├── extractor.py
│   │   ├── store.py
│   │   ├── dedupe.py
│   │   └── quality.py
│   ├── analysis/
│   │   ├── company_model.py
│   │   ├── value_chain.py
│   │   ├── moats.py
│   │   ├── pressures.py
│   │   ├── dependencies.py
│   │   ├── value_capture.py
│   │   ├── theses.py
│   │   ├── contradiction.py
│   │   └── forecasting.py
│   ├── reports/
│   │   ├── compiler.py
│   │   ├── html.py
│   │   ├── pdf.py
│   │   ├── one_pager.py
│   │   ├── markdown.py
│   │   ├── charts.py
│   │   ├── diagrams.py
│   │   └── templates/
│   ├── persistence/
│   │   ├── repository.py
│   │   └── paths.py
│   └── evals/
│       ├── runner.py
│       ├── rubric.py
│       └── fixtures/
└── tests/
```

## 4. CLI

### Baseline

```bash
moat observe COMPANY
```

Options:

```text
--website URL
--type public|private|auto
--ticker TICKER
--lens general|investor|strategy|founder|employee|customer
--depth standard|deep
--as-of YYYY-MM-DD
--output PATH
--model MODEL_ALIAS
--research-budget N
--no-pdf
--no-one-pager
--debug
```

### Inspect

```bash
moat inspect PATH_TO_OBSERVATION
```

Print summary, validation errors, source count, evidence count, unknowns, and artifact paths.

### Validate

```bash
moat validate PATH_TO_OBSERVATION
```

Validate schema and report integrity.

Future:

```bash
moat update COMPANY
moat compare COMPANY...
```

## 5. Configuration

Environment variables should support provider credentials without committing secrets.

Example:

```text
MOAT_LLM_PROVIDER=
MOAT_LLM_API_KEY=
MOAT_SEARCH_PROVIDER=
MOAT_SEARCH_API_KEY=
MOAT_DEFAULT_MODEL=
MOAT_OUTPUT_DIR=
```

Provider-specific keys may also be supported.

`.env.example` contains names only.

## 6. Core Enums

```python
EpistemicType = Fact | Inference | Scenario | Unknown
Confidence = Low | Medium | High
Trajectory = Strengthening | Stable | Weakening | Unclear
ThesisStatus = Provisional | Supported | Weakened | Unresolved | Falsified
CompanyType = Public | Private
FreshnessClass = Short | Medium | Durable | Variable
```

Avoid numeric confidence unless methodology is added later.

## 7. Company Schema

Required fields:

```json
{
  "canonical_name": "ElevenLabs",
  "slug": "elevenlabs",
  "official_domain": "elevenlabs.io",
  "company_type": "private",
  "ticker": null,
  "exchange": null,
  "aliases": [],
  "resolution_confidence": "high"
}
```

## 8. Source Schema

Required:

```json
{
  "source_id": "src_001",
  "url": "...",
  "title": "...",
  "publisher": "...",
  "published_at": null,
  "accessed_at": "...",
  "source_type": "official",
  "primary": true,
  "independence_group": "elevenlabs-series-d-announcement",
  "content_hash": "...",
  "retrieval_method": "...",
  "status": "ok"
}
```

## 9. Evidence Schema

```json
{
  "evidence_id": "ev_001",
  "statement": "...",
  "source_ids": ["src_001"],
  "locator": "...",
  "observed_at": "...",
  "epistemic_type": "fact",
  "confidence": "high",
  "freshness_class": "short",
  "tags": [],
  "notes": null
}
```

Rules:

- fact evidence must cite at least one source;
- generated inference cannot masquerade as evidence;
- exact quotations should be short and clearly marked;
- source locator should permit human verification where possible.

## 10. Research Plan Schema

```json
{
  "questions": [
    {
      "id": "rq_001",
      "domain": "technology",
      "question": "Which core models does the company operate itself?",
      "priority": "high",
      "preferred_source_types": ["technical_docs", "official", "research"],
      "status": "pending"
    }
  ]
}
```

## 11. Required Research Coverage

A completed deep run must address:

- identity;
- business model;
- products;
- customer outcomes;
- customer segments;
- economics/financials to available level;
- market structure;
- competitors;
- substitutes;
- pricing;
- technology;
- value chain;
- candidate moats;
- dependencies;
- switching costs;
- distribution;
- platform absorption;
- internal build;
- management adaptation;
- capital/funding;
- recent developments;
- regulation if material;
- counterevidence;
- forward scenarios;
- signals;
- unknowns.

A section may conclude "insufficient evidence."

## 12. Search Strategy

For each research question:

1. seek primary source;
2. seek independent corroboration where material;
3. seek contrary evidence when claim is strategically important;
4. record failed/blocked searches when they create a meaningful evidence gap.

Do not infer source independence from different URLs alone.

## 13. Research Budget

The orchestrator must enforce a configurable budget.

Budget units can initially be provider calls.

Default deep-run behavior should allow targeted follow-up after quality gate and contradiction pass.

Stop conditions:

- required coverage reached;
- major claims adequately sourced;
- additional retrieval produces diminishing novel evidence;
- budget exhausted.

If budget is exhausted, mark affected unknowns.

## 14. Public Company Branch

When public:

Prioritize:

- latest annual filing;
- latest quarterly filings;
- recent earnings calls;
- investor presentations;
- material current reports;
- segment reporting;
- management guidance;
- disclosed risk factors;
- relevant market expectations.

Record reporting period for every financial metric.

Do not mix periods without labels.

## 15. Private Company Branch

When private:

Research:

- official disclosures;
- funding rounds;
- disclosed valuation;
- investors;
- pricing;
- customer announcements;
- case studies;
- technical documentation;
- hiring;
- partnerships;
- credible independent reporting.

Never convert estimated revenue/headcount/valuation into fact.

Company-provided growth metrics remain attributed claims unless independently verified.

## 16. Value Chain Schema

```json
{
  "layers": [
    {
      "id": "vc_01",
      "name": "Speech generation",
      "description": "...",
      "company_control": "high",
      "value_capture_role": "...",
      "dependencies": [],
      "substitutes": [],
      "pressures": []
    }
  ],
  "edges": []
}
```

Qualitative labels must have report-visible definitions.

## 17. Moat Schema

```json
{
  "moat_id": "moat_01",
  "name": "...",
  "mechanism": "technology|data|network|distribution|switching_cost|scale|brand|regulatory|infrastructure|relationship|cost|ecosystem|other",
  "description": "...",
  "supporting_evidence_ids": [],
  "counter_evidence_ids": [],
  "affected_value_chain_layers": [],
  "trajectory": "unclear",
  "trajectory_reason": "...",
  "confidence": "medium",
  "unknowns": []
}
```

A moat with no supporting evidence cannot be reported as established.

## 18. Pressure Schema

```json
{
  "pressure_id": "pr_01",
  "name": "...",
  "type": "direct_competition|commoditization|platform_absorption|internalization|open_source|price_compression|regulation|supplier_power|customer_power|architectural_substitution|distribution_shift|other",
  "mechanism": "...",
  "affected_moat_ids": [],
  "evidence_ids": [],
  "trajectory": "strengthening",
  "confidence": "medium"
}
```

## 19. Dependency Schema

```json
{
  "dependency_id": "dep_01",
  "name": "...",
  "category": "...",
  "provider_or_actor": "...",
  "criticality": "low|medium|high",
  "substitutability": "low|medium|high|unknown",
  "evidence_ids": [],
  "strategic_risk": "..."
}
```

## 20. Internal-Build Schema

```json
{
  "capability": "...",
  "target_level": "minimum_viable|commercially_adequate|parity",
  "team_range": {"min": 0, "max": 0},
  "time_months_range": {"min": 0, "max": 0},
  "capital_notes": "...",
  "infrastructure": [],
  "dependencies": [],
  "maintenance_burden": "...",
  "remaining_gap": "...",
  "assumptions": [],
  "evidence_ids": [],
  "confidence": "low"
}
```

If evidence cannot support numeric ranges, use null ranges and qualitative analysis.

## 21. Thesis Schema

```json
{
  "thesis_id": "th_01",
  "statement": "...",
  "mechanism": "...",
  "supporting_evidence_ids": [],
  "counter_evidence_ids": [],
  "assumptions": [],
  "affected_moat_ids": [],
  "status": "supported",
  "confidence": "medium",
  "contradiction_queries": []
}
```

## 22. Contradiction Pass Acceptance Rule

Every thesis included in the executive summary must:

- have at least one explicit falsification question;
- receive a contradiction research pass;
- record whether counterevidence was found;
- be revised after that pass if necessary.

No exceptions in deep mode.

## 23. Scenario Schema

```json
{
  "scenario_id": "sc_01",
  "title": "...",
  "horizon": "...",
  "description": "...",
  "starting_evidence_ids": [],
  "mechanism": "...",
  "assumptions": [],
  "company_response_options": [],
  "implications": [],
  "leading_indicator_ids": [],
  "disconfirming_evidence": [],
  "unknowns": [],
  "confidence_in_mechanism": "medium"
}
```

Do not output arbitrary probabilities.

## 24. Signal Schema

```json
{
  "signal_id": "sig_01",
  "name": "...",
  "why_it_matters": "...",
  "what_to_watch": "...",
  "source_targets": [],
  "related_thesis_ids": [],
  "cadence_hint": "event|weekly|monthly|quarterly|annual"
}
```

V1 records signals but does not monitor them automatically.

## 25. Observation Schema

`observation.json` is the canonical artifact.

It must include:

- schema version;
- observation ID;
- company;
- as-of;
- generated-at;
- config/run metadata;
- research coverage;
- business model;
- market;
- value chain;
- moats;
- pressures;
- dependencies;
- substitutes;
- internal-build analyses;
- management adaptation;
- theses;
- contradiction results;
- scenarios;
- signals;
- unknowns;
- evidence IDs;
- source IDs;
- artifact manifest.

## 26. Report Requirements

### `report.html`

Must:

- open locally without application server;
- have navigation/table of contents;
- show as-of and generated dates;
- include clickable source references;
- visually distinguish Fact / Inference / Scenario / Unknown;
- include required charts/diagrams;
- include methodology;
- include evidence limitations;
- print cleanly;
- avoid horizontal overflow at desktop and print widths.

### `report.pdf`

Must:

- be generated from the same content model;
- have selectable text;
- have working or printed source references;
- avoid clipped charts;
- contain page numbers;
- have readable typography.

### `one-pager.pdf`

Must:

- be exactly one page;
- be readable at 100% scale;
- contain no body text below a configured minimum font size;
- communicate company, moats, pressures, trajectory, key thesis/question, signals, as-of date, and evidence quality;
- avoid dense source lists; use compact references or a report pointer.

### `executive-summary.md`

Must:

- stand alone;
- include key findings;
- include source links/references;
- distinguish inference from fact;
- link to artifacts using relative paths where applicable.

## 27. Required V1 Visuals

Generate at least:

1. `moat-map`
2. `value-chain`
3. `competitive-capability-matrix`
4. `strategic-trajectory` when longitudinal or historical evidence supports it; otherwise replace with `dependency-map`.

Each visual must be generated from observation data, not independent prose.

## 28. Citation Integrity

Before artifact completion, validate:

- every cited source ID exists;
- every evidence source ID exists;
- every executive-summary factual claim maps to evidence;
- no report URL was invented;
- duplicate sources are not presented as independent corroboration;
- private-company estimates are labeled.

Failure should block "complete" status.

## 29. Research Log

Append JSONL events:

```json
{"event":"query","worker":"technology","query":"...","ts":"..."}
{"event":"source","source_id":"src_001","ts":"..."}
{"event":"evidence","evidence_id":"ev_001","ts":"..."}
{"event":"thesis_revision","thesis_id":"th_01","ts":"..."}
```

Logs should avoid storing secrets.

## 30. Artifact Manifest

Observation includes:

```json
{
  "artifacts": [
    {"type":"html","path":"report.html"},
    {"type":"pdf","path":"report.pdf"},
    {"type":"one_pager","path":"one-pager.pdf"},
    {"type":"markdown","path":"executive-summary.md"}
  ]
}
```

## 31. Evals

### Dogfood Fixture A: Private Company

Initial target: ElevenLabs.

Minimum expected research dimensions:

- proprietary model capability;
- speech/audio product stack;
- pricing;
- voice/network assets;
- enterprise/agent strategy;
- frontier-model substitution;
- platform absorption;
- build-vs-buy;
- funding/valuation with date;
- management adaptation;
- evidence limitations caused by private status.

Do not hard-code expected conclusions.

### Dogfood Fixture B: Public Company

Select a non-pure-play generative-model company before implementation testing.

Fixture should define expected source classes and analytical dimensions, not expected bullish/bearish conclusions.

## 32. Evaluation Rubric

Score the system, not the company.

Suggested rubric, 0–4 per dimension:

- identity resolution;
- primary-source coverage;
- source diversity;
- factual accuracy;
- citation integrity;
- market understanding;
- value-chain decomposition;
- moat mechanism quality;
- substitution analysis;
- dependency analysis;
- internal-build reasoning;
- contradiction quality;
- scenario discipline;
- uncertainty handling;
- visual usefulness;
- one-pager usefulness;
- report coherence;
- reproducibility.

A rubric score is allowed because it evaluates agent performance, not company quality.

## 33. Tests

### Unit

- schema validation;
- source deduplication;
- independence grouping;
- freshness calculation;
- path generation;
- citation validation;
- report section completeness.

### Integration

- resolver -> planner;
- research -> evidence;
- evidence -> analysis;
- thesis -> contradiction;
- observation -> HTML;
- HTML -> PDF;
- observation -> one-pager.

### Regression

Run dogfood fixtures after meaningful model/prompt/architecture changes.

Compare:

- required-source retrieval;
- critical evidence retention;
- unsupported-claim count;
- citation failures;
- rubric dimensions;
- artifact rendering.

## 34. Definition of Done — V1

V1 is complete when:

1. `moat observe COMPANY` works end-to-end.
2. Company identity is resolved and persisted.
3. Public/private branch is selected correctly.
4. Research covers mandatory domains or explicitly records gaps.
5. Evidence is atomic, sourced, and persisted.
6. Analysis produces value chain, moats, pressures, dependencies, and internal-build analysis.
7. Material theses receive contradiction research.
8. Scenarios contain assumptions, signals, and disconfirming evidence.
9. No universal company/moat score is emitted.
10. HTML report renders correctly.
11. Full PDF renders correctly.
12. One-pager is exactly one readable page.
13. Required visuals are present.
14. Citation-integrity validation passes.
15. Observation JSON validates against schema.
16. Research log exists.
17. ElevenLabs dogfood run is manually reviewed.
18. Public-company dogfood run is manually reviewed.
19. Both fixtures are added to regression evaluation.
20. Methodology changes discovered during dogfood are reconciled back into docs and schemas.

## 35. Build Sequence

### Phase 1 — Skeleton
- repo/package;
- config;
- CLI;
- schemas;
- persistence;
- provider interfaces.

### Phase 2 — Research
- resolver;
- planner;
- search/fetch adapters;
- workers;
- source/evidence store;
- quality gate.

### Phase 3 — Analysis
- business model;
- value chain;
- moats;
- pressures;
- dependencies;
- build-vs-buy;
- theses.

### Phase 4 — Epistemic Control
- contradiction engine;
- unknown handling;
- confidence/freshness;
- scenario engine;
- signal registry.

### Phase 5 — Artifacts
- HTML;
- charts;
- diagrams;
- PDF;
- one-pager;
- Markdown summary;
- citation validator.

### Phase 6 — Dogfood
- ElevenLabs;
- manually review;
- fix methodology;
- choose/run public company;
- manually review;
- fix methodology;
- freeze V1 eval fixtures.

## 36. First IDE Task

Implement only Phase 1 first.

Acceptance:

```bash
moat observe "ElevenLabs" --dry-run
```

should:

1. parse CLI input;
2. create a run ID;
3. instantiate validated placeholder schemas;
4. create the intended observation directory;
5. write config/run metadata;
6. print the planned pipeline stages;
7. make zero external research calls.

Do not begin agent prompts or report styling until the domain schemas and persistence model are stable.
