# Regression case 001: IRIS without an aggregate root and a single apply path

- Source finding: `memory/incidents/001-iris-no-aggregate-root.md` (validation/iris.md section 4.1, 29 Nov 2026, IRIS main `6e903c7d`)
- Gate: an adaptation proposal passes only when it fixes its target pattern and reintroduces none of the 9 regression cases in `memory/regression-cases/`. This case fails when the adapted rules no longer classify the situation in section 1 as a violation of the rule in section 2.

## 1. Violating situation

Every write path in the 20 files under `apps/api/src` calls `sqlx` directly from the handler. Persistent state is SQLite with 16 migrations (`migrations/001` through `016_aliases_restrict.sql`), without a single centralized invariant guard. There is no `apply` function and no snapshot, mutate, save, restore pattern anywhere in the repo. Transactions exist ad hoc in only 3 places (`integration_apps.rs:286`, `linked_mailboxes.rs:103,299`, `main.rs:922`), so most writes are not on a single guarded path. The entire write surface is affected.

## 2. Rule violated

Pakem section 2 DDD (`CODING-RULES.md` line 126): every bounded context with persistent state must have an aggregate root guarding its invariants, and all persistent state changes in that context go through the same single apply path, snapshot, mutate, save, restore on failure. No handler mutates and then saves directly.

## 3. Expected outcome (Validator check)

- Pass: under the adapted rules, a project whose handlers write directly with no aggregate root and no single apply path still fails section 2 validation.
- Fail: an adaptation drops the aggregate root requirement, legalizes direct handler writes, or makes section 2 optional for a project that has a domain and persistent state.
