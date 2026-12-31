# Git review and delivery

## Review scope

Read applicable repository and subtree instructions, contribution guides, and Git rules. Inspect branch status, staged changes, unstaged changes, and untracked files. Identify the task's changes and preserve unrelated work. Ask if you cannot establish which changes belong to the task.

Reuse evidence that still covers the changes under review or delivery. Run focused checks when evidence is missing or no longer applies. Review technical prose against current project facts and decisions against their rationale and implementation. For review-only requests, report findings and relevant validation without editing or staging files. When validation or a hook prevents delivery, keep a recoverable state and report the completed actions, sanitized error, and smallest safe repair.

## Commit

When the user requests a commit, follow explicit task instructions and applicable project branch rules. If the current branch is the default branch and neither source resolves whether to create a work branch or commit there, ask once before proceeding.

Resolve commit format and language separately, using the first applicable source for each:

1. Explicit task instructions.
2. Applicable project rules and tools such as commitlint.
3. Consistent structured conventions across relevant recent non-merge commits. Isolated or loosely formatted titles do not establish a convention.
4. The fallback `type(scope): 中文说明`, with optional scope. Use `type/english-kebab-topic` when naming a work branch without a project convention.

Group changes into independently revertible commits and keep dependent tests, lockfiles, migrations, and generated files with their source. Include repository-required delivery records with their implementation. Stage only the requested paths or hunks. Review the staged diff for scope, title convention, secrets, conflict markers, and stray artifacts. Commit with hooks enabled and verify the commit and remaining changes. Report the commit and actual validation.

## Push

For an authorized push, follow project pre-push rules and verify the remote, target branch, upstream, and outgoing commits. Set the intended upstream on a first push. Keep hooks enabled. Force pushes, history rewrites, and remote ref deletion each require authorization for the specific target and scope. After pushing, verify that the authorized commits reached the expected remote branch. Apply the same recovery and reporting rules if delivery fails.

## Publish or update a PR/MR

Use the installed upstream [pr skill](https://github.com/mattpocock/skills/tree/main/skills/engineering/pr) for the body and project conventions for the title. Report missing writing guidance or platform access as an incomplete delivery step. Retain the prepared body if the platform is unavailable. Use platform tools for the requested repository, base, head, and action, then read back the hosted result.

Follow the active workflow's draft PR/MR timing, including opening a draft before final review when a workflow such as `implement-spec` calls for it. Push and create the draft only when each action is authorized, preserve the workflow's closing references, and reuse an existing draft for the same delivery. Draft status does not mean acceptance. Final body updates, comments, and conversion from draft to ready-for-review each require separate authorization. Formal delivery still requires the workflow's integration verification and final reviews, with blockers cleared.

For separately authorized tracker updates, preserve existing content and link actual tickets, verified commits, checks, and confirmed PR/MR URLs as needed. Apply tracker status changes according to the project's acceptance evidence and workflow.
