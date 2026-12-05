# Private GitHub setup and sync

Use this route for a standalone remote configuration, private repository creation, or a sync retry. Command behavior and destination checks are owned by [private GitHub sync](operations.md#private-github-sync). Without a remote, the helper creates a private `recap-knowledge` repository under the authenticated `gh` account and pushes the formal branch history, including committed content later deleted from the branch tip. With a remote, it pushes only to one verifiable private `github.com` destination.

## Confirm once

A private repository puts knowledge off the local machine. One confirmation names the destination and covers creation plus transfer scope together.

- **Capture confirmation.** When [capture cleanup](capture.md#5-publish-verify-and-clean-up) finds no remote and no standing confirmation, it asks once whether to create a private repository and push the formal branch history. On a yes it runs `cleanup OP --sync`, which pins that operation's published commit; after an earlier local cleanup, the same command is rerun. The confirmation stands for later captures in the conversation, including a retry after its first creation fails, until the user declines or changes the destination.
- **Standalone setup confirmation.** `$recap 设置私仓` or "set up a private repo" without transfer wording gets one confirmation that names the destination the helper will actually use.

  - **A remote exists:** resolve the single remote's effective push URL and its GitHub repository. The confirmation names that target and states that the helper verifies its identity and private visibility. Do not offer a creation name; the helper uses the existing remote.
  - **No remote:** the confirmation names the authenticated `gh` account and the repository the helper will create: the default `recap-knowledge`, or the library's configured `recap.github-repository` value. State that creation is private and the push includes the formal branch history.
  - **After the user confirms:** re-read remote presence and the effective push URL before running `knowledge.py --root ROOT sync`. If a remote appeared or disappeared, or the push target differs from the confirmed one, stop and report the change; the old confirmation does not authorize the new target. With an unchanged, verified target, run `sync`; this does not recapture or create a commit.
- **Explicit setup and sync.** `$recap 设置私仓并同步` or "set up and sync" already names creation and transfer. Run `sync` without asking again; destination verification and the stop on a changed target still apply. A later ordinary setup request that the user upgrades to setup-and-sync follows the same rule.
- **Asked but not answered.** Later captures in this conversation treat the question as still pending: clean up locally and do not repeat it. An explicit setup or sync request still starts this route.
- **Decline or defer.** Keep the verified local save and clean up locally; change no repository. Do not ask again in this conversation. A later explicit request starts this route: an ordinary setup request receives the confirmation above, while a setup-and-sync or retry request runs directly.

Choose a different repository name before the first sync with `git -C ROOT config --local recap.github-repository NAME`. The helper verifies repository identity and private visibility through `gh`. Public, internal, ambiguous or unsupported destinations stop the flow; so does a name already taken, because the helper does not adopt an existing repository. A failed destination check never becomes a reason to create or switch repositories.

## Retry sync

`$recap 重试同步`, or an explicit request to retry after a failure report, runs `knowledge.py --root ROOT sync` for the current formal branch without recapturing or creating another commit. Destination verification and the stop on a changed target still apply. A verified capture does not use this route on its own; it follows its [cleanup boundary](capture.md#5-publish-verify-and-clean-up).

Complete when sync reports success for the exact formal commit and destination, or the user asked to stay local and the library stayed local. Report a failure with its retained local save and the available retry command.
