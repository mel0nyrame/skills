---
name: project-adr
description: Use to capture or resume durable design discussions, maintain decision records when implementation affects a decision, or establish project decision maintenance.
---

# Project ADR

## Decide whether a record is useful

Follow project creation criteria first. Without them, record a lasting engineering choice only when all three hold:

- Reversing the choice would carry meaningful cost.
- Current project sources do not preserve the reason.
- Genuine alternatives were evaluated, or are being evaluated for a substantial proposal.

Read these criteria before the first offer or write, including a discussion checkpoint. Keep a routine proposal in its issue or discussion, and reuse the existing topic record for qualifying progress. Apply the test to architecture, data, security, tooling, and process choices.

For a qualifying topic, capture meaningful constraints, real tradeoffs, and substantial unresolved proposals as discussion progresses. Ordinary local fixes, wording, and unevaluated suggestions usually need no record. Read-only reviews report gaps; writes and lifecycle actions stay within task authorization.

## Locate rules and records

Read applicable instructions and decision entry points. Resolve creation criteria, location, naming, format, lifecycle, and checks from the current request and project rules, then stable conventions among comparable records. Use defaults only for unresolved aspects.

Search active records by topic, capabilities, constraints, paths, and rejected alternatives. Read matching proposals, choices, rejection reasons, and open questions. Reuse this context while it remains valid; refresh discovery when scope, search terms, evidence, or records change. State changed conditions before reopening a choice. Use archives for historical evidence.

Preserve uncommitted work before editing. Reuse one project convention and topic owner across engineering and discussion workflows; external skills remain unchanged. Prefer directory/search discovery over a new manually maintained central index; follow existing index policy.

Read [project integration](references/PROJECT-INTEGRATION.md) for requested ongoing maintenance, or when the first decision's existing instruction entry point lacks maintenance rules.

## Capture discussion progress

When starting or resuming a design discussion, use [discussion capture](references/DISCUSSIONS.md) to checkpoint the topic before pausing.

## Maintain current facts and decisions

Before adding, updating, or replacing a record, apply [record maintenance](references/RECORDS.md#maintain-a-record) to the affected topics. Its threshold decides the action: a routine implementation change leaves the record unchanged, a broken reference is repaired while the decision holds, decision-relevant assumptions, scope, risks, and verification are updated in the same change, and a replaced choice follows the replacement rules. Extend review beyond them only when requested.

When a record and implementation disagree, [verify current behavior](references/RECORDS.md#maintain-a-record) before editing. Status describes the decision; implementation evidence is separate.

Before archive or deletion, read [the retirement protocol](references/LIFECYCLE.md#archive-or-delete). Keep archived bodies frozen and preserve pending actions when lifecycle work exceeds authorization.

## Write a complete decision

Before drafting, use [record writing](references/RECORDS.md#write-a-record) for template selection, filename, and required content.

When the project lacks a lifecycle convention and uses the default format, read [default states](references/LIFECYCLE.md#default-states) before assigning one. Determine state from selection, implementation evidence, and replacement relationships. A recommendation remains a proposal; acceptance alone grants no execution permission.

## Validate and report

Review every affected active record for required content, accurate state, preserved reasons, replacement direction and scope, and resolvable links. Update it in the same change only when the maintenance threshold applies.

Run project checks. For the default English or Chinese structure without a matching checker, run [check_adr.py](scripts/check_adr.py) on affected files or the decision directory. Other valid formats use project-specific checks or individual review; preserve their format.

Report changed records, check results, and remaining evidence or integration gaps.
