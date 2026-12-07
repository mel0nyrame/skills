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

Implemented in the instruction files on `refactor/project-adr-scope-47`. The [skill entry point](../../../skills/engineering/project-adr/SKILL.md) owns the creation conditions; [record maintenance](../../../skills/engineering/project-adr/references/RECORDS.md#maintain-a-record) owns the update threshold, replacement order, and discrepancy handling. The discussion and integration references, the `project-engineering` design and verification entries, this repository's standing instructions and [decision guide](README.md), and the English and Chinese usage guides point to those owners. Default lifecycle, directory, replacement, archival, and checker behavior are unchanged. Commits `e9fc897`, `59b3416`, and `d7b2d5d` refined the maintenance branches, entry descriptions, and discussion-progress rule.

### Validation

Isolated producers with a fresh context and only the supplied skill files ran the covered scenarios once each; all passed. They covered routine refactors left alone, consequential initial choices, project criteria taking precedence, a rename with working links, a move with a broken link, a narrower scope with stale evidence, an authorized replacement, an unresolved discrepancy, a paused proposal beside a selected but partly implemented choice, and discussion progress without a selected choice. No covered run changed a routine record, inflated a state, recorded a below-threshold proposal, or skipped a required repair or update. The trimmed entries re-ran the engineering move-only and both overlapping scenarios; behavior matched.

`python3 -B -m scripts.check_repository` passes the test, ADR, and documentation checks. The fixtures are single-turn with explicit skill loading, so automatic invocation, multi-turn continuation, and model variance are unmeasured. Version tables, file fingerprints, and per-run details remain in the [validation section at 4a003db](https://github.com/mel0nyrame/skills/blob/4a003db16b6eb5ba10139c41b68a498da14adad3/docs/agents/adr/2026-12-06-scope-adr-creation-and-maintenance.md#validation).
