# Finding 009: GenCV auto-merge exception without a project CHANGELOG

- Source: `~/workspace/validation/gencv.md` section 3.5
- Validation date: 29 Nov 2026, around 18:50-19:15 WIB
- Pakem version at finding: v1.2.0
- Evaluated repo: `Urdemonlord/GenCV`, clone `~/workspace/gencv-sandbox`, branch `main`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Related rule: Pakem section 7 Enforcement
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

The GenCV auto-merge exception is not recorded in the project CHANGELOG. Pakem section 7 requires an approved exception to be recorded in two places, the project supplement section 6 and the project CHANGELOG. The exception "green PRs may be squash merged without asking" (approved by Arya 2 Nov 2026, no expiry, GenCV only) is recorded in `CODING-RULES.md` section 7 and in the GenCV `PROJECT-SUPPLEMENT.md` section 6 written during this validation. But there is no CHANGELOG file in the repo (no `CHANGELOG*` at the root or in `apps/web`, checked 29 Nov 2026), so the second recording place required by section 7 does not exist.

## Root cause

The GenCV repo has no CHANGELOG file at all, so there is no place to satisfy the second half of the section 7 recording duty. The exception itself is already recorded in two other places (`CODING-RULES.md` section 7 and the GenCV `PROJECT-SUPPLEMENT.md` section 6), the first of which is not part of the section 7 duty itself.

## Affected project and environment

- Project: GenCV, repo `Urdemonlord/GenCV`, main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Environment: the project exception recording process, applying to the GenCV auto-merge exception only (approved by Arya 2 Nov 2026, no expiry, GenCV only)
- The same pattern was also recorded in the IRIS validation (IRIS also has no CHANGELOG.md; the product version lives in `packaging/VERSION`), but this finding is specific to GenCV

## Tried solutions

Nothing has been tried; the validation was observation only. No CHANGELOG file was created during the validation.

## Test evidence

- The exception is recorded in `CODING-RULES.md` section 7 and in the GenCV `PROJECT-SUPPLEMENT.md` section 6
- No CHANGELOG file exists in the repo (no `CHANGELOG*` at the root or in `apps/web`, checked 29 Nov 2026)
- Claim verdict in the validation report: PARTIAL

## Side effects

No side effects were observed, because no change was applied. Whether Arya ever approved another exception that is recorded nowhere is unknown; there is no trace of one in the repo (status UNVERIFIED in the validation report).

## Changed rule version

None; the rule version at the finding is Pakem v1.2.0, no adaptation yet.

## Rollback way

Not applicable; no change was applied.
