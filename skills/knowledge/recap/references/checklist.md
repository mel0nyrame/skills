# Routine publication checklist

Use `python3 "$SKILL_DIR/scripts/knowledge.py" --root "$ROOT" COMMAND`. Global options precede the command. Run `doctor` before initialization. Resolve any reported portability errors first.

## First capture

After `doctor` passes, initialize only a new empty root with `init`, then read its generated `AGENTS.md`. Existing populated roots require [migration](operations.md#migrate-an-existing-library).

## Publication commands

Set a unique `OP`, the actual writer `ID`, a separate `INPUT` directory and a `PACKET` file outside formal paths. The [input-directory example](formats.md#packet-input-directory) supplies the initial topic/source/cursor batch.

| Order | Command | Completion criterion |
| --- | --- | --- |
| 1 | `begin OP --writer-id ID` | One operation-owned candidate and frozen base exist. |
| 2 | `PYTHONIOENCODING=utf-8 python3 "$SKILL_DIR/scripts/knowledge.py" --root "$ROOT" packet "$OP" --from-dir "$INPUT" > "$PACKET"` | POSIX shell: formal root and matching editing candidate are clean; command succeeds and the saved packet parses as UTF-8 JSON. It contains base hashes and the author's explicit reasons/evidence, outside formal paths. |
| 3 | `inspect PACKET` | Candidate validates; inspect its diff, source coverage and returned `approval_sha256`. |
| 4 | `integrate OP` | Candidate includes newer formal changes. If conflicts or review are required, follow [operations](operations.md#independent-review). |
| 5 | `publish OP --approved-sha256 HASH` | Use the latest candidate hash. Reserved changes also need the user's exact approval through `approve OP FILE`. |
| 6 | `cleanup OP` | Re-read saved knowledge and test retrieval first. This cleans only the matching, successfully published operation and branch; add `--temp` for eligible temporary extraction. Sync is a separate decision below. |

The packet command above is for POSIX shells, including Git Bash on Windows. For Windows PowerShell or any shell that transcodes redirection, use the [binary-output method](operations.md#utf-8-redirected-output); the environment setting alone cannot prevent shell transcoding.

Sync follows the [capture cleanup boundary](capture.md#5-publish-verify-and-clean-up). Append `--sync` only when the library already has a qualified private GitHub remote and the user or library rules allow transfer; that call pins the push to this operation's exact published commit. With no remote, ask once before running any command that creates one, as [confirm once](setup.md#confirm-once) describes, and keep the cleanup local until the user confirms. A remote that is public, internal, ambiguous or otherwise unsupported is a destination problem: stop and report it instead of creating or switching repositories.

Inspect substantive prose with the [standalone reading check](knowledge.md#built-in-writing-contract). Use the contract for the current step:

| Step or condition | Read |
| --- | --- |
| Recover a local source | [Extraction](sessions.md#helper-extraction), then [chunk display](sessions.md#read-extracted-chunks) |
| Resume a previous capture | [Continuity and gaps](sessions.md#completeness-and-incrementality) |
| Recover compressor-held originals | [Context-management tools](sessions.md#context-management-tools) |
| Write a topic | [Topic fields](formats.md#topic-input) and [body types](formats.md#body-templates) |
| Write a source or cursor | [Source record](formats.md#source-record) and [change packet](formats.md#change-packet) |
| Prepare `packet` inputs | [Input directory](formats.md#packet-input-directory) |
| Review the candidate or publish | [Approval and publication](operations.md#prepare-and-publish) |
| Integrate concurrent same-file edits | [Independent review](operations.md#independent-review) |
| Resume interrupted publication | [Recovery](operations.md#publication-and-interrupted-recovery) |

Group independent reads of these selected sections, the extraction receipt and current topic summaries in one host tool request. Keep source inspection, candidate review and publication as decision points. After a context summary, reopen only material whose required details were lost. Small sources use the same coverage, evidence and publication checks; their size does not determine merge complexity.

## Common corrections

If `inspect` fails after writing candidate material, retain that operation and inspect its status/diff before retrying. The candidate may be dirty even though nothing was published. Do not reset or clean the formal root to repair a candidate.

- Read a topic with `--purpose topic`, including before editing it.
- If the author check finds a defect in an ordinary `ready` candidate without approval or reviews, use [candidate revision](operations.md#revise-an-unapproved-candidate), then inspect the revised diff and latest hash. Keep defective candidates unpublished. Conflicts and reviewer rejections still use `resolve`.
- Preserve listed ignored files outside the candidate before retrying; never automatically prune them.
- Never change a partial receipt to complete by clearing its gaps. Re-extract with the supported adapter or disclose unresolved coverage.
