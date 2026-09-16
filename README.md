# Moat Observer

Moat Observer is an open-source, CLI-first research agent for producing
auditable competitive-intelligence observations. It separates sourced evidence
from inference, tests important theses for contradiction, and preserves
uncertainty rather than manufacturing a universal moat score.

The repository is currently at **Phase 1: skeleton plus one reviewed dogfood
baseline**. The dry run validates inputs and persistence without making research
or model calls. The ElevenLabs dogfood command compiles the checked-in research
fixture through the complete reporting and validation path.

## Development setup

Python 3.12 or newer is required. With `uv` installed:

```powershell
uv sync --dev
uv run moat observe "ElevenLabs" --dry-run
uv run pytest
```

The dry run writes under `output/<company>/<as-of>/` by default. Set
`MOAT_OUTPUT_DIR` or pass `--output` to choose another root.

## ElevenLabs E2E dogfood

The reviewed V1 research fixture exercises the observation, citation,
contradiction, visualization, HTML, PDF, one-page, logging, and evaluation
pipeline:

```powershell
uv run moat observe "ElevenLabs" --dogfood
```

This compiles a dated package from the checked-in, evidence-backed dogfood
observation. It does not perform new live retrieval on every invocation; source
freshness and live research remain explicit future provider work.

## Current commands

```text
moat observe COMPANY --dry-run
moat observe "ElevenLabs" --dogfood
moat inspect PATH_TO_OBSERVATION
moat validate PATH_TO_OBSERVATION
```

Live, provider-backed observation is not available yet. A non-dry observation
without `--dogfood` exits clearly because research providers are intentionally
not wired yet.

The mission, analytical method, system design, and V1 specification live in
[`docs/`](docs/).
