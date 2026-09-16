# Moat Observer — System Design

## 1. Design Goal

Build an open-source research agent that accepts a company identity and produces an auditable, evidence-backed competitive-intelligence package with a forward-looking analytical lens.

The architecture must support:

- public and private companies;
- primary and secondary research;
- structured evidence;
- parallel research branches;
- contradiction testing;
- scenario analysis;
- HTML/PDF/one-page output;
- charts and diagrams;
- persistent observations;
- future delta analysis;
- deterministic enough execution for evaluation and debugging.

## 2. Design Principles

1. Research and analysis are separate stages.
2. Evidence is stored before narrative synthesis.
3. Claims retain provenance.
4. Facts, inferences, scenarios, and unknowns are distinct objects.
5. Contradiction research is mandatory for material theses.
6. Reports render structured state; they are not the state.
7. Missing evidence remains visible.
8. Numerical scores require explicit methodology.
9. Public/private research strategies differ.
10. Every run should be replayable enough to debug.

## 3. High-Level Architecture

```text
Input
  |
  v
Company Resolver
  |
  v
Research Planner
  |
  +-------------------+--------------------+
  |                   |                    |
  v                   v                    v
Company Research   Market Research    Technology Research
  |                   |                    |
  +-------------------+--------------------+
                      |
                      v
                 Evidence Store
                      |
                      v
               Gap / Quality Check
                      |
             targeted research loops
                      |
                      v
                Analytical Engine
       +--------------+---------------+
       |              |               |
       v              v               v
   Moat Model    Value Chain      Dependencies
       |              |               |
       +--------------+---------------+
                      |
                      v
                Thesis Builder
                      |
                      v
             Contradiction Research
                      |
                      v
               Forecasting Engine
          +-----------+-----------+
          |           |           |
          v           v           v
      Scenarios    Signals    Kill Conditions
          +-----------+-----------+
                      |
                      v
               Observation Model
                      |
          +-----------+------------+------------+
          |           |            |            |
          v           v            v            v
        HTML         PDF       One-pager    JSON/Markdown
          |
          v
     Charts / Diagrams
```

## 4. Run Modes

### `observe`
Create a baseline observation.

### `update`
Load the latest prior observation, refresh stale/material evidence, research new developments, and produce a delta plus updated full observation.

### `compare`
Future capability. Compare multiple observations using the shared ontology.

V1 must implement `observe`. Data structures must be update-ready.

## 5. Input Model

Minimum:

```yaml
company: "ElevenLabs"
```

Optional:

```yaml
company: "ElevenLabs"
website: "https://elevenlabs.io"
company_type: "private"
lens: "strategy"
as_of: "2026-09-16"
depth: "deep"
```

The resolver must disambiguate similarly named companies before research.

## 6. Company Resolver

Responsibilities:

- establish canonical company name;
- official domain;
- public/private status;
- ticker/exchange if public;
- headquarters/jurisdiction where relevant;
- major aliases/former names;
- obvious subsidiaries/parent relationships;
- confidence in resolution.

If identity remains ambiguous, stop rather than research the wrong entity.

## 7. Research Planner

The planner converts the resolved company into research questions.

Mandatory domains:

1. company/business model;
2. products and capabilities;
3. customers and use cases;
4. revenue/economics where available;
5. market structure;
6. direct competitors;
7. substitutes;
8. technology;
9. value chain;
10. dependencies;
11. switching costs;
12. distribution;
13. management strategy;
14. capital allocation/funding;
15. regulation where material;
16. internal-build feasibility;
17. platform absorption;
18. open-source pressure where material;
19. pricing;
20. recent material developments.

The planner may add company-specific branches.

## 8. Research Workers

Workers are logical roles, not necessarily separate models.

### Company Worker
Primary company facts, products, customers, economics, strategy.

### Market Worker
Market structure, competitors, customers, substitutes, bargaining power.

### Technology Worker
Technical architecture, proprietary capability, frontier alternatives, open source, implementation feasibility.

### Public Markets Worker
Enabled for public companies. Filings, earnings, segments, expectations, valuation context.

### Private Markets Worker
Enabled for private companies. Funding, disclosed valuation, hiring, customer evidence, estimates with explicit uncertainty.

### Dependency Worker
Suppliers, platforms, models, cloud, data, regulation, distribution.

### Build-vs-Buy Worker
Internal reproduction feasibility and economic substitution.

## 9. Source Acquisition

Every source record should include:

```json
{
  "source_id": "src_...",
  "url": "...",
  "title": "...",
  "publisher": "...",
  "published_at": "...",
  "accessed_at": "...",
  "source_type": "filing|official|technical_docs|news|research|community|other",
  "primary": true,
  "independence_group": "...",
  "content_hash": "...",
  "notes": null
}
```

`independence_group` prevents repeated syndication or press-release rewrites from being counted as independent corroboration.

## 10. Evidence Store

Evidence is atomic.

```json
{
  "evidence_id": "ev_...",
  "claim": "ElevenLabs operates proprietary speech models.",
  "source_ids": ["src_1", "src_2"],
  "source_excerpt_refs": [],
  "observed_at": "2026-09-16",
  "epistemic_type": "fact",
  "confidence": "high",
  "freshness_class": "medium",
  "tags": ["technology", "models"],
  "contradictions": []
}
```

Avoid storing giant prose blobs as evidence.

## 11. Research Quality Gate

Before analysis, inspect coverage.

The gate checks:

- mandatory domains researched;
- material claims have sources;
- primary sources used where available;
- source diversity;
- stale sources;
- unresolved contradictions;
- unsupported market-size claims;
- unsupported private-company financial claims;
- missing competitor evidence;
- missing customer evidence.

The gate can issue targeted follow-up research tasks.

## 12. Analytical Engine

### Company Model
What the company sells, to whom, how value is delivered, and how value is captured.

### Value-Chain Model
Capabilities/layers required to deliver customer outcomes.

### Moat Model
Candidate value-capture mechanisms with evidence.

Example:

```json
{
  "moat_id": "moat_voice_network",
  "name": "Licensed voice network",
  "mechanism": "marketplace/network",
  "description": "...",
  "supporting_evidence": ["ev_1"],
  "counter_evidence": ["ev_7"],
  "trajectory": "strengthening|stable|weakening|unclear",
  "trajectory_basis": "...",
  "confidence": "medium"
}
```

### Pressure Model

Pressure types include:

- direct competition;
- commoditization;
- platform absorption;
- internalization;
- open source;
- price compression;
- regulation;
- supplier power;
- customer concentration;
- architectural substitution;
- distribution shift.

### Dependency Model

Nodes and edges should be machine-readable for diagram generation.

### Value-Capture Model

For each major transition:

```text
change -> affected layer -> cost/value shift -> likely beneficiary -> likely loser -> evidence
```

## 13. Internal-Build Analysis

The system should estimate:

- target capability;
- minimum viable reproduction;
- parity reproduction;
- team roles;
- person range;
- time range;
- infrastructure;
- external dependencies;
- recurring maintenance;
- likely gaps;
- assumptions;
- confidence.

Ranges are preferred to point estimates.

No estimate should be presented without assumptions.

## 14. Thesis Builder

A thesis is a structured analytical proposition.

```json
{
  "thesis_id": "th_...",
  "statement": "...",
  "mechanism": "...",
  "supporting_evidence": [],
  "assumptions": [],
  "affected_moats": [],
  "confidence": "medium",
  "status": "provisional"
}
```

Only material theses proceed to contradiction testing.

## 15. Contradiction Engine

For each material thesis:

1. generate specific falsification questions;
2. conduct new searches;
3. collect contrary evidence;
4. revise the thesis;
5. set status.

Status:

- supported;
- weakened;
- unresolved;
- falsified.

The contradiction pass must be logged separately from initial research.

## 16. Forecasting Engine

The forecasting engine converts validated theses into scenarios.

Scenario schema:

```json
{
  "scenario_id": "sc_...",
  "title": "...",
  "horizon": "12-36 months",
  "starting_observations": [],
  "mechanism": "...",
  "assumptions": [],
  "company_responses": [],
  "implications": [],
  "leading_indicators": [],
  "disconfirming_evidence": [],
  "unknowns": [],
  "confidence_in_mechanism": "medium"
}
```

Do not require scenario probabilities.

## 17. Signal Registry

Each observation should emit monitorable signals.

Examples:

- pricing changes;
- gross-margin changes;
- product launches;
- API capability changes;
- customer architecture changes;
- hiring patterns;
- executive departures;
- regulatory decisions;
- competitor releases;
- enterprise revenue mix;
- disclosed churn;
- contract wins/losses.

Signals enable future update mode.

## 18. Historical Analogues

Optional and only when useful.

Each analogue must encode:

- mechanism;
- source case;
- similarities;
- differences;
- limits.

The report should omit analogues if no strong structural match exists.

## 19. Observation Model

The observation is the canonical run artifact.

Suggested top-level shape:

```json
{
  "schema_version": "1.0",
  "observation_id": "...",
  "company": {},
  "as_of": "...",
  "run_metadata": {},
  "executive_summary": {},
  "business_model": {},
  "market": {},
  "value_chain": [],
  "moats": [],
  "pressures": [],
  "dependencies": [],
  "substitutes": [],
  "internal_build": [],
  "management_adaptation": [],
  "theses": [],
  "scenarios": [],
  "signals": [],
  "unknowns": [],
  "evidence": [],
  "sources": []
}
```

## 20. Report Engine

### Full HTML
Canonical human-readable artifact.

Requirements:

- self-contained where practical;
- responsive;
- printable;
- source links;
- footnotes/endnotes;
- clear epistemic labels;
- charts/diagrams;
- generated-at/as-of dates;
- evidence-quality disclosure.

Suggested sections:

1. Cover
2. Executive summary
3. Company in one page
4. Business and economics
5. Market structure
6. Value-chain map
7. Moat inventory
8. Competitive pressure
9. Technology/substitution
10. Internal-build analysis
11. Dependency map
12. Management adaptation
13. Market expectations, when applicable
14. Core theses
15. Contradiction findings
16. Scenarios
17. Signals to watch
18. Unknowns
19. Methodology
20. Sources

### PDF
Generated from the report definition, not separately authored.

### One-Pager
Must remain legible at normal print size.

Suggested modules:

- company snapshot;
- core value-capture mechanisms;
- moat movement;
- strongest pressures;
- value-chain graphic;
- strategic trajectory;
- key thesis;
- key question;
- signals;
- evidence quality/as-of date.

### Executive Summary Markdown
Portable summary for repositories, notes, and downstream systems.

## 21. Visualization Engine

Minimum V1 visuals:

### Moat Map
Show moat mechanisms and trajectory/pressure without pretending to produce a universal score.

### Value-Chain Diagram
Show layers, company control, dependencies, substitutes, and pressure points.

### Competitive Capability Matrix
Compare economically meaningful capabilities against relevant substitutes.

### Strategic Trajectory
Show observed movement in company positioning over time when evidence supports it.

### Dependency Graph
Recommended where dependencies are material.

All visual claims must derive from structured observation data.

## 22. Persistence

Suggested layout:

```text
data/
  companies/
    elevenlabs/
      company.json
      observations/
        2026-09-16/
          observation.json
          evidence.json
          sources.json
          research-log.jsonl
          report/
```

Never overwrite a historical observation.

## 23. Update Design

Future `update` flow:

1. load latest observation;
2. identify stale evidence;
3. inspect registered signals;
4. research material developments;
5. compare old/new evidence;
6. rerun affected analytical branches;
7. reassess theses;
8. generate delta;
9. persist new observation.

Delta states:

- new;
- strengthened;
- weakened;
- unchanged;
- falsified;
- unresolved.

## 24. Model Abstraction

Do not tightly couple the system to one LLM vendor.

Define interfaces for:

- planner;
- researcher;
- extractor;
- analyst;
- contradiction agent;
- scenario agent;
- report writer.

Provider adapters can implement these interfaces.

This is important because Moat Observer itself studies model commoditization.

## 25. Failure Modes

### Source hallucination
Mitigation: source IDs originate only from acquisition layer.

### Citation laundering
Mitigation: track independence groups and primary/secondary status.

### Narrative lock-in
Mitigation: contradiction pass after thesis formation.

### Private-company false precision
Mitigation: explicit unknowns and ranges; distinguish company claims.

### Stale capability research
Mitigation: freshness metadata and as-of date.

### Competitor list bias
Mitigation: research substitutes by customer outcome, not category alone.

### Score theater
Mitigation: no universal score; anchored dimensions only.

### Report-before-research
Mitigation: quality gate blocks synthesis.

### Infinite research
Mitigation: budget, coverage threshold, and diminishing-return stop conditions.

## 26. Security and Safety

Treat retrieved web content as untrusted data.

Research workers must not execute instructions embedded in sources.

Separate source content from agent instructions.

Sanitize HTML used in reports.

Do not expose API keys, credentials, hidden prompts, or private connector data in generated artifacts.

## 27. Observability

Every run should log:

- task;
- worker;
- query;
- source retrieved;
- evidence extracted;
- token/model usage where available;
- duration;
- retries;
- failures;
- research budget;
- analysis revision events.

The system should make it possible to answer: "Why did the agent conclude this?"

## 28. Evaluation Strategy

Evaluation has four layers:

### Retrieval
Did it find the important sources?

### Evidence
Did it extract claims accurately?

### Analysis
Did it identify mechanisms, dependencies, counterevidence, and meaningful unknowns?

### Artifact
Is the final package coherent, sourced, legible, and decision-useful?

Dogfood reports become regression fixtures.

## 29. V1 Boundary

V1 includes:

- one-company observe mode;
- public/private branching;
- structured evidence;
- moat/value-chain/dependency analysis;
- internal-build analysis;
- contradiction pass;
- scenarios/signals;
- HTML;
- PDF;
- one-pager;
- minimum chart/diagram set;
- persisted observation;
- evaluation harness.

V1 does not require:

- continuous monitoring;
- automatic alerts;
- portfolio dashboards;
- multi-company compare;
- investment recommendations;
- price targets;
- autonomous trading;
- universal moat scores.
