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
