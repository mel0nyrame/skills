# Separate recap capture from GitHub transfer authorization

Status: implemented

## Problem

Recap publishes formal knowledge to a local Git commit. Users want optional GitHub synchronization, including private repository creation when no remote exists. They also want a standalone prompt that lets a personal agent offer capture after answering, without changing recap's explicit-only invocation policy.

## Decision

Keep the bot creation prompt outside `SKILL.md`. The deliverable is the creation prompt combined with the existing recap skill, not a second skill or merely instructions for an already configured bot. The bot offers capture after each substantive answer, excluding acknowledgments and capture status messages. The bot must obtain current user consent before invoking recap. Silence or an ambiguous reply does not authorize capture. Default to the name `拾知`. The host creates the bot and attaches the existing skill using its own capabilities. If bot creation, skill attachment, or access to the selected conversation is unavailable, report the missing capability rather than claiming success or substituting another capture path. Consent covers the last substantive answer and its necessary discussion context, not unrelated history.

Reuse the formal commit already produced by the [local publication workflow](../../../skills/knowledge/recap/references/operations.md#publication-and-interrupted-recovery). Do not stage files or create another commit for transport. Push all Git history reachable from the formal library branch without per-capture scope confirmation. Do not mirror other refs or upload local-only files; candidates, uncommitted drafts, and raw extraction remain local. Earlier reachable commits remain in scope even when their content is no longer present in the branch tip.

Run synchronization automatically after successful local verification, without an agent inspecting remote configuration on each run. Derive remote presence from Git configuration rather than storing a duplicate Boolean. With no remote, use `gh` to create a private GitHub repository. With an existing remote, push only when the helper can determine one authorized destination and verify that the push target is a private GitHub repository. Do not prompt for routine transfer approval. Stop on public or non-GitHub targets, ambiguous destination, or divergent history; do not merge or force-push. Preserve and report the verified local save independently.

With no remote, default to `recap-knowledge` under the personal GitHub account authenticated by `gh`. Allow a repository name configured for the library. Do not adopt a repository merely because its name matches. On a name collision, let the user configure an existing remote or select a different name.

Use the next successful local save to retry a failed sync. Expose a separate sync retry that does not recapture the conversation or create a commit. No implementation or live GitHub operation is authorized by accepting this design alone.

Same-topic review found no existing owner for remote transfer or personal-agent-triggered capture. The [guide approval](0005--recap-guide-maintenance.md), [cursor normalization](0008--recap-published-cursor-paths.md), and [candidate revision](2026-11-17-recap-ready-candidate-revision.md) decisions continue to apply. None is superseded.

## Alternatives

- Ask for transfer approval or scope selection on every capture. Not selected: the user wants routine synchronization without agent checks or repeated confirmation.
- Push to any configured remote without checking its visibility. Not selected: automatic transfer is limited to a determinable, verified private GitHub destination.
- Automatically reconcile or overwrite divergent history. Not selected: preserve knowledge that another device committed on the remote.
- Stage and commit again before pushing. Not recommended: the publisher already commits the verified candidate; new staging can pick up unrelated work.
- Offer capture after every message, including acknowledgments and capture reports. This follows a literal per-message cadence but adds noise and can create a confirmation loop. Not selected.

## Consequences and risks

Release the publication lock after selecting the exact commit. A separate sync lock prevents overlapping repository setup or push while other agents can still publish locally. Report local publication and remote transfer separately. A transport failure should not undo verified local publication. A private GitHub repository still discloses data outside the local machine to the service and to identities with access. Existing history may include content that is no longer present in the current files.

The [sync contract](../../../skills/knowledge/recap/references/operations.md#private-github-sync) owns command behavior. Regression tests use a stubbed GitHub CLI and disposable Git repositories to check private creation, push destination checks, committed-history scope, publication-lock release during network calls, local failure isolation, and non-fast-forward rejection. The tests use the production Git push options and named remote with local-only transport. They do not contact GitHub or verify authentication against its live service. The [creation prompt](../../knowledge/recap-bot.md) and its Chinese counterpart define the consent and missing-capability paths. The prompt does not guarantee that a particular host supports those capabilities.
