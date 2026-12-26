# Root-cause tracing

Trace failures backward through the call stack to find the original trigger instead of patching where the symptom appears.

> Adapted from [obra/superpowers (`root-cause-tracing.md`)](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/root-cause-tracing.md) (MIT License, Copyright (c) 2025 Jesse Vincent).

## When to use

- Errors appear deep in the call stack (wrong directory, wrong path, bad DB handle)
- Stack traces span multiple layers and hide where invalid data originated
- Unclear which test or caller triggers side-effect pollution

## Backward tracing workflow

1. **Observe the symptom**: Record the exact failing operation and error (for example, `git init` running inside a source directory).
2. **Find the immediate cause**: Locate the exact line executing the failing call.
3. **Walk up the caller chain**: List each caller and the argument passed down at every hop until reaching the entry point.
4. **Inspect the bad value**: Check where empty strings, `None`/`undefined`, stale state, or uninitialized fixtures enter.
5. **Fix at the source**: Fix the origin trigger, then reinforce boundaries with [defense-in-depth.md](./defense-in-depth.md).

## Instrumentation when manual tracing stalls

Log **before** the failing operation (writing to stderr so test runners do not suppress loggers):

```typescript
async function gitInit(directory: string) {
  console.error('DEBUG git init:', {
    directory,
    cwd: process.cwd(),
    nodeEnv: process.env.NODE_ENV,
    stack: new Error().stack,
  });

  await execFileAsync('git', ['init'], { cwd: directory });
}
```

Filter test output for the debug marker to isolate the exact test file and line number causing the call.

## Isolating test pollution

When a test suite creates unexpected artifacts and the culprit test is unknown:

1. Run test files one by one (or bisect halves), checking whether the artifact appears after each run.
2. Clean the artifact between runs so earlier pollution does not mask the culprit.
3. Record the first test file that reproduces the artifact, then trace backward inside that test.

## Core invariant

Never patch only where the error throws. If you can trace one level higher, keep walking until you confirm the source.
