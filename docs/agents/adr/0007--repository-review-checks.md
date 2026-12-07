# Keep repository checks executable and semantic review evidence-based

Status: implemented

## Problem

Documentation checks depended on a temporary script while CI checked Python behavior and ADR structure. Reviewers also confused removal of repeated wording with removal of obligations. Historical forward-test hashes identified supplied instructions but the fixture inputs could not be rebuilt from a checkout.

## Decision

The original decision selected repository-owned standard-library checks. The [2026-12-05 scope](2026-12-05-skill-script-ci.md) narrowed CI and retired the original forward fixtures. The [current CI decision](2026-12-07-ci-repository-checks.md) replaces that CI scope and adds structure checks and a development dependency to the shared runner. This record still owns encoding and semantic review. Keep semantic judgments in review-only standards reached from project instructions.

The original forward fixtures recorded the source commit and byte hashes so results could be checked against the tested version. They are retained in Git history.

Use the [local runner](../../../scripts/check_repository.py) for regression, ADR, documentation, and structure checks. It stops on failure and preserves the exit code. File and name selectors narrow unittest discovery; subsequent checks stay in scope. A local Windows run produced subprocess decoding errors without UTF-8 streams. Set `PYTHONIOENCODING=utf-8` and keep `PYTHONUTF8=0` to exercise locale-dependent defaults.

The repository's `AGENTS.md` directs decision creation and maintenance to the repository-owned `project-adr` skill so changes use the checked-out rules rather than a potentially stale installed copy. This extends the existing check and decision-maintenance contracts; no selected policy is replaced and no successor record is needed.

The [documentation checker](../../../scripts/check_docs.py) and [PR-body checker](../../../scripts/check_pr_body.py) implement local mechanical checks. The [current CI decision](2026-12-07-ci-repository-checks.md) describes the structure checker and which checks run in CI. [Review standards](../../../CODING_STANDARDS.md) own semantic judgments and bounded tool output; [maintenance instructions](../../maintaining.md) own command usage and limits.

Existing packaging and decision-capture policies remain active; this topic replaces no prior record.

## Alternatives

- Keep ad hoc temporary checks: rejected because another checkout cannot reuse or maintain them.
- Encode semantic equivalence as text-pattern lint: rejected because equivalent instructions can use different wording and an unchanged phrase can still have a changed condition.
- Require historical evidence to match current HEAD: rejected because it would invalidate accurate records of earlier instruction versions.
- Add another CI platform: rejected because the existing GitHub Actions workflow already runs the repository's checks on Ubuntu and Windows.
- Require local users to remember separate encoding exports: rejected because local checks can diverge from CI and produce avoidable decoding failures.
- Enable UTF-8 mode for all tests: not selected as the shared default because CI deliberately exercises locale-dependent defaults. Explicit UTF-8 standard streams address subprocess output without changing that coverage.

## Consequences and risks

Local Windows validation through `python3 -B -m scripts.check_repository` passed regression, ADR, and documentation checks. [PR #32 Evidence](https://github.com/mel0nyrame/skills/pull/32) records the exact counts and tested branch snapshots; they are not claims about later merged repository totals. Platform CI results remain separate from this local execution evidence.

The 2026-12-05 scope temporarily limited the regression suite to bundled skill scripts. The current suite also exercises the repository structure checker.

Review still establishes truthful claims, retained obligations, and whether a visual explains the diff. For stateful commands, that judgment includes the failure boundary, preserved files/state and evidence, and supported retry or recovery, backed by behavioral tests for the actual contract. Claims that artifacts are irreproducible or operations cannot continue need a scoped supported-path reproduction or an explicit unexecuted-inference label; static inspection alone does not establish impossibility. Reviewers compare bilingual actors, actions, conditions, guarantees, and requirement strength; mechanical pairing cannot establish translation accuracy. ADRs retain validation conclusions and decision-relevant evidence, while routine exact counts belong in PR Evidence or test reports. Necessary ADR counts stay bound to their validated commit rather than being refreshed to match unrelated repository growth. Markdown syntax outside the checker's documented scope requires separate inspection. Reconsider these checks when repository Markdown forms or the PR template change.
