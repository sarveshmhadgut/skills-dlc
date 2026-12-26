# Commit message examples and templates

## Good Examples

### Simple Feature

```text
feat(auth): add HMAC-SHA256 session cookie verification
```

### Bug Fix with Body and GitHub Issue Link

```text
fix(audit): prevent shebang lines from triggering dotfile warning

The SC001 regex matched `/env` inside `#!/usr/bin/env bash`, causing a
false-positive critical finding on safe shell scripts. Require a literal
dot prefix before sensitive filenames such as `.env` or `.ssh`.

Fixes #14
```

### Breaking Change

```text
feat(api)!: require UUID v4 for thread_id path parameters

BREAKING CHANGE: Non-UUID thread identifiers now return HTTP 422 instead
of 404. Clients must generate valid UUID v4 strings for new threads.
```

### Revert

```text
revert: feat(ui): enable experimental halftone shader

This reverts commit 9a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b.
Causes WebGL2 context loss on Safari 17.
```

## Anti-Patterns to Avoid

- `update files`: vague, with no type, scope, or intent.
- `fix: Fixed the bug in login.`: past tense, capitalization after the colon, and a trailing period.
- `feat: add auth, update README, and reformat tests`: bundles unrelated changes into one non-atomic commit.
