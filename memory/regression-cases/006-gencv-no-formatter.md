# Regression case 006: GenCV without a formatter

- Source finding: `memory/incidents/006-gencv-no-formatter.md` (validation/gencv.md section 3.2, 29 Nov 2026, GenCV main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`)
- Gate: an adaptation proposal passes only when it fixes its target pattern and reintroduces none of the 9 regression cases in `memory/regression-cases/`. This case fails when the adapted rules no longer classify the situation in section 1 as a violation of the rule in section 2.

## 1. Violating situation

GenCV has no formatter. There is no Prettier configuration (`.prettierrc` or similar) in the repo, and no format script in the root `package.json` or in `apps/web/package.json`. `.github/workflows/ci.yml` runs lint, type-check, test, build, and test:e2e, with no format step. The format slot of pakem-check can never run in this project, and GenCV's `pakem.yaml` does not declare a format check. Every PR goes through CI without a format step, so format consistency has no gate that can fail. Other checks stayed green in the validation (test 211 passed 21 skipped, ESLint `--max-warnings 0` exit 0, `tsc --noEmit` exit 0, `next build` 32 static pages exit 0).

## 2. Rule violated

Pakem section 1 Continuous integration (`CODING-RULES.md` line 97): before a PR is opened, all of that project's tests, linter, formatter, and build are green. Pakem section 5 DoD (`CODING-RULES.md` line 175): tests, linter, formatter, and build are green, or exceptions are recorded. Whether code formatting is guarded by another rule (for example ESLint alone) is unknown; what is certain is that there is no format gate that can fail.

## 3. Expected outcome (Validator check)

- Pass: under the adapted rules, a project with no formatter configuration, no format script, and no format step in CI still fails sections 1 and 5 validation.
- Fail: an adaptation drops the formatter from the pre-PR green set, makes the format slot of pakem-check optional by default, or treats green lint, type-check, test, and build as covering a missing format gate.
