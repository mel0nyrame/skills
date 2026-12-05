# Separate recap capture from GitHub transfer authorization

Status: implemented

## Problem

Recap publishes formal knowledge to a local Git commit. Users want optional GitHub synchronization, including private repository creation when no remote exists. They also want a standalone prompt that lets a personal agent offer capture after answering, without changing recap's explicit-only invocation policy.

## Decision

Keep the bot creation prompt outside `SKILL.md`. The deliverable is the creation prompt combined with the existing recap skill, not a second skill or merely instructions for an already configured bot. The bot offers capture after each substantive answer, excluding acknowledgments and capture status messages. The bot must obtain current user consent before invoking recap. Silence or an ambiguous reply does not authorize capture. Default to the name `拾知`. The host creates the bot and attaches the existing skill using its own capabilities. If bot creation, skill attachment, or access to the selected conversation is unavailable, report the missing capability rather than claiming success or substituting another capture path. Consent covers the last substantive answer and its necessary discussion context, not unrelated history.

Reuse the formal commit already produced by the [local publication workflow](../../../skills/knowledge/recap/references/operations.md#publication-and-interrupted-recovery). Do not stage files or create another commit for transport. Push all Git history reachable from the formal library branch without per-capture scope confirmation. Do not mirror other refs or upload local-only files; candidates, uncommitted drafts, and raw extraction remain local. Earlier reachable commits remain in scope even when their content is no longer present in the branch tip.

Run synchronization automatically after successful local verification when the library already has a GitHub remote. Derive remote presence from Git configuration rather than storing a duplicate Boolean. With an existing remote, push only when the helper can determine one authorized destination and verify that the push target is a private GitHub repository; do not prompt for routine transfer approval. With no remote, ask once before running the existing flow, and put repository creation and transfer scope in that one confirmation: a private repository is created under the authenticated `gh` account and the formal branch history is pushed. A declined, deferred or unanswered setup keeps the verified local save, changes no repository, and is not asked again in that conversation; later captures in the conversation stay local. A later explicit setup or sync request starts the [setup route](../../../skills/knowledge/recap/references/setup.md). A failed sync keeps the local save; a later capture returns to the same cleanup boundary, and a standalone retry runs only on an explicit retry request. A maintenance inspection that finds a failed sync reports the retry path without running it. Stop on public or non-GitHub targets, ambiguous destination, or divergent history; do not merge or force-push. Preserve and report the verified local save independently.

With no remote, default to `recap-knowledge` under the personal GitHub account authenticated by `gh`. Allow a repository name configured for the library. Do not adopt a repository merely because its name matches. On a name collision, let the user configure an existing remote or select a different name.

Use the next successful local save to retry a failed sync. Expose a separate sync retry that does not recapture the conversation or create a commit. No implementation or live GitHub operation is authorized by accepting this design alone.

Same-topic review found no existing owner for remote transfer or personal-agent-triggered capture. The [guide approval](0005--recap-guide-maintenance.md), [cursor normalization](0008--recap-published-cursor-paths.md), and [candidate revision](2026-11-17-recap-ready-candidate-revision.md) decisions continue to apply. None is superseded.

## Alternatives

- Create a private repository without asking. Not selected: the user wants one confirmation before a new private off-device copy and its history are created, while a configured remote keeps routine sync without repeated confirmation.
- Ask for transfer approval or scope selection on every capture. Not selected: repeated confirmation belongs only to the first setup of a library without a remote.
- Push to any configured remote without checking its visibility. Not selected: automatic transfer is limited to a determinable, verified private GitHub destination.
- Automatically reconcile or overwrite divergent history. Not selected: preserve knowledge that another device committed on the remote.
- Stage and commit again before pushing. Not recommended: the publisher already commits the verified candidate; new staging can pick up unrelated work.
- Offer capture after every message, including acknowledgments and capture reports. This follows a literal per-message cadence but adds noise and can create a confirmation loop. Not selected.

## Consequences and risks

Release the publication lock after selecting the exact commit. A separate sync lock prevents overlapping repository setup or push while other agents can still publish locally. Report local publication and remote transfer separately. A transport failure should not undo verified local publication. A private GitHub repository still discloses data outside the local machine to the service and to identities with access. Existing history may include content that is no longer present in the current files.

The confirmation is per conversation. No library state records a decline, so a new conversation can ask once again; persisting that answer would change the library schema and the helper contract.

Instruction-level behavior was exercised with independent fresh-context agents against disposable libraries, a stubbed `gh`, and a local push transport. Observed: a bare capture with no remote asked once and stayed local; later captures in the same conversation after an unanswered or deferred question stayed local without asking again; a configured private remote synced without a question; an explicit local-only request stayed local; a public remote stopped with a report and neither creation nor push; a capture after a failed creation stayed local without repeating the question; a maintenance status check reported the retry command without syncing; and an explicit setup-and-sync created and pushed without another confirmation. The simulation made no GitHub network call and wrote no real knowledge library. Uncovered: live `gh` authentication and network behavior, Windows host variants, concurrent maintenance during sync, and a full capture-authoring run, which this decision does not change.

The [sync contract](../../../skills/knowledge/recap/references/operations.md#private-github-sync) owns command behavior. The one-time confirmation lives in the [setup reference](../../../skills/knowledge/recap/references/setup.md#confirm-once) that the [routing decision](2026-12-05-recap-skill-routing.md) exposes as an entry route. Regression tests use a stubbed GitHub CLI and disposable Git repositories to check private creation, push destination checks, committed-history scope, publication-lock release during network calls, local failure isolation, and non-fast-forward rejection. The tests use the production Git push options and named remote with local-only transport. They do not contact GitHub or verify authentication against its live service. The [creation prompt](../../knowledge/recap-bot.md) and its Chinese counterpart define the consent and missing-capability paths. The prompt does not guarantee that a particular host supports those capabilities.
