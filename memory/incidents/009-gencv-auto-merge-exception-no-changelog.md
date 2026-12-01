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

## Reconcile status (test run, 1 Dec 2026)

- Status: still open.
- Checked at: GenCV main 3d5395f (origin/main, unchanged from validation). No CHANGELOG file at the root or in apps/web.
- Note: test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: retired. Fixed by GenCV PR #91, squash 88978aad099b9f2f780f9f1487e7b907be90eec6.
- Checked at: GenCV main a8d27a0a8161a772806360c719702c5af1812718. CHANGELOG.md now exists at the repo root and records the exception under Unreleased: "Approved exception (Pakem section 7): green PRs may be squash merged without asking. Approved by Arya 2 Nov 2026, without limit, GenCV only, does not apply to other projects." PR #91 changed only CHANGELOG.md.
- Residual: PROJECT-SUPPLEMENT.md is still absent from GenCV main (not in the root listing), so the supplement half of the section 7 two-place recording duty is still unmet in the repo. The finding as written is about the CHANGELOG, and that half is now met.
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS at the checked ref. No git command was run in any local or VPS clone.
