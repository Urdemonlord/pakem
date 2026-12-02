# Rust Adapter (Pakem v1.2)

Pakem rules applied to Rust. This file only holds Pakem-specific commands and examples. For the language itself, use the official Rust documentation, do not copy it here.

- Pakem version: v1.2 (draft)
- Style guide (default, v2.3.0): Google Rust Style Guide, https://google.github.io/styleguide/rustguide.html. The project's formatter enforces it as a CI gate when configured to match the guide; the guide itself is not copied here.
- Verified against: Herd, `workspace/universal-herd/PROJECT-SUPPLEMENT.md` section 5. The commands below are the same commands Herd PRs use.

## Commands

All must be green before a PR opens, or the exceptions are recorded in the PR body.

| Command | Purpose |
|---|---|
| `cargo test --workspace` | Tests |
| `cargo clippy --workspace --all-targets -- -D warnings` | Linter, warnings fail the build |
| `cargo fmt --check` | Formatter |
| `cargo build` | Build |

Known exception, Herd: clippy Tauri E0463, recorded in the PR body. Pin the toolchain when the project needs it, for example `RUSTUP_TOOLCHAIN=1.79.0` for SolDana (Anchor build). Use `--all-targets`, not `--lib`: a helper gated to one OS still compiles in the lib test target on other OSes and trips `dead_code` in CI, so a `--lib` check can pass locally while CI fails (Herd PR #9, 29 Nov 2026). CI runs `--all-targets`, local checks must match.

## Rejection proof (verified 29 Nov 2026, cargo 1.100.0, minimal project in /tmp)

- `cargo fmt --check` exits 1 on unformatted code, 0 after `cargo fmt`.
- `cargo clippy -- -D warnings` exits 101 on an unused variable, the error names `-D unused-variables`.
- `cargo test --lib` passes 1 test, then fails it (exit 101) after injecting `assert_eq!(add(2, 3), 6)`.

Test discovery: `cargo test` finds `#[test]` functions in the crate and integration tests in `tests/*.rs`. A run that finds no tests is not green, it means the glob found nothing.

## Axum service

From `rust-axum-backend-patterns` v1.2.0 (Hermes), general rules only. Sebarin-specific parts (posts, platform connectors, billing) stay in that project, not in Pakem.

- Workspace with small crates: `core` owns config, errors, models; `api` owns routes and state.
- Connect the pool and run migrations before binding. Never serve on an un-migrated database.
- Bind to a free port, verify with `ss -ltnp`. A foreign service answering `/health` with 200 reads like a router bug, check the `Server:` response header first.
- Verify the loopback path and the public path. A passing loopback test hides a broken proxy.
- Validate input at the route boundary. Argon2 for passwords, short-lived JWTs, secrets in env only.
- Axum 0.8 path capture is `{id}`, not `:id`. Enable crate features explicitly (`multipart` for `Multipart`, `fs` for `ServeDir`).
- Test routes without the model: extract `bangun_router(state, guards)` and drive it with tower `oneshot`, no port bound. Give the backend enum a `#[cfg(test)]` dummy variant.
- Bind the listener yourself so a taken port fails at startup instead of a silent dead service. For `axum-server` with rustls, install the CryptoProvider first in `main` and use `into_make_service_with_connect_info` when a handler reads the peer address.
- `/health` and static pages stay exempt from auth and rate limit, or the healthcheck locks itself out and a browser navigating to `/` answers `401` to every visitor. Details in Runtime guards below.
- Never `pkill -f "target/release/<binary>"`, the pattern matches the shell running the pkill. Resolve the PID from the listening socket instead.
- A compile is not proof. Prove a service with a real round trip: start it, push a payload through, compare checksums on both ends.

### Background worker

From `references/worker-scheduling.md`, generalized. The API creates job rows with status `scheduled`; the worker owns consumption. A single-pass mode (`WORKER_ONCE=1`) runs one loop iteration for tests and CI.

- Claim work with one atomic conditional update (`UPDATE ... SET status='publishing' WHERE id=$1 AND status IN ('pending','failed') RETURNING ...`). No row returned means another worker claimed it, skip.
- Do not mark the aggregate `published` until every target is terminal: all published, some failed, all failed, otherwise still scheduled.
- Retry is an API concern, not a worker concern. A manual retry resets failed targets to `pending` and the aggregate to `scheduled`; never reset a `published` target.
- Backoff lives in the row: on failure increment `retry_count` and set `retry_after = NOW() + 2^(retry_count+1)` minutes; after 5 failures stop auto-retry (`retry_after = NULL`). Candidate selection takes `pending` always, `failed` only when `retry_after <= NOW()`.

### Runtime guards

From `references/http-guards-and-tests.md`. Guards are opt-in env vars, all off by default. Defaults keep localhost frictionless; the guards exist for the day the port is exposed.

| Var | Default | Behaviour |
|---|---|---|
| `AUTH_TOKEN` | empty = open | every route except `/health` needs `Authorization: Bearer <token>` |
| `RATE_LIMIT` | `0` = off | requests per minute per client, fixed 60 s window |
| `MAX_CONCURRENT` | `1` | work slots, the rest queue |
| `QUEUE_WAIT` | `120` | seconds to wait for a slot before `429` |
| `REQUEST_TIMEOUT` | `300` | seconds until response headers must be ready, else `504` |
| `MAX_BODY_KB` | `64` | body cap, `413` beyond it |

- Middleware carries its own state, not the router's, so guards are testable on a bare router with a stub handler. Layer order: token outermost, then rate limit, timeout, body cap. An unauthenticated request must not consume rate budget or hold a slot.
- Compare the token in constant time (XOR-accumulate), a plain `==` leaks length and prefix through timing.
- Rate-limit key is the first hop of `X-Forwarded-For` when present, else the peer address from `ConnectInfo`. XFF is spoofable when the port is exposed directly; put it behind a proxy that overwrites the header. Bound the limiter map, prune expired entries past a cap, or a long-running server accumulates one entry per client forever.
- Timeout covers time-to-headers only, a streaming body is not cut mid-flight. Say so in the docs.
- Acquire the concurrency slot in the handler after the cache check, not in middleware. A cache hit answered in 0.8 ms while another job held the only slot; behind the queue it would have waited seconds. Queue-full answers `429` + `Retry-After`, never a hang. Return a small error struct, not `Response` (`Result<T, Response>` trips `result_large_err`).
- Warn at startup when bound off loopback without a token, do not refuse to start. A container test server on `0.0.0.0` is legitimate. Prove the warning without exposing the port: bind an unroutable TEST-NET address (`192.0.2.1`), the warning prints, then bind fails.
- Tests worth having, one assertion each: `/health` 200 without a token; `401` + `WWW-Authenticate` with a wrong or missing token; token accepted, handler runs; `400` on empty input; client error on malformed JSON; `413` past the body cap; `429` + `Retry-After` when the window is exhausted, with a different client key still served; `504` from the timeout middleware over a deliberately slow route; queue rejection by holding a permit directly.

## Error handling

- Return `Result<T, E>`, do not `unwrap()` or `expect()` on user input or any external input. `unwrap()` is only acceptable in tests and in code where failure is impossible by construction, and the reason must be obvious from the surrounding code.
- Do not swallow errors silently. Map them to the project's error type with context (`map_err`, `?`, `anyhow::Context` when the project already uses it), so the caller can tell errors apart.
- Panic on the runtime path is a bug pattern, not bad luck. See `examples/03-clean-code.md`.

## DDD example

Aggregate root and one apply path, from Herd (`State` and `StateStore::apply`):

```rust
// One apply path for all persistent state changes:
// snapshot, mutate, save, restore on failure.
// No handler mutates and then saves directly.
pub fn apply<F>(&self, f: F) -> Result<State, Error>
where
    F: FnOnce(&mut State) -> Result<(), Error>,
{
    let mut next = self.snapshot();
    f(&mut next)?;
    self.save(&next)?; // atomic: temp + fsync + rename
    Ok(next)
}
```

- Entities are recognized by identity (`Link` by path, `ServiceDef` by name). A read model (`ProjectCandidate`) is not an entity.
- Decision logic lives in pure functions (`normalize_domain`, `validate_service_name`), not in handlers.
- Invariants are written first, tested, and guarded in one place.

## Clean Code example

A JSON-RPC handler does only four things:

```rust
fn handle(req: Request) -> Response {
    let input = validate(req)?;        // 1. validate input
    let out = domain_service(input)?;  // 2. call the domain service
    store.apply(|s| s.commit(out))?;   // 3. save through apply
    Response::ok(out)                  // 4. return the response
}
```

Named constants for meaningful numbers (port, timeout, grace period). Comments explain why, not what. A test name states the behavior (`clear_pin_after_delete`).

## TDD

- Tests are written first or together with the code: unit tests for the domain rule, integration tests in `tests/`, a real smoke test of the running daemon.
- A green test proves nothing until it has gone red from an injected bug, report `injected -> RED with this message`. Mutation proof is mandatory for domain logic.
- Test binaries must not use ephemeral ports in a way that needs new approvals. Use the project's fixed ports.

## Ponytail

- Stdlib first: `std::fs`, `std::process`, `std::time` before a crate. One pattern per problem.
- Do not add a dependency for what the stdlib or the platform already does. A new crate must be justified in the PR body: why, the std-only alternative, the license, and whether it raises the MSRV.
- The smallest correct change. `net: -N lines possible`, or `Lean already. Ship.`
