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

## Reconcile status (test run, 1 Dec 2026)

- Status: carried forward. Blocker: needs Arya's design decision on whether retrofitting a single apply path is in scope for Pakem v2.0 or recorded as a time-boxed exception.
- Checked at: IRIS main 6e903c7d (unchanged from validation). No `fn apply` anywhere in apps/api/src or crates; 17 files in apps/api/src still call sqlx::query directly.
- Note: test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: carried forward. Blocker: needs Arya's design decision on whether retrofitting a single apply path is in scope for Pakem v2.0 or recorded as a time-boxed exception (unchanged since validation).
- Checked at: IRIS main d63bdf5d560be01a40e1eb84a9e2c9a3bc9c2375. No `fn apply` in any .rs file under apps/api/src (22 files, up from 20 at validation) or crates (9 files); 17 files in apps/api/src still call sqlx::query directly, plus 15 sqlx::query calls in crates/database/src/lib.rs. No aggregate root or repository type was added by PRs #65-68.
- Method limit: the check rests on the finding's own evidence markers (`fn apply` absence plus direct sqlx::query call sites). A repository or aggregate type under another name was not searched.
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS (gh api contents and git/trees at the checked ref). No git command was run in any local or VPS clone.
