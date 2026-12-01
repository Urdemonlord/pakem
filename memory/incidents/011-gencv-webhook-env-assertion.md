# Finding 011: GenCV webhook env-var non-null assertion, third production site

- Source: `~/workspace/skill-proof/ponytail-v53-live-test.md`, section N-GENCV-1 (live test of upstream Ponytail v5.3 against GenCV)
- Validation date: 1 Dec 2026
- Pakem version at finding: v1.3
- Evaluated repo: `Urdemonlord/GenCV`, detached worktree `/tmp/gencv-3d5395f` at commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b` (the validated commit; main has since moved and its history was rewritten, so this finding describes `3d5395f`, not current main)
- Related rule: Pakem section 3 Clean Code (no `unwrap()` or equivalent on input; honest, distinguishable errors); upstream never-cut "validation at trust boundaries"
- Related finding: 008 (same root cause, second occurrence)
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

The GenCV webhook endpoint reads an environment variable with a non-null assertion and dereferences it without validation. If `MEOWPAY_WEBHOOK_SECRET` is unset, `.trim()` throws a vague TypeError and every webhook delivery becomes a 500, with an error that names no variable. This is the same shape as finding 008 (`server.ts:20`), in a third production place the Pakem validation did not count. Finding 008's root-cause statement ("the problem is narrow and localized, not a widespread pattern") is no longer true: the pattern appears at three production sites.

## Root cause

Environment variables are read with `!` and dereferenced immediately, with no startup validation that the variable exists. The validation counted `!` occurrences with one pattern and trusted the number without listing every site, so the webhook route was missed. Same root cause as finding 008: unvalidated env at a trust boundary.

## Affected project and environment

- Project: GenCV, repo `Urdemonlord/GenCV`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Environment: production webhook code, `apps/web/app/api/credits/webhook/route.ts:22`
- `apps/web/app/api/credits/webhook/route.ts:22`: `process.env.MEOWPAY_WEBHOOK_SECRET!.trim()`
- Count correction to finding 008, re-counted at the same commit with pattern `rg -P '[A-Za-z0-9_\)\]]!(?=[\.\[\)\],;:])'`: 41 total `!` occurrences (not 43), 34 in `*.test.*` files (not 41), 1 in `*.spec.*` files, 6 in production (not 2). The 4 missed production sites: `server.ts:20` (finding 008, two sites), `route.ts:22` (this finding), and 3 sites checked safe in the live test (`server.ts:137` guarded at line 125, `server.ts:223` row confirmed at line 214, `client.ts:67` comparison against undefined is false).

## Tried solutions

Nothing has been tried; the live test was observation only. The fix recommended is the same as for 008: validate env presence at startup and throw a named error.

## Test evidence

- `apps/web/app/api/credits/webhook/route.ts:22` confirmed at the validated commit.
- Upstream finds it independently via the never-cut "validation at trust boundaries" rule and the "correct on edge cases" rule.
- What happens if skipped: a missing secret turns every webhook delivery into a 500, and the error names no variable.
- The other 3 production `!` sites were checked and are safe (see the Affected section), so the count correction does not add further findings.

## Side effects

No side effects were observed, because no change was applied. Threshold consequence: this is the second finding with the same root cause as 008 (unvalidated env at a trust boundary), so the v1.3 confidence threshold (2 findings, same root cause) is met for a draft adaptation proposal on env validation. No proposal has been written yet; that is Arya's decision.

## Changed rule version

None at the time of the finding; the rule version at the finding is Pakem v1.3. Updated 1 Dec 2026: proposal P8 applied (new env-validation rule in section 3, v1.4 draft), together with finding 008, which supplied the first same-root-cause finding. The rule version that changed is v1.4 draft.

## Rollback way

Not applicable; no change was applied.

## Reconcile status (test run, 1 Dec 2026)

- Status: still open.
- Checked at: GenCV main 3d5395f (origin/main, unchanged from validation). route.ts:22 unchanged (`process.env.MEOWPAY_WEBHOOK_SECRET!.trim()`).
- Note: the file is absent from the current checkout HEAD (feat/auth-ui 6cc08b4), because that branch does not contain the credits webhook. The finding describes main, where the code is present, so it stands. Test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: retired. Fixed by GenCV PR #92, squash 4e80573fadd53aa302988caf7906fa9829f933d6 (same squash as finding 008).
- Checked at: GenCV main a8d27a0a8161a772806360c719702c5af1812718, read via GitHub API (the local gencv-sandbox clone must not be used for this: its single-branch feat/auth-ui refspec leaves refs/remotes/origin/main at 3d5395f). route.ts no longer has `process.env.MEOWPAY_WEBHOOK_SECRET!.trim()`; POST now guards with isBillingConfigured() (503 "billing disabled") and reads the secret through getBillingConfig(), which throws a named error when it is missing. At this HEAD the route answers 503 when billing is unconfigured, before any secret is read, so the 500 path no longer exists. Whether a 503 guard already stood in front of the old `!` read at 3d5395f was not re-checked in this pass.
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS at the checked ref. No git command was run in any local or VPS clone.
