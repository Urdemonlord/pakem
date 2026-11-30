# Pakem CHANGELOG

Every meaningful change to the Pakem rules is recorded here. The format follows semver for rules: MAJOR for a compatibility-breaking change (a Core rule changes), MINOR for a new rule or section that is compatible, PATCH for a clarification or wording fix with no change in meaning. The version a project pins is in that project's `pakem.yaml`, not here.

## Unreleased (v1.3 draft)

- New rule in section 3 Clean Code [Core]: a comment must never justify a shortcut. If a trade-off exists, fix the code, or write a test that fails when the trade-off is violated. A comment is not a substitute for a fix, because comments are not enforceable. Source: Lauren Tan, "All Code Is Slop (Except Mine)", AI Engineer Code Summit, Nov 2026 (agents justified quick fixes in comments, timers spread to 183, team banned 99% of comments). Correct/incorrect example added to `examples/03-clean-code.md`. Compatible addition, no Core rule removed or reversed.
- Enforcement for that rule: `scripts/pakem-check.sh` now runs a built-in `no-justification-comments` check after the declared checks, scanning comment text in tracked source files for justification phrases (13 patterns; string literals are honoured, so a marker inside a string does not open a comment; vendored, build, and fixture dirs are skipped in git mode and walk mode alike). Fixtures added, `scripts/test-pakem-check.sh` now 17 cases, all green. Validated against real code: 0 hits in IRIS (git mode and walk mode, 203 tracked files), 0 hits in GenCV (git mode and walk mode, 197 tracked files), and 0 hits in Herd (walk mode over the workspace copy plus git mode over a git-initialized copy of its source tree, 1,260 tracked files; Herd HEAD itself was not available as a checkout here). The first validation found 1 hit in GenCV, `apps/web/lib/sync/test-database.test.ts:40`, a test comment stating weak matching is not sufficient, which is the opposite of excusing a shortcut. The scanner now skips a negated sufficiency match (`not`, `never`, or `n't` plus up to two words before the phrase), and the GenCV comment itself was left untouched. The check does not flag its own script. Honest limits, recorded here: a phrase scan cannot catch a justification worded in novel language, it catches the known shapes, and the rule text itself is the backstop; the negation window covers up to two words in between; multi-line strings are not tracked across lines; a block terminator inside a string on a continuation line is read as the terminator. The earlier draft of this bullet claimed 0 hits in Herd and IRIS with fixture dirs skipped and strings never read; that claim was wrong as a general statement (the GenCV hit, the git-mode fixture gap, and the string case were all real) and is corrected by this paragraph.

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
