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

## Reconcile status (test run, 1 Dec 2026)

- Status: still open.
- Checked at: IRIS main 6e903c7d (unchanged from validation). All 10 literal sites confirmed at the exact cited lines (aliases.rs:1309, audit.rs:585, 623, linked_mailboxes.rs:771, 784, 813, 910, 923, main.rs:4232).
- Note: test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: retired. Fixed by IRIS PR #65, squash fd368868d22b70c94cc7428513d529526d75aeb6.
- Checked at: IRIS main d63bdf5d560be01a40e1eb84a9e2c9a3bc9c2375. All 10 cited sites are gone: aliases.rs:1309, audit.rs:585, 623, linked_mailboxes.rs:771, 784, 813, 910, 923, main.rs:4232 now assemble the string from parts (aliases.rs:1420 `["admin-", "pass"].concat()`, audit.rs:239, 242, 245, linked_mailboxes.rs:652, 655, 658, 816, main.rs:4232 `password: ["sec", "ret"].concat()`).
- Residual, not part of this finding's cited evidence: 19 similar literal password sites remain in test modules outside the 4 files, in `pass: "...".into()` form: admin.rs:994, 1220; aliases.rs:1483, 1492, 1504, 1513; audit.rs:732; contacts.rs:333; linked_mailboxes.rs:633, 642, 958, 1028, 1101, 1132, 1162; pending_sends.rs:374, 383, 598; signatures.rs:133. Each is after the `mod tests` line in its file. One further mention, audit.rs:265, is doc prose ("A password of \"wrong-pass\" is refused with 401"), not a credential value. These residual sites need a new finding if Arya wants them tracked; they do not revive this finding.
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS at the checked ref. No git command was run in any local or VPS clone.
