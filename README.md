# Pakem

![Pakem logo](assets/logo/pakem-logo-final.svg)

Global coding rules. A rulebook, not advice. Where it conflicts with old habits, it wins.

Pakem is the engineering standard for every project, repo, and coding task: one set of rules, enforced the same way everywhere, that learns from real failures instead of opinions. Its soul is Ponytail, a senior dev who is lazy in the efficient sense. The best code is the code never written.

Version 2.1.0. English is the source of truth. License: MIT.

## The soul: Ponytail

Every decision passes the Ponytail ladder first. Stop at the first rung that holds.

1. Does it need to exist? Speculative needs are skipped, and the skip is said in one line. YAGNI.
2. Can the stdlib do it? Use the stdlib.
3. Can a native platform feature do it? Use that, for example `<input type="date">` instead of a picker library, CSS instead of JS, DB constraints instead of application code.
4. Can an already-installed dependency do it? Use that. Do not add a dependency for something a few lines can do.
5. Can it be one line? One line.
6. Only then: the minimum code that works.

Ponytail may never cut tests and proof discipline, security and credentials, domain invariants, repository atomicity, or live verification. An aggregate root and a single apply path are not over-engineering, they guard invariants.

## The rules

`CODING-RULES.md` is the full rulebook. Its foundations, in order:

| Section | Rule |
| --- | --- |
| Soul | Ponytail [Core] |
| 0 | Context7 first [Conditional] |
| 1 | Extreme Programming, TDD with mutation proof [Core] |
| 2 | Domain-Driven Design, one aggregate root per bounded context [Core] |
| 3 | Clean Code [Core] |
| 4 | KISS, inside Ponytail |
| 5 | Definition of Done per PR, plus the Launch DoD for public web projects [Core] |
| 6 | Engineering Evidence: `CLAIM / VERDICT / EVIDENCE / UNVERIFIED` [Core] |
| 7 | Enforcement, exceptions only with Arya's approval |
| 8 | Lessons from Hermes |
| 9 | Mahoraga adaptation: adaptation without mutation |
| 10 | Security, the single source for security rules, plus application security A1-A10 |

Every section carries a label: Core (mandatory for all projects), Conditional (mandatory when its condition holds), Adapter (form depends on the language), or Project-specific (content lives in the project's own document).

Two rules that catch people out:

- A comment must never justify a shortcut. Fix the code, or write a test that fails when the trade-off is violated. Comments are not enforceable.
- Environment variables are input. Validate required variables at startup, fail fast with an error that names the missing variable, and read them through a validated config module. Non-null assertions (`!`) and `unwrap()` on env values are forbidden.

## How Pakem learns

Pakem changes only from evidence, never from a hunch.

- **Finding.** A real failure, recorded as one file in `memory/incidents/`, with problem, root cause, affected project and environment, tried solutions, test evidence, side effects, changed rule version, and rollback way. The canonical term is Finding (Indonesian: temuan).
- **Confidence threshold.** One proposal is written after two findings with the same root cause. One finding is a data point, not a rule.
- **Adaptation proposal.** A draft that changes a rule. It passes only when it fixes its target pattern and reintroduces none of the regression cases. Rule changes need Arya's approval.
- **Regression suite.** The nine v1.3 seed findings are a held-out suite in `memory/regression-cases/`, one case per finding: violating situation, rule violated, expected outcome with a Pass/Fail check for the Validator. The gate borrows the held-out validation idea from Microsoft SkillOpt; SkillOpt itself is not adopted as the validator.
- **Rejected proposals are kept**, with the reason, so a decided trade-off is not re-argued.

## Validation

Validated in the field on two live projects with different stacks, 29 Nov 2026: IRIS (Rust, Partial, 327 tests) and GenCV (TypeScript, Partial, 211 tests). The shared pattern in both: DDD without an aggregate root or a single apply path.

The first rule change from Pakem's own data is P8, env validation at startup, from findings 008 and 011, which share the same root cause. Fourteen findings are recorded as of 2 Dec 2026.

## Use it in your project

1. Pin the version in `pakem.yaml`.
2. Run the checker: `scripts/pakem-check.sh`. Exit 0 is all green, 1 is a check failed, 2 is no valid `pakem.yaml`. CI runs the same script local runs use.
3. Follow the adapter for your stack: `adapters/rust.md`, `adapters/typescript.md`, `adapters/python.md`, `adapters/deploy.md`.
4. Use `templates/PULL_REQUEST_TEMPLATE.md`, which carries the runtime and non-runtime Definition of Done checklists and the Engineering Evidence block.
5. Read `examples/` for correct and incorrect examples taken from real cases.
6. Read `GLOSSARY.md` before arguing about a term, and `COMPATIBILITY.md` before upgrading a pinned version.

Short variants exist for agents with small context windows: `CODING-RULES-mini.md` and `CODING-RULES-nano.md`. They keep security, invariants, and proof discipline.

## Repo layout

- `CODING-RULES.md`, the rulebook
- `GLOSSARY.md`, the binding terms
- `CHANGELOG.md`, every rule change, semver for rules
- `memory/incidents/`, one file per finding
- `memory/regression-cases/`, the held-out suite
- `validation/`, the field validation reports
- `adapters/`, per-stack rules
- `examples/`, correct and incorrect examples
- `scripts/pakem-check.sh`, the checker, plus `scripts/launch-check.py` (the `launch-web` check), `scripts/fixtures/` and `scripts/test-pakem-check.sh`
- `templates/`, PR template, project supplement template, launch checklist, CI workflow

## Changing the rules

Do not edit `CODING-RULES.md` directly to add a rule. Record the failure as a finding, wait for a second finding with the same root cause, write the adaptation proposal as a draft, and get Arya's approval. Core Rules are immutable except through that process. An exception to a rule is recorded in the project supplement and the CHANGELOG, with rule, reason, project, and validity period, and only Arya can approve one.

## Status

Pakem is in active use and still learning. It is validated, not finished: the observation window for the v1.3 findings was cut short on Arya's order to ship v2.0, and the Python adapter still awaits confirmation in a real Python project. What is written here is what has been verified, and the gaps are stated, not hidden.
