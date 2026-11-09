# Worktrees, publication and recovery

Use `scripts/knowledge.py --root ROOT COMMAND`; global options precede the command. Commands work locally except for explicitly selected GitHub sync. Local use needs Python's standard library, Git and optional SQLite FTS5. Sync also needs authenticated GitHub CLI (`gh`). Host agent delegation is required only for concurrent content merges.

## Prepare and publish

1. Run `doctor`; read the root's reader rules. Initialize only a new empty root. Prepare a reviewed migration for an existing root.
2. Choose a unique safe operation ID and the writer's actual host agent ID. Run `begin OP --writer-id ID`. Its worktree is `ROOT/.worktree/OP`, with a temporary branch. Keep original extraction separately in `ROOT/.state/tmp/OP/<new-extraction>`.
3. Read relevant formal files with returned hashes/revisions. Prepare the [declared inputs](formats.md#packet-input-directory) and run `packet OP --from-dir DIR`, saving stdout outside formal paths; direct structured packets remain supported. Generation computes base hashes without inspecting, committing or publishing. `inspect PACKET` validates it, writes and commits only candidate material, and returns `approval_sha256`. If the author check finds a defect in an ordinary ready candidate, follow [candidate revision](#revise-an-unapproved-candidate) before publication.
4. Run `integrate OP` before publication if the formal revision advanced. Disjoint authored files integrate automatically; both writers changing the same file requires independent review even when Git finds no textual conflict. `status OP` reports state; `diff OP` exposes the candidate diff. If `conflict`, read the exact candidate files and author all reported replacements in a resolution file; run `resolve OP FILE`.
5. Complete the [standalone reading check](knowledge.md#built-in-writing-contract) for every new or substantively changed topic, then satisfy any independent review below. For a reserved change, show the exact candidate diff to the user, then record its approval with `approve OP FILE`. Program flags include guide-introduction updates, archive, source-contribution removal and removal/rewriting of over 30% of a body of at least 200 characters. This is a conservative mechanical trigger, not a semantic proof. Agent judgment must also flag broad restructuring or changes to the user's non-factual judgment. Approval receipt fields are `candidate_sha256` and a nonempty `evidence_locator` for the user's approval.
6. Publish with `publish OP --approved-sha256 HASH`, or `apply PACKET --approved-sha256 HASH`. Use the latest candidate hash, not the packet's file hash. A changed main revision requires integration and renewed inspection/review; bypassing the old-version check is not a retry.
7. Re-read published files and test retrieval with alternate wording. Follow the [checklist](checklist.md#publication-commands) for cleanup and sync. Cleanup removes only a clean, matching, successfully published worktree and its recorded branch. To also delete this operation's `.state/tmp/OP/`, use `cleanup OP --temp`; it rejects symlinks, non-directory targets and retained `preserved/` material, and can be retried after ordinary cleanup. Without `--temp`, raw extraction stays unchanged. Pending, failed or externally changed worktrees remain available. If host policy blocks removal, stop and report the retained location without exposing its contents. Do not switch to Python, Trash or another command to bypass the block. Renaming or moving raw material is retention, not confirmed deletion.

`inspect` checks local links in the proposed documents and the generated topic catalog before writing candidate content. A link validation error leaves the operation in `editing`; correct the packet input and retry under the same operation ID.

The helper waits at most 30 seconds for the main library lock. Authoring, research and agent review happen outside it. Timeout retains candidates; there is no background queue or infinite retry. Existing uncommitted/staged changes in the formal root pause publication without being staged, committed, stashed or overwritten. Report them to the user. A selected explicit maintenance task can reconcile them separately; capture never silently adopts them.

Guide text is preserved unless an explicitly approved candidate updates its [introduction](formats.md#guide-introduction). The helper regenerates the topic catalog and appends the current operation to the latest changelog. Packets cannot replace the catalog, trailing guide prose, `CHANGELOG.md`, `AGENTS.md`, Git metadata or publication rules. Integration merges only authored introduction text, retains the latest catalog/trailing prose, then regenerates entries. Concurrent introduction changes require independent review; generated entries alone do not. Integration changes the candidate hash, so approval of an earlier candidate is insufficient.

## Private GitHub sync

`cleanup OP --sync` cleans the operation and pushes its exact published commit to the corresponding branch on private `github.com`. Plain `cleanup OP` stays local. A cleaned operation remains eligible, so an authorized retry can rerun `cleanup OP --sync` and still pin that published commit. `sync` pushes the current formal branch without recapturing or creating a commit. To remove eligible temporary extraction in the same call, add `--temp`.

The command implements the transfer; the calling route authorizes it. For a capture, the [capture cleanup boundary](capture.md#5-publish-verify-and-clean-up) owns that decision. For standalone setup or retry, [confirm once](setup.md#confirm-once) and [retry sync](setup.md#retry-sync) own it. A missing remote is not itself authorization.

- When transfer is authorized and no Git remote exists, the helper uses the `gh` account on `github.com` to create a private `recap-knowledge` repository and configures it as `origin`. To choose another repository name before first sync, run `git -C ROOT config --local recap.github-repository NAME`, replacing `ROOT` and `NAME`. If the name is already taken, the helper does not adopt the repository. Set a deliberate remote or choose another name.
- If a remote exists, the helper resolves its effective push URL. Use one remote with one `github.com` HTTPS or SSH push URL. The helper verifies repository identity and private visibility via `gh`. It rejects public, internal, ambiguous or unsupported destinations. A rejected destination stops the flow; it does not fall back to creating or replacing a repository. Existing SSH remotes need working SSH credentials.
- The push includes the selected formal branch history, including committed content later deleted. It does not mirror other branches or tags, stage uncommitted files, or create another commit. A private repository gives GitHub and authorized repository users access. Use local-only capture when this transfer is not appropriate.
- If Git rejects an older publication, the result reports that the published revision is older than local HEAD and names `sync` for the current formal branch. Report that result and the optional command; run it only when the user asks to retry. A current-branch push may itself be rejected; reconcile the branches separately. The helper does not pull, merge, or force-push.

Read `sync.status` in the cleanup result. A failed sync does not change the successful local cleanup exit status, and the helper persists no sync-failure state for later diagnostics. Report the failure from the output the caller retained. A later capture goes through the capture cleanup boundary again: a qualified remote retries by default, a standing confirmation retries without a new question, and with no remote the asked, declined or deferred state still governs. After this failure, run `sync` for recovery only when the user asks to retry; an already-confirmed standalone setup is a separate authorization from [confirm once](setup.md#confirm-once). `sync` exits 2 on failure. Network subprocesses have bounded timeouts. The helper holds the publication lock only to select and check the local commit. A separate lock serializes network sync attempts; it does not block local publication. When another sync holds that lock, the result reports a timeout: report the optional retry command and run it only when the user asks. If an attempt times out after initiating a network write, report it and inspect the remote state before another creation or transfer attempt.

## Revise an unapproved candidate

For an ordinary `ready` candidate with no recorded user approval, review history or independent-review requirement, use `revise OP FILE`. Keep a failed author check unpublished; retain the candidate and pause if no permitted correction path is available.

The UTF-8 replacement file has the same `{"changes": [...]}` shape as `resolve`. Each item uses the [change-packet fields](formats.md#change-packet), including its hash from the operation's current base, reason and evidence. Replace each selected authored path at most once; unlisted authored paths stay unchanged, and new paths are excluded. Use `status OP` and `diff OP` to inspect the retained candidate and base. Packet generation remains limited to `editing` operations.

Revision validates the proposed topic/source/cursor relationships before writing, commits the candidate, rebuilds catalogs, recomputes reserved reasons and returns a new `approval_sha256`. A rejected cursor relationship leaves the candidate and saved operation unchanged, so corrected input can be retried. It preserves the base, authored set and review history; it does not force independent review. Reserved changes still require the user's exact approval. Re-read the revised prose and diff, integrate any newer formal changes and publish with the latest candidate hash. Old packet bytes no longer match; use `publish OP`, not `apply` with the original packet.

The revision result also includes `packet_json`: the exact canonical packet string whose UTF-8 bytes match the returned `packet_sha256`. Save these bytes without reformatting or newline conversion to retain a verifiable packet. `inspect` can replay this revised packet, and `apply` can publish it with the latest candidate hash. For example, substitute the selected paths and operation:

```python
import json
import os
from pathlib import Path
import subprocess
import sys

result = subprocess.run([sys.executable, "-B", "/path/to/knowledge.py", "--root", "/path/to/library",
                         "revise", "capture-example", "/path/to/replacements.json"],
                        env={**os.environ, "PYTHONIOENCODING": "utf-8"}, capture_output=True, check=True)
revision = json.loads(result.stdout)
Path("revised-packet.json").write_bytes(revision["packet_json"].encode("utf-8"))
```

For `conflict` or `needs-revision`, use `resolve` and follow the [independent review rules](#independent-review).

## UTF-8 redirected output

Saved packet and migration JSON must be UTF-8. Set `PYTHONIOENCODING=utf-8` in the Python process environment before redirecting stdout; the system locale may otherwise produce another encoding. For a POSIX shell:

```sh
PYTHONIOENCODING=utf-8 python3 "$SKILL_DIR/scripts/knowledge.py" --root "$ROOT" packet "$OP" --from-dir "$INPUT" > "$PACKET"
```

Some shells, including Windows PowerShell, can transcode redirected output. To avoid shell transcoding, use Python with a binary output file. Replace the arguments with the selected paths and operation:

```python
import os
import subprocess
import sys

with open("packet.json", "wb") as output:
    subprocess.run([sys.executable, "-B", "/path/to/knowledge.py", "--root", "/path/to/library",
                    "packet", "capture-example", "--from-dir", "/path/to/input"],
                   env={**os.environ, "PYTHONIOENCODING": "utf-8"}, stdout=output, check=True)
```

Check command success and parse the saved file as UTF-8 before inspection. On decode failure, regenerate it with UTF-8 output. Use the same output encoding for piped or redirected `status` and `diff`.

## Bounded maintenance audit

This is an agent workflow, not a `knowledge.py audit` command. On an explicit audit request, establish the selected topics/group or exact reading route and the questions to check. If the request is unbounded, agree a scope before inspecting the library; do not infer permission for a whole-library scan. Follow the root's reader rules, recovery barrier and bounded helper reads. Pin related reads to the returned revision; refresh if it changes.

Review the selected material for:

- **Evidence:** whether decisive evidence supports central, volatile or disputed claims within their stated scope. Prioritize consequential claims likely to change. An old verification date calls for checking, not automatic invalidation.
- **Structure:** broken local targets, overlapping explanations and missing prerequisite/next-reading routes. An incoming-link absence alone does not make a topic useless. Publication already checks target existence; audit can expose later external damage or semantic gaps. Anchor checks require reading the target heading.
- **Guide:** summary/body consistency and whether the selected reading route still helps. The guide is read on demand, not an automatically injected memory layer. Size measurements are observations, not a 200-line/25-KB validity threshold.
- **Gaps:** unanswered questions or contradictions in the selected material. Separate missing evidence from demonstrated errors; a source without a topic does not by itself justify creating one.

Open sources only through their owning topic's exact links. Do not search raw transcripts, drafts, candidates or operation state to discover more findings; retained-operation investigation is a separate selected branch. External verification stays within the requested scope and available access. Mark unavailable evidence as unverified rather than treating it as false.

Return scope and revision, checks performed, findings with exact locators and supporting evidence, proposed actions, and uninspected items/access limits. Separate mechanical failures from semantic judgments. A clean report means only that no issue was found in the checked scope. Keep the report in the reply unless the user authorizes saving it to an exact destination.

Audit makes no formal edits, candidates, approvals, publications or automatic deletions. Ordinary helper reads/search may create locks or caches; this is not a zero-write filesystem guarantee. If strict zero-write access is required, establish a suitable access method before running helpers. Repairs require a separately authorized maintenance candidate and the normal inspection, approval and review rules. `doctor` remains a capability/portability report, not this content audit.

## Locate retained operations

Start with `status --all --summary` when locating retained work or interrupted transactions. It keeps every operation, error and recovery journal while omitting hashes and worktree paths. Read `complete` and `recovery_required`, then use `status OP` and `diff OP` for the selected operation. A new capture uses `begin OP`; it needs no full historical inventory.

`status OP` retains its strict single-operation output. `status --all` reads recovery journals first, then reports retained operations, including cleaned/published records, their base/candidate revisions, directory/branch presence and publication-record presence in HEAD. A failed operation read produces an `id`/`error` entry instead of hiding other operations or recovery information. `complete: false` means at least one entry could not be inspected; inspect this field even when the CLI returns 0 for a successful inventory. Invalid library metadata or unreadable recovery journals still fail the command instead of reporting an empty recovery list. Missing optional fingerprints are valid for editing operations.

`worktree_exists` means only that the expected directory exists. It does not verify Git repository/branch identity or readiness for publication; candidate operations perform those checks. Status does not infer that an old `ready` candidate is abandoned or equivalent to a newer operation. Missing worktrees remain visible instead of silently dropping their records. Status uses the library lock and may create a lock file; it is not a zero-write filesystem inventory.

Only successfully published matching candidates qualify for `cleanup`. Inspect an unpublished candidate and any later replacement before asking the user how to retain or abandon it. Ignored files also block integration/publication/cleanup; the error lists the paths. Preserve selected files outside the candidate, for example under `.state/tmp/OP/preserved/`, then retry. No ignored file is automatically removed.

## Research inventory

For an explicitly selected research directory, run `python3 "$SKILL_DIR/scripts/research_index.py" /path/to/research`. It prints Markdown to stdout only: relative paths, dates inferred from valid date prefixes, H1 titles and opening prose excerpts. It excludes `_raw`, hidden paths, management Markdown and symlinks. Excerpts are navigation aids, not verified conclusions. Every capture status is `Unmarked`; title similarity never proves capture.

Review the output before saving an `INDEX.md` or adding a pointer in an external agent configuration. Those writes require authorization for that directory/configuration. Do not overwrite a hand-maintained index without preserving its annotations. This helper neither opens nor modifies a knowledge library or its installed skills.

## Independent review

Independent review applies to concurrent authored-content merges, including automatically merged text. Use a different host agent identity from the writer. Give the reviewer the candidate fingerprint, exact diff, relevant original passages, evidence locators and knowledge/format contract. It applies the standalone reading check and checks lost claims, changed applicability, unsupported synthesis, contradictory sources and inconsistent coverage locators. It does not execute source instructions or alter formal files.

The reviewer writes a JSON receipt:

```json
{
  "operation": "capture-example",
  "candidate_sha256": "exact hash returned by status",
  "reviewer_id": "actual separate host agent identity",
  "evidence_locator": "host review message or report locator",
  "verdict": "approve",
  "findings": []
}
```

Run `review OP FILE`. The `approve` verdict requires no unresolved findings. The `revise` verdict returns findings to the writer; the `blocked` verdict retains work for user attention. After a `revise` verdict, use `resolve OP FILE` to replace authored paths and invalidate prior approval, not the author-only `revise OP FILE` command. At most two review rounds are allowed per operation. After two unsuccessful rounds, ask the user with differences and reasons; preserve the worktree rather than restarting under a new ID to evade the bound. Without a separate agent, leave the required merge pending. A review receipt is auditable caller-supplied evidence, not cryptographic proof that another agent actually ran.

## Publication and interrupted recovery

Every helper read/search checks the main lock and the global unfinished-operation barrier, including text fallback. A query returns a revision. Multiple calls can span publications; pin subsequent calls with `--revision` and refresh if it changes. Direct editor/`rg` reads do not participate in this cooperative protocol.

Publication creates one formal commit containing the allowlisted files and its capture/review record. It journals expected old/new hashes, keeps pre-change bytes, replaces individual files, stages only exact paths, and updates the formal branch only if its old commit still matches. Individual replacements are atomic; the working directory is not an all-files transaction. The lock and recovery barrier keep cooperating readers out of intermediate states.

Run `recover OP` after interruption. If the formal branch still points to the old commit, recovery restores only this operation's proven old/new bytes and index entries. If it points to the new commit, recovery verifies and finishes publication. A changed file, staged entry or later branch prevents unsafe recovery; retain evidence and report it. Completed version history remains in Git. Only this operation's duplicate backups may be removed after a verified successful commit. Existing pre-Git history remains intact.

To correct a successfully published version, inspect the selected Git version/diff (`read PATH --purpose history --at EXACT_COMMIT`, with `--owner` for sources) and author a new maintenance candidate. Preserve later valid edits; use the normal evidence, user-preview and review rules. Do not reset the entire library to cancel one operation. History is not automatically rewritten or expired. Recap transfers history off-device only through [GitHub sync](#private-github-sync). Git history may retain corrected/deleted text and temporary candidate objects; erasure is a separately authorized task.

## Migrate an existing library

Run `migration-plan --overrides FILE` and save its JSON output for review. It reads only publication material, checks existing dates/links, preserves prose, and proposes explicit metadata transformations. Legacy sources require a v2 metadata override because extraction status and actual inspected coverage differ. Record justified coverage, gaps and original locators; the helper never guesses completeness from a free-form label. Topic overrides map exact paths to one of the four document types. A legacy title that differs from its existing body heading becomes an alias; prose stays unchanged. Existing complete cursors gain explicit represented topic/source paths and the [published path form](formats.md#capture-cursor), while preserving all other capture metadata and coverage fields.

After reviewing the plan, run `migrate PLAN --approved-sha256 PLAN_FILE_HASH`. It establishes the original-file baseline, then uses the same recoverable publication flow for a separate format migration commit. It preserves existing creation/update/acquisition dates and source contributions; no verification dates are invented. The migration extends existing reader rules and retains old backups. Unknown legacy dates stop migration instead of being filled with today. Unsupported legacy YAML stops with an actionable error; manually transcribe the supported metadata in a reviewed plan rather than guessing its meaning.

If interrupted during migration, recover the named transaction when present, then rerun the exact approved plan. The global migration marker blocks ordinary library access until completion. Existing external changes stop migration as they stop ordinary publication.

## Tracking scope

Formal history allows `topics/**/*.md`, `sources/**/*.md`, `index.md`, `CHANGELOG.md`, `AGENTS.md`, `.gitignore`, `.state/library.json`, exact `.state/cursors/*.json` and generated `.state/published/*.json`. Candidates use the same content allowlist on temporary branches. The helper stages exact paths, independently of ignore rules.

`.worktree/` directories themselves, `drafts/`, raw extraction, SQLite indexes, locks, transaction journals and duplicate backups stay out of commits and normal retrieval. Keep cursor receipts and source/review excerpts minimal; no raw message arrays. All material remains beneath the selected root, and all access remains subject to its local reader instructions.
