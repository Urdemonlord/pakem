# Pakem CHANGELOG

Every meaningful change to the Pakem rules is recorded here. The format follows semver for rules: MAJOR for a compatibility-breaking change (a Core rule changes), MINOR for a new rule or section that is compatible, PATCH for a clarification or wording fix with no change in meaning. The version a project pins is in that project's `pakem.yaml`, not here.

## Unreleased

- Finding 004 baseline correction: `set_catch_all` at IRIS main `6e903c7d` is 102 lines (689-790), not 232 as the finding said and not 153 as the official reconcile said. The pusher's 102 was correct. The other seven cited functions re-measured identical; the finding still holds and regression case 004 is corrected the same way.
- Finding 007 retired: GenCV PR #95 merged 1 Dec 2026 (squash `44dd90f`), JobList split from 917 to 136 lines. Only finding 004 remains open.

## v2.0.0, 1 Dec 2026

First public release (MIT, per decisions D2-D6: private until v2.0, public at v2.0). Decided by Arya 1 Dec 2026, with the v1.3 observation window cut short on his order to ship. The v1.3 and v1.4 draft work below ships in this version.

- New rule in section 3 Clean Code [Core]: a comment must never justify a shortcut. If a trade-off exists, fix the code, or write a test that fails when the trade-off is violated. A comment is not a substitute for a fix, because comments are not enforceable. Source: Lauren Tan, "All Code Is Slop (Except Mine)", AI Engineer Code Summit, Nov 2026 (agents justified quick fixes in comments, timers spread to 183, team banned 99% of comments). Correct/incorrect example added to `examples/03-clean-code.md`. Compatible addition, no Core rule removed or reversed.
- Finding collection (Mahoraga): Pakem now learns from real failures. Eleven findings from the 29 Nov 2026 validation round (IRIS main `6e903c7d`, GenCV main `3d5395f`) plus the 1 Dec 2026 live test are recorded as one markdown file per finding in `memory/incidents/`, each with the eight fields from the PLAN section 15.1 Memory Layer (problem, root cause, affected project and environment, tried solutions, test evidence, side effects, changed rule version, rollback way). The canonical term is "Finding" (Indonesian: temuan, decided by Arya 30 Nov 2026); "incident" is listed only as an Avoid term in the glossary. `GLOSSARY.md` defines seven terms (Finding, Adaptation proposal, Confidence threshold, Regression case, Observer, Validator, Core Rules), written in English, the binding language. Two ADRs record the agreed decisions: ADR 0001, one file per finding in `memory/incidents/`; ADR 0002, v1.3 changes no rule, adaptation proposals are drafts only. No ADR existed in the repo before, so numbering starts at 0001. One proposal is written after 2 findings with the same root cause. Decided 30 Nov 2026: the glossary is written in English (English is the Pakem source of truth), and the directory keeps the PLAN section 4 name `memory/incidents/`.
- Regression suite (v1.4): the nine v1.3 seed findings are now a held-out regression suite, one case per finding in `memory/regression-cases/` (001-009, same slugs as `memory/incidents/`). Each case has three parts: violating situation, rule violated, and expected outcome with a Pass/Fail check for the Validator. An adaptation proposal passes only when it fixes its target pattern and reintroduces none of the 9 cases. The gate borrows the held-out validation idea from Microsoft SkillOpt; SkillOpt itself is not adopted as the validator. Adding the suite changes no rule. Decided by Arya 30 Nov 2026.
- New rule in section 3 Clean Code [Core]: environment variables are input. Validate required variables at startup, fail fast with an error that names the missing variable, and read them through a validated config module. Non-null assertions (`!`) and `unwrap()` on environment variables are forbidden. Source: findings 008 and 011 (same root cause, unvalidated env at a trust boundary; 008 at GenCV `server.ts:20`, 011 at `route.ts:22`); upstream Ponytail's never-cut rule "validation at trust boundaries" independently found 011 in the 1 Dec 2026 live test. Proposal P8, decided by Arya 1 Dec 2026, the first proposal to meet the 2-finding confidence threshold from Pakem's own data. Case 008 in the regression suite gains a check that the fix validates at startup with a named error.
- Reconcile (official, P6, 1 Dec 2026): the v1.3 observation window was closed early on Arya's order to ship v2.0. Of 11 findings, 8 retired by the merged fix PRs (IRIS #65-68, GenCV #91-94), 2 still open (004 long functions, partially fixed by PR #67; 007 JobList, PR #95 still open), 1 carried forward (001, blocked on Arya's design decision), 0 stale. The 9 regression cases stay intact. One factual correction is owed to the Validator: case 004 cites set_catch_all as 232 lines, re-measured at 153 lines in the validated commit; the case outcome is unchanged.
- README: `README.md` added (Ponytail ladder, rule table, how Pakem learns, validation status, usage, repo layout, rule-change process), approved by Arya 1 Dec 2026.
- Repository made public at this version.

## v1.2.0, 29 Nov 2026

Phase v1.2 done, adapters and automation. The Definition of Done closed 29 Nov 2026: PR template used in a real PR (Herd PR #11), pakem-check.sh runs in a repo with the same result as CI (pakem-check green in PR #11 CI), Context7 connected with a registered API key, Rust adapter commands match Herd PR commands.

- Adapters: `adapters/rust.md`, `adapters/typescript.md`, `adapters/python.md`, each with test, linter, formatter, and build commands, error-handling equivalents, DDD and Clean Code examples, TDD, and Ponytail. Rust and TypeScript commands verified against Herd PRs, Python commands verified on a minimal throwaway project (29 Nov 2026, uv 0.13.10, pytest 9.2.0, ruff 0.17.6), still awaiting confirmation in a real Python project. Each adapter now carries a rejection proof with exact exit codes and its test-discovery glob (29 Nov 2026); the Rust clippy command is `--workspace --all-targets` after the PR #9 false pass. New `adapters/deploy.md` from `rust-service-container-image` v1.0.0 (same base for build and runtime stages, toolchain pin, image verification, iterate off prod), and an "Axum service" section in the Rust adapter from `rust-axum-backend-patterns` v1.2.0, general rules only; Sebarin-specific parts are recorded in the PLAN skip list. The three `references/` files were read 29 Nov 2026 and applied the same day: "Background worker" and "Runtime guards" in the Rust adapter, "CI image build and release" in the deploy adapter.
- PR template: `templates/PULL_REQUEST_TEMPLATE.md`, with the runtime and non-runtime DoD checklists, the Context7 table, the exception column, and the Engineering Evidence block.
- Checker: `scripts/pakem-check.sh` and `templates/workflows/pakem-check.yml`, both reading the project's own `pakem.yaml`, exit 0 all green, 1 a check failed, 2 no valid `pakem.yaml`. CI runs the same script local runs use. Negative fixtures now live in the repo (`scripts/fixtures/`, 8 cases: pass, one failing check each, missing and empty `pakem.yaml`), verified by `scripts/test-pakem-check.sh`, 8 passed, 0 failed.
- Context7 MCP: connected as the custom connector `custom.context7` to the public remote server `https://mcp.context7.com/mcp`, API key registered 29 Nov 2026 (placement bearer_header), two read-only tools, verified live with a hickory-resolver lookup. The honest note in section 0 is updated.
- Security: new section 10, the single source for security rules, consolidating the rules that were scattered in `AGENTS.md` (never commit or show a secret, PR body with `--body-file`, no literal secret in test code, history rewrite to clear a leak).

## v1.1.0, 28 Nov 2026

Phase v1.1 done, documentation and standardization. All changes below are compatible with v1.0.0, no Core rule was removed or reversed.

- Rule classification: every section is labeled Core, Conditional, Adapter, or Project-specific, with an explicit condition for Conditional rules (Context7 when using a new library, DDD when a domain and persistent state exist).
- Correct and incorrect examples: `examples/00-context7.md` through `examples/04-kiss-ponytail.md`, all from real Herd, IRIS, and WARAS cases, linked from their rule sections.
- Project supplement template: `templates/PROJECT-SUPPLEMENT.md`, verified by filling it in for Herd in `workspace/universal-herd/PROJECT-SUPPLEMENT.md` without changing the structure.
- Short variants: `CODING-RULES-mini.md` (30.8 percent of the full version) and `CODING-RULES-nano.md` (15 lines), security, invariants, and proof discipline kept in both.
- Exception process: a sub-section in section 7 Enforcement, only Arya can approve one, format is rule, reason, project, validity period, recorded in the project supplement and CHANGELOG.
- Drafts of `COMPATIBILITY.md` (pin the version in `pakem.yaml`, conscious migration, semver for rules) and `CONFORMANCE.md` (statuses Conformant, Partial, Not evaluated, no percentage score).
- Language: English is the source of truth from this version on, the Indonesian original of v1.1.0 is archived at `archive/pakem-v1.1.0-id/`.

## v1.0.0, 28 Nov 2026

The first baseline. The Herd coding rules were generalized into global rules, applying to all projects, repos, and coding work going forward, on Arya's order of 28 Nov 2026 12:28 WIB.

- Soul: Ponytail, with the ladder YAGNI, stdlib, native feature, installed dependency, one line, only then the minimum code. Default level full, ultra only when Arya asks explicitly. Ponytail applies to Ponytail himself.
- Section 0, Context7 first, with an explicit fallback order: Context7 MCP, official documentation, official registry, source code of the version used.
- Section 1, XP: TDD classified by the kind of change, with mutation proof through bug injection (`injected -> RED`); small releases; continuous integration with CodeRabbit and Cubic; simple design and refactoring; honest data.
- Section 2, DDD: ubiquitous language, bounded context, one aggregate root per bounded context with persistent state, atomic repository.
- Section 3, Clean Code.
- Section 4, KISS, living inside Ponytail, not a separate rule.
- Section 5, Definition of Done per PR, split into runtime and non-runtime PRs.
- Section 6, Engineering Evidence, the standard format `CLAIM / VERDICT / EVIDENCE / UNVERIFIED`.
- Section 7, Enforcement.
- Section 8, Lessons from Hermes, from 460 SKILL.md files on the VPS.
- Section 9, Mahoraga adaptation: Adaptation without Mutation, with its adaptive system as a separate project, ITERA (Iterative Engineering Intelligence), decided by Arya on 28 Nov 2026.
