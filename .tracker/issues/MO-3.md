---
id: MO-3
title: G1 — Persist temporal captures
status: Done
statusType: completed
priority: null
assignee: null
createdBy: null
project: Moat Observer
milestone: null
initiative: null
cycle: null
parent: null
createdAt: "2026-12-27T22:40:42.731Z"
updatedAt: "2026-12-27T22:46:59.202Z"
startedAt: null
completedAt: "2026-12-27T22:46:59.202Z"
canceledAt: null
linearUrl: null
gitBranchName: null
---

## Description

Depends on MO-2. Outcome: store dated captures transactionally.
Acceptance: preserve prior versions and failed attempts; repeated run IDs do not duplicate records; bounded public retrieval and offline fixtures.

## Comments

### nikhil — 2026-12-27T22:46:59.161Z
Implemented transactional SQLite captures, run idempotency, hash checks and failure records. HTTPS adapter tested with mocked DNS/HTTP; no live site was fetched. See docs/07-continuous-capture.md.
