---
name: project-engineering
description: Use when investigating or implementing project changes, maintaining engineering knowledge, setting up project conventions, reviewing Git changes, committing, pushing, or delivering PR/MR updates.
---

# Project Engineering

For a new project or an explicit request to establish project conventions, follow [project startup](references/PROJECT-STARTUP.md).

For a standalone Git review, commit, push, or PR/MR request, follow [Git delivery](references/GIT-DELIVERY.md) and report the result. Commit, push, PR/MR publication, comments, and tracker updates each require explicit authorization.

When coordinating other implementers, resuming interrupted work, or handing off results, follow [collaboration rules](references/COLLABORATION.md). When coordinating, also apply the [coordinator scope](#coordinating-delegated-work) and follow [Git delivery](references/GIT-DELIVERY.md#publish-or-update-a-prmr) for draft timing and final gates.

## 1. Establish the change context

For resumed or handed-off work, start with [resume interrupted work](references/COLLABORATION.md#resume-interrupted-work).

Follow the instructions and documentation entry points for each affected subtree. Inspect the implementation and callers to identify the editing entry point, reusable code, and focused check. Expand the investigation when the change crosses architecture, generation, infrastructure, or data boundaries.

Before choosing an approach, search active decisions by the affected topic, paths, constraints, symbols, and configuration. Read matching choices, proposals, rejection reasons, and open questions. Refresh discovery when new scope or evidence could reveal another relevant record. State changed conditions before reopening an earlier choice; consult archives when historical evidence is needed.

During design, use `project-adr` to preserve meaningful constraints, evaluated alternatives, and substantial proposals with future value, including when implementation is deferred; apply its creation criteria before the first proposal or record. Existing proposals provide context; execution still follows the current authorization.

## 2. Verify the editing boundary

Distinguish explicit project rules from observed implementation patterns and unresolved claims. Cite the authority for a rule; use patterns as investigation leads. Verify a claim's scope before treating an asset as mandatory or a store as authoritative. Resolve material unknowns from project evidence; ask the user when an unresolved unknown changes correctness or scope.

Follow architecture boundaries, dependency direction, and shared entry points. Extend suitable existing capabilities through their supported extension points. Add parallel infrastructure only when the existing capability does not own the responsibility or cannot meet a verified requirement. Leave mechanical style to project tooling.

Distinguish the runtime source of truth from the manual editing entry point: a database may own runtime facts while schemas and migrations own schema changes.

Read the matching branch before implementation:

| Change | Reference |
| --- | --- |
| Generated or derived artifacts | [Generated artifacts](references/CHANGE-BOUNDARIES.md#generated-artifacts) |
| Persistent schema, ownership, flow, isolation, lifecycle, deletion, or rebuilds, including agent stores | [Persistent data](references/CHANGE-BOUNDARIES.md#persistent-data) |

## 3. Implement and preserve useful knowledge

Make the smallest change within the verified boundaries. When documentation and implementation disagree, compare rules, decisions, configuration, tests, and generation sources. Correct a rule violation, update stale facts, or describe the unresolved or transitional state with evidence. Git history can explain a change; current sources establish current behavior.

Persist findings future maintainers need and cannot readily recover from code, configuration, or tests: boundaries, reuse conditions, editing entry points, data lifecycle, and non-obvious validation limits. Update an existing owner and reuse accurate records. Each finding needs scope, conclusion, evidence, confidence, and applicable conditions. Make it discoverable through a project entry point or a conditional local link.

When creating or extending instructions, engineering documents, capability entries, indexes, or gates, read [knowledge governance](references/PROJECT-GOVERNANCE.md). For read-only tasks, report findings and proposed destinations without writing them.

## 4. Validate and deliver

Run focused project checks and inspect the results, including affected generated outputs, data migrations, and recovery or rollback effects. Apply [record maintenance](../project-adr/references/RECORDS.md#maintain-a-record) to affected topics in the same change, including reference repair and replacement. Routine implementation changes leave records unchanged. Keep selected but unfinished work distinct from implemented behavior. When repairs under the same hypothesis fail repeatedly, revalidate the hypothesis before another attempt and follow the [repair budget](references/COLLABORATION.md#repair-budget).

Report the change, check results, knowledge locations, and unresolved limits using the [short handoff](references/COLLABORATION.md#short-handoff) when returning or handing off work. If no knowledge or decision update is needed, say why.

Use `project-prose` for technical prose. Follow [Git delivery](references/GIT-DELIVERY.md) when Git review or delivery is requested. Protect unrelated changes, inspect the staged diff before committing, verify the destination before pushing, and verify the hosted result after publication. A commit-only request ends after local verification.

## Coordinating delegated work

This section applies only to the agent coordinating other implementers, not to implementers or standalone users.

Verify branches, worktrees, integration, and evidence, and default to read-only verification. Directly edit project files only to resolve necessary integration-branch merge conflicts, without adding new behavior. Delegate other project changes, including fixes, ADR updates, and approved, verifiable, in-project retro improvements within the current scope, to the implementer. Report shared skills, global configuration, and cross-project suggestions separately. The user decides whether to merge a PR/MR; coordinate before renaming a shared or already-pushed branch.

Apply [collaboration rules](references/COLLABORATION.md) for repair budgets, resuming interrupted work, short handoffs, worktree ownership, and retro permissions. The coordinator does not implement retro improvements directly; `project-prose` does not grant that permission.

For tracker workflows that close tickets through PRs/MRs or when the user requests a PR/MR, follow [Git delivery](references/GIT-DELIVERY.md#publish-or-update-a-prmr). After the first ticket merges into the integration branch, push and open a draft PR/MR when push and draft creation are each authorized, retaining closing references and reusing an existing draft. Final body updates, comments, and conversion to ready-for-review each require separate authorization. Formal delivery still requires integration verification, two independent final reviews, and cleared blockers.
