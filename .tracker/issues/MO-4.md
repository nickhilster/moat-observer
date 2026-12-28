---
id: MO-4
title: G1 — Compare and report source changes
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
createdAt: "2026-12-27T22:40:42.773Z"
updatedAt: "2026-12-27T22:46:59.292Z"
startedAt: null
completedAt: "2026-12-27T22:46:59.292Z"
canceledAt: null
linearUrl: null
gitBranchName: null
---

## Description

Depends on MO-3. Outcome: source-linked deterministic delta.
Acceptance: ignore defined noise; retain before/after locators and hashes; failures and normalization changes do not imply removal.

## Comments

### nikhil — 2026-12-27T22:46:59.245Z
Implemented versioned line comparisons, configured watch-term filtering, source-linked Markdown/JSON and snapshot inspection. Filtered diffs remain in JSON. See tests/test_continuous.py.
