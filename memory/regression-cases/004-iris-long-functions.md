# Regression case 004: IRIS long functions

- Source finding: `memory/incidents/004-iris-long-functions.md` (validation/iris.md section 4.4, 29 Nov 2026, IRIS main `6e903c7d`)
- Gate: an adaptation proposal passes only when it fixes its target pattern and reintroduces none of the 9 regression cases in `memory/regression-cases/`. This case fails when the adapted rules no longer classify the situation in section 1 as a violation of the rule in section 2.

## 1. Violating situation

Several functions are far longer than one screen, sharpest in `set_catch_all` and `create_alias`, which mix validation, server writes, and mirror reconciliation in a single function. Evidence: `apps/api/src/main.rs:718`, `login`, 194 lines; `apps/api/src/main.rs:189`, `main`, 315 lines (startup wiring, mostly declarative); `apps/api/src/aliases.rs:689`, `set_catch_all`, 102 lines; `apps/api/src/aliases.rs:243`, `create_alias`, 166 lines; `apps/api/src/aliases.rs:409`, `delete_alias`, 124 lines; `crates/mail/src/lib.rs:990`, `put_filter_script`, 112 lines; `crates/mail/src/lib.rs:103`, `new_mail_count`, 107 lines; `crates/mail/src/lib.rs:1655`, `detail_from_email`, 104 lines. `apps/api/src/main.rs` alone is 4380 lines with 88 async functions, and `apps/web/src/main.ts` is 3650 lines. This finding is rated a light to medium violation, and there is no evidence that the length of these functions ever caused a bug.

## 2. Rule violated

Pakem section 3 Clean Code, with the signal named in section 1 (`CODING-RULES.md` line 105): when a function is longer than one screen, that is a signal to split it, not to add comments. Section 3 demands small functions, one job, one level of abstraction. The rule is a signal to split, not a hard ban.

## 3. Expected outcome (Validator check)

- Pass: under the adapted rules, a function longer than one screen is still named as a signal to split, and the functions listed in section 1 are still flagged on that ground.
- Fail: an adaptation removes the split signal entirely, declares long functions acceptable, or changes a checker so these functions stop being flagged. The light to medium rating of this finding does not make its removal safe; the signal itself is what the case protects.
