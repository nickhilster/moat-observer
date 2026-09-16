# Moat Observer

Moat Observer is an open-source, CLI-first research agent for producing
auditable competitive-intelligence observations. It separates sourced evidence
from inference, tests important theses for contradiction, and preserves
uncertainty rather than manufacturing a universal moat score.

The repository is currently at **Phase 1: skeleton**. The implemented dry run
validates inputs, creates the persisted observation shape, and prints the future
pipeline without making research or model calls.

## Development setup

Python 3.12 or newer is required. With `uv` installed:

```powershell
uv sync --dev
uv run moat observe "ElevenLabs" --dry-run
uv run pytest
```

The dry run writes under `output/<company>/<as-of>/` by default. Set
`MOAT_OUTPUT_DIR` or pass `--output` to choose another root.

## Current commands

```text
moat observe COMPANY --dry-run
moat inspect PATH_TO_OBSERVATION
moat validate PATH_TO_OBSERVATION
```

Only dry-run observation is available in Phase 1. A non-dry observation exits
with a clear message because research providers are intentionally not wired yet.

The mission, analytical method, system design, and V1 specification live in
[`docs/`](docs/).

