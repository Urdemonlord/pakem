# Finding 007: GenCV JobList around 744 lines in one function

- Source: `~/workspace/validation/gencv.md` section 3.3
- Validation date: 29 Nov 2026, around 18:50-19:15 WIB
- Pakem version at finding: v1.2.0
- Evaluated repo: `Urdemonlord/GenCV`, clone `~/workspace/gencv-sandbox`, branch `main`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Related rule: Pakem section 3 Clean Code
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

The `JobList` component is around 744 lines in a single function. The file `apps/web/app/lowongan/job-list.tsx` has 917 lines. The only component function, `export function JobList({`, starts at line 173 and runs to the end of the file (line 917). Pakem section 3 demands small functions, one job, one level of abstraction, and a function longer than one screen is a signal to split it.

## Root cause

One component holds all of the job-listing logic in a single function without being split. The exact cause was not traced further by the validation, which judged only the shape of the code against the section 3 rule.

## Affected project and environment

- Project: GenCV, repo `Urdemonlord/GenCV`, main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Environment: the job-listing page, `apps/web/app/lowongan/job-list.tsx`
- The second-largest relevant file is `apps/web/app/career-intelligence/career-intelligence.tsx` (393 lines) and `apps/web/lib/sync/client.ts` (335 lines). `JobList` is far above both.

## Tried solutions

Nothing has been tried; the validation was observation only. No function split was done during the validation.

## Test evidence

- `apps/web/app/lowongan/job-list.tsx` is 917 lines in total
- `export function JobList({` starts at line 173 and runs to the end of the file (line 917), so around 744 lines in a single function
- Comparison: `apps/web/app/career-intelligence/career-intelligence.tsx` 393 lines, `apps/web/lib/sync/client.ts` 335 lines
- Claim verdict in the validation report: FAILED

## Side effects

No side effects were observed, because no change was applied. Whether this length ever caused a bug is unknown; only the shape of the code was judged against the section 3 rule (status UNVERIFIED in the validation report).

## Changed rule version

None; the rule version at the finding is Pakem v1.2.0, no adaptation yet.

## Rollback way

Not applicable; no change was applied.

## Reconcile status (test run, 1 Dec 2026)

- Status: still open.
- Checked at: GenCV main 3d5395f (origin/main, unchanged from validation). job-list.tsx still 917 lines, JobList still starts at line 173.
- Note: the file is absent from the current checkout HEAD (feat/auth-ui 6cc08b4), because that branch does not contain the lowongan portal. The finding describes main, where the code is present, so it stands. Test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: still open.
- Checked at: GenCV main a8d27a0a8161a772806360c719702c5af1812718, read via GitHub API (the local gencv-sandbox clone must not be used for this: its single-branch feat/auth-ui refspec leaves refs/remotes/origin/main at 3d5395f). job-list.tsx is still 917 lines and JobList still starts at line 173. PR #94 (Prettier) did not reformat the file. PR #95, which splits JobList, is still open and not merged; its head d9d5d79bb946681086a654f1485d430f55d0ef1c touches job-list.tsx plus 16 new split files.
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS at the checked ref. No git command was run in any local or VPS clone.
