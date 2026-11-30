# Finding 004: IRIS long functions

- Source: `~/workspace/validation/iris.md` section 4.4
- Validation date: 29 Nov 2026
- Pakem version at finding: v1.2.0
- Evaluated repo: `Urdemonlord/irisproject`, clone `~/workspace/iris-work/irisproject`, main `6e903c7d` (v0.5.0)
- Related rule: Pakem section 3 Clean Code
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

Several functions are far longer than one screen. Pakem section 1 names a function longer than one screen as a signal to split, not a hard ban. This finding is rated a light to medium violation, sharpest in `set_catch_all` and `create_alias`, which mix validation, server writes, and mirror reconciliation in a single function. `apps/api/src/main.rs` alone is 4380 lines with 88 async functions, and `apps/web/src/main.ts` is 3650 lines.

## Root cause

Functions grew by mixing several jobs in one function body, for example validation, server writes, and mirror reconciliation in `set_catch_all` and `create_alias`, without being split as they grew. The exact cause per function was not traced further by the validation, which judged only the shape of the code against the section 3 rule.

## Affected project and environment

- Project: IRIS (self-hosted email), repo `Urdemonlord/irisproject`, main `6e903c7d`
- Environment: non-test code in `apps/api/src` and `crates/mail/src`, plus `apps/web/src/main.ts`. Test helpers such as `fake_jmap` and `fake_mgmt` are excluded from the count.

## Tried solutions

Nothing has been tried; the validation was observation only. There is no specific fix recommendation for this finding in the validation report beyond the general judgment that these functions are a signal to split.

## Test evidence

- `apps/api/src/main.rs:718`, `login`, 194 lines
- `apps/api/src/main.rs:189`, `main`, 315 lines (startup wiring, mostly declarative)
- `apps/api/src/aliases.rs:689`, `set_catch_all`, 232 lines
- `apps/api/src/aliases.rs:243`, `create_alias`, 166 lines
- `apps/api/src/aliases.rs:409`, `delete_alias`, 124 lines
- `crates/mail/src/lib.rs:990`, `put_filter_script`, 112 lines
- `crates/mail/src/lib.rs:103`, `new_mail_count`, 107 lines
- `crates/mail/src/lib.rs:1655`, `detail_from_email`, 104 lines
- `apps/api/src/main.rs` is 4380 lines with 88 async functions, `apps/web/src/main.ts` is 3650 lines

## Side effects

No side effects were observed, because no change was applied. There is no evidence that the length of these functions ever caused a bug; only the shape of the code was judged.

## Changed rule version

None; the rule version at the finding is Pakem v1.2.0, no adaptation yet.

## Rollback way

Not applicable; no change was applied.
