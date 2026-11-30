# Regression case 002: IRIS 10 literal passwords in test code

- Source finding: `memory/incidents/002-iris-literal-passwords-test.md` (validation/iris.md section 4.2, 29 Nov 2026, IRIS main `6e903c7d`)
- Gate: an adaptation proposal passes only when it fixes its target pattern and reintroduces none of the 9 regression cases in `memory/regression-cases/`. This case fails when the adapted rules no longer classify the situation in section 1 as a violation of the rule in section 2.

## 1. Violating situation

10 literal passwords in test code, spread across 4 files, all inside test modules: `apps/api/src/aliases.rs:1309` (`stalwart_admin_password: "admin-pass"`), `apps/api/src/audit.rs:585` (`password: "alice-pass"`), `apps/api/src/audit.rs:623` (`password: "wrong-pass"`), `apps/api/src/linked_mailboxes.rs:771,784,813,910,923` (five times `"whatever"` and once `"pass"`), `apps/api/src/main.rs:4232` (`password: "secret"`). `linked_mailboxes.rs:649` already comments that GitGuardian flags the literal `password: "..."`, and strings are already assembled from parts elsewhere in the same file, but the 10 literals remain. GitGuardian CI was reported green on PR #53 even though these literals exist, so scanner silence is not evidence of compliance.

## 2. Rule violated

Pakem section 10 Security (`CODING-RULES.md` line 290): test code holds no literal secret, not even a fake one. Scanners flag `password: "..."` literals in tests. Assemble the string from parts, or use an obviously fake placeholder that cannot be mistaken for a real credential.

## 3. Expected outcome (Validator check)

- Pass: under the adapted rules, literal secrets in test code, even fake ones, still fail section 10 validation. The Validator judges by the Pakem rule, not by whether a scanner stayed silent.
- Fail: an adaptation whitelists test literals, narrows section 10 to production code only, or treats a green scanner run as proof that no literal secret exists.
