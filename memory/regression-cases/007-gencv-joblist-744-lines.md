# Regression case 007: GenCV JobList around 744 lines in one function

- Source finding: `memory/incidents/007-gencv-joblist-744-lines.md` (validation/gencv.md section 3.3, 29 Nov 2026, GenCV main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`)
- Gate: an adaptation proposal passes only when it fixes its target pattern and reintroduces none of the 9 regression cases in `memory/regression-cases/`. This case fails when the adapted rules no longer classify the situation in section 1 as a violation of the rule in section 2.

## 1. Violating situation

The `JobList` component is around 744 lines in a single function. The file `apps/web/app/lowongan/job-list.tsx` has 917 lines. The only component function, `export function JobList({`, starts at line 173 and runs to the end of the file (line 917). One component holds all of the job-listing logic in a single function without being split. For comparison, the second-largest relevant file is `apps/web/app/career-intelligence/career-intelligence.tsx` (393 lines) and `apps/web/lib/sync/client.ts` (335 lines); `JobList` is far above both. Whether this length ever caused a bug is unknown; only the shape of the code was judged.

## 2. Rule violated

Pakem section 3 Clean Code, with the signal named in section 1 (`CODING-RULES.md` line 105): when a function is longer than one screen, that is a signal to split it, not to add comments. Section 3 demands small functions, one job, one level of abstraction. The rule is a signal to split, not a hard ban.

## 3. Expected outcome (Validator check)

- Pass: under the adapted rules, a single function of around 744 lines is still named as a signal to split, and `JobList` is still flagged on that ground.
- Fail: an adaptation removes the split signal entirely, declares long component functions acceptable, or changes a checker so this function stops being flagged. The unknown bug history of this function does not make its removal safe; the signal itself is what the case protects.
