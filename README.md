# Pakem

![Pakem logo](assets/logo/pakem-logo-final.svg)

Global coding rules. A rulebook, not advice. When it clashes with an old habit, the rulebook wins.

Pakem is a compact engineering rulebook for small teams and solo builders, assembled from XP, TDD, DDD, and Clean Code, with proof discipline on every change. It is validated in its author's projects, not yet proven at large-team scale. One set of rules, enforced the same way everywhere. It learns from real failures, not opinions. Its soul is Ponytail, a senior dev who is lazy in the efficient sense: the best code is the code never written.

Too heavy? Start smaller. The [mini](CODING-RULES-mini.md) rulebook keeps the core rules for a small team, and the [nano](CODING-RULES-nano.md) rulebook keeps only the non-negotiables for a solo project. Full Pakem is the ceiling, not the entry ticket.

Version 2.5.0. English is the source of truth. License: MIT.

## The soul: Ponytail

Before you write anything, run it through the Ponytail ladder. Stop at the first rung that holds.

1. Does it need to exist? If the need is speculative, skip it, and say so in one line. YAGNI.
2. Can the stdlib do it? Then use the stdlib.
3. Can a native platform feature do it? Use that. `<input type="date">` instead of a date picker library, CSS instead of JS, a DB constraint instead of application code.
4. Can a dependency you already have do it? Use that. Do not add a dependency for something a few lines can do.
5. Can it be one line? Then it is one line.
6. Only now: write the minimum code that works.

Ponytail never cuts these: tests and proof discipline, security and credentials, domain invariants, repository atomicity, live verification. An aggregate root and a single apply path are not over-engineering. They guard invariants.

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
| 11 | Research first, one research file per task when the build depends on facts outside the repo [Conditional] |

Every section carries a label. Core means mandatory for all projects. Conditional means mandatory when its condition holds. Adapter means the form depends on the language. Project-specific means the content lives in the project's own document.

Two rules that catch people out:

- A comment must never justify a shortcut. Fix the code, or write a test that fails when the trade-off is violated. Comments are not enforceable.
- Environment variables are input. Validate the required ones at startup, fail fast with an error that names the missing variable, and read them through a validated config module. Non-null assertions (`!`) and `unwrap()` on env values are forbidden.

## How Pakem learns

Pakem changes only from evidence, never from a hunch.

- **Finding.** A real failure, recorded as one file in `memory/incidents/`: problem, root cause, affected project and environment, tried solutions, test evidence, side effects, changed rule version, and how to roll back. The canonical term is Finding. In Indonesian: temuan.
- **Confidence threshold.** A proposal gets written after two findings with the same root cause. One finding is a data point, not a rule.
- **Adaptation proposal.** A draft that changes a rule. It passes only when it fixes its target pattern and brings back none of the regression cases. Rule changes need Arya's approval.
- **Regression suite.** The nine v1.3 seed findings are a held-out suite in `memory/regression-cases/`, one case per finding: the violating situation, the rule violated, and the expected outcome with a Pass/Fail check for the Validator. The gate borrows the held-out validation idea from Microsoft SkillOpt. SkillOpt itself is not adopted as the validator.
- **Rejected proposals are kept**, with the reason, so a decided trade-off is not re-argued.

## Validation

Tested in the field on two live projects with different stacks, 29 Nov 2026: IRIS (Rust, Partial, 327 tests) and GenCV (TypeScript, Partial, 211 tests). Both had the same pattern: DDD without an aggregate root or a single apply path.

The first rule change from Pakem's own data is P8, env validation at startup, from findings 008 and 011, which share the same root cause. Fourteen findings are recorded as of 2 Dec 2026.

## Use it in your project

Install Pakem with one command. From a Pakem checkout:

```bash
bash scripts/install.sh --ci --pr-template .
```

Or without a checkout. Download the installer first, read it, then run it:

```bash
curl -fsSL https://raw.githubusercontent.com/Urdemonlord/pakem/v2.5.0/scripts/install.sh -o /tmp/pakem-install.sh
bash /tmp/pakem-install.sh --ci --pr-template .
```

What that copies into your project: `scripts/pakem-check.sh` and `scripts/launch-check.py` (the checker), a `pakem.yaml` pinned to version 2.5.0, and with `--ci` the CI workflow at `.github/workflows/pakem-check.yml`, with `--pr-template` the PR template at `.github/PULL_REQUEST_TEMPLATE.md`. It never overwrites an existing `pakem.yaml` without `--force`.

Then fill in `pakem.yaml`. Pakem never guesses commands. Uncomment the `checks:` lines and write the project's real test, lint, format, and build commands. At least one check is required. Until the checks are filled in, the checker exits 2. That is the expected result, not a failed install.

Run the checker: `bash scripts/pakem-check.sh .` Exit 0 is all green, 1 is a check failed, 2 is no valid `pakem.yaml`. CI runs the same script you run locally.

Follow the adapter for your stack: `adapters/rust.md`, `adapters/typescript.md`, `adapters/python.md`, `adapters/deploy.md`. Use `templates/PULL_REQUEST_TEMPLATE.md` when the project has it. Read `examples/` for correct and incorrect examples taken from real cases. Read `GLOSSARY.md` before arguing about a term, and `COMPATIBILITY.md` before upgrading a pinned version.

Short variants exist for agents with small context windows: `CODING-RULES-mini.md` and `CODING-RULES-nano.md`. They keep security, invariants, and proof discipline.

Agents: read `SKILL.md`, or `llms.txt` for the file index.

No installer? Copy `scripts/pakem-check.sh` and `scripts/launch-check.py` into the project's `scripts/` dir by hand, write `pakem.yaml` with the version pinned and the project's own checks, same layout as the installer produces.

## Repo layout

- `CODING-RULES.md`, the rulebook
- `SKILL.md`, the agent skill
- `AGENTS.md`, notes for agents working in this repo or adopting Pakem
- `llms.txt`, the file index for agents
- `GLOSSARY.md`, the binding terms
- `CHANGELOG.md`, every rule change, semver for rules
- `memory/incidents/`, one file per finding
- `memory/regression-cases/`, the held-out suite
- `docs/`, validation reports and notes
- `adapters/`, per-stack rules
- `examples/`, correct and incorrect examples
- `scripts/pakem-check.sh`, the checker, plus `scripts/launch-check.py` (the `launch-web` check), `scripts/install.sh` (the installer), `scripts/test-install.sh` (installer tests), `scripts/fixtures/` and `scripts/test-pakem-check.sh`
- `templates/`, PR template, project supplement template, launch checklist, agent task contract, CI workflow

## Changing the rules

Do not edit `CODING-RULES.md` directly to add a rule. Record the failure as a finding, wait for a second finding with the same root cause, write the adaptation proposal as a draft, and get Arya's approval. Core Rules are immutable except through that process. An exception to a rule is recorded in the project supplement and the CHANGELOG, with rule, reason, project, and validity period. Only Arya can approve one.

## Status

Pakem is in active use and still learning. It is validated, not finished. The observation window for the v1.3 findings was cut short on Arya's order to ship v2.0, and the Python adapter still awaits confirmation in a real Python project. What is written here is what has been verified, and the gaps are stated, not hidden.

v2.3.1 is the community baseline. From this version onward, rule changes ship at most once a month, wording fixes ship as PATCH, and any change that tightens a rule is released as MINOR with a written rationale.

All comparison scores cited here (Google 38/90, OWASP ASVS 43/90, 12-Factor App 26/90) are qualitative self-assessments by the author, not independent audits. Treat them as a map of overlap, not a grade.

Questions the community asks first are answered in [docs/faq.md](docs/faq.md).

The experiment behind the claim is published in [docs/validation/pakem-vs-no-pakem.md](docs/validation/pakem-vs-no-pakem.md): the same web built with and without Pakem, both passing 14/14 acceptance checks.
