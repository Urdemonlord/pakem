# Finding 003: IRIS web without tests, linter, and formatter

- Source: `~/workspace/validation/iris.md` section 4.3
- Validation date: 29 Nov 2026
- Pakem version at finding: v1.2.0
- Evaluated repo: `Urdemonlord/irisproject`, clone `~/workspace/iris-work/irisproject`, main `6e903c7d` (v0.5.0)
- Related rule: Pakem section 1 XP and section 5 DoD
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

The IRIS web app has no tests, linter, and formatter. `apps/web/package.json` only has the scripts `dev`, `build`, `postbuild`, `prebuild`, `pretypecheck`, `preview`, `typecheck`. There is no test, lint, or format script. `apps/web/src/main.ts` is 3650 lines without a single test file. Pakem section 1 demands a component or behavior test plus a browser smoke test for UI changes, and there is no evidence of either in the repo. The validation records this as a gap in the section 5 supplement.

## Root cause

A test harness for the UI was never started. The rule is clear; the hard part is starting a test harness for a monolithic 3650-line UI file, which is real work, not a one-liner.

## Affected project and environment

- Project: IRIS (self-hosted email), repo `Urdemonlord/irisproject`, main `6e903c7d`
- Environment: the entire web UI (login, compose, organize, alias), `apps/web/src/main.ts` 3650 lines
- Pakem's automated checks for the Rust part stay green (327 tests passing, clippy and typecheck clean, fmt clean, build clean), so this finding is specific to the web side

## Tried solutions

Nothing has been tried; the validation was observation only. The validation report recommends adding one web test script first (or officially recording why there is none) before the next validation. That recommendation had not been executed when this file was written.

## Test evidence

- `apps/web/package.json` only has the scripts `dev`, `build`, `postbuild`, `prebuild`, `pretypecheck`, `preview`, `typecheck`, with no test, lint, or format script
- `apps/web/src/main.ts` is 3650 lines without a single test file
- No evidence of a component test, behavior test, or browser smoke test for UI changes in the repo

## Side effects

No side effects were observed, because no change was applied. The risk recorded in the validation report: UI changes run without a test safety net, so UI regressions are only caught through manual use.

## Changed rule version

None; the rule version at the finding is Pakem v1.2.0, no adaptation yet.

## Rollback way

Not applicable; no change was applied.

## Reconcile status (test run, 1 Dec 2026)

- Status: still open.
- Checked at: IRIS main 6e903c7d (unchanged from validation). package.json scripts unchanged (no test, lint, or format script); main.ts still 3650 lines; no test files under apps/web/src.
- Note: test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: retired. Fixed by IRIS PR #68, squash d63bdf5d560be01a40e1eb84a9e2c9a3bc9c2375.
- Checked at: IRIS main d63bdf5d560be01a40e1eb84a9e2c9a3bc9c2375. apps/web/package.json now has `test` (vitest run), `test:watch`, `lint` (eslint .), `format` and `format:check` (prettier). vitest.config.ts, eslint.config.mjs, and .prettierrc.json exist under apps/web, and apps/web/src/site.test.ts exists as the first test file under apps/web/src.
- Residual: main.ts is still 3651 lines with no test file covering it (site.test.ts does not cover main.ts); the format script covers only src/**/*.test.ts, vitest.config.ts, eslint.config.mjs, and .prettierrc.json, not main.ts. The 2 decisions still open with Arya are printWidth vs repo-wide format and follow-up tests for main.ts. The content of site.test.ts was not read in this pass, so the kind of test it holds was not verified, only its existence.
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS at the checked ref. No git command was run in any local or VPS clone.
