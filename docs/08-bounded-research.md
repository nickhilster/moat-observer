# Bounded research and thesis review

G2 adds a local research workflow over the G1 capture store. It searches an
explicit list of retained snapshots for operator-authored support and
contradiction queries. It produces a reproducible dossier and accepts a separate
review file before creating a new strategy observation. The original observation
and capture history remain unchanged.

## Reproduce the fictional case

```bash
store="$(mktemp -d)/captures.sqlite3"
uv run --locked moat watch add tests/fixtures/continuous/policy.json --store "$store"
for run in t0 t1 counter; do
  uv run --locked moat capture --entity cedar-example --run-id "$run" \
    --fixtures "tests/fixtures/continuous/$run" --store "$store"
done
uv run --locked moat research run --plan tests/fixtures/research/plan.json \
  --baseline tests/fixtures/research/baseline.json --store "$store"
result="$(mktemp -d)/reviewed.json"
uv run --locked moat research apply --plan tests/fixtures/research/plan.json \
  --baseline tests/fixtures/research/baseline.json \
  --review tests/fixtures/research/review.json --store "$store" --output "$result"
uv run --locked moat research report "$result"
```

The Cedar example is fictional. Its earlier pricing wording and later
counterexample are both retained. The synthetic review leaves the thesis
unresolved. The result can be supplied as a later `--baseline`. Output files
are created exclusively and existing files are never overwritten.

## Contracts and boundaries

* `research-seed/1` creates a provisional observation from operator-supplied
  hypotheses using `moat research seed --input SEED.json --output BASELINE.json`.
  The seed includes entity_id, company_name, created_at and theses with
  thesis_id, statement, mechanism and falsification_question. It performs no
  research. The existing thesis model's low confidence is the default for an
  unassessed seed.
* `research-plan/1` declares an entity, UTC cutoff, capture IDs, query budget
  and per-query hit limit. Each targeted thesis needs a contradiction query.
  Search is literal, case-insensitive, and requires all terms on the same
  normalized line. Each execution records scanned captures, gaps and truncation.
  Zero hits cannot establish that an event did not occur.
* `research-dossier/1` binds the baseline hash, query executions and exact
  candidate lines to capture IDs and hashes. It rejects future-dated records,
  other entities and invalid baseline references. It performs no web searches,
  model calls or paid requests.
* `research-review/1` names the reviewer, reviewer_kind, reviewed_at and
  dossier_hash. Each candidate decision needs a rationale. Accepted support
  and contrary evidence also require reviewer-assessed qualitative confidence.
  Use reviewer_kind `human` only for an actual human review. `synthetic` is
  restricted to fixture captures. The application records the assertion and
  cannot authenticate the reviewer or establish semantic entailment.
* `reviewed-research/1` contains the prior ID/hash, dossier, review and new
  observation. Only explicitly accepted passages are linked to theses.
  Source text is evidence of what the page says. Publisher independence and
  product truth remain unassessed. Existing evidence and counterevidence are
  retained. Reusing the same evidence is idempotent. Changing its relation
  requires a correction workflow, which is not implemented.
* A status change needs an explicit thesis decision. Supported requires reviewed
  support, and weakened or falsified requires reviewed contrary evidence.
  Pending candidates, unavailable captures or truncated searches prevent a
  definitive status change. Unresolved remains available. Other inherited
  analysis is not refreshed. The new observation has no rendered artifacts.

This is a bounded local search, not general web research. Source selection,
query adequacy, interpretation and review remain operator responsibilities.
Claim Checker retains authority over public-claim verdicts. No output is
published automatically. Independent corroboration, full research coverage,
correction propagation and live discovery remain open.

## Live pilot

The user approved a bounded local pilot on 2026-12-28. The scope
was Microsoft's TypeScript project, specifically these two public files.

* [README](https://raw.githubusercontent.com/microsoft/TypeScript/main/README.md)
* [Package manifest](https://raw.githubusercontent.com/microsoft/TypeScript/main/package.json)

The [repository license](https://github.com/microsoft/TypeScript/blob/main/LICENSE.txt)
is Apache 2.0 and the package manifest declares Apache-2.0. Verify the scope
and applicable notices before retention. Follow [GitHub's acceptable use
policies](https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies)
and robots.txt. Public visibility alone does not authorize collection or
redistribution. The web pages were inspected for pilot planning. Two subsequent live
capture runs succeeded for both sources and produced unchanged normalized
content. The local dossier replayed identically. Three literal queries ran,
including two falsification queries with no matches. The agent-authored
assessment remains a draft pending human semantic review. The pilot evidence
and draft are in the Git-ignored `.moat-observer/pilots/typescript/` directory.

The approved limit was two manual capture runs, two URLs per run, plus robots checks,
with zero paid calls. Stop on access denial, redirects or policy restrictions.
Use a local private store and preserve license notices if any material is
later redistributed. No scheduled monitoring or publication is proposed.
A possible hypothesis is that the project is moving toward a native compiler.
Search for the native workspace reference and explicitly search for evidence
of its removal or deprecation. Treat package metadata as a project signal,
not proof of deployment or adoption. A human must review semantic support
before changing the thesis.
