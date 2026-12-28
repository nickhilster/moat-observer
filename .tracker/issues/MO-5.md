---
id: MO-5
title: G1 — Verify two-observation workflow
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
createdAt: "2026-12-27T22:40:42.824Z"
updatedAt: "2026-12-27T22:46:59.384Z"
startedAt: null
completedAt: "2026-12-27T22:46:59.384Z"
canceledAt: null
linearUrl: null
gitBranchName: null
---

## Description

Depends on MO-4. Outcome: reproducible synthetic CLI workflow.
Acceptance: automated tests cover baseline, material and noise changes, failures, replay, unsafe targets and source links.

## Comments

### nikhil — 2026-12-27T22:46:59.340Z
Verified two-observation CLI fixtures, noise filtering, outage, replay, unsafe targets, rollback and hash mismatch. 19 tests passed, Ruff passed, source distribution and wheel built. Legacy ElevenLabs package validated.
