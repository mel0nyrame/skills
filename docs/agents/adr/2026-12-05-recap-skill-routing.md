# Route recap requests to workflow references

Status: implemented

## Problem

The [recap entry point](../../../skills/knowledge/recap/SKILL.md) contains both request selection and detailed instructions, especially for capture. The user wants a shorter entry point that selects a workflow and points to its instructions. The [pstack entry point](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/SKILL.md#playbooks) provides the reference pattern of matching a request and opening its playbook.

## Decision

Replace the body of `SKILL.md` with invocation rules, shared access constraints, and a routing table. Give each route a direct link to its steps and completion checks under `references/`. Keep source selection, evidence, file formats, search, and publication rules with their existing owners.

The user confirmed four routes. Keep invocation explicit-only. An explicit invocation with no task captures the current conversation. Clarify ambiguous instructions before selecting a route, including a request that could fit more than one route, before any route work begins.

- **Capture.** [capture.md](../../../skills/knowledge/recap/references/capture.md) keeps the existing capture workflow, including first-capture preparation, publication, verification, and post-publication sync.
- **Query.** [query.md](../../../skills/knowledge/recap/references/query.md) keeps the existing formal-topic search and source-reading rules.
- **Private GitHub setup and sync.** [setup.md](../../../skills/knowledge/recap/references/setup.md) clarifies whether to sync when the user asks for setup without specifying transfer, with one confirmation covering repository creation and transfer scope. An explicit setup-and-sync or sync retry uses the existing [sync procedure](../../../skills/knowledge/recap/references/operations.md#private-github-sync). With no remote, that procedure can create a private repository and push the formal branch history in one run.
- **Maintenance.** [maintenance.md](../../../skills/knowledge/recap/references/maintenance.md) routes evidence checks, topic corrections, guide edits, retained-operation inspection, interrupted-publication recovery, and external research inventory. Preserve the existing recovery checks on all affected library reads and writes.

## Alternatives

- Treat ambiguous requests as capture. The user selected clarification before entering a writing workflow.
- Place query under maintenance. The user selected a direct query route for ordinary retrieval.
- Expose only a standalone retry. The user selected a shared setup and sync route so the entry point also covers initial remote configuration.

## Consequences and risks

`SKILL.md` now holds invocation rules, shared access constraints and the four-route table. Capture steps, completion checks and approval gates moved to `capture.md`, query steps to `query.md`, the setup confirmation to `setup.md`, and the maintenance branches to `maintenance.md`; the helper commands and their checks are unchanged. The capture sync boundary now asks once before creating a repository, as the [GitHub transfer decision](2026-11-29-recap-github-sync-and-personal-agent.md) records.

Representative prompts were checked against the router and its linked instructions: a bare invocation and an explicit capture request reach capture; `$recap 看一下` starts with a clarification; a knowledge question reaches query; setup without transfer wording reaches the combined confirmation; explicit setup-and-sync and sync retry skip it; evidence review and interrupted recovery reach maintenance. An invocation that could fit several routes asked which one before initializing, searching or touching a remote. The repository test suite, the decision-record check, and the documentation link and anchor check pass. Scripted scenario runs in disposable libraries observed the routing and capture boundaries recorded by the [GitHub transfer decision](2026-11-29-recap-github-sync-and-personal-agent.md); their receipts bind to the tested instruction hashes outside this record, and routing remains model guidance rather than a script-enforced dispatch.

Routing stays prompt-level guidance: no script enforces the selected route, and a router edit must keep its row and reference file consistent. The [GitHub transfer decision](2026-11-29-recap-github-sync-and-personal-agent.md) now owns the one-time setup confirmation for a library without a remote; the [query decision](0004--recap-lexical-search-contract.md), [guide decision](0005--recap-guide-maintenance.md), [cursor decision](0008--recap-published-cursor-paths.md), and [candidate revision decision](2026-11-17-recap-ready-candidate-revision.md) continue to govern their respective workflows.
