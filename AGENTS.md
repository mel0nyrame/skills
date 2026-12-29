# Repository instructions

Preserve user changes. Reuse the task's isolated worktree or create one under the primary worktree's `.worktree/`, unless the task specifies a location. Commit, push, or publish only with explicit authorization. Keep credentials outside the repository.

Preserve public behavior and invocation policies unless the task changes them. Follow surrounding formatting. Write skill instructions in English, keep entry points focused, and put conditional details in linked references. Keep English and Chinese guides aligned in meaning.

- **Decisions.** Read the [repository decision rules](docs/agents/adr/README.md) before proposing or implementing decision-relevant changes, recording progress, or maintaining an ADR. Use the [local project-adr skill](skills/engineering/project-adr/SKILL.md).
- **Packaging and releases.** Read the [packaging decisions](docs/agents/adr/) before changing manifests or submodule policy. Leave upstream submodules unpopulated, preserve third-party attribution, and verify discovery in isolated Claude and Codex installations. Follow the [release policy](docs/agents/adr/0003--repository-release-versions.md).
- **Validation and delivery.** Follow the [maintenance checks](docs/maintaining.md#checks) and [review standards](CODING_STANDARDS.md) when relevant. In a PR, report actual evidence and limits. Show representative prompts for changed skill behavior and link relevant issues.
- **Git.** Use a work branch for changes to the default branch. Name work branches `type/english-kebab-topic` and write commit titles as `type(scope): 中文说明` with optional scope, unless the task specifies otherwise.
