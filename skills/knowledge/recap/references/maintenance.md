# Maintain or recover

Use this route for corrections, evidence review, guide edits, retained work, interrupted publication, or an external research inventory. Inspect only the requested or affected topics and links. A maintenance request does not run a capture or a sync of its own.

- **Retained work:** use the [operation inventory](operations.md#locate-retained-operations) to investigate missing candidates and old `ready` records; preserve unpublished work.
- **Guide maintenance:** update the [guide introduction](formats.md#guide-introduction) through a candidate with exact user approval. Its generated catalog remains helper-owned.
- **Research navigation:** for an explicitly selected external directory, [research inventory](operations.md#research-inventory) prints navigation without inferring capture status.
- **Read-only audit:** follow [bounded maintenance audit](operations.md#bounded-maintenance-audit) to inspect a selected scope and report findings without preparing or publishing changes.
- **Retrieval evaluation:** follow [retrieval baseline](search.md#retrieval-baseline) for an explicitly selected question set; report measured results separately from untested suggestions.
- **Evidence maintenance:** review dates trigger checking, not automatic invalidation. Reconcile evidence without erasing unresolved disagreement.
- **Recovery:** follow [interrupted publication](operations.md#publication-and-interrupted-recovery) before further library reads or writes. Successful historical corrections become new candidates and commits, preserving later valid work.
- **Sync retry:** report a failed commit and reason only when a retained failure output or other reliable evidence is available; the helper persists no sync-failure state, so say when the failure cannot be reconstructed. Give the optional retry command from [retry sync](setup.md#retry-sync), and run it only when the user explicitly asks.

A correction to published prose uses the [publication flow](operations.md#prepare-and-publish) with its evidence, approval and review rules.

Complete when every requested branch is finished or reported with its retained evidence, the affected topics and links are checked, and no unrelated worktree, branch or library path changed.
