# Collaboration and handoff

These rules apply when a coordinator delegates work, when an implementer returns or resumes work, and when either hands off a task. Project rules and the current task authorization take precedence.

## Worktree ownership

The coordinator scope in the main instructions owns what may be edited directly. During implementation, the implementer owns writes in the assigned worktree. On completion, explicitly return the worktree. On a blocker, state whether the worktree is returned and what remains uncommitted. After return, stop writing until the coordinator re-assigns the worktree and confirms ownership. The coordinator synchronizes the base after handoff; the implementer does not.

## Repair budget

Unless a project or task sets a different budget, allow at most 3 repair rounds for the same problem and stop early after 2 consecutive rounds without measured improvement. Before assigning or starting a repair round, record the problem, round number, comparable metric, improvement criterion, and per-round time limit. One implementation attempt plus targeted verification is one round; a timeout also counts. Changing task, plan, version, session, or person does not reset the count. Count improvement only when measured; unconfirmed improvement is not improvement.

The implementer continues from the existing problem record, accumulated rounds, metric, and time limit. When the budget or time limit is exhausted, or a precondition is missing, stop that item and report it instead of switching approaches to continue on your own.

When repairs under the same hypothesis fail repeatedly, revalidate the hypothesis before another attempt. At the limit, report attempts, results, continuation cost, and options. Do not continue without additional explicit user authorization, and do not lower the acceptance threshold.

## Resume interrupted work

Before resuming, receiving a result, or waiting, check the tracker when one applies, task state, acceptance criteria, applicable decisions, delivery references, and actual Git state. Rebuild context from the current request, repository, and applicable tracker instead of carrying over assumptions from an earlier task. Check the worktree path, branch, base commit, and existing uncommitted changes. For a standalone task without a dispatch baseline, verify and record the starting baseline and existing changes. Preserve the current state and report mismatches or conflicts instead of overwriting others' work.

Recover failed, cancelled, or separately delivered work by task, version, and evidence; verify what actually exists, deduplicate findings, and add only missing fields. Do not restart a cancelled task. For each item, decide whether to accept it, return it for repair within budget, switch to ready work, or ask the user. Missing platform access, rate limits, or invalid measurements are blockers; do not re-dispatch while the condition is unchanged, and do not block accepting other results.

Wait only with in-flight work or an explicit external condition. Save the wait start, release condition, and resumption entry. If reliable notification is unavailable, report the blocker and investigate a suspected missed notification separately instead of polling or re-dispatching. With no in-flight work or external condition, advance ready work or report delivery or the blocker.

## Short handoff

Return results along the original channel: to the coordinator for delegated work, or once to the user for standalone work. Send only these five items:

1. Conclusion, including ticket or task identity and worktree ownership.
2. Version: baseline and verified commit, or the uncommitted state.
3. Evidence link or readable path.
4. Gaps and risks.
5. Next step.

Keep the complete diff, worktree and branch details, verification commands and results, improvement metrics, and applicable retro at one canonical evidence location. Add only missing fields on later handoffs. Distinguish implemented, verified, committed, and published or remotely delivered work.

For progress and decision reports, separate integrated, verified, blocked, and pending user decisions instead of reporting only closure ratios. Report rounds used per problem, wait duration, repeated checks and their reasons, and actual token usage when available; mark missing data as unknown and do not estimate from character counts. A decision request states the problem, impact, options, and recommendation. A delivery report leads with the result, then evidence, delivery reference, risks, and open items, distinguishing implemented, verified, committed, and merged work.

## Retro permissions

When the workflow uses `retro`, combine findings for the same problem only when it is resolved, reaches its limit, or yields a reusable lesson; add only new evidence. Do not request a retro after every small fix, blocker, or no-suggestion outcome. Present suggestions to the owner to decide; implement them only after separate approval.

Only approved, verifiable retro improvements within the current project scope may be assigned to the implementer. Report shared skills, global configuration, and cross-project suggestions separately; do not implement them automatically. The coordinator does not implement retro improvements directly. Reviewing or editing prose with `project-prose` does not authorize applying retro suggestions or other project changes.
