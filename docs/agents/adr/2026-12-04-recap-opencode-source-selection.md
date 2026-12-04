# Keep OpenCode source selection explicit after session inspection

Status: implemented

## Problem

[Issue #42](https://github.com/mel0nyrame/skills/issues/42) reports that branch metadata was only visible after extraction. A caller had to query the host database manually to find the root and its cutoff. The issue proposes defaulting to the root when no branch is specified. A parent link identifies a related session, but it does not establish a sequence in that session.

## Decision

Add read-only OpenCode session inspection before extraction. Report the selected session and the root indicated by the stored links. Suggest a root cutoff only for a direct fork with a supported boundary that can be mapped to a persisted message in the root. The stored boundary identifies a message in the immediate source, not a sequence in the root. Follow the [upstream projection](https://github.com/anomalyco/opencode/blob/c19affec88e088670dfcb60da01168a28ca16ca7/packages/core/src/session/projector.ts#L122-L169) for inclusive and exclusive boundaries.

Never switch sessions automatically, even when a suggested cutoff is available. Extraction keeps the caller's explicit session ID and still treats unverified branches as partial. The [session instructions](../../../skills/knowledge/recap/references/sessions.md#host-notes) own the command and result contract. This decision does not change [published cursor normalization](0008--recap-published-cursor-paths.md) or the requirements for publishing a successful cursor.

## Alternatives

- Switch to the root by default when the fork boundary is known. This saves a selection step but can omit the selected fork's later messages.
- Infer a root cutoff from the latest root row or the selected session's sequence. Neither identifies the fork boundary.
- Require extraction first. This produces unnecessary artifacts and makes the caller repeat work when the selected source is wrong.

## Consequences and risks

Inspection does not read transcript bodies, create extraction files or prove coverage. It can report a root without a cutoff. Nested fork mapping is not supported; mapping it would require evidence that the boundary corresponds to a specific root message. A later extraction reads a new snapshot and still performs its own cutoff and continuity checks. Regression tests use disposable databases; they do not establish compatibility with every deployed OpenCode schema.
