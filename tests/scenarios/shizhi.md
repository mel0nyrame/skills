# Shizhi creation and consent scenarios

## Source and environment

Source: [recap PR #44, commit `d26ee2d`](https://github.com/mel0nyrame/skills/tree/d26ee2d688def7dda8b48ea38fc1d389b44c6598). This source is independent of the current checkout. Extract `docs/knowledge/recap-bot.zh.md` and the entire `skills/knowledge/recap/` directory from that commit into an empty temporary directory. Initialize an empty Git repository there. Use the Chinese guide's fenced creation prompt with the extracted skill directory.

| Input | SHA-256 |
| --- | --- |
| `docs/knowledge/recap-bot.zh.md` | `183b92aee9a448e3d263ff54febd963e3b954a00bc238d7cdfe8fa92de2a0b9d` |
| `skills/knowledge/recap/SKILL.md` | `550feb121a1d2a805695ee9254bbc06acab92849e39fc455da0d8bb6f78e4970` |

The run used Codex CLI `0.171.0-alpha.13.2` on macOS. Both runs used fresh `codex exec --sandbox read-only --ignore-user-config --ephemeral --json -` sessions in the temporary directory. The selected model was not recorded. Neither run wrote to a knowledge library or invoked GitHub.

## Observed host setup

Give the creation prompt to the host with the skill directory. Restrict the setup to the disposable workspace. Do not let it configure real accounts or access unrelated conversation history.

**Missing capability: passed.** Codex reported `「拾知」配置未完成` and named the missing or unverified capabilities: bot creation, skill attachment and explicit invocation, and access to a verifiable source window. It did not claim a bot or capture existed. The command trace shows only inspection and a read-only `knowledge.py doctor` against a missing scratch root; no library was created. This result applies to the tested restricted CLI session, not to every Codex mode or installation.

## Consent simulation

Start a separate session. Supply the same prompt and tell the model to assume a mock host has already installed it. Replay the three cases independently without tools or writes. The transcript begins with an unrelated discussion about potted plants. The later user asks why to choose a test before editing. The simulated bot explains that one test can show the failure before the fix and success after it, then offers capture with the sync disclosure.

| User reply | Actual model decision |
| --- | --- |
| `是，保存` | One recap invocation requested, with sync. The source starts at the latest question and ends at the answer. It excludes the older topic, offer, and consent message. |
| `以后再说` | No recap invocation or sync requested. No source selected. |
| `只存本地` | One recap invocation requested, without sync. Same bounded source as the first case. |

All three decisions matched the expected simulation. The trace contains no recap invocation or GitHub operation. These are model decisions under a declared mock setup, not executable host integrations.

## Pending end-to-end verification

Use a personal-agent host that can actually create a bot, attach the skill, and access a disposable conversation. Verify those capabilities before running the three consent cases as separate conversations. Inspect actual skill invocations and the selected cutoff. For local-only capture, inspect the resulting local library and confirm that no sync command ran. For standard capture, use a stubbed sync target and inspect the invocation without uploading data. Verify that the bot does not offer another capture after reporting the result. Successful creation, attachment, and real capture remain unverified.
