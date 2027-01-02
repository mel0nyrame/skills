# Project Engineering for project conventions, implementation, and Git delivery

English | [简体中文](project-engineering.zh.md) · [All guides](../README.md)

`project-engineering` helps an assistant implement a bounded change, establish project conventions, or review and deliver Git changes. It establishes the rules, reusable implementation, authoritative editing location, and validation before making changes. Knowledge that future maintainers need should remain in the project after the conversation ends.

This guide follows the [execution instructions](../../skills/engineering/project-engineering/SKILL.md) and [knowledge-governance reference](../../skills/engineering/project-engineering/references/PROJECT-GOVERNANCE.md). The export feature below is a teaching example. Replace its paths with your project's paths.

## Start with a concrete task

Suppose you want CSV export on a reports page. “Add an export button” does not establish whether an export service already exists, which fields may be exported, or whether the client is generated. Those details affect both the editing location and verification.

In the target project, send this request using the collection's Codex plugin.

```text
$skills:project-engineering
Add CSV export to the reports page, matching current list fields and preserving
permission checks. Inspect repository rules and existing export code before
choosing the editing location. Implement and validate the change. Report affected
files and knowledge worth preserving. Do not stage, commit, or push.
```

Use `$project-engineering` standalone or `/skills:project-engineering` in Claude Code. The assistant needs project-file access and, for implementation, editing and validation tools.

## Follow the work through

The assistant first reads instructions applying to the target paths, contribution guidance, and relevant documents. Before choosing an approach, it searches active decision topics and reads related proposals, selected choices, rejection reasons, and open questions. Changed conditions must be stated when reopening an earlier choice. Investigation scales with the task. One component change should not automatically become a whole-project audit.

During design, it uses `project-adr` to preserve meaningful constraints, evaluated alternatives, and substantial proposals, including when implementation is deferred. It applies the creation criteria before the first proposal or record, follows the project's decision rules, and reuses the existing topic owner. The main instructions cover context, editing boundaries, implementation, and verification. [Knowledge governance](../../skills/engineering/project-engineering/references/PROJECT-GOVERNANCE.md) is loaded when creating or extending project knowledge; generated-artifact and persistent-data details have their own conditional routes.

For the first decision in a project whose existing instructions lack maintenance rules, or for requested ongoing maintenance, it reads [project integration](../../skills/engineering/project-adr/references/PROJECT-INTEGRATION.md). That workflow defines standing triggers, directory contracts, and authorization for wiring checks.

It then follows relevant calls to find the change entry point. An existing shared export service needs a suitability check. A generated client normally requires changing its schema and regenerating. One example of a coding pattern is a lead for investigation, not evidence of a repository-wide rule.

Persistent-data changes require understanding ownership, retention, deletion, and rebuild behavior. A page-only button does not by itself justify new database-governance documents.

For generated artifacts or persistent-data changes, the assistant reads the matching [change-boundary checklist](../../skills/engineering/project-engineering/references/CHANGE-BOUNDARIES.md) before editing. The main workflow retains the reading conditions and completion checks; detailed branch rules are loaded when applicable.

After implementation, the assistant runs focused checks and inspects actual results. It applies the [record maintenance conditions](../../skills/engineering/project-adr/references/RECORDS.md#maintain-a-record) to affected decision topics in the same change, including reference repair and replacement relationships. A verification claim should identify the check and outcome.

## Files you may receive

There is no fixed bundle generated on every invocation. The task determines implementation paths. Engineering knowledge goes into an existing owner first. These paths are fallbacks when no suitable owner exists.

| File or directory | When it is used | What it contains |
| --- | --- | --- |
| Target modules, tests, necessary generated artifacts | Required by implementation | Delivered behavior and executable verification |
| `docs/engineering/ENGINEERING.md` | Useful findings need preserving and no suitable document owns them | Module boundaries, reuse conditions, editing entry points, validation limits |
| `docs/engineering/DATA.md` | Relevant lasting data rules have no existing owner | Ownership, lifecycle, deletion, and rebuild constraints |
| The project's ADR directory | A durable design topic or implementation change needs recording | Proposals, selected choices, rejection reasons, open questions, evidence, and replacement relationships |

In the teaching example, routing exports through a shared permission service could affect future export features and merit documentation. A function's current line number is directly discoverable and usually needs no separate record.

When a target project has no decision convention, the `project-adr` fallback is `docs/adr/`. This collection itself uses `docs/agents/adr/`. Those paths apply to different projects.

## Check the actual result

Expect an inspectable diff, commands actually run with results, and locations of knowledge added, updated, or reused. No new knowledge file is necessary when nothing useful needs preserving; the report should explain that conclusion.

For the CSV example, verify the requested fields and permissions, relevant tests, and synchronized generated artifacts. Open any reported engineering document. It should explain useful constraints and evidence rather than repeat a directory listing.

A read-only investigation leaves files unchanged and reports findings in chat. Use [project-adr](project-adr.md) for decisions and [project-prose](project-prose.md) for technical writing.

## Coordinating other implementers

An assistant coordinating other implementers verifies branches, worktrees, integration, and evidence, and defaults to read-only verification. It edits project files directly only to resolve necessary integration-branch merge conflicts, without adding new behavior. Other changes, including fixes, ADR updates, and approved, verifiable, in-project retro improvements within scope, go to the implementer. The user decides whether to merge a PR/MR; coordinate before renaming a shared or already-pushed branch.

The [collaboration rules](../../skills/engineering/project-engineering/references/COLLABORATION.md) define shared expectations for delegated and resumed work. A repair round records the problem, round number, comparable metric, improvement criterion, and time limit. By default the same problem allows at most 3 rounds, stopping early after 2 consecutive rounds without measured improvement; changing task, plan, version, session, or person does not reset the count, and only measured improvement counts. At the limit the assistant reports attempts, results, continuation cost, and options and needs additional explicit user authorization to continue.

Resuming verifies the current task state, applicable tracker, delivery references, and actual Git state, preserves existing work, and does not restart cancelled tasks. Waiting saves its start, release condition, and resumption entry. A short handoff returns only the conclusion with ticket and worktree ownership, version or uncommitted state, evidence path, gaps and risks, and next step; full diffs, logs, checks, metrics, and retro details stay at one canonical evidence location. Progress and delivery reports separate integrated, verified, blocked, and pending decisions or implemented, verified, committed, and merged work. Retro findings for the same problem are combined only when it is resolved, reaches its limit, or yields a reusable lesson. Suggestions need separate approval before implementation; only approved, verifiable, in-project improvements within scope go to the implementer, while shared skills, global configuration, and cross-project suggestions are reported separately. The coordinator does not implement retro improvements directly, and `project-prose` does not grant that permission.

PR/MR delivery follows the active workflow's draft timing, including opening a draft before final review when the workflow calls for it. For tracker workflows that close tickets through PRs or when you request a PR, after the first ticket merges into the integration branch, push and open a draft PR when push and draft creation are each authorized, retaining closing references and reusing an existing draft. Draft status does not mean acceptance. Final body updates, comments, and conversion to ready-for-review each require separate authorization. Formal delivery still requires integration verification, two independent final reviews, and cleared blockers. See [Git delivery](../../skills/engineering/project-engineering/references/GIT-DELIVERY.md).

## Project startup and Git delivery

If your saved prompts use `$project-git`, see the [migration guide](project-git.md) for the replacement invocation.

For a new project or when you ask to establish conventions, the assistant checks existing rules and shows you a short proposal for missing Git conventions before writing the approved rule to `AGENTS.md` when the task authorizes project writes; otherwise it hands the confirmed change to an implementer or reports the proposal. It recommends a work branch by default and links to an existing contribution guide if that guide already owns the rule. See [project startup](../../skills/engineering/project-engineering/references/PROJECT-STARTUP.md).

You can also use this skill for a review or a local commit in an existing project. For example, in a repository with no `AGENTS.md`, a consistent history of structured English commit titles, and a current work branch:

```text
$skills:project-engineering
Commit only the login timeout fix. Leave the unrelated edits in the working tree.
```

The assistant uses the project's English title convention and reports the local commit. Format and language follow the task request, project rules and tooling, then consistent recent history. An unresolved language falls back to Chinese. Routine commits do not write project conventions. On the default branch, if neither the request nor project rules settle the branch choice, the assistant asks once. It also asks if it cannot identify the task's changes.

Commits, pushes, PR/MR publication, comments, and tracker edits each require explicit authorization. For PR/MR publication, use the installed upstream [pr skill](pr.md) for the body and verify the result on the hosting platform. See [Git delivery](../../skills/engineering/project-engineering/references/GIT-DELIVERY.md).
