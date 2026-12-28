---
id: MO-2
title: G1 — Register approved company sources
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
createdAt: "2026-12-27T22:40:42.688Z"
updatedAt: "2026-12-27T22:46:59.118Z"
startedAt: "2026-12-27T22:40:47.445Z"
completedAt: "2026-12-27T22:46:59.118Z"
canceledAt: null
linearUrl: null
gitBranchName: null
---

## Description

Depends on MO-1. Outcome: register an explicit local watch policy.
Acceptance: stable entity and source IDs; reject unsafe URLs and conflicting registrations; preserve approval and retention metadata.

## Comments

### nikhil — 2026-12-27T22:46:59.075Z
Implemented watch/1 policy registration, stable IDs, URL checks, rights metadata and conflict rejection. Tests in tests/test_continuous.py.
