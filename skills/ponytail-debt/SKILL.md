---
name: ponytail-debt
description: >-
  Scans shortcut: and ponytail: comments into a read-only debt ledger with
  ceilings and no-trigger rot flags. Use when asked for shortcut debt or
  /ponytail-debt.
---

# Ponytail debt

Harvest explicit shortcut markers into a read-only ledger. The skill scans
comments but does not edit source files or maintain state automatically.

## Scan

Run the canonical repository scan:

```bash
git grep --no-index --exclude-standard -nE '(#|//|/[*]) ?(shortcut|ponytail):'
```

Use a user-named marker word only when they explicitly provide one. Search for
that marker with the same comment-prefix and case-sensitive conventions.

Skip prose, documentation mentions, strings, keyboard shortcuts, and
keyboard-shortcut false positives unless the match is a real source comment.

## Ledger

Group markers by file. Emit one row per marker:

```text
<file>:<line>, <what was simplified>. ceiling: <limit>. upgrade: <trigger>.
```

Example:

```text
src/cache.py:42, fixed-size LRU cache. ceiling: 1000 entries. upgrade: 1000 misses/minute.
```

If a marker has no clear upgrade trigger, append `no-trigger`:

```text
<file>:<line>, <what was simplified>. ceiling: <limit>. upgrade: no-trigger.
```

The format of the comment is:

```text
shortcut: <ceiling>, <upgrade path>
```

Treat legacy `ponytail:` comments the same as `shortcut:` comments.

## Optional ownership

Use blame only for a concrete line when ownership context is useful:

```bash
git blame -L<line>,<line> -- <file>
```

Do not infer debt age or intent from blame alone.

## Boundaries

- This skill is read-only.
- It does not edit comments, source files, configuration, or ledgers.
- Do not commit, push, open issues, or resolve debt unless the user asks.
- Persist a ledger only if the user explicitly asks to persist it.
- A marker is debt documentation, not automatically a defect. Escalate a marker
  only when observed or supplied load crosses its ceiling.

## Verification

- [ ] Confirm the scan command is read-only and repository-wide.
- [ ] Group output by file and include line numbers.
- [ ] Split ceiling and upgrade path from each marker.
- [ ] Tag missing upgrade triggers with `no-trigger`.
- [ ] Skip prose and keyboard-shortcut false positives.
- [ ] State the final summary.

Summary with debt:

```text
<N> markers, <M> with no trigger.
```

Clean result:

```text
No shortcut debt. Clean ledger.
```

## Attribution

Adapted from `DietrichGebert/ponytail`, MIT.

## Related skills

- [`ponytail`](../ponytail/SKILL.md): minimal-diff coding rules that create `shortcut:` debt markers.
