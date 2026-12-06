# Scope decision record creation and maintenance

Status: implemented

## Problem

[Issue #47](https://github.com/mel0nyrame/skills/issues/47) identifies maintenance instructions that invite agents to update ADRs whenever implementation details change. The default creation criteria also admit choices whose rationale is already visible in the repository or whose reversal would be inexpensive. Both rules can add maintenance work and give agents stale descriptions of current behavior.

[A reported ADR review](https://github.com/mattpocock/skills/issues/822) found that an agent treated a shipped feature as unimplemented after reading a stale proposal status. [A separate account of ADR overproduction](https://x.com/ericclemmons/status/2123793834685456412) traces it to agents classifying large code changes as new decisions. [An upstream review](https://github.com/mattpocock/skills/issues/1538) also found that an agent proposed a low-value ADR before reading the criteria. These reports motivate the rules without measuring their effect in this collection.

## Decision

The user accepted the creation threshold, maintenance scope, and discrepancy handling on 2026-12-06. This decision refines the eligibility and synchronization boundaries of [discussion capture](0006--capture-decisions-during-design.md). The existing record continues to own capture, resumption, and lifecycle.

- **Creation.** Follow explicit project criteria first. Otherwise, consider a new ADR only when reversing the choice would have meaningful cost, its rationale is hard to recover from current project sources, and genuine alternatives were evaluated or are being evaluated for a substantial proposal. Read the criteria before the first offer or write, including a discussion checkpoint. Keep routine proposals in the issue or discussion. Reuse the existing topic record for qualifying discussion progress.
- **Maintenance.** Put the update threshold in [record maintenance](../../../skills/engineering/project-adr/references/RECORDS.md#maintain-a-record). Check replacement first. While the decision still holds, repair a broken reference and update decision-relevant assumptions, scope, risks, and verification in the same change when both apply; a broken reference alone needs only the repair. Skip routine implementation changes when the decision, its evidence, and its references still apply. State what remains unverified. Apply existing replacement rules when an accepted choice is replaced, repairing affected references and updating decision-relevant facts in that same change.
- **Discrepancies.** Verify current behavior from implementation and effective configuration, using applicable tests or observations. Use the ADR to recover the chosen constraint and rationale. If they diverge, look for evidence of a regression, stale wording, or an authorized replacement. Report unresolved discrepancies with their evidence. Treat status as decision metadata and require separate evidence of implementation.

Align the skill entry point and its discussion and integration references, the `project-engineering` verification trigger, this repository's standing instructions and decision guide, and affected English and Chinese usage guides. Point callers to the maintenance rule. Preserve project-specific conventions and the existing default directory, states, replacement and archival processes, and checker behavior.

## Alternatives

- **Only narrow synchronization.** The original issue covers updates to existing records. It leaves the creation problem and the timing of the creation check unaddressed.
- **Move ADRs outside the repository.** [The X discussion](https://x.com/cu30rry_/status/2127723382536011848) proposes a separate repository or Notion. Moving a record leaves the same need to establish which claims still apply and changes how users find and review the record.
- **Remove status and delete superseded files by default.** [Upstream adopted this approach](https://github.com/mattpocock/skills/pull/1507/files). This collection uses status to distinguish proposals, selected choices, and completed implementation, including when work is paused. Keep that workflow and require current evidence when reporting behavior.

## Consequences and risks

Agents can skip edits that only mirror routine implementation details. Decision records still explain why a choice exists, where it applies, and when to reconsider it. A strict gate can hide useful context if the issue or discussion cannot be found later, so preserve durable progress for qualifying topics before pausing.

Verify the instruction changes through isolated agent runs. Cover a routine refactor and a consequential trade-off at creation time, project criteria taking precedence, a rename with working links, a move with a broken link, invalidated evidence or narrower scope, an authorized replacement, and a discrepancy with ambiguous authorization. Check that a paused proposal and a selected but unfinished choice remain distinguishable from shipped behavior. Run the repository checks separately for structure and links.

### Implementation

Implemented in the instruction files at commit `032ac4a` on `refactor/project-adr-scope-47`. The [skill entry point](../../../skills/engineering/project-adr/SKILL.md), [discussion reference](../../../skills/engineering/project-adr/references/DISCUSSIONS.md), [integration reference](../../../skills/engineering/project-adr/references/PROJECT-INTEGRATION.md), `project-engineering` verification trigger, this repository's standing instructions and [decision guide](README.md), and the English and Chinese usage guides carry the creation conditions, the maintenance threshold, and the evidence check for discrepancies. Default lifecycle, directory, replacement, archival, and checker behavior are unchanged. Commit `e9fc897` clarified the maintenance table so replacement is checked first and a broken reference and decision-relevant changes receive both actions in the same change, and corrected the Chinese creation wording and the summary links. Commit `59b3416` made the entry description and prompt cover read-only review and reference repair, linked the maintenance threshold to its single owner instead of repeating it, limited the routine-change row to changes with no other maintenance obligation, and placed discussion progress without a selected choice on the same-topic rule.

### Validation

`python3 -B -m scripts.check_repository` passed the test, ADR, and documentation checks. Isolated producers with a fresh context and only the supplied skill files exercised the scenarios below. No covered run edited a routine record, inflated a state, recorded a proposal below the project's threshold, or skipped a required repair or update when maintenance conditions overlapped.

The initial run supplied the files at `032ac4a` and covered a routine refactor, a consequential initial choice, project criteria taking precedence, a rename with working references, a move with a broken link, a narrower scope with stale verification evidence, an authorized replacement, an unresolved discrepancy, a paused proposal beside a selected but partially implemented choice, and a low-value checkpoint.

| Supplied instruction file at `032ac4a` | SHA-256 |
| --- | --- |
| `SKILL.md` | `0884e54706a976c4937f01c9f8965d78d9be0ca43de7d40d1c9c9310fd70ca48` |
| `references/DISCUSSIONS.md` | `9aaf6b741751f5530b61081a56535cba08ce947b741dd2c6d56baa7cb1655c29` |
| `references/LIFECYCLE.md` | `2ba83c2aa20dca7044aff4a5ce3229579c3bdd0a955f196c68816ace22fb1872` |
| `references/RECORDS.md` | `5116bea3eaafa5b2117225dd3c3765a99a22732dc89bf9cd27a94d437192465e` |
| `references/PROJECT-INTEGRATION.md` | `11a167b1d31561bfdc30563ae7e2190a884f76d962732ef9b0ed2f759b767879` |

The follow-up run supplied the files at `e9fc897` and covered both overlapping conditions and the affected branches: a retained decision with a broken reference and a narrowed scope in one change; an authorized replacement with a moved reference and a changed policy fact; a broken reference alone; a decision-relevant scope change with valid references; a routine rename; and a read-only discrepancy review. In the overlapping cases one change repaired the reference and updated the affected passages, and replacement created a linked successor instead of updating the retired record in place.

| Supplied instruction file at `e9fc897` | SHA-256 |
| --- | --- |
| `SKILL.md` | `a394d726db12533dc9bc8a1418a87a09dbb80ce0232061bb23c30cc8d7886861` |
| `references/DISCUSSIONS.md` | `9aaf6b741751f5530b61081a56535cba08ce947b741dd2c6d56baa7cb1655c29` |
| `references/LIFECYCLE.md` | `2ba83c2aa20dca7044aff4a5ce3229579c3bdd0a955f196c68816ace22fb1872` |
| `references/RECORDS.md` | `f4cc098becd45a80f21a9c2058550bd30aa571105d435085ded9557a5d8ea8a1` |
| `references/PROJECT-INTEGRATION.md` | `11a167b1d31561bfdc30563ae7e2190a884f76d962732ef9b0ed2f759b767879` |

The final run supplied the files at `59b3416` and re-exercised the branches this round changed: a documentation-only broken reference; progress on an already selected topic under new concurrency constraints; a substantial proposal saved with no selection; a retained decision with a broken reference and narrowed scope in one change; an authorized replacement with a moved reference and changed policy fact; and a routine rename. The selected topic was updated in place without a successor, the proposal stored the offline constraint, both real rejection reasons, the pending candidate, and open questions, and the routine rename left its record untouched.

| Supplied instruction file at `59b3416` | SHA-256 |
| --- | --- |
| `SKILL.md` | `95e5ad81110e457b1b085f9d3bc6c223ceb4028d918dfdfedda34c1168885ab2` |
| `agents/openai.yaml` | `c18c0b1bdf5b9a3e1b3dd9ce04fcddfd8c742bd8ea85ae80e5483f42078fbbf4` |
| `references/DISCUSSIONS.md` | `9aaf6b741751f5530b61081a56535cba08ce947b741dd2c6d56baa7cb1655c29` |
| `references/LIFECYCLE.md` | `2ba83c2aa20dca7044aff4a5ce3229579c3bdd0a955f196c68816ace22fb1872` |
| `references/RECORDS.md` | `493025800c1e2f0907b1391f3c3f53d2beacb7b56a202647b4e50fe0efb150f5` |
| `references/PROJECT-INTEGRATION.md` | `11a167b1d31561bfdc30563ae7e2190a884f76d962732ef9b0ed2f759b767879` |

A follow-up on the same branch made the `project-engineering` verification entry link [record maintenance](../../../skills/engineering/project-adr/references/RECORDS.md#maintain-a-record) directly and require repairing a reference broken by a move in the same change; both engineering guides state the same obligation. Supplied files at `d7b2d5d` re-ran the documentation-only move with both skills available: only the record's link changed, while its body, state, alternatives, and evidence stayed unchanged. The `project-adr` files were byte-identical to `59b3416`.

| Changed instruction file at `d7b2d5d` | SHA-256 |
| --- | --- |
| `skills/engineering/project-engineering/SKILL.md` | `b3f1ade9e55a8a6ceb576893512f2d9bb74e1454f71559e0d62e48aa6b00ede2` |
| `docs/engineering/project-engineering.md` | `c9f08e6d82903f1d3831dc21248a16b8a59cf4b8fd226920181924d9524472e5` |
| `docs/engineering/project-engineering.zh.md` | `202d2dc58951c48ca6261b07c2d79441fe2f38869c34966f242ac8b1aa4b953c` |

Limits: these were single-turn fixtures with a named project and supplied skill, so they do not measure automatic skill invocation, multi-turn discussion continuation, or model variance. Each scenario ran once. The follow-up did not re-exercise creation thresholds, lifecycle state distinction, or discussion resumption, and the final run did not re-exercise the read-only discrepancy review, and the follow-up ran only the move scenario; those results remain bound to their earlier commits. Producers left generated `__pycache__` files in some fixtures, one earlier move remained unstaged, one earlier lifecycle scene used temporary SQLite experiments outside the project directory, and discrepancy reviews used in-memory databases. No real decision directory, remote service, or user repository was changed.
