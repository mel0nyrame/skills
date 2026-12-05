# Conditional change boundaries

## Generated artifacts

Identify the source and supported generation command before editing. Change the source, regenerate its outputs, inspect the derived diff, and run generation checks. Report any output you could not synchronize or verify.

## Persistent data

When adding persistent data or changing its schema, flow, ownership, isolation, lifecycle, deletion, or rebuild strategy, confirm:

- Owner, scope, namespace, and runtime source of truth.
- Schema, migration, and backward compatibility.
- Lifecycle, retention, deletion, and audit.
- Invalidation and rebuild of derived data, caches, and replicas, including propagation of source deletion.

Apply the same checks to agent memory, embeddings, vector indexes, summaries, checkpoints, and context caches. Derived data, caches, and indexes must not become a business source of truth without explicit design, migration, and compatibility policies.

Before implementation, identify affected stores and their authoritative owners, the compatible migration/rebuild approach, and validation. Resolve unknowns that materially change correctness or scope. Before delivery, verify affected data paths and recovery behavior and preserve non-obvious ownership or lifecycle findings through the skill's knowledge-maintenance workflow.
