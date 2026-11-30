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
