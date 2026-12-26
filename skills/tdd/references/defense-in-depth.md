# Defense-in-depth validation

After fixing a root cause caused by invalid data, validate at every layer data crosses so alternative paths, refactors, or mocks cannot bypass a single check.

> Adapted from [obra/superpowers (`defense-in-depth.md`)](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/defense-in-depth.md) (MIT License, Copyright (c) 2025 Jesse Vincent).

## Four validation layers

### Layer 1: Entry-point validation

Reject obviously invalid input at the public boundary (empty strings, missing paths, wrong types, non-directories):

```typescript
function createProject(name: string, workingDirectory: string) {
  if (!workingDirectory || workingDirectory.trim() === '') {
    throw new Error('workingDirectory cannot be empty');
  }
  if (!existsSync(workingDirectory) || !statSync(workingDirectory).isDirectory()) {
    throw new Error(`Invalid workingDirectory: ${workingDirectory}`);
  }
}
```

### Layer 2: Business-logic validation

Confirm arguments make sense for the internal operation even if a caller bypassed the public API or mocked Layer 1:

```typescript
function initializeWorkspace(projectDir: string, sessionId: string) {
  if (!projectDir) {
    throw new Error('projectDir required for workspace initialization');
  }
}
```

### Layer 3: Environment guards

Block context-specific hazards (for example, refusing `git init` outside temporary directories during tests):

```typescript
if (process.env.NODE_ENV === 'test') {
  const normalized = normalize(resolve(directory));
  const tmpDir = normalize(resolve(tmpdir()));
  const prefix = tmpDir.endsWith(sep) ? tmpDir : tmpDir + sep;
  if (normalized !== tmpDir && !normalized.startsWith(prefix)) {
    throw new Error(`Refusing git init outside temp dir during tests: ${directory}`);
  }
}
```

### Layer 4: Diagnostic instrumentation

Log operational context (target path, working directory, stack trace) immediately before risky operations so future regressions point straight to their caller.

## Application checklist

1. Trace data flow from origin to failure.
2. List every boundary the value crosses.
3. Add the matching layer check at each boundary.
4. Test that bypassing Layer 1 still triggers Layer 2 (or Layer 3 in test mode).
