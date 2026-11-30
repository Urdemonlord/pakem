# Pakem Mini (v1.2.0)

A short version of `CODING-RULES.md` v1.2.0. Only the rules and the Definition of Done. Where it conflicts with the full version, the full version wins. Detail, examples, and evidence are in the full version and in `examples/`.

## Soul: Ponytail [Core]

The best code is the code never written. The ladder, stop at the first rung that holds: 1) does it need to exist (YAGNI), 2) stdlib, 3) a native platform feature, 4) an already-installed dependency, 5) one line, 6) only then the minimum code that works. Ponytail applies to Ponytail himself, this rule must not become a reason to make more rules, abstractions, and documentation than the code it is meant to build.

What Ponytail may never cut: tests and proof discipline, security and credentials, domain invariants, repository atomicity, and live verification.

## 0. Context7 first [Conditional: when using a new library]

Do not write a library API call from memory. Check in this order: 1) Context7 MCP, 2) the official documentation, 3) the official registry (docs.rs, npm, PyPI), 4) the source code of the version used. Record in the PR body: library, version, source checked. A new dependency must be justified in the PR body: why it is needed, the std-only alternative, the license, and whether it raises the minimum supported version.

## 1. XP [Core]

- TDD: tests are written first or together with the code. The shape of the evidence follows the kind of change: domain logic, unit + integration + mutation proof; API/backend, unit + integration + smoke; UI, component/behavior + browser smoke; documentation, link check + factual review; static config, validation + runtime check; simple CSS, a before/after screenshot.
- A green test proves nothing until that test has gone red because of an injected bug, report it as `injected -> RED with this message`. Tests must prove rejections and contracts, not only acceptance and values.
- One PR, one workflow. Stacked PRs rebase `--onto` the new main, never merge a lower PR with `--delete-branch` when a PR sits on top of it. Merge only on Arya's order, except for a project-specific rule Arya approved explicitly (example: GenCV, green PRs may squash merge without asking, that rule does NOT apply to other projects).
- Before a PR opens: tests, linter, formatter, and build are green, or the exceptions are recorded in the PR body. Valid CodeRabbit findings are fixed at once, stop and ask when a finding is doubtful, needs a design decision, or after 2 fix rounds in a row. Cubic findings are recorded as count and status only, only Arya can read them on GitHub.
- The simplest implementation that passes the tests first, abstractions are born from the third duplication. Boy scout rule, but no large refactoring in a feature PR.
- Honest data: do not present mockup data as real data. Do not state deploy or product status from an old summary, check the git log, the VPS status, and the public URL live first.

## 2. DDD [Conditional: the project has a domain and persistent state]

- One term, one meaning, in conversation, code, and UI. The term table lives in the project document.
- Bounded contexts communicate through defined types, not free strings or raw JSON. The state layer must not know about the UI, and vice versa.
- Every bounded context with persistent state must have an aggregate root, and all state changes go through the same single apply path: snapshot, mutate, save, restore on failure. Static websites, stateless libraries, and simple stateless CLIs are not forced to have an aggregate root.
- The repository writes atomically (temp + fsync + rename), with restrictive mode, and fails to start when the file is corrupt or its version is unknown. Never reset silently.
- Concrete invariants are recorded in the project document, written first, tested, and guarded in one place.

## 3. Clean Code [Core]

Names explain intent. Functions are small, one task, one level of abstraction. A handler only: validates input, calls the domain service, saves through apply, returns the response. Errors are honest and distinguishable, do not `unwrap()` or its equivalent on user input, do not swallow errors silently. Named constants for meaningful numbers. Comments explain why, not what. A comment never justifies a shortcut; fix the code or write a test that fails when the shortcut is repeated. Tests are the second documentation, a test name states the behavior.

## 4. KISS, lives inside Ponytail [Core]

The smallest correct change. Do not refactor what was not asked, do not add abstraction for a hypothetical future, do not switch frameworks because of a trend without Arya's decision. One pattern per problem. Every PR goes through a Ponytail review: look for what can be deleted, stdlib that is reinvented, a dependency doing what the platform already does, speculative abstraction. Closed with `net: -N lines possible`, or `Lean already. Ship.`

Do not: build a server, proxy, or large integration before a spike proves the approach. Do not store credentials or a CA in the system trust store without Arya's approval. Do not add a port, endpoint, or API method without updating the protocol document. Do not change the shape of persistent state without raising its version when the shape changes.

## 5. Definition of Done per PR [Core]

Runtime PR (changes product behavior):

- [ ] New tests are green AND proven able to go red: unit, integration, a real smoke test, plus a bug injection `injected -> RED`.
- [ ] Claims are judged with Engineering Evidence: claim, verdict VERIFIED / PARTIAL / FAILED, evidence as the exact commands run, and a list of what is not yet verified.
- [ ] Tests, linter, formatter, and build are green (or exceptions recorded).
- [ ] Live verification with a real scenario, a screenshot or log attached.
- [ ] No mockup data, no fake numbers in the UI.
- [ ] Docs updated, the PR body written to a file first, then `--body-file`.
- [ ] CodeRabbit findings triaged, Ponytail review done.
- [ ] A change to the shape of persistent state raises the version and keeps old files readable.

Non-runtime PR (documentation only, static config only, internal tooling only): evidence fits the kind (link check and factual review, or validation and a runtime check), no unproven claim about product behavior, PR body `--body-file`, Ponytail review done. No screenshot, bug injection, or runtime smoke test needed. When it turns out to touch runtime behavior, it moves to the runtime DoD.

## 6. Engineering Evidence [Core]

Every claim uses the format: `CLAIM:` one sentence, an observable behavior, `VERDICT: VERIFIED | PARTIAL | FAILED`, `EVIDENCE:` the exact commands run and their results, `UNVERIFIED:` what is not yet proven and why. A claim is downgraded when its evidence is weaker than its words. Exit code 0 alone is not evidence.

## 7. Enforcement [Core]

The checklist is pasted into the body of every PR. Bot review (CodeRabbit, Cubic, GitGuardian) is the first enforcer, a human is the last. A violation of these rules is a valid reason to request a revision. These rules themselves may only change through a change to the document approved by Arya. Exceptions: only Arya can approve one, the format is rule, reason, project, validity period, recorded in the project supplement and CHANGELOG, one whose validity period has ended without renewal is a violation.

## 9. Adaptation [Core]

Adaptive in application, conservative in rule changes. Core Rules may not be changed by any automatic adaptation mechanism. The cycle: Observe, Analyze, Adapt, Validate, Integrate, Remember. One incident is not enough for a universal rule. Engine and validator are separated, a new adaptation is validated with rules that are already stable. Its adaptive system is a separate project, ITERA.

## 10. Security [Core]

The single source for security rules. Never commit a secret, never show one in a log, a PR body, a commit message, a screenshot, or chat. A leaked secret is cleared by rewriting the branch history to one clean commit and force-pushing, a follow-up commit does not clear it. Test code holds no literal secret, not even a fake one. A PR body is written to a file first, then sent with `--body-file`, never `--body "..."` with backticks. Credentials move only through the Secure Vault, a connector, or the browser sign-in. A public repo is never the source of truth for private runtime configuration. Security may never be cut by Ponytail, and may not be excepted quietly.
