# TypeScript Adapter (Pakem v1.2)

Pakem rules applied to TypeScript. This file only holds Pakem-specific commands and examples. For the language itself, use the official TypeScript documentation, do not copy it here.

- Pakem version: v1.2 (draft)
- Style guide (default, v2.3.0): Google TypeScript Style Guide, https://google.github.io/styleguide/tsguide.html. The project's formatter enforces it as a CI gate when configured to match the guide; the guide itself is not copied here.
- Verified against: Herd desktop UI (`npm run build`, `npm run check`), the same commands Herd PRs use for UI changes. Package manager: npm, or Bun where the project already uses it. The project declares its own commands in `pakem.yaml`.

## Commands

All must be green before a PR opens, or the exceptions are recorded in the PR body.

| Command | Purpose |
|---|---|
| `npm test` (or the project's test script) | Tests |
| `npm run check` (or `tsc --noEmit`) | Type checking |
| `npm run lint` (or `eslint .`) | Linter, when the project has one |
| `npm run format -- --check` (or `prettier --check .`) | Formatter, when the project has one |
| `npm run build` | Build |

When a project has no test or lint script, the adapter does not invent one. The project adds the script first, or records why it has none.

## Rejection proof (verified 29 Nov 2026, tsc 5.9.3, prettier 3.6.2, node 24.22.1, minimal project in /tmp)

- `tsc --noEmit` exits 0 on clean code, exits 2 with `error TS2322` on a string assigned to a number.
- `prettier --check .` passes a formatted file, exits 1 naming the unformatted one.
- `npm test` (script `node --test`) passes, then exits 1 after injecting a wrong assertion.

Test discovery: the project's test script finds tests by its own glob, commonly `**/*.test.{ts,tsx}` for vitest or jest. A run that finds no tests is not green, it means the glob found nothing.

## Error handling

- `throw` only for real errors, and catch at the boundary where the error can be handled or reported. Do not `throw` on user input and then let it crash the UI, validate first and return a typed error.
- Do not swallow errors silently: no empty `catch {}`, no `.catch(() => {})` that hides the failure. Log it, show it, or return it.
- A rejected promise that nobody handles is a bug. Every async path ends in handling or reporting.
- Prefer a narrow type over `any`. `any` hides the contract the tests are supposed to prove.

## DDD example

Aggregate root and one apply path, the same shape as Rust, in TypeScript:

```typescript
// One apply path for all persistent state changes:
// snapshot, mutate, save, restore on failure.
// No handler mutates and then saves directly.
export function apply<T>(store: Store<T>, f: (draft: T) => void): void {
  const next = structuredClone(store.snapshot());
  f(next);
  store.save(next); // atomic write, never a partial file
}
```

- Entities are recognized by identity (a link by its path, a service by its name). A read model is not an entity.
- Decision logic lives in pure functions, not in handlers or components.
- Invariants are written first, tested, and guarded in one place.

## Clean Code example

A handler does only four things:

```typescript
async function handle(req: Request): Promise<Response> {
  const input = validate(req);        // 1. validate input
  const out = domainService(input);   // 2. call the domain service
  apply(store, (s) => s.commit(out)); // 3. save through apply
  return Response.json(out);          // 4. return the response
}
```

Names explain intent, functions are small, one task, one level of abstraction. Named constants for meaningful numbers (port, timeout, retry count). A test name states the behavior.

## TDD

- Tests are written first or together with the code: component or behavior tests, plus a browser smoke test for UI changes.
- A green test proves nothing until it has gone red from an injected bug, report `injected -> RED with this message`. Mutation proof is mandatory for domain logic.
- A simple visual CSS change is proven with a before/after screenshot or a browser smoke test, not a forced unit test.

## Ponytail

- Native platform first: `<input type="date">` instead of a picker library, CSS instead of JS, `fetch` instead of a HTTP client for a simple call.
- Do not add a dependency for what the platform or the stdlib already does. A new package must be justified in the PR body: why, the native alternative, the license, and whether it raises the minimum supported version.
- The smallest correct change. `net: -N lines possible`, or `Lean already. Ship.`
