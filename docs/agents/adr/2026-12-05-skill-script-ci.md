# Limit cross-platform CI to bundled skill scripts

Status: implemented

## Problem

A prose-only PR ran the full repository suite on two systems. In [PR #51's run](https://github.com/mel0nyrame/skills/actions/runs/47473493176), the Windows test step took 6 min 7 s. The run did not measure individual test durations.

## Decision

Run bundled script regression tests on Ubuntu and Windows for changes to scripts, their tests, or the workflow. Keep both native environments and locale-dependent encoding coverage. This replaces only the CI scope of the [repository checks decision](0007--repository-review-checks.md); its local checks and review rules still apply.

## Alternatives

Running the local repository checker on both systems also tests maintenance tools and documentation. Those checks do not exercise bundled scripts. Dropping Windows would remove native path, locking, and encoding coverage.

## Consequences and risks

Prose-only changes no longer start the matrix. Script changes still run the full script suites on both systems. New suites need matching trigger paths and discovery commands. Repository checks and PR-body validation now depend on local execution.
