# Git conventions at project startup

Use this workflow for a new project or when the user asks to establish project conventions.

1. Read the applicable `AGENTS.md`, contribution guide, and Git tooling configuration. Keep existing project conventions. Where the contribution guide already owns a rule, link to it from `AGENTS.md` rather than copying it.
2. For missing conventions, propose one short Git rule covering branch choice, commit titles, and authorization. Recommend a work branch for changes to the default branch. Tailor the rule to the project and show it to the user for confirmation.
3. Once confirmed, add the agreed rule or link to the applicable `AGENTS.md` only when the task authorizes project writes; otherwise hand the confirmed change to an implementer or report it as a proposal. Create `AGENTS.md` only when the confirmed rule needs a home.

Example for a project that chooses work branches and Chinese commit descriptions:

> Git: Create a work branch before committing changes from the default branch. Use `type(scope): 中文说明` for commit titles with optional scope. Commit, push, and PR publication each require explicit authorization.
