# Route Git delivery through Project Engineering

Status: implemented

## Problem

The standalone Git skill and the engineering skill share responsibility for delivering project changes. A separate installation entry for Git expands the catalog, while projects still need a way to preserve their own branch and title conventions.

## Decision

Use [project-engineering](../../../skills/engineering/project-engineering/SKILL.md) for standalone Git review and delivery as well as implementation. Route startup and explicit convention setup to a short reference. Store confirmed conventions in the project's applicable instructions or link to the existing contribution guide. For routine commits, infer missing title conventions from consistent history and use Chinese only when language is unresolved. Ask about branch choice on the default branch when the request and project rules leave it open. Preserve separate authorization for delivery actions.

## Alternatives

Keep the standalone Git skill for explicit invocation. That would preserve old prompt names but require users to choose between two entry points for one delivery workflow. Keeping all Git guidance in the engineering entry point would load startup and commit details during unrelated changes.

## Consequences and risks

Saved prompts that explicitly name the old skill need the [replacement invocation](../../engineering/project-git.md). The catalog omits the old skill. Repository checks cover packaging, links, and metadata. Host discovery and model behavior need separate evidence.
