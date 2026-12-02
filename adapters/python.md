# Python Adapter (Pakem v1.2)

Pakem rules applied to Python. This file only holds Pakem-specific commands and examples. For the language itself, use the official Python documentation, do not copy it here.

- Pakem version: v1.2 (draft)
- Style guide (default, v2.3.0): Google Python Style Guide, https://google.github.io/styleguide/pyguide.html. The project's formatter enforces it as a CI gate when configured to match the guide; the guide itself is not copied here.
- Status: commands verified 29 Nov 2026 on a minimal throwaway project in the sandbox (uv 0.13.10, pytest 9.2.0, ruff 0.17.6, Python 3.12): all four adapter commands green, and each one proven to fail on a matching violation (failing test, unused import, unformatted file, syntax error). Still NOT yet verified in a real Arya Python project. The first Python project that adopts Pakem must confirm them against its own repo and record the result here.

## Commands

All must be green before a PR opens, or the exceptions are recorded in the PR body. Environment: `uv`, or Poetry where the project already uses it. The project declares its own commands in `pakem.yaml`.

| Command | Purpose |
|---|---|
| `uv run pytest` | Tests |
| `uv run ruff check .` | Linter |
| `uv run ruff format --check .` | Formatter |
| `uv run python -m compileall .` (or the project's build) | Build check |

When a project has no test or lint setup yet, the adapter does not invent one. The project adds it first, or records why it has none.

## Rejection proof (verified 29 Nov 2026, uv 0.13.10, pytest 9.2.0, ruff 0.17.6, minimal project in /tmp)

- `uv run pytest` passes 2 tests, then fails 1 after injecting `assert False`.
- `uv run ruff check .` passes, then exits 1 with `F401` on an unused import.
- `uv run ruff format --check .` passes, then exits 1 on an unformatted file.
- `uv run python -m compileall .` passes, then exits 1 with `SyntaxError` on a broken file.

Test discovery: pytest finds `test_*.py` and `*_test.py` by default. A run that finds no tests is not green, it means the glob found nothing.

## Error handling

- `raise` with a specific exception, never a bare `raise` of a generic `Exception` for a case the caller must tell apart.
- `except` catches only the exception it can handle. Do not write bare `except:` or `except Exception: pass`, that swallows the failure silently.
- Validate external input at the boundary and return a typed error, do not let a traceback reach the user.
- A function that returns `None` on failure and a value on success hides the failure. Return a result type or raise, so the caller cannot ignore it by accident.

## DDD example

Aggregate root and one apply path, the same shape as Rust and TypeScript, in Python:

```python
# One apply path for all persistent state changes:
# snapshot, mutate, save, restore on failure.
# No handler mutates and then saves directly.
def apply(store: Store, f: Callable[[State], None]) -> State:
    nxt = copy.deepcopy(store.snapshot())
    f(nxt)
    store.save(nxt)  # atomic write, never a partial file
    return nxt
```

- Entities are recognized by identity (a link by its path, a service by its name). A read model is not an entity.
- Decision logic lives in pure functions, not in handlers.
- Invariants are written first, tested, and guarded in one place.
- For ML projects: dataset validation, reproducibility (pinned seed, pinned data version), and model tests are part of the evidence, not an afterthought. A model result without its data version and seed is unverified.

## Clean Code example

A handler does only four things:

```python
def handle(req: Request) -> Response:
    data = validate(req)          # 1. validate input
    out = domain_service(data)    # 2. call the domain service
    apply(store, lambda s: s.commit(out))  # 3. save through apply
    return Response(out)          # 4. return the response
```

Names explain intent, functions are small, one task, one level of abstraction. Named constants for meaningful numbers (port, timeout, retry count). A test name states the behavior.

## TDD

- Tests are written first or together with the code: unit tests for the domain rule, integration tests, a real smoke test.
- A green test proves nothing until it has gone red from an injected bug, report `injected -> RED with this message`. Mutation proof is mandatory for domain logic.
- For ML: a test that only checks the model runs proves nothing about the model. Test the behavior on a fixed fixture with a pinned seed.

## Ponytail

- Stdlib first: `pathlib`, `json`, `sqlite3`, `http.server` before a package. One pattern per problem.
- Do not add a dependency for what the stdlib already does. A new package must be justified in the PR body: why, the std-only alternative, the license, and whether it raises the minimum supported version.
- The smallest correct change. `net: -N lines possible`, or `Lean already. Ship.`
