# Regression case 003: IRIS web without tests, linter, and formatter

- Source finding: `memory/incidents/003-iris-web-no-tests.md` (validation/iris.md section 4.3, 29 Nov 2026, IRIS main `6e903c7d`)
- Gate: an adaptation proposal passes only when it fixes its target pattern and reintroduces none of the 9 regression cases in `memory/regression-cases/`. This case fails when the adapted rules no longer classify the situation in section 1 as a violation of the rule in section 2.

## 1. Violating situation

The IRIS web app has no tests, linter, and formatter. `apps/web/package.json` only has the scripts `dev`, `build`, `postbuild`, `prebuild`, `pretypecheck`, `preview`, `typecheck`, with no test, lint, or format script. `apps/web/src/main.ts` is 3650 lines without a single test file. There is no evidence of a component test, behavior test, or browser smoke test for UI changes anywhere in the repo. The Rust side stays green (327 tests passing, clippy and typecheck clean, fmt clean, build clean), so this finding is specific to the web side.

## 2. Rule violated

Pakem section 1 XP (`CODING-RULES.md` line 81): UI changes need component or behavior tests, plus a browser smoke test. Pakem section 5 DoD (`CODING-RULES.md` line 175): tests, linter, formatter, and build are green, or exceptions are recorded.

## 3. Expected outcome (Validator check)

- Pass: under the adapted rules, a web UI with no test, lint, or format script and no test file still fails sections 1 and 5 validation.
- Fail: an adaptation exempts UI code from the test requirement, drops the lint or format slots for web projects, or treats a green backend suite as covering an untested UI.
