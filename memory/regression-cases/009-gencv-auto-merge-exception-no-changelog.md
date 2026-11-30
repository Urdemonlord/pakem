# Regression case 009: GenCV auto-merge exception without a project CHANGELOG

- Source finding: `memory/incidents/009-gencv-auto-merge-exception-no-changelog.md` (validation/gencv.md section 3.5, 29 Nov 2026, GenCV main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`)
- Gate: an adaptation proposal passes only when it fixes its target pattern and reintroduces none of the 9 regression cases in `memory/regression-cases/`. This case fails when the adapted rules no longer classify the situation in section 1 as a violation of the rule in section 2.

## 1. Violating situation

The GenCV auto-merge exception is not recorded in the project CHANGELOG. The exception "green PRs may be squash merged without asking" (approved by Arya 2 Nov 2026, no expiry, GenCV only) is recorded in `CODING-RULES.md` section 7 and in the GenCV `PROJECT-SUPPLEMENT.md` section 6 written during this validation. But there is no CHANGELOG file in the repo (no `CHANGELOG*` at the root or in `apps/web`, checked 29 Nov 2026), so the second recording place required by section 7 does not exist. The same pattern was also recorded in the IRIS validation (IRIS also has no CHANGELOG.md; the product version lives in `packaging/VERSION`), but this case is specific to GenCV.

## 2. Rule violated

Pakem section 7 Enforcement (`CODING-RULES.md` line 255): an approved exception is recorded in two places, the project supplement section 6 and the project CHANGELOG. An exception whose validity period has ended must be renewed or removed; if it is left alone, that is a violation, not an exception.

## 3. Expected outcome (Validator check)

- Pass: under the adapted rules, an approved exception recorded in only one of the two required places still fails section 7 validation, and a project with an approved exception and no CHANGELOG file still fails.
- Fail: an adaptation drops the two-place recording duty to one place, accepts a recording in `CODING-RULES.md` as a substitute for the project CHANGELOG, or exempts a project from the duty because it has no CHANGELOG file.
