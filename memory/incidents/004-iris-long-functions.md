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
- `apps/api/src/aliases.rs:689`, `set_catch_all`, 102 lines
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

## Reconcile status (test run, 1 Dec 2026)

- Status: still open.
- Checked at: IRIS main 6e903c7d (unchanged from validation). Function starts at the same lines (create_alias:243, delete_alias:409, set_catch_all:689, login:718); main.rs still 4380 lines.
- Note: test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: still open. Partially fixed by IRIS PR #67, squash dcf37fbecb61ec74dccc1571d026cf90372b24c4.
- Checked at: IRIS main d63bdf5d560be01a40e1eb84a9e2c9a3bc9c2375. create_alias fell from 166 to 62 lines (431-493) and set_catch_all from 153 to 89 lines (890-979), each split into single-responsibility helpers. But delete_alias is unchanged at 124 lines (493-617); login is still 194 lines (718-912); main is still 315 lines (189-504); new_mail_count is still 107 lines (103-210); detail_from_email is still 104 lines (1655-1759); put_filter_script is still 112 lines (990-1102); main.rs is still 4380 lines; main.ts is 3651 lines. The finding's claim, several functions far longer than one screen, still holds.
- Baseline correction: re-measured at the recorded commit 6e903c7 via API, create_alias is 166 lines (the finding is correct, the pusher's 161 is wrong) and set_catch_all is 153 lines, not 232 as the finding says and not 102 as the pusher measured. The 153 figure still supports the finding. Regression case 004 cites 232 and needs the same one-number correction.
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS at the checked ref. No git command was run in any local or VPS clone.

## Correction (independent re-measurement, 1 Dec 2026)

- The baseline number in the official reconcile section above is wrong: `set_catch_all` at the validated commit `6e903c7d` is 102 lines, not 153. The test-evidence line above (`232 lines`) is corrected to 102 in the same change, and regression case 004 is corrected the same way.
- How it was measured, twice, from two independent sources that agree byte for byte (GitHub API contents endpoint and raw.githubusercontent.com, same sha256 `a10e0c3120bb3d6c5535f7faa76de3f25cfd24eda9d7dfdceba7eb4656d08144`): the function signature starts at `aliases.rs:689` and its closing `}` is at line 790, so the body is 102 lines (689-790 inclusive). By the reconcile's own next-fn-start method the span is 104 lines (next item is `mod tests` at 793). No standard method gives 153; 689 + 153 lands at line 841, inside the test module. The pusher's 102 was correct.
- The other seven functions re-measured identical to the finding and to the reconcile (create_alias 166, delete_alias 124, login 194, main 315, new_mail_count 107, detail_from_email 104, put_filter_script 112), and the post-fix numbers at `d63bdf5` reproduce exactly (create_alias 62, set_catch_all 89), so the method itself is consistent; only the 153 baseline was wrong.
- Outcome unchanged: 102 lines is still far longer than one screen, so the finding still holds and the case still guards the split signal. Only the cited number changes, from 232 (finding) and 153 (reconcile) to 102.
- The two sentences in the official reconcile section above that cite 153 ("from 153 to 89 lines" and "set_catch_all is 153 lines, not 232 ... and not 102 as the pusher measured") are superseded by this section and left in place as history, not silently rewritten.
