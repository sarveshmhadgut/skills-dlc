# Shortcut debt

Use this reference for decisions that intentionally trade completeness for a
bounded, explicit shortcut.

## Comment format

Prefer the repository's existing line-comment style:

```text
// shortcut: <ceiling>, <upgrade trigger>
```

Examples:

```text
# shortcut: 100 records, migrate to pagination
// shortcut: 10 MB payload, stream and validate chunks
/* shortcut: single process, add worker queue at 100 jobs/minute */
```

The ceiling says when the simplification stops being safe or acceptable. The
upgrade path names the concrete trigger that requires more implementation.
Comments that do not contain both fields are rot-prone.

## Legacy markers

`ponytail:` is the legacy marker. It is scanned and reported the same way:

```text
ponytail: <limit>, <upgrade path>
```

Normalize each legacy marker to `shortcut: <ceiling>, <upgrade path>` when it is
directly edited.

## Rot risk

A marker with no usable upgrade trigger is tagged `no-trigger`. It is not
actionable debt until the trigger is concrete.

```text
no-trigger
```

Do not convert a marker into a finding merely because it exists. The marker
documents a decision; it becomes a finding only when measured load, size,
frequency, or behavior crosses its ceiling.

## Ledger row

Each ledger row uses this format:

```text
<file>:<line>, <what was simplified>. ceiling: <limit>. upgrade: <trigger>.
```

Rows should be grouped by file. Mark missing triggers as `no-trigger`.
Optional blame output can identify ownership, but it does not change the debt
classification.

## Harvesting

Use [../../ponytail-debt/SKILL.md](../../ponytail-debt/SKILL.md) for the read-only
scan, grouping, summary, and false-positive rules.
