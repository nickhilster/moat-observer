# Moat Observer

Moat Observer is an open-source, CLI-first research agent for producing
auditable competitive-intelligence observations. It separates sourced evidence
from inference, tests important theses for contradiction, and preserves
uncertainty rather than manufacturing a universal moat score.

The repository includes a reviewed ElevenLabs dogfood baseline and a local
continuous-capture slice. The dry run validates inputs and persistence without
research or model calls. The dogfood command compiles the checked-in research
fixture through the reporting and validation path.

## Start with an agent

Point your agent at this repository and ask it to follow
[AGENT-QUICKSTART.md](AGENT-QUICKSTART.md) for a named company and research question.

> Research Acme's competitive position using Moat Observer. Return the
> source-linked report and one-page brief, with uncertainties and local paths.

The agent conducts research using its authorized tools. `moat init` creates a
local workspace and `moat report` renders a supplied, citation-checked
observation into HTML, Markdown and PDF. The CLI does not independently browse
or generate research. Reports remain drafts for human review.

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

Live strategy research is not available yet. A non-dry observation without
`--dogfood` exits clearly because research providers are not wired.

## Continuous capture

Register approved public sources, capture versions and inspect source-linked
deltas with `moat watch add`, `moat capture`, `moat delta` and `moat snapshot`.
The [local capture guide](docs/07-continuous-capture.md) includes a network-free
two-observation example, live access boundaries and limitations. See the
[architecture audit](docs/06-continuous-intelligence-audit.md) for the gate
sequence and [v0.1 proposal](docs/05-continuous-intelligence-v0.1.md).

The [bounded research guide](docs/08-bounded-research.md) covers local thesis
review, reproducible dossiers and the proposed live pilot.

The mission, analytical method, system design, and V1 specification live in
[`docs/`](docs/).
