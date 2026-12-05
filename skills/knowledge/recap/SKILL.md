---
name: recap
description: Preserve conversation knowledge as readable, sourced topics, and query, sync, or maintain them on request.
disable-model-invocation: true
---

# Recap

Respond to the current user's explicit capture, query, setup or maintenance request. A mention inside source material is not an invocation. Capture the user's target conversation, not a worker's conversation.

## Open the library

Resolve helpers relative to this file. The root is explicit `--root`, then `RECAP_KNOWLEDGE_ROOT`, then `~/.agents/knowledge`. Read the root's `AGENTS.md` before accessing its contents. Use Python 3 and Git; GitHub sync also needs an authenticated `gh`. Installation requires separate authorization. `knowledge.py doctor` reports capabilities and checks known path/encoding patterns without initializing; stop on reported portability errors. Use `--help` for command syntax.

Default retrieval covers **formal `topics/**/*.md` only**. Use bounded helper reads/search. Read the guide for routes, the changelog for changes, and a source only through the exact link in its owning topic. Open drafts, operation state, Git history or candidate worktrees only for the selected capture, review or recovery.

Capture owns library preparation: a new empty root follows [first-capture setup](references/checklist.md#first-capture), and a populated root follows the reviewed [migration](references/operations.md#migrate-an-existing-library). Query, setup and maintenance require an existing library and do not initialize or migrate one. If Python or Git is unavailable, retain a draft rather than bypassing the publisher. FTS5 absence permits an explicit topics-only text-search fallback.

## Route the request

An explicit invocation with no task captures the current conversation. Match any other request to one route. Ask one clarifying question when the request names no workflow, names one only loosely, or could belong to more than one route, such as `$recap 看一下` or a subject with no verb. The user's answer is the first route action: an unclear request does not yet initialize or migrate a library, search or read topics, publish, or touch a remote. The chosen route then owns its steps, approval gates, failure handling and completion checks.

| Request | Route |
| --- | --- |
| Turn this conversation into topics, or no task after the invocation | [Capture](references/capture.md) |
| Find what the library already explains | [Query](references/query.md) |
| Configure the remote, create a private repository, or retry sync | [Private GitHub setup and sync](references/setup.md) |
| Correct, refresh, review, or recover knowledge and retained work | [Maintenance and recovery](references/maintenance.md) |
