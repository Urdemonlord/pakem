# Finding 001: IRIS without an aggregate root and a single apply path

- Source: `~/workspace/validation/iris.md` section 4.1, and the second claim in section 3
- Validation date: 29 Nov 2026
- Pakem version at finding: v1.2.0
- Evaluated repo: `Urdemonlord/irisproject`, clone `~/workspace/iris-work/irisproject`, main `6e903c7d` (v0.5.0)
- Related rule: Pakem section 2 DDD
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

IRIS has no aggregate root and no single apply path. Every write path in the 20 files under `apps/api/src` calls `sqlx` directly from the handler. Persistent state is SQLite with 16 migrations (`migrations/001` through `016_aliases_restrict.sql`), without a single centralized invariant guard. There is no `apply` function or snapshot, mutate, save, restore pattern anywhere in the repo. This finding is pervasive; the entire write surface is affected.

## Root cause

The IRIS codebase predates Pakem, so a DDD structure with an aggregate root was never designed from the start. The rule is clear; the hard part is the cost, because this is a structural retrofit, not a drive-by fix, and it needs a design decision from Arya. Whether any prior design plan to introduce an apply path exists is unknown, because there is no trace of one in the repo.

## Affected project and environment

- Project: IRIS (self-hosted email), repo `Urdemonlord/irisproject`, main `6e903c7d`
- Environment: the entire API write surface, 20 files in `apps/api/src`, SQLite with 16 migrations
- Transactions exist ad hoc in only 3 places, so most writes are not on a single guarded path

## Tried solutions

Nothing has been tried; the validation was observation only. The validation records this finding as a gap in the section 3 supplement and recommends Arya decide whether retrofitting a single apply path is in scope for Pakem v2.0 or recorded as a time-boxed exception. That decision had not been made when this file was written.

## Test evidence

- `crates/database/src/lib.rs:6-33`, `init_pool` only creates a pool and runs `sqlx::migrate!`, no repository type
- Handlers in `apps/api/src` call `sqlx::query` directly; transactions exist ad hoc in only 3 places (`integration_apps.rs:286`, `linked_mailboxes.rs:103,299`, `main.rs:922`)
- No `apply` function or snapshot, mutate, save, restore pattern anywhere in the repo
- 16 SQLite migrations, `migrations/001` through `016_aliases_restrict.sql`
- Claim verdict in the validation report: VERIFIED

## Side effects

No side effects were observed, because no change was applied. The risk recorded in the validation report: without a centralized invariant guard, domain invariants are guarded only by the discipline of each handler, so an invariant violation can enter through any write path.

## Changed rule version

None; the rule version at the finding is Pakem v1.2.0, no adaptation yet.

## Rollback way

Not applicable; no change was applied.
