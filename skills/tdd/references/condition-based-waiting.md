# Condition-based waiting

Replace arbitrary sleeps and timeouts in tests with polling on the actual condition you care about. Arbitrary waits pass on fast machines and flake under load or CI.

> Adapted from [obra/superpowers (`condition-based-waiting.md`)](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/condition-based-waiting.md) (MIT License, Copyright (c) 2025 Jesse Vincent).

## When to use

- Tests contain arbitrary delays (`sleep`, `setTimeout`, `time.sleep`)
- Tests flake under parallel runs or CI load
- Waiting for asynchronous events, state transitions, counts, or files

Skip condition-based waiting only when testing actual time-based behavior (debounce windows, throttle intervals), and comment **why** the duration is required.

## Core pattern

```typescript
// Avoid: guessing timing
await new Promise(r => setTimeout(r, 50));
const result = getResult();

// Prefer: waiting for the actual condition
await waitFor(() => getResult() !== undefined);
const result = getResult();
```

## Generic polling helper

```typescript
async function waitFor<T>(
  condition: () => T | undefined | null | false,
  description = 'condition',
  timeoutMs = 5000,
): Promise<T> {
  const startTime = Date.now();
  while (true) {
    const result = condition();
    if (result !== undefined && result !== null && result !== false) return result;
    if (Date.now() - startTime > timeoutMs) {
      throw new Error(`Timeout waiting for ${description} after ${timeoutMs}ms`);
    }
    await new Promise(r => setTimeout(r, 10));
  }
}
```

## Common scenarios

| Scenario | Predicate |
| :--- | :--- |
| Event emitted | `events.find(e => e.type === 'DONE')` |
| State reached | `machine.state === 'ready'` |
| Count reached | `items.length >= 5` |
| File created | `fs.existsSync(path)` |
| Compound state | `obj.ready && obj.value > 10` |

## Common mistakes

- **Polling too fast (`1ms`)**: Wastes CPU; poll around `10ms`.
- **No timeout**: Hangs forever on failure; always fail with a clear timeout message.
- **Stale snapshot**: Read fresh state inside the predicate on every poll iteration.
- **Unjustified timed wait**: When a fixed delay is genuinely required, wait for the triggering event first and comment the exact tick/interval math.
