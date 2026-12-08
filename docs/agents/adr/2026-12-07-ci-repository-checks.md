# Run repository checks in CI for instruction and documentation changes

Status: implemented

## Problem

The [2026-12-05 CI scope](2026-12-05-skill-script-ci.md) ran bundled script tests only. Instruction, documentation, decision, and checker changes produced no CI result, and the local runner depended on the reviewer remembering to run it. The [repository checks decision](0007--repository-review-checks.md) already owned the runner but kept it outside CI.

## Decision

Run two jobs for pull requests and pushes to `main` when a change touches root `*.md`, `docs/**`, `skills/**`, `scripts/**`, `tests/**`, `.claude-plugin/**`, `.codex-plugin/**`, `.agents/plugins/**`, `.gitmodules`, `LICENSE`, `requirements-dev.txt`, or the workflow itself.

- `unittest` runs `test_check_adr.py`, `test_recap_*.py`, and `scripts.check_structure` on Ubuntu and Windows, keeping `PYTHONUTF8=0` and `PYTHONIOENCODING=utf-8`.
- `repository-check` runs the [shared runner](../../../scripts/check_repository.py) on Ubuntu, which sequences regression tests, ADR validation, documentation checks, and structure checks.

Keep documentation and decision checks on one system; the matrix keeps the existing path, locking, and encoding coverage. This replaces the 2026-12-05 CI scope and extends the runner decision with the same local command and a development dependency. The structure checker validates this repository's manifest conventions and requires explicit-only invocation settings to agree across both hosts. Verify manifest acceptance and skill discovery in the actual hosts.

## Alternatives

- Keep every repository check local: rejected because instruction and documentation changes had no CI signal and relied on reviewer discipline.
- Run the full runner on both systems: rejected because documentation and ADR checks do not exercise bundled scripts, so Windows would add runtime without new platform coverage for them.
- Add a documentation-only job: rejected because the shared runner already sequences the checks and a second job would repeat checkout and setup.
- Lint instruction wording by keyword: rejected because equivalent wording can preserve a rule and an unchanged phrase can change its condition.

## Consequences and risks

Prose-only changes start both jobs. The matrix keeps its focused selectors, and the Ubuntu repository check uses the shared runner. The Windows job tests the ADR validator on fixtures. The Ubuntu job checks the repository's decision and documentation files. Workflow syntax is proven only when Actions runs the file; no local parser validates it. The structure check uses PyYAML's SafeLoader through a development-only pinned dependency; CI installs `requirements-dev.txt`, and a missing dependency prints an install hint. Published skills do not import it. Reconsider the triggers if the workflow runtime grows enough to slow ordinary documentation changes. See [maintenance instructions](../../maintaining.md) for triggers, coverage, and local commands.
