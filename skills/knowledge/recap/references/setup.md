# Private GitHub setup and sync

Use this route for remote configuration, private repository creation, or a sync retry. Command behavior and destination checks are owned by [private GitHub sync](operations.md#private-github-sync). Without a remote, the helper creates a private `recap-knowledge` repository under the authenticated `gh` account and pushes the formal branch history, including committed content later deleted from the branch tip. With a remote, it pushes only to one verifiable private `github.com` destination.

## Confirm once

A private repository puts knowledge off the local machine. One confirmation covers creation and transfer scope together:

- **Setup without transfer wording.** A request such as `$recap 设置私仓` or "set up a private repo" gets one confirmation. Name the destination: the default `recap-knowledge` under the `gh` account, or the library's configured `recap.github-repository` value. State that the helper creates a private repository when no remote exists, and that the push includes the formal branch history. With the user's confirmation, run `knowledge.py --root ROOT sync`; it creates only when no remote exists.
- **Explicit setup and sync.** `$recap 设置私仓并同步` or "set up and sync" already names creation and transfer. Run the same flow without asking again.
- **No remote after a capture.** The [capture route](capture.md#5-publish-verify-and-clean-up) asks the same single question at cleanup, before `cleanup OP --sync`. A library that already has a private remote skips the question and syncs by default.
- **Decline or defer.** Keep the verified local save and clean up locally; change no repository. Do not ask again in this conversation. A later explicit setup or sync request starts this route and receives the confirmation above.
- **Retry sync.** `$recap 重试同步`, or a verified capture after a failed sync, runs `knowledge.py --root ROOT sync` for the current formal branch without recapturing or creating another commit.

Choose a different repository name before the first sync with `git -C ROOT config --local recap.github-repository NAME`. The helper verifies repository identity and private visibility through `gh`. Public, internal, ambiguous or unsupported destinations stop the flow; so does a name already taken, because the helper does not adopt an existing repository.

Complete when sync reports success for the exact formal commit and destination, or the user declined or deferred and the library stayed local. Report a failure with its retained local save and the retriable command.
