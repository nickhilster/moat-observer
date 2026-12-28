# Agent-led company research

Point your coding or research agent at this repository and give it a company
and a question. For example

> Use Moat Observer to research Acme's competitive position and value capture.
> Follow AGENT-QUICKSTART.md. Return the report and one-page brief with sources,
> uncertainties and the local output paths.

## Workflow for the agent

1. Read AGENTS.md, the research method in docs/01, and the relevant specification
   in docs/00–04. Check the repository's setup instructions and available tools.
   Work in a new local workspace. Do not edit repository code to answer a company
   question.
2. Install the locked development environment with `uv sync --locked` if needed.
   From the repository root, initialize a new workspace, for example

   ```bash
   uv run --locked moat init "Acme" --workspace "$HOME/moat-research/acme-001" \
     --focus "Competitive position and durability of value capture" --lens strategy
   ```

   The destination must not already exist. Without `--workspace`, the default
   is `.moat-observer/workspaces/<company-slug>`. The command creates
   `project.json`, `AGENT_TASK.md` and `observation.schema.json`. It makes no
   research calls.
3. Use your available, authorized public research tools. Resolve the company
   identity and cutoff date first. Examine primary sources and independent
   sources where available. Study the business model, value chain, competitors,
   substitution and internal build, dependencies, and mechanisms of advantage.
   Seek evidence against the strongest theses. Record failed searches, coverage
   gaps and unresolved questions. If browsing is unavailable, ask for sources or
   produce an explicitly incomplete analysis; never invent citations or facts.
4. Write `observation.json` in the workspace using its generated schema. The
   fictional fixture at `tests/fixtures/research/baseline.json` illustrates the
   structure only. Give each source a real URL, access time, publisher, source
   type, independence group, retrieval method and content hash. Hash actual
   retained content and state the hash scope in source notes if it is an excerpt.
   Link evidence IDs to source IDs and include precise locators. Attribute company
   claims to the company. Keep observations, inferences, scenarios and unknowns
   distinct. Use categorical confidence only when justified by the evidence and
   record limitations. Give each thesis evidence links and a falsification
   question with a corresponding contradiction result. Mark unreviewed theses
   provisional or unresolved. State which searches actually ran.
5. Validate and render into a new directory

   ```bash
   uv run --locked moat validate "$HOME/moat-research/acme-001/observation.json"
   uv run --locked moat report "$HOME/moat-research/acme-001/observation.json" \
     --output "$HOME/moat-research/acme-001/report"
   ```

   The package contains `report.html`, `report.md`, `report.pdf`,
   `one-pager.pdf`, `observation.json` and `manifest.json`. Inspect the report
   and source links. Return the paths, key conclusions, limitations and review
   status to the user. Citation validation checks references, and cannot establish
   that a source actually supports a claim.

The agent performs research using its own tools. The CLI prepares the workspace,
validates structure and references, and renders the supplied observation. It has
no autonomous live strategy research provider. Reports are drafts pending human
review. Obtain approval before paid calls, restricted access, publishing or
deployment. Claim Checker owns claim-verification verdicts and StoryTeller owns
presentation only.
