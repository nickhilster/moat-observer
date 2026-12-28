# Local capture loop

This is the G1 implementation of the [continuous intelligence extension](05-continuous-intelligence-v0.1.md).
The strategy observation and dogfood formats remain unchanged. Capture records
are source observations. A text change does not establish a product change or
an independent claim assessment.

## Reproduce the synthetic milestone

From the repository root, with Python 3.12+ and uv installed

```bash
uv sync --locked
store="$(mktemp -d)/captures.sqlite3"
uv run --locked moat watch add tests/fixtures/continuous/policy.json --store "$store"
uv run --locked moat capture --entity cedar-example --run-id t0 \
  --fixtures tests/fixtures/continuous/t0 --store "$store"
uv run --locked moat capture --entity cedar-example --run-id t1 \
  --fixtures tests/fixtures/continuous/t1 --store "$store"
uv run --locked moat delta --entity cedar-example --run-id t1 --store "$store"
uv run --locked moat delta --entity cedar-example --run-id t1 --format json --store "$store"
```

Cedar Example and all fixture content are fictional. The pricing page adds a
single sign-on line. The changelog is unchanged. The report links the source
URL and both capture IDs. Inspect either ID with
`uv run --locked moat snapshot CAPTURE_ID --store "$store"`.
The fixture URLs are placeholders and cannot be fetched live.

Repeat a run ID to replay its stored result without fetching again. Use a new
ID for a new observation. The `noise` fixture changes only navigation and
standalone update timestamps. The `outage` fixture records a suspected removal
and exits nonzero. Read its stored report with `delta`. A failed attempt never
replaces the last successful comparison baseline.

## Register real sources

Use the fixture policy as a template. Supply a stable entity ID, company name,
unique source IDs and exact public HTTPS URLs. Each source needs an operator
approval reference, a rights note and `normalized_text` retention permission.
These fields record the operator's assertion. The application cannot verify
the approver's identity or the rights determination. Confirm terms, access
permissions and retention before registering. Never put credentials or private
URLs in a policy. The optional `material_terms` are case-insensitive literal
substrings applied to changed lines. Without terms, every text change is
flagged for review. With terms, unmatched changes are marked filtered and
retained in the JSON report and snapshots. A match is a review candidate,
not a verified strategic conclusion. A missed synonym can cause a false
negative. Review filtered changes periodically.

```bash
uv run --locked moat watch add /path/to/approved-policy.json
uv run --locked moat capture --entity COMPANY_ID --run-id FIRST_RUN --live
uv run --locked moat delta --entity COMPANY_ID --run-id FIRST_RUN
```

Live access is opt-in on each new run. The adapter requests only the registered
HTTPS URL and its origin's robots.txt. It checks DNS addresses for public
routing, pins the connection address while verifying TLS for the hostname,
refuses redirects, respects robots exclusions, bounds response size to 1 MiB
and uses a 10-second socket timeout. It supports UTF-8 HTML and plain text.
Access denials, unsupported content and network failures are recorded. It
does not bypass authentication or retry blocked requests. This is a manual
single-run adapter. Scheduling, per-origin rate budgets and a hard total
elapsed-time limit remain future work. Check source terms before repeated use.

## Records and limits

The default store is `.moat-observer/captures.sqlite3`, ignored by Git.
Use `--store` for a separate local file. The store is not encrypted. Restrict
filesystem access and back it up using SQLite's backup facilities. Do not
commit real captures or share them without a rights and privacy review.
Keep fixture and live stores separate. Comparisons across transports or
normalizer versions are marked incompatible.

Watch policies are immutable after registration in this version. Re-registering
the identical policy is idempotent; conflicting policies are rejected. Policy
revision, redaction/tombstones, export and correction propagation need a
versioned workflow before production use.

Each run writes its captures and comparisons in one SQLite transaction.
Capture IDs derive from entity, source and run ID. The application never
updates prior captures. A concurrent caller can still perform duplicate
network requests before the transaction deduplicates its records. The store
is locally editable and is not a tamper-proof audit log.

The capture keeps normalized text, its SHA-256, the fetched-byte hash, URL,
UTC time, retrieval status and normalizer version. Raw bytes are not retained.
Hashes establish equality to retained bytes when recomputed. They cannot
prove what a site served or whether a statement is true. Diff locators use
one-based lines with an exclusive end. Empty ranges indicate insertion or
deletion points. HTML extraction prefers main/article content and excludes
navigation, headers, footers, scripts and styles. It removes standalone
ISO-dated update labels and normalizes whitespace. Dynamic rendering, complex
tables and semantic equivalence are not supported. Empty extraction and
HTTP 404/410 do not establish removal.

The JSON delta preserves filtered differences and pending review state.
The Markdown view summarizes candidates and links to source records.
No command publishes, approves a claim, updates a thesis or calls an LLM.
The next gate requires an approved research scope, evidence qualification and
a real contradiction pass before changing a strategy observation.

## TrackerBuddy

The repository uses the generated `.tracker/` records. No Node dependency was
added to the Python package. With a TrackerBuddy CLI on PATH, use
`trackerbuddy list`, `trackerbuddy show MO-6` and `trackerbuddy doctor`.
Alternatively, run `node /path/to/trackerbuddy/packages/cli/bin.js` with the
same arguments from this repository root. Use the CLI to change issues and
regenerate the board. Tracker event files are a local outbox.

TrackerBuddy event JSON files are kept local because their repository
provenance includes the absolute checkout path. Issues and the generated board
remain version controlled. The outbox is not transferred by Git.
