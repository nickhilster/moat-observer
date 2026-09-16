# Moat Observer — White Paper

## Abstract

Moat Observer is an open-source research and analysis agent for longitudinal competitive intelligence. It builds an evidence-backed model of a company, decomposes its sources of value creation and capture, identifies competitive advantages and dependencies, studies forces that may strengthen or erode them, and constructs conditional scenarios about how the company's position may evolve.

The system is designed around a simple premise: a company's current capabilities are less informative than the mechanisms that allow it to capture value and the rate at which those mechanisms are changing.

Moat Observer therefore treats competitive advantage as a dynamic system rather than a static label.

## 1. The Analytical Problem

Company research commonly fails in one of several ways.

First, descriptive research can be accurate but strategically shallow. Knowing products, revenue, funding, competitors, and management does not by itself explain durability.

Second, narrative analysis can be strategically interesting but weakly grounded. A compelling story about disruption is easy to construct after selecting convenient evidence.

Third, point-in-time analysis decays rapidly. This is increasingly problematic in markets affected by foundation models, software commoditization, platform bundling, open source, and rapidly falling implementation costs.

Fourth, conventional category boundaries can hide substitution. A competitor does not need to look like the company it threatens. A platform may absorb a standalone capability. A customer may internalize what it previously purchased. A new technical architecture may remove an entire layer of the value chain.

Moat Observer addresses these problems by combining evidence collection, market structure, value-chain analysis, competitive strategy, technical substitution analysis, economics, contradiction testing, and conditional forecasting.

## 2. Unit of Analysis: Value Capture

The central unit is not the product. It is the mechanism through which the company captures economic value.

A company may create or capture value through:

- proprietary technology;
- proprietary or privileged data;
- scale economies;
- network effects;
- distribution;
- brand and trust;
- switching costs;
- workflow integration;
- regulation or licensing;
- physical infrastructure;
- supply control;
- customer relationships;
- ecosystem position;
- cost advantage;
- talent or organizational capability;
- intellectual property;
- marketplace liquidity;
- bundling;
- contractual structure.

These mechanisms are hypotheses to investigate, not boxes to automatically check.

## 3. Value-Chain Decomposition

The agent decomposes the company into economically meaningful capabilities and dependencies.

For a hypothetical voice company, the chain might include:

data -> model training -> speech generation -> voice identity -> orchestration -> telephony -> workflow integration -> customer outcome

Each layer is evaluated independently.

This prevents a common analytical error: concluding that because one capability is commoditizing, the entire company is commoditizing.

The reverse error is equally important. A company may possess impressive proprietary technology while a platform shift makes that technology economically irrelevant.

## 4. Value-Chain Compression

Value-chain compression occurs when technological or organizational change reduces the number, cost, complexity, or importance of layers required to produce an outcome.

Examples include:

- five software vendors becoming one integrated platform;
- an outsourced workflow becoming internally reproducible;
- a specialist API becoming a native foundation-model capability;
- a multi-person operational process becoming an agent workflow;
- expensive proprietary infrastructure becoming an open-source commodity.

Moat Observer asks four questions:

1. Which layers are compressing?
2. What mechanism is causing the compression?
3. Who loses bargaining power?
4. Who captures the resulting economic surplus?

Compression does not automatically harm incumbents. An incumbent may capture the savings, bundle the new capability, or relocate its moat upward or downward in the stack.

## 5. Substitution and Platform Absorption

Traditional competitor analysis focuses on companies selling similar products. Moat Observer broadens substitution into several classes:

### Direct substitution
A competitor offers substantially the same outcome.

### Architectural substitution
A different technical architecture solves the problem without requiring the incumbent's layer.

### Internalization
Customers can economically reproduce enough of the capability internally.

### Platform absorption
A larger platform makes the capability native or bundles it into a broader product.

### Open-source commoditization
Open implementations reduce scarcity, price, or switching friction.

### Behavioral substitution
Customers change workflow such that the original product becomes less necessary.

The agent should identify the mechanism, current evidence, adoption barriers, and likely value-capture consequences for each material substitute.

## 6. The Internal-Build Test

A recurring analytical question is:

> What would it take for a capable customer, platform, or competitor to reproduce enough of this company's delivered value that purchasing the product becomes optional?

The test estimates, where evidence permits:

- team composition;
- engineering effort;
- time;
- infrastructure;
- data requirements;
- capital;
- operational complexity;
- maintenance burden;
- regulatory constraints;
- quality gap;
- opportunity cost.

The result is not false precision. Estimates should be ranges with assumptions and confidence.

The internal-build test is especially important when general-purpose models and infrastructure make specialized capabilities easier to reproduce.

## 7. Dependency Analysis

A moat can appear strong while depending on infrastructure controlled by another actor.

Moat Observer maps dependencies including:

- cloud and compute providers;
- foundation-model providers;
- distribution platforms;
- app stores;
- payment networks;
- suppliers;
- manufacturing partners;
- critical customers;
- data licensors;
- regulatory regimes;
- labor and talent pools;
- capital markets;
- standards and protocols.

Dependencies are evaluated for concentration, substitutability, bargaining power, and potential strategic conflict.

The result should include a dependency graph.

## 8. Management Adaptation

Moats migrate.

A company facing commoditization in one layer may move:

- upward into workflow;
- downward into infrastructure;
- sideways into adjacent products;
- toward distribution;
- toward proprietary data;
- toward marketplaces;
- toward enterprise integration;
- toward regulated or operational complexity.

Moat Observer distinguishes:

1. management statements;
2. product and capital-allocation actions;
3. observed customer adoption;
4. demonstrated economic contribution.

This prevents strategic announcements from being treated as completed strategic transitions.

## 9. Market Expectations

For public companies, operational quality and investment attractiveness are not the same question.

Where data is available, Moat Observer should distinguish:

- observed company performance;
- consensus or market expectations;
- valuation assumptions;
- plausible expectation gaps.

The system should not automatically convert this analysis into a buy/sell recommendation or price target.

For private companies, analogous expectation signals may include valuation, funding terms, investor narratives, hiring intensity, and growth claims, with appropriate caution regarding incomplete disclosure.

## 10. Epistemic Model

Every material analytical object should carry an epistemic type.

### Fact
Directly supported by cited evidence.

### Inference
A conclusion derived from one or more facts. The reasoning chain must be inspectable.

### Scenario
A plausible future state conditional on explicit assumptions.

### Unknown
A material question the research could not resolve.

Confidence and freshness are separate from epistemic type.

A fact can be stale.
An inference can be high-confidence.
A scenario can be plausible without being probable.
An unknown should not silently disappear from the final report.

## 11. Forecasting Framework

Moat Observer forecasts through mechanisms and conditions.

A scenario contains:

- starting observations;
- causal mechanism;
- affected value-capture mechanism;
- assumptions;
- potential company response;
- expected consequences if the mechanism continues;
- leading indicators;
- disconfirming evidence;
- time horizon;
- confidence in the underlying mechanism;
- unresolved variables.

The system should prefer multiple coherent scenarios where uncertainty is material.

It should avoid presenting scenario probabilities unless a defensible quantitative method and suitable data exist.

## 12. Contradiction Engine

Narrative coherence is dangerous.

After forming material theses, Moat Observer performs a separate contradiction pass designed to invalidate them.

If the emerging thesis is "switching costs are high," the contradiction pass might search for:

- rapid customer migrations;
- low implementation times;
- churn;
- multi-homing;
- pricing pressure;
- customer complaints;
- competitor wins;
- evidence that integration is standardized.

The contradiction pass should not merely generate hypothetical objections. It must conduct new research targeted at finding contrary evidence.

Each major thesis can end in one of four states:

- supported;
- weakened;
- unresolved;
- falsified.

## 13. Historical Analogues

Historical analogues may improve scenario reasoning when selected by structural mechanism rather than superficial resemblance.

An analogue record should state:

- historical transition;
- relevant mechanism;
- similarities;
- differences;
- limits of analogy.

"Company X is the next Kodak" is not analysis.

## 14. Longitudinal Observation

The first run creates a baseline observation.

Future runs compare against that baseline.

The primary questions become:

- What materially changed?
- Which previous facts are stale?
- Which theses gained support?
- Which weakened?
- Which were falsified?
- What new pressures emerged?
- What strategic responses occurred?
- Which leading indicators moved?

This turns research into a maintained model rather than repeated summaries.

## 15. Confidence Decay and Freshness

Evidence has different useful lifetimes.

Examples:

- API pricing: short-lived;
- executive role: medium-lived;
- historical acquisition: durable;
- product capability: potentially short-lived;
- regulatory status: variable.

Sources and derived claims should carry observed dates and freshness metadata.

The update engine prioritizes evidence whose freshness window has expired or whose dependencies changed.

## 16. Decision Lenses

The underlying research remains stable while optional lenses alter emphasis.

Possible lenses:

- investor;
- founder/competitor;
- corporate strategy;
- product leader;
- potential employee;
- customer/vendor risk.

A lens must not change the evidence to manufacture a preferred conclusion.

## 17. Output Philosophy

The primary artifact is a structured observation model.

Reports are renderings of that model.

This separation enables:

- HTML;
- PDF;
- one-pager;
- charts;
- diagrams;
- comparisons;
- longitudinal deltas;
- machine-readable APIs;
- future portfolio monitoring.

## 18. No Universal Moat Score

Moat Observer should resist collapsing complex systems into one number.

Quantification is appropriate where:

- the dimension is clearly defined;
- the scale has interpretable anchors;
- evidence supports comparison;
- uncertainty is visible.

A universal "Moat Score: 83" creates precision without meaning.

The system instead exposes individual moat mechanisms, pressures, evidence strength, trajectory, and dependencies.

## 19. Research Integrity

Preferred source order depends on the claim, but generally:

1. regulatory filings and official disclosures;
2. company technical documentation and primary product evidence;
3. earnings calls and investor materials;
4. government/regulatory sources;
5. credible independent reporting;
6. high-quality industry research;
7. customer or developer evidence;
8. community sources for experiential signals;
9. secondary aggregators when necessary.

Company claims should be labeled as company claims when independent verification is unavailable.

Source diversity matters. Ten articles repeating one press release do not constitute ten independent observations.

## 20. Initial Validation

The first two dogfood cases intentionally differ.

### Private-company case
ElevenLabs is the initial candidate.

This tests:

- incomplete financial disclosure;
- technical model research;
- product/API pricing;
- platform absorption;
- internal-build economics;
- private funding and valuation evidence;
- management adaptation.

### Public-company case
Select a company outside pure-play generative models.

This tests:

- filings;
- segment economics;
- earnings calls;
- market expectations;
- valuation context;
- public competitive disclosures.

The manually reviewed outputs become regression fixtures.

## 21. Long-Term Direction

Moat Observer evolves through four stages:

V1 — deep company research package.

V2 — persistent company observations and delta reports.

V3 — comparable multi-company market intelligence.

V4 — monitored signals that trigger targeted re-research when material evidence changes.

The long-term product is not a report generator.

It is a continuously maintained, auditable model of how competitive value moves through markets.
