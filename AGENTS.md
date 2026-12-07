# Repository Guidelines

## Project Structure

Skill layout, plugin manifests, decision filenames, and documentation links have machine checks; see [repository checks](docs/maintaining.md). Project decisions live in `docs/agents/adr/`.

## Development and Validation

Run checks from the repository root:

```sh
python3 -B -m scripts.check_repository
npx skills@latest add . --list
claude plugin validate .claude-plugin/plugin.json --strict
claude plugin validate .claude-plugin/marketplace.json --strict
```

The shared runner checks tests, decisions, documentation, and structure. CI runs it for instruction, documentation, and checker changes; [repository checks](docs/maintaining.md) owns the triggers and platform coverage. The `npx` and `claude` commands verify real host discovery and manifest acceptance, which these checks do not.

## Style and Naming

Write skill instructions in English. Follow existing four-space Python and two-space JSON/YAML indentation. Keep `SKILL.md` focused; link conditional details in supporting references. Preserve invocation policies set by project decisions.

## Testing Expectations

Keep `tests/` for behavioral regression tests of bundled skill scripts. Packaging changes must keep every bundled skill discoverable. Verify actual Claude and Codex discovery in isolated configuration directories; schema results and structure checks do not establish it.

## Decision Maintenance

Use this repository's [project-adr skill](skills/engineering/project-adr/SKILL.md) when creating or maintaining decision records, rather than an installed copy. Before proposing or implementing related work, search active decisions and read relevant proposals, choices, rejection reasons, and open questions. Check the creation criteria before the first proposal or record. During discussion, preserve durable constraints, evaluated alternatives, and substantial proposals in the existing topic owner. Checkpoint progress before pausing, distinguish selection from implementation, and apply the maintenance threshold before changing a record. Follow the [decision rules](docs/agents/adr/README.md) for creation criteria, lifecycle, maintenance, and checks.

## Submodules, Decisions, and Licensing

Before changing manifests or submodule policy, read the [packaging decisions](docs/agents/adr/). Maintain affected records with implementation changes.

For releases, follow [the version policy](docs/agents/adr/0003--repository-release-versions.md) and tag the merged `main` commit as `vX.Y.Z`.

Keep external upstream submodules unchecked out. Populating upstream collections can alter recursive discovery. Keep credentials outside repository files. Preserve third-party notices and synchronize original-content license copies with root `LICENSE`.

## Commits and Pull Requests

For reviews, read [review standards](CODING_STANDARDS.md).

Use focused commits and follow the [Git naming defaults](skills/engineering/project-git/references/CONVENTIONS.md) unless explicitly overridden.

Commit, push, and platform publication require explicit authorization. Preserve unrelated staged and unstaged work. PR descriptions should explain behavior, scope, validation actually performed, and remaining limitations. Include representative prompt examples for changed skill behavior and link relevant existing issues.

## Parallel Worktree Preference

- Enabled for this repository. Reuse this task's worktree or create an isolated worktree before implementation.
- Default location: the primary worktree's `.worktree/` directory. Honor an explicit task location.
- Preserve existing changes and task worktrees. Reuse this preference without asking again.
