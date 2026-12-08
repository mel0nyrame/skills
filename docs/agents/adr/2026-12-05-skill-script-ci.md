# Limit cross-platform CI to bundled skill scripts

Status: superseded

## Problem

A prose-only PR ran the full repository suite on two systems. In [PR #51's run](https://github.com/mel0nyrame/skills/actions/runs/47473493176), the Windows test step took 6 min 7 s. The run did not measure individual test durations.

## Decision

Run bundled script regression tests on Ubuntu and Windows for changes to scripts, their tests, or the workflow. Keep both native environments and locale-dependent encoding coverage. Keep `tests/` for bundled script behavior on all platforms. This replaces the CI scope, maintenance-tool tests and forward fixtures in the [repository checks decision](0007--repository-review-checks.md). Local ADR, documentation and PR-body checks remain available. The [2026-12-07 CI scope](2026-12-07-ci-repository-checks.md) later replaced this decision; this record keeps its problem, rationale, and alternatives.

## Alternatives

Running the local repository checker on both systems also tests maintenance tools and documentation. Those checks do not exercise bundled scripts. Dropping Windows would remove native path, locking, and encoding coverage.

## Consequences and risks

Prose-only changes no longer start the matrix. Script changes still run the full script suites on both systems. New suites need matching trigger paths and discovery commands. Repository checks and PR-body validation now depend on local execution.
