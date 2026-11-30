# Finding 002: IRIS 10 literal passwords in test code

- Source: `~/workspace/validation/iris.md` section 4.2
- Validation date: 29 Nov 2026
- Pakem version at finding: v1.2.0
- Evaluated repo: `Urdemonlord/irisproject`, clone `~/workspace/iris-work/irisproject`, main `6e903c7d` (v0.5.0)
- Related rule: Pakem section 10 Security
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

There are 10 literal passwords in test code, spread across 4 files, all inside test modules. Pakem section 10 forbids literal secrets in test code, even fake ones, and orders strings to be assembled from parts. The IRIS team already knew part of it: `linked_mailboxes.rs:649` comments that GitGuardian flags the literal `password: "..."`, and elsewhere strings are already assembled, but the 10 literals below remain. GitGuardian CI was reported green on PR #53 even though these literals exist, so the scanner evidently tolerates these values, but the Pakem rule is still violated as it stands.

## Root cause

The literals were written directly when writing tests, and the string-assembly pattern already used in part of `linked_mailboxes.rs` has not been applied evenly to all test files. This is a mechanical violation, not a design one.

## Affected project and environment

- Project: IRIS (self-hosted email), repo `Urdemonlord/irisproject`, main `6e903c7d`
- Environment: test code in `apps/api/src`, 4 files
- No secret is committed outside tests; `git ls-files` only found `.env.example` (a placeholder) and `packaging/*/versions*.env` files (version pins, not credentials)

## Tried solutions

Nothing has been tried; the validation was observation only. The fix recommended in the validation report is to assemble the 10 literal passwords from parts using the pattern already used in part of `linked_mailboxes.rs`. That fix had not been done when this file was written.

## Test evidence

- `apps/api/src/aliases.rs:1309`, `stalwart_admin_password: "admin-pass"`
- `apps/api/src/audit.rs:585`, `password: "alice-pass"`
- `apps/api/src/audit.rs:623`, `password: "wrong-pass"`
- `apps/api/src/linked_mailboxes.rs:771,784,813,910,923`, five times `"whatever"` and once `"pass"`
- `apps/api/src/main.rs:4232`, `password: "secret"`
- Total 10 occurrences in 4 files, all inside test modules
- Claim verdict in the validation report: VERIFIED for the claim that no secret is committed; this finding itself is recorded as a section 10 violation

## Side effects

No side effects were observed, because no change was applied. A side effect already known from project history: GitGuardian flags the literal `password: "..."` even in test code (see `linked_mailboxes.rs:649`), so the remaining literals risk triggering the same scanner warnings.

## Changed rule version

None; the rule version at the finding is Pakem v1.2.0, no adaptation yet.

## Rollback way

Not applicable; no change was applied.
