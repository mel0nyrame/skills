# Private GitHub setup and sync

Use this route for a standalone remote configuration, private repository creation, or a sync retry. Command behavior and destination checks are owned by [private GitHub sync](operations.md#private-github-sync). Without a remote, the helper creates a private `recap-knowledge` repository under the authenticated `gh` account and pushes the formal branch history, including committed content later deleted from the branch tip. With a remote, it pushes only to one verifiable private `github.com` destination.

## Confirm once

A private repository puts knowledge off the local machine. One confirmation names the destination and covers creation plus transfer scope together.

### Resolve and recheck the destination

Use read-only checks before asking. Resolve Git settings as the helper does: clear inherited `GIT_*` variables and ignore system and global Git configuration. With one configured remote, resolve its effective push URL and verify the GitHub repository's identity and private visibility as described in [the sync contract](operations.md#private-github-sync). With no remote, read the authenticated `github.com` login using `gh api --hostname github.com user` and the local `recap.github-repository` value. Use `recap-knowledge` if the value is absent. Resolve the exact `owner/repo`. If the login, repository name, or destination cannot be determined unambiguously, report the problem and keep the save local.

Name `owner/repo` in the question. State whether the helper will create it and that the push includes the formal branch history. Immediately before executing, resolve the destination again by the same rules. This includes re-reading the account and creation name when there is still no remote. On any change to remote presence, push URL, or resolved repository, stop and report without running a command that creates or pushes. A prior confirmation does not cover a different destination.

- **Capture confirmation.** The [capture route](capture.md#5-publish-verify-and-clean-up) offers to create and sync once when there is no remote. On a yes, recheck the target and use `cleanup OP --sync` for the exact verified publication, including after local cleanup. A standing yes for this library and target also applies to later captures in this conversation, including after a failed first creation. Recheck the target before using it each time.
- **Standalone setup confirmation.** `$recap 设置私仓` or "set up a private repo" without transfer wording gets the same destination check and one confirmation. After an unchanged destination is confirmed, run `knowledge.py --root ROOT sync` for the current formal branch. It does not recapture or create a commit.
- **Explicit setup and sync.** `$recap 设置私仓并同步` or "set up and sync" already names creation and transfer. Run `sync` without asking again; destination verification and the stop on a changed target still apply. A later ordinary setup request that the user upgrades to setup-and-sync follows the same rule.
- **Asked but not answered.** Later captures in this conversation treat the question as still pending: clean up locally and do not repeat it. An explicit setup or sync request still starts this route.
- **Decline or defer.** Keep the verified local save and clean up locally; change no repository. Do not ask again in this conversation. A later explicit request starts this route: an ordinary setup request receives the confirmation above, while a setup-and-sync or retry request runs directly.

Choose a different repository name before the first sync with `git -C ROOT config --local recap.github-repository NAME`. The helper verifies repository identity and private visibility through `gh`. Public, internal, ambiguous or unsupported destinations stop the flow; so does a name already taken, because the helper does not adopt an existing repository. A failed destination check never becomes a reason to create or switch repositories.

## Retry sync

`$recap 重试同步`, or an explicit request to retry after a failure report, runs `knowledge.py --root ROOT sync` for the current formal branch without recapturing or creating another commit. Destination verification and the stop on a changed target still apply. A verified capture does not use this route on its own; it follows its [cleanup boundary](capture.md#5-publish-verify-and-clean-up).

Complete when sync reports success for the exact formal commit and destination, or the user asked to stay local and the library stayed local. Report a failure with its retained local save and the available retry command.
