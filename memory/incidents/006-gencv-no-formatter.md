# Finding 006: GenCV without a formatter

- Source: `~/workspace/validation/gencv.md` section 3.2
- Validation date: 29 Nov 2026, around 18:50-19:15 WIB
- Pakem version at finding: v1.2.0
- Evaluated repo: `Urdemonlord/GenCV`, clone `~/workspace/gencv-sandbox`, branch `main`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Related rule: Pakem section 1 Continuous integration
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

GenCV has no formatter. There is no Prettier configuration (`.prettierrc` or similar) in the repo, and no format script in the root `package.json` or in `apps/web/package.json`. `.github/workflows/ci.yml` runs lint, type-check, test, build, and test:e2e, with no format step. The format slot of pakem-check can never run in this project, and GenCV's `pakem.yaml` does not declare a format check, per the adapter rule ("when the project has one"). This is a structural violation that is cheap to fix.

## Root cause

A formatter was never added to the project. Whether code formatting is guarded by another rule (for example ESLint alone) is unknown; what is certain is that there is no format gate that can fail.

## Affected project and environment

- Project: GenCV, repo `Urdemonlord/GenCV`, main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Environment: every PR, because every PR goes through CI without a format step, and all of the `apps/web` code
- Other checks stayed green in the validation: test 211 passed 21 skipped, ESLint `--max-warnings 0` exit 0, `tsc --noEmit` exit 0, `next build` 32 static pages exit 0

## Tried solutions

Nothing has been tried; the validation was observation only. No formatter configuration was added during the validation.

## Test evidence

- No Prettier configuration (`.prettierrc` or similar) in the repo
- No format script in the root `package.json` or in `apps/web/package.json`
- `.github/workflows/ci.yml` runs lint, type-check, test, build, and test:e2e, with no format step
- GenCV's `pakem.yaml` does not declare a format check
- Claim verdict in the validation report: PARTIAL

## Side effects

No side effects were observed, because no change was applied. The effect recorded in the validation report: the missing format check means the format slot of pakem-check never runs, so format consistency has no gate that can fail.

## Changed rule version

None; the rule version at the finding is Pakem v1.2.0, no adaptation yet.

## Rollback way

Not applicable; no change was applied.

## Reconcile status (test run, 1 Dec 2026)

- Status: still open.
- Checked at: GenCV main 3d5395f (origin/main, unchanged from validation). No Prettier or Biome config, no format script in either package.json, ci.yml has no format step.
- Note: test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: retired. Fixed by GenCV PR #94, squash a8d27a0a8161a772806360c719702c5af1812718.
- Checked at: GenCV main a8d27a0a8161a772806360c719702c5af1812718. .prettierrc.json exists at the repo root; `format` and `format:check` scripts exist in the root package.json and in apps/web/package.json; ci.yml has a format gate ("Check formatting of changed files"). PR #94 touched only 6 files (ci.yml, .prettierignore, .prettierrc.json, both package.json files, bun.lock), no source files.
- Residual: the repo-wide reformat of about 170 files has not landed; the CI gate is scoped to files changed in the PR until it does (stated in the ci.yml comments). Pre-existing format drift outside changed files is still ungated.
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS at the checked ref. No git command was run in any local or VPS clone.
