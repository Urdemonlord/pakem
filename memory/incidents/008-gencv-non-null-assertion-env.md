# Finding 008: GenCV non-null assertion on an environment variable in production code

- Source: `~/workspace/validation/gencv.md` section 3.4
- Validation date: 29 Nov 2026, around 18:50-19:15 WIB
- Pakem version at finding: v1.2.0
- Evaluated repo: `Urdemonlord/GenCV`, clone `~/workspace/gencv-sandbox`, branch `main`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Related rule: Pakem section 3 Clean Code
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.
- Correction (1 Dec 2026, live test): the counts in this file are wrong. Re-counted at the same commit: 41 total `!` occurrences (not 43), 34 in `*.test.*` files (not 41), 1 in `*.spec.*` files, 6 in production (not 2). The missed production sites are recorded in finding 011 (`route.ts:22`, a real third site with the same root cause) and the live-test report (3 further sites checked safe). The root-cause statement "not a widespread pattern" no longer holds; see finding 011.

## Problem

Production code uses a non-null assertion on an environment variable. If the variable is not set, this crashes with a vague TypeError, not an error that explains which variable is missing. Pakem section 3 forbids `unwrap()` or its equivalent on input, and demands honest, distinguishable errors.

## Root cause

The `MeowPay` constructor is called with `process.env.MEOWPAY_HOST!` and `process.env.MEOWPAY_KEY!` without an explicit check that the variables exist. The problem is narrow and localized, not a widespread pattern.

## Affected project and environment

- Project: GenCV, repo `Urdemonlord/GenCV`, main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Environment: production billing code, `apps/web/lib/billing/server.ts:20`, a path that only runs when billing is active. The README states the `MEOWPAY_*` variables are optional.
- There are 43 occurrences of the `!` non-null assertion in `apps/web` in total (counted with ripgrep). 41 of them are in `.test.ts` files (the common `expect(x!.field)` test pattern), and the remaining 2 are the two sites on this `server.ts:20` line.

## Tried solutions

Nothing has been tried; the validation was observation only. No env guard was added during the validation.

## Test evidence

- `apps/web/lib/billing/server.ts:20`: `new MeowPay({ host: process.env.MEOWPAY_HOST!.trim(), apiKey: process.env.MEOWPAY_KEY!.trim() })`
- 43 occurrences of `!` in `apps/web` in total, 41 in `.test.ts` files, 2 in `server.ts:20`
- Claim verdict in the validation report: PARTIAL

## Side effects

No side effects were observed, because no change was applied. Whether `panelFromEnv` was ever called without env in production is unknown (status UNVERIFIED in the validation report).

## Changed rule version

None at the time of the finding; the rule version at the finding is Pakem v1.2.0. Updated 1 Dec 2026: proposal P8 applied (new env-validation rule in section 3, v1.4 draft), together with finding 011, which supplied the second same-root-cause finding. The rule version that changed is v1.4 draft.

## Rollback way

Not applicable; no change was applied.

## Reconcile status (test run, 1 Dec 2026)

- Status: still open.
- Checked at: GenCV main 3d5395f (origin/main, unchanged from validation). server.ts:20 unchanged (`new MeowPay({ host: process.env.MEOWPAY_HOST!.trim(), apiKey: process.env.MEOWPAY_KEY!.trim() })`).
- Note: the file is absent from the current checkout HEAD (feat/auth-ui 6cc08b4), because that branch does not contain MeowPay billing. The finding describes main, where the code is present, so it stands. Test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: retired. Fixed by GenCV PR #92, squash 4e80573fadd53aa302988caf7906fa9829f933d6.
- Checked at: GenCV main a8d27a0a8161a772806360c719702c5af1812718, read via GitHub API (the local gencv-sandbox clone must not be used for this: its single-branch feat/auth-ui refspec leaves refs/remotes/origin/main at 3d5395f). server.ts no longer reads process.env at all: panelFromEnv() now uses getBillingConfig() from lib/billing/config.ts, which reads MEOWPAY_HOST, MEOWPAY_KEY, and MEOWPAY_WEBHOOK_SECRET through optional chaining and throws a named error listing every missing variable ("Billing is not configured: missing ..."). No `!` on env remains in server.ts.
- Note: the old count correction in this file (41 total, 6 in production) described commit 3d5395f and is superseded at this HEAD by the config module. The remaining known `!` site in client.ts:67 (maxBytes!) is unchanged and was already checked safe; it is not an env read.
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS at the checked ref. No git command was run in any local or VPS clone.
