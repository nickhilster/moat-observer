# ElevenLabs dogfood baseline

Date: 2026-09-16  
Status: locally validated and manually reviewed

## Outcome

The first end-to-end observation uses ElevenLabs as a deliberately difficult
case: it is a fast-growing category leader whose underlying model advantage is
also exposed to rapid capability diffusion. The run produced the complete V1
artifact set from a checked-in, evidence-backed fixture.

The central conclusion is not that ElevenLabs lacks a moat. It is that the most
durable sources of value appear to be moving upward from standalone speech
quality into enterprise voice-agent operations, distribution, deployment and
trust controls, and licensed voice supply. This remains a thesis, not a fact.

## Evidence boundaries

- Company metrics are labeled as company-reported, including ARR, funding,
  product breadth, and marketplace payout claims.
- Independent reporting is used to corroborate financing and commercial scale,
  but does not convert private-company claims into audited facts.
- Benchmark and technical evidence supports increasing model-level pressure;
  it does not prove that production products are interchangeable.
- Litigation and safety reporting are treated as regulatory and trust pressure,
  not as proof of liability or wrongdoing.
- No numeric internal-build estimate is presented because defensible labor,
  infrastructure, quality, and migration-cost inputs are unavailable.

## Contradiction work

The run explicitly searched for evidence against four candidate theses: model
quality leadership, enterprise platform expansion, voice-marketplace supply,
and developer/API integration. The resulting theses preserve counterevidence
and uncertainty instead of collapsing it into a universal moat score.

## Review record

- Citation integrity: passed for 19 sources and 18 evidence records.
- Artifact validation: passed for HTML, Markdown, JSON, SVG, full PDF, and the
  exactly-one-page executive brief.
- Automated tests: eight passed; Ruff passed.
- Full PDF: all 11 rendered pages visually inspected for clipping and legibility.
- One-page PDF: rendered and inspected after correcting a wrapped moat label.
- HTML: checked at 1440 x 1000 and 390 x 844. No document-level horizontal
  overflow, duplicate SVG accessibility IDs, or browser-console errors remained.

## Method changes produced by dogfooding

1. Keep raw API switching costs separate from higher-level operational workflow
   switching costs.
2. Require explicit source-provenance language for private-company metrics.
3. Omit numeric build-versus-buy estimates when the required inputs are absent.
4. Validate SVG accessibility identifiers across the whole HTML document.
5. Extract and assert critical one-page PDF labels so visual truncation becomes
   a regression test.

## Reproduction and limits

Run:

```powershell
uv run moat observe "ElevenLabs" --dogfood
```

The command recompiles a dated package from the reviewed fixture; it does not
repeat live web research. Generated reports are intentionally ignored by Git.
The durable baseline is the fixture, validation code, tests, and this review.
