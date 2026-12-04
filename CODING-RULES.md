# Global Coding Rules (Pakem)

Version: v2.5.0 (4 Dec 2026). Date: 4 Dec 2026. Status: applies GLOBALLY to all projects, repos, and coding work going forward.
Origin: the Universal Herd coding rules (`workspace/universal-herd/CODING-RULES.md`, 28 Nov 2026), generalized on Arya's order, 28 Nov 2026 12:28 WIB.
Note: the Indonesian original of v1.1.0 is archived at `archive/pakem-v1.1.0-id/CODING-RULES.md`. This English version is the source of truth.
This document is the rulebook, not advice. Where it conflicts with old habits, it wins. Where a project-specific rule conflicts with it, it wins, unless Arya explicitly approves the exception.

The soul of Pakem: Ponytail. Ponytail is a senior dev who is lazy in the efficient sense, not the careless one. The best code is the code never written. Ponytail is not one part of this kit, he is the first reviewer of every other rule: every XP, DDD, and Clean Code decision must pass the Ponytail ladder before it is written. The other foundations: SDLC Extreme Programming, Domain-Driven Design, Clean Code, and KISS, which now live inside Ponytail, not beside it. Plus one rule zero: check Context7 first, after the Ponytail ladder answers "this really needs to exist". Plus research first when the work depends on facts outside the repo, before design-direction or code (section 11).

The architecture of the rules, top to bottom: PONYTAIL as the highest philosophy, as little code and as little complexity as possible. Context7 for API correctness. XP for the development process. DDD for domain integrity. Clean Code for implementation quality. ENGINEERING EVIDENCE for test evidence, proof, and honest reporting. DEFINITION OF DONE, only claim what has actually been verified. SECURITY, no secret in the repo, no secret in the open, and no shortcut past it.

Ponytail applies to Ponytail himself. This rule must not become a reason to make more rules, abstractions, and documentation than the code it is meant to build. If a new rule does not reduce code or complexity, that rule is the first thing to cut.

## Rule Classification (v1.1)

Every section below carries one label. The label decides whether a rule is mandatory for all projects, or only when its condition holds.

- **Core**: mandatory for all projects, no conditions. The foundation: Ponytail, security, honest data, proof discipline, and Engineering Evidence.
- **Conditional**: mandatory when its condition holds, not applicable when it does not. The condition is written explicitly in that section.
- **Adapter**: a rule whose form depends on the language or stack, its content lives in that language's adapter (Rust, TypeScript, Python), not here.
- **Project-specific**: a rule whose content is set by the project, recorded in that project's own document, not here. Only the principle is global here.

A rule with no label is a reference or an explanation, not an enforced rule.

## The Soul: Ponytail [Core]

Source: the Hermes custom skill on the VPS, `~/.hermes/skills/custom/ponytail/SKILL.md`, adapted to Muse on 28 Nov 2026 on Arya's order. Default level: full. Ultra only when Arya asks explicitly.

The Ponytail ladder, stop at the first rung that holds:

1. Does it need to exist? Speculative needs, skip, and say so in one line. YAGNI.
2. Can the stdlib do it? Use the stdlib.
3. Can a native platform feature do it? Use that, for example `<input type="date">` instead of a picker library, CSS instead of JS, DB constraints instead of application code.
4. Can an already-installed dependency do it? Use that. Do not add a new dependency for something a few lines can do.
5. Can it be one line? One line.
6. Only then: the minimum code that works.

Ponytail rules:

- No unrequested abstraction: no interface with one implementation, no factory for one product, no config for a value that never changes.
- No boilerplate, no scaffolding "for later", later can scaffold for itself.
- Delete beats add. Boring beats clever, clever is what someone decodes at 3 a.m.
- As few files as possible. The shortest working diff wins.
- Complex request? Ship the lazy version and ask in the same response, "X is done, Y already covers it. Need the full X? Say so." Do not stall on an answer that can be defaulted.
- Default versus ask: pick the default when a wrong guess is cheap to redo. Stop and ask when it is destructive, irreversible, or expensive to redo.
- Surgical edits: touch only the lines related to the request. Do not "fix" comments, formatting, or names next to them. Follow the existing style, even if you would do it differently.
- Dead code you did not write: mention it in one line, never delete it unasked. Orphaned code your own change created: delete it.
- An old flow and a new flow living side by side is a bug. When the product flow changes, treat the old flow's copy, forms, and CTAs as YAGNI deletion candidates in the same commit.

What Ponytail may never cut:

- Tests and proof discipline, security and credentials, domain invariants, repository atomicity, and live verification. If the Ponytail ladder wants to cut one of these, the ladder loses.
- An aggregate root and a single apply path are not over-engineering, they guard invariants. Do not ask for an aggregate to be inlined on Ponytail grounds.
- Lazy means writing less code, not picking a more fragile algorithm on edge cases. If two stdlib options are equally short, take the one that is correct on edge cases.

Project-specific rules (domain names, bounded contexts, file paths, ports, and each project's concrete invariants) live in that project's own document, for example `workspace/universal-herd/CODING-RULES.md` for Herd, or the project's GOAL.md. A project document may not weaken this global rule.

## 0. Context7 First [Conditional: applies when using a new crate, package, API, or library function]

Correct and incorrect examples: `examples/00-context7.md`.

Never write a library API call from memory.

- Before using a new crate, package, API, or library function, check the currently applicable documentation, in this explicit fallback order: 1) Context7 MCP, 2) that library's official documentation, 3) official registries (docs.rs, npm, PyPI, pkg.go.dev), 4) the source code of the version used, when the documentation is not enough. Do not stop working just because Context7 is unavailable, move down to the next source in this order. The version checked must be the version used.
- Record the check in the PR body, one line: library, version, and source checked. A PR that introduces a new API without this line is not ready for review.
- Honest note: Context7 is connected since Pakem v1.2 (28 Nov 2026) as the custom connector `custom.context7`, through the public remote MCP server `https://mcp.context7.com/mcp`. It is not a native Muse tool. Reach it with `python3 ~/workspace/custom-connectors/custom.context7/bin/client.py list-tools` and `call-tool` for `resolve-library-id` then `query-docs`, both read-only, verified live 28 Nov 2026 with a real hickory-resolver lookup. An API key is registered as `custom.context7` (29 Nov 2026, placement bearer_header); `client.py` attaches it as a Bearer surrogate on every call. The key value lives on the VPS in `~/.hermes/.env` as `CONTEXT7_API_KEY`, verified live before registration (HTTP 200 with Bearer auth). Without a registered key the client runs keyless, at the server's default rate limits. If the connector is unreachable, fall back to the order above, starting with the Context7 web site.
- A new dependency must be justified in the PR body: why it is needed, what the std-only or framework-built-in alternative is, its license, and whether it raises the minimum supported version. Do not add a dependency because it looks convenient.

## 1. SDLC: Extreme Programming [Core]

Correct and incorrect examples: `examples/01-xp-tdd.md`.

XP, adapted for one builder plus one reviewer (Arya) plus bot review. Its values: communication, simplicity, feedback, courage, respect. In practice:

### Test-driven development

- Tests are written first, or together with the code, never after it.
- Verification is classified by change type, not applied flat. The principle stays the same, every change needs evidence, but the form of evidence follows its kind:
  - Domain logic: unit tests for the domain rule, integration tests, and mutation proof through bug injection.
  - API or backend: unit tests, integration tests, and a real smoke test.
  - UI: component or behavior tests, plus a browser smoke test.
  - Documentation: link checks and a factual review against the original source.
  - Static config: validation and a runtime check.
  - Simple visual CSS change: screenshots before and after, or a browser smoke test, not a forced unit test.
- Red, green, refactor. Red test first, the simplest implementation until green, then tidy up.
- Tests must prove behavior, not mirror implementation.
- A green test proves nothing until that test has gone red because of an injected bug (the Hermes test-proof-discipline and verifier-mode lesson). Report it as `injected -> RED with this message`, not just "tests pass". Tests must prove rejection, not just acceptance, and prove contracts (arity, columns, call shape), not just values. Tests are found by glob, not a hand-written list, and "no tests found" must never read as green. Verify on the surface the user actually uses before claiming done, and report what is not yet verified as not yet verified.
- Mutation proof covers the code changed in the PR, not the whole codebase. Only the diff is mutated: a bug is injected into a behavior-bearing line the PR changed, and the test for that behavior must go red. Lines that carry no behavior are not mutation targets: blank lines, comments, imports, pure type declarations, and generated code. A surviving mutant on such a line is not a finding. The gate is actionable, not a kill rate: no percentage is required, and 100% is not the target. A surviving mutant is a finding only when it shows a real hole, a behavior-bearing changed line with no test that goes red when its behavior is inverted. Untested behavior-bearing lines are listed as UNVERIFIED in the Engineering Evidence, not hidden behind a percentage. What does not change: the manual `injected -> RED` proof is still required for risky changes (domain logic, runtime PRs). Reference: Petrovic and Ivankovic, State of Mutation Testing at Google, ICSE-SEIP 2018 (diff-based mutation, arid lines suppressed, findings judged by actionability); Petrovic et al., Practical Mutation Testing at Scale, 2021 (mutate only changed code during review, filter mutants, actionable over kill rate).

### Small releases

- One PR, one workflow. Do not mix two large features in one PR when they can be split.
- Stacked PRs follow the proven rebase procedure: rebase `--onto` the new main, never merge a lower PR with `--delete-branch` when a PR sits on top of it.
- Merge only on Arya's order, unless a project-specific rule Arya explicitly approved says otherwise (example: GenCV, green PRs may squash merge without asking). One project's auto-merge rule does NOT apply to other projects.

### Continuous integration

- Before a PR is opened: all of that project's tests, linter, formatter, and build are green (the exact commands follow the project's stack, for example `cargo test`, `cargo clippy`, `cargo fmt --check`, `npm run build`, `npm run check`). Known exceptions are recorded in the PR body, not hidden.
- Valid CodeRabbit findings are fixed right away (new branch, new PR, merge when CI is green). Stop and ask when a finding is doubtful, needs a design decision, or after 2 fix rounds in a row.
- Cubic findings are recorded as count and status only. Their content is not read when blocked by a security check, only Arya can read them on GitHub. Arya's standing rule also applies: always check cubic-dev-ai follow-ups and auto-fix the valid ones.

### Simple design and refactoring

- The simplest implementation that passes the tests first. Abstractions are born from the third duplication, not from a guess.
- Boy scout rule: leave the file cleaner than before, but no large refactoring in a feature PR.
- When a function is longer than one screen, that is a signal to split it, not to add comments.

### Honest data

- Do not present mockup data as real data. Numbers in the UI must come from a real source, empty state must be honestly empty, errors must be honestly errors.
- Do not state deploy or product status from an old summary. Check the git log, the VPS status, and the public URL live first.

## 2. Domain-Driven Design [Conditional: applies to projects with a domain and persistent state; static websites, stateless libraries, and simple stateless CLIs are not forced]

Correct and incorrect examples: `examples/02-ddd.md`.

### One language (ubiquitous language)

One term, one meaning, in conversation, in code, and in the UI. Every project must have its own term table in its project document, with the code name for each term. When a term is not yet in the table, define it in the PR body first, before using it in code. Do not use two names for one thing.

### Bounded context

Each context has its own owner, boundary, and language, recorded in the project document (which context, what it holds, where it lives). Boundary rule: contexts communicate through defined types, not through free strings or raw JSON. The state layer must not know about the UI, and the UI must not know how state is stored.

### Aggregates and repositories

- Every bounded context with persistent state must have an aggregate root guarding its invariants, and all persistent state changes in that context go through the same single apply path: snapshot, mutate, save, restore on failure. No handler mutates and then saves directly. Static websites, libraries without persistent state, and simple CLIs without persistent state are not forced to have an aggregate root. A service with several bounded contexts has one aggregate root per context, not one for the whole service.
- The repository writes atomically (temp + fsync + rename), with restrictive mode, and fails to start when the file is corrupt or its version is unknown. Never reset silently.
- Entities are recognized by their identity. A read model is not an entity.
- A domain service is a pure function whenever possible. Decision logic lives in pure functions that are easy to test, not in handlers.

### Invariants to guard

Concrete invariants (name format, length, duplicates, certificate lifetime, process stop/start rules, and the like) are recorded in the project document, not here. [Project-specific: the project sets the invariant content, the global principle is: invariants are written first, tested, and guarded in one place, not scattered across handlers and UI.]

## 3. Clean Code [Core]

Correct and incorrect examples: `examples/03-clean-code.md`.

- Names explain intent, not type or vague abbreviation.
- Functions are small, one task, one level of abstraction. A handler only: validates input, calls the domain service, saves through apply, returns the response.
- Errors are honest and distinguishable: the project's existing error codes, a human-readable message. Do not `unwrap()` or its equivalent (panic, uncaught throw) on user input, do not swallow errors silently. [Adapter: per-language error handling equivalents, Rust `unwrap` and `Result`, TypeScript `throw` and `try`, Python `raise` and `except`, live in that language's adapter, v1.2]
- Environment variables are input. Validate required variables at startup, fail fast with an error that names the missing variable, and read them through a validated config module. Do not use non-null assertions (`!`) or `unwrap()` on environment variables. [v1.4, proposal P8, findings 008 and 011]
- Named constants for meaningful numbers (port, timeout, grace period, lifetime). No raw numbers scattered through the code.
- Comments explain why, not what. When code needs a long comment to explain what, split the code.
- A comment must never justify a shortcut. If a trade-off exists, fix the code, or write a test that fails when the trade-off is violated. A comment is not a substitute for a fix, because comments are not enforceable. `pakem-check` enforces this with a built-in scan (`no-justification-comments` in `scripts/pakem-check.sh`) over comment text in tracked source files; a flagged comment must be removed or replaced by a test, not reworded to dodge the scan.
- Tests are the second documentation. A test name states the behavior.
- Per-language style detail lives in that language's adapter (see `adapters/`): the adapter names the style guide and the formatter that enforces it. Where the guide conflicts with a Pakem rule, the Pakem rule wins.

## 4. KISS (lives inside Ponytail) [Core]

Correct and incorrect examples: `examples/04-kiss-ponytail.md`.

This section now answers to the Ponytail soul above. KISS is no longer a separate rule, it is the name of the principle, Ponytail is how to use it.

- The smallest correct change. Do not refactor what was not asked, do not add abstraction for a hypothetical future.
- YAGNI: do not build a feature that is in no gap or issue.
- Do not switch frameworks because of a trend without Arya's decision.
- Do not add a dependency, trait, or new pattern when the stdlib and what already exists are enough. One pattern per problem.
- When a design needs a diagram to be explained, the design is probably too complicated. Simplify first.
- Every PR goes through a Ponytail review: look for what can be deleted, stdlib that is reinvented, a dependency doing what the platform already does, speculative abstraction, and dead flexibility. One line per finding: location, what is cut, what replaces it. Closed with `net: -N lines possible`, or `Lean already. Ship.` when nothing can be cut.

Do-not list (global, adapt the concrete names per project):

- Do not build a server, proxy, or large integration before a spike proves the approach.
- Do not store credentials or a CA in the system trust store without Arya's approval.
- Do not add a port, endpoint, or API method without updating the protocol document.
- Do not change the shape of persistent state without raising its version when the shape changes.

## 5. Definition of Done per PR [Core]

DoD differs by PR type, so that rules made to raise quality do not turn into administrative work that adds no quality.

### Runtime PR (changes product behavior)

- [ ] New tests are green AND proven able to go red: unit, integration, a real smoke test, plus a bug injection reported as `injected -> RED`.
- [ ] Claims are judged with the Engineering Evidence format: claim, verdict VERIFIED / PARTIAL / FAILED, evidence as the exact commands run, and a list of what is not yet verified. A claim is downgraded when its evidence is weaker than its words.
- [ ] Tests, linter, formatter, and build are green (or exceptions are recorded).
- [ ] Live verification with a real scenario, not only unit tests. A screenshot or log is attached.
- [ ] No mockup data, no fake numbers in the UI.
- [ ] Docs updated: the protocol document for a new method or endpoint, the design document for a UI change.
- [ ] The PR body is written to a file first, then `--body-file` (never `--body "..."` containing backticks).
- [ ] CodeRabbit findings are triaged, the valid ones fixed or their reason recorded.
- [ ] Ponytail review done: deletion findings handled or rejected with a reason, closed with `net: -N lines possible` or `Lean already. Ship.`
- [ ] A change to the shape of persistent state raises the version and keeps old files readable.

### Non-runtime PR (documentation only, static config only, internal tooling only)

- [ ] Evidence fits the kind: documentation, link checks and a factual review; config, validation and a runtime check; internal tooling, the commands run and their results.
- [ ] No unproven claim about product behavior.
- [ ] The PR body is written to a file first, then `--body-file`.
- [ ] Ponytail review done, with the same closing.
- [ ] No live-verification screenshot or log, no bug injection, and no runtime smoke test is needed, because no runtime behavior changes. When a PR claimed as non-runtime turns out to touch runtime behavior, that PR moves to the runtime DoD.

### Launch DoD (web projects facing the public) [Conditional: applies to a web project at launch]

A launch is a runtime change, so the Runtime PR DoD above applies first. On top of it, the launch checklist in `templates/LAUNCH_CHECKLIST.md` must be complete, with evidence, not claims.

- [ ] Machine-checked items pass in `scripts/pakem-check.sh` output (the `launch-web` check, in a project that declares a `launch:` section in `pakem.yaml`): a 404 page file exists, `robots.txt` exists, `sitemap.xml` exists and parses, a favicon exists, every page has a unique title and a unique description (except a page that builds its metadata with `generateMetadata`, whose title and description are verified in the live smoke test instead), an `og:image` exists, any JSON-LD on a page parses and carries `@context` and `@type`, and every route the project declares in `programmatic_routes:` carries a `noindex` signal. The HTTP 404 status itself is machine-checked only when a `live_url` is set; without one, the status is proven by the live smoke test, not by the file check.
- [ ] Manual items are proven with a screenshot or a browser smoke test, not claimed: loading states, form error states, a thank you page after submit, mobile breakpoints, and an alt-text audit (meaningful images get a description, decorative images get an empty `alt`).
- [ ] Operational readiness is written down before launch, one section per area in the launch readiness document (H10-H14 in `templates/LAUNCH_CHECKLIST.md`): volume and capacity estimates, behavior when a backend dies, end-to-end monitoring, a staged rollout plan, and a rollback plan. Each section states the decision and its evidence, not a claim. When the project declares a `readiness_doc:` in the `launch:` section of `pakem.yaml`, the machine check verifies the document exists and names all five areas; it cannot verify that the numbers or the plans are true, so the truth of each section is proven by its written evidence in the launch PR. Reference: Google Site Reliability Engineering, Launch Coordination Checklist (circa 2005, https://sre.google/sre-book/launch-checklist/).
- [ ] Core Web Vitals are measured on field data (75th percentile, via PageSpeed Insights) and meet the "good" thresholds: LCP at most 2.5 seconds, INP at most 200 milliseconds, CLS at most 0.1. This is a manual checklist item, not a CI gate: a Lighthouse CI gate is stronger but adds load to every web PR, so the checklist comes first and the gate only if it proves necessary. If PageSpeed Insights reports no field data yet (a new site has no visitors before launch), record "field data unavailable" in the launch PR and re-measure when PSI first reports field data, no later than 28 days after launch.
- [ ] Structured data matches the visible page: for each page carrying JSON-LD, the markup describes what the page actually shows. Spot-checked in the launch PR, not claimed.
- [ ] No programmatic or user-generated page is indexed without a recorded human review. The review record names the page, the reviewer, and the date; until then the page stays `noindex`.

### Structured data and indexability (group C)

Two rules for web projects, in this section and not in section 10, because they are not security.

- **C1 Structured data must be valid and match the visible page.** JSON-LD on a page must parse, carry `@context` and `@type`, and describe the content the visitor actually sees. Markup that does not match the visible content is a violation of the Google structured data policies, not a shortcut. Reference: Google Search Central, structured data policies; strategy section 4.2.
- **C2 Programmatic and user-generated pages default to `noindex` until a human reviews them.** Any page generated at scale or published by a user stays out of the index until a recorded human review approves it. The project declares its programmatic routes in `programmatic_routes:` under the `launch:` section of `pakem.yaml`, and the machine check verifies the `noindex` signal on each. A route that passes human review leaves the check by being removed from `programmatic_routes:`; the review record (page, reviewer, date) stays in the launch PR or project docs. Curated job-board routes are never declared there: GenCV job pages are curated listings, and indexing them is the product, not user-published pages under the Google user-generated spam guidance of 26 Oct 2026. Reference: Google Search Central, spam policies (scaled content abuse, Mar 2024, extended May 2026 to AI Overviews and AI Mode) and user-generated spam guidance, 26 Oct 2026; strategy section 4.2.
- [ ] The HTTP statuses were verified against the live URL when one exists (`live_url` in `pakem.yaml`); without a live URL, the file checks pass and the status check is recorded as unverified in the PR body.

## 6. Engineering Evidence [Core]

Every engineering claim needs evidence, in the same standard format in all PRs and reports. This format unites XP, DDD, Clean Code, and Ponytail: not what is claimed, but what is proven.

Report format:

```text
CLAIM: <one sentence, an observable behavior>

VERDICT: VERIFIED | PARTIAL | FAILED

EVIDENCE:
- <the exact command run, and its result>
- <the exact command run, and its result>

UNVERIFIED:
- <what is not yet proven, and why>
```

What the verdicts mean:

- VERIFIED: proven, the evidence is enough for the claim.
- PARTIAL: only partly proven, the rest goes in UNVERIFIED.
- FAILED: failed, or contradicted by the evidence.

Example:

```text
CLAIM: Repository writes are atomic.

VERDICT: VERIFIED

EVIDENCE:
- cargo test repository::atomic_write
- Injected rename failure
- Test returned expected error
- Previous state remained intact

UNVERIFIED:
- Crash consistency under actual power loss
```

Rules for this format: a claim is downgraded when its evidence is weaker than its words. The commands run must be exact, not summaries. Exit code 0 alone is not evidence, and a wrapper summary is not evidence. What is not yet verified is written as not yet verified, not removed.

## 7. Enforcement [Core]

- The checklist above is pasted into the body of every PR.
- Bot review (CodeRabbit, Cubic, GitGuardian) is the first enforcer, a human is the last.
- A violation of this rule is a valid reason to request a revision, however small the PR.
- This rule itself may only change through a change to this document approved by Arya.

### Exception process

When a rule cannot be followed in one project, do not violate it quietly, file an exception. A verbal approval is not enough, an exception must be recorded.

The filing format, written in the PR body or in the project supplement:

- Which rule: the section and content of the rule being excepted.
- Reason: why the rule cannot or should not be followed in this case, and which alternatives were already considered.
- Project: which project is excepted, an exception for one project does not apply to another.
- Validity period: until when, or without a limit when it really is permanent. An exception without a validity period must be written as "without limit" explicitly, not left blank.
- Who approves: only Arya can approve. Bot review, another reviewer, or a team agreement cannot.

Recording: an approved exception is recorded in two places, the project supplement section 6 and the project CHANGELOG. An exception whose validity period has ended must be renewed or removed, if it is left alone, that is a violation, not an exception. Exceptions that no longer apply are removed from the table, not left to pile up.

The limit: security and credentials, proof discipline, and domain invariants cannot be excepted quietly. A deviation from any of the three still needs Arya's explicit approval, with a validity period, and is recorded like any other exception. No exception applies to all projects at once, unless Arya states so explicitly.

An example of an approved and recorded exception: GenCV, green PRs may squash merge without asking (approved by Arya 2 Nov 2026, without limit, GenCV only, does not apply to other projects).

## 8. Lessons from Hermes (28 Nov 2026, from the VPS, 460 SKILL.md) [Reference, not a rule]

Source: `~/.hermes/skills`, Hermes v0.22.5, read directly on 28 Nov 2026. Skills read: external-agent-skill-adaptation, hermes-agent-skill-authoring, skill-library-publication, test-proof-discipline, verification-before-completion, hermes-verifier-mode, hermes-agentic-coding-20-80, open-source-project-launch, scope-control-and-project-continuation.

- Skill size and structure (hermes-agent-skill-authoring): one SKILL.md is ideally 8-14k characters. Past 20k, split into `references/*.md`. Structure: Overview, When to Use (plus "do not use for"), content, Common Pitfalls, Verification Checklist. Frontmatter is mandatory: name in lowercase hyphen, at most 64 characters, description, version, author, license, metadata with related_skills. Names must be neutral and class-level, not in the style of another person or project, unless Arya asks for attribution in the name.
- Adaptation, never install blind (external-agent-skill-adaptation): read the source format first, never run a third-party installer without reading it. Split the suite by portability: what is markdown-only can be moved, what needs scripts plus credentials usually cannot be moved, leave it and say so explicitly. Keep source attribution.
- Safe publication (skill-library-publication): moving a private tree to a public repo raw is a security and legal incident, not a release. Classify first: Framework, Library, Project or client, Vendored third-party (must be excluded), Operator-personal (must be excluded). Sanitize emails, public IPs, home paths, and tokens, including truncated tokens. Fix dangling references, do not delete all of `references/` with one regex. State the direction of truth: the authorized private runtime copy, the repo is a publication edition that may lag, do not call it a "mirror" unless a hash proves it. Ship `scripts/check.sh` that fails when the frontmatter name does not match the directory, a link is broken, versions collide, or an email or token is present, and prove that gate can go red by injecting an email.
- Open source launch (open-source-project-launch): ready code is not the same as ready to launch. The 60-second audit: README has an image, CI badge green, the latest release downloadable, LICENSE present, one install command. A repo without CI is a private repo that happens to be public. Every claim in the README must be runnable by the reader. Published binaries must be CI builds, not local builds. Publishing to a registry is a user action, not an agent action.
- 20/80 discipline (hermes-agentic-coding-20-80): keep only rules that truly improve correctness and verification. Solver loop: define the result operationally, read first before choosing an approach, find the backbone (entry point, data flow, state, user surface), build the smallest vertical slice that proves the solution, verify on the user surface, then expand scope.
- Scope control (scope-control-and-project-continuation): diagnosis, recall, or a context switch is not an intervention. Do not change config, restart a service, or apply a behavior change unless the user explicitly asks for an intervention. Lock in the active project first, distinguish the kind of request, and do not slip a mitigation in as "default helpfulness".

## 9. Adaptation, Mahoraga: Adaptation without Mutation [Core]

Pakem adapts like Mahoraga: adaptive in application, conservative in rule changes. The full detail is in `CODING-RULES-PLAN.md` Section 15. Its adaptive system is a separate project, ITERA (Iterative Engineering Intelligence), decided by Arya on 28 Nov 2026. Pakem is the standard and its principles, ITERA is the engine that learns from failures, finds patterns, proposes adaptations, and validates them.

- Core Rules may not be changed by any automatic adaptation mechanism: Ponytail, TDD, Security, DDD, Honest Verification.
- Adaptation cycle: Observe, Analyze, Adapt, Validate, Integrate, Remember. Gather evidence, understand the root cause, test the solution, then propose or apply the adaptation.
- One incident is not enough for a universal rule. A confidence threshold is needed, several cases with the same root cause.
- Pakem may not change the rule currently being used to validate the change itself. Engine and validator are separated, a new adaptation is validated with rules that are already stable.
- Every adaptation is recorded: the problem, the root cause, the affected projects and environments, the solutions tried, the test evidence, the side effects, the rule version that changed, and how to roll back.
- The goal is not a Pakem with ever more rules, but a Pakem that repeats the same mistakes ever more rarely. The more mature Pakem gets, the simpler its implementation should ideally become, not more complex.

## 10. Security [Core]

This is the single source for security rules. Older notes scattered in `AGENTS.md` are incident history, not the rule. When they disagree with this section, this section wins.

- Never commit a secret. Tokens, API keys, passwords, private keys, and `.env` files do not belong in a repo, in any branch, in any commit. Credentials live in environment variables, a secret manager, the Secure Vault, or connector storage. Never put a credential in a URL.
- Never show a secret in the open. No secret in a log, a PR body, a commit message, a screenshot, or chat. Redact it, do not describe it.
- When a secret reaches a commit, a follow-up commit does not clear it. The old commit stays in the history and scanners re-scan all of it. Clear it by rewriting the branch history to one clean commit and force-pushing, or by marking the finding a false positive in the scanner dashboard.
- Test code holds no literal secret, not even a fake one. Scanners flag `password: "..."` literals in tests. Assemble the string from parts, or use an obviously fake placeholder that cannot be mistaken for a real credential.
- A PR body is written to a file first, then sent with `--body-file`. Never use `--body "..."` with backticks in it: backticks run as command substitution, the body breaks and the command inside runs.
- Credentials move only through approved flows: the Secure Vault, a connector, or the browser sign-in. Never paste a credential in chat, never store one in an ordinary file, never log one.
- Call out injection, auth gaps, unsafe deserialization, and exposed ports when they are seen, even when nobody asked.
- A public repo is never the source of truth for private runtime configuration. See `COMPATIBILITY.md`.

### Application security (A1-A10)

The bullets above cover secrets. The rules below cover the application itself. Each rule names its OWASP reference, with OWASP ASVS 5.0.0 as the primary reference and the OWASP Top 10 and cheat sheets as supporting references; correct and incorrect examples are in `examples/10-security.md`. A rule marked conditional applies only when its condition holds.

- **A1 Validate input at the trust boundary [Core].** Reject what does not match an allowlist; never trust the shape of data from the client. Reference: OWASP Top 10 2021, A03 Injection; ASVS 5.0.0 V1, V2.
- **A2 Parameterized queries always; encode output for its context [Core].** No SQL built from string concatenation. HTML output is encoded for its context, and Markdown or other user content rendered as HTML is sanitized first. "Sanitize the input and trust the output" is not a defense. Reference: OWASP Top 10 2021, A03 Injection; ASVS 5.0.0 V1.
- **A3 Authorize on the server, on every request [Core].** Deny by default, check ownership of the resource before read or write, check roles on the server, never in the UI alone. Reference: OWASP Top 10 2021, A01 Broken Access Control; ASVS 5.0.0 V8.
- **A4 Local passwords are Argon2id only [Conditional: applies when the product stores local passwords].** Argon2id minimum 19 MiB memory, 2 passes, 1 lane. No fast hash, no plaintext, no unsalted hash. Reference: OWASP Top 10 2021, A02 Cryptographic Failures; OWASP Authentication Cheat Sheet; ASVS 5.0.0 V11.
- **A5 Sessions are server state with a random ID [Conditional: applies when the product has sessions].** Session ID from a CSPRNG, minimum 128-bit entropy, regenerated at login and at privilege change. Idle timeout 15-30 minutes plus an absolute timeout. Cookie HttpOnly, Secure, SameSite=Lax or Strict. State lives on the server, so revoke is instant. Reference: OWASP Session Management Cheat Sheet; ASVS 5.0.0 V7, V3.
- **A6 Password reset leaks nothing [Conditional: applies when the product has local passwords and reset].** Reset token random and short-lived. The answer is identical whether the email exists or not. The reset endpoint is rate limited. Reference: OWASP Authentication Cheat Sheet; ASVS 5.0.0 V6.
- **A7 Uploads are allowlisted, bounded, and renamed [Conditional: applies when the product accepts file uploads].** Allowlist of file types checked from file content, not the Content-Type header. Limit size, count, and name length. Rename with an application-generated random name. Store outside the webroot, serve through a handler that maps an ID to a file, only for authorized users, protected against CSRF. Antivirus scan is an extra layer, not a replacement for the allowlist. Reference: OWASP File Upload Cheat Sheet; CWE-434; ASVS 5.0.0 V5.
- **A8 Rate limit every auth endpoint [Core].** Login, reset, and registration limit attempts per IP, with backoff and a generic error message. Starting point: 5 attempts per minute per IP. A missing application rate limit is not fixed by a firewall ban that can lock out the owner. The application limit alone does not stop such a ban either: a firewall policy that bans after a few failures in a longer window can still lock out the owner, so the firewall policy for the login path needs separate review. Reference: OWASP Authentication Cheat Sheet; findings 012 and 014; ASVS 5.0.0 V6.
- **A9 Generic errors to the user, detail only to the server log [Core].** Debug mode and stack traces are never on in production. The user gets a generic message plus a trackable error code; the stack trace, query, and internal file names go to the server log only. Reference: OWASP Top 10 2021, A05 Security Misconfiguration; ASVS 5.0.0 V16.
- **A10 Databases and internal services are not public [Conditional: applies when the project deploys a database or internal service].** The database user has least privilege, and its credentials are not the application credentials. This is deploy configuration, recorded in the deploy adapter, not application code. Reference: OWASP Top 10 2021, A05 Security Misconfiguration; ASVS 5.0.0 V13.
- Security and credentials may never be cut by Ponytail, and may not be excepted quietly. See section 7 for the exception process.

## 11. Research First [Conditional: applies when what is built depends on facts outside the repo]

Correct and incorrect examples: the PLN landing rebuild, `~/workspace/weblab/examples/landing-pln/` (v1, built without research) versus `landing-pln-v2/` (v2, built after research), 4 Dec 2026. V1 used a Swiss token set with no PLN blue, the old motto, and 7 unverified service claims. V2 uses the official colours from the PLN identity guide p. 13 (yellow #FFFF00, red #FF0000, blue #00AFF0, dark teal #035B71, bright teal #00A2B9), the current motto "Empower All", and 7 claims retracted. The checker stayed 8/8 and the tests 21/21 in both versions, so no existing rule caught the error. Only research did. Research cost: one 755-line file with a source per claim. Research answers what the facts are, live verification answers whether the build runs and renders correctly. Both run.

Before design-direction or code is written, when what is built depends on facts outside the repo (a brand, a company, a product, a service, a third-party API, or real-world data):

- Write one research file per task in the working folder first. Every claim in it names its source plus URL and access date. A claim with no source goes in a NOT VERIFIED section, never guessed.
- Build only from that research file. Colours, copy, numbers, service conditions, and channel names must trace to one line in the research file. What is not in the research file must not appear in the product.
- Retracted claims are recorded, not deleted silently. The research file records what an earlier version claimed and why it was retracted, so the same mistake is not repeated in the next round.
- A third-party copy of an official document is recorded as a copy, not presented as the official source. Example: the PLN identity guide was read through a Scribd copy, not a file hosted on pln.co.id, so the HEX values need confirmation against the original document for absolute certainty.
- The report or PR carries one line: which research file, how many claims verified, how many retracted, and what is still unverified. Without that line, the research is treated as not done.
- When no official source is found, stop at that fact and ask Arya, or mark it unverified. Never guess from an old source or memory.
- This step does not apply when the content comes purely from the repo itself. Skipping it is recorded in one line. Arya can override this step with one word.
- This step is a written rule the agent runs at the start of work, not a tool, a config file, or an env var. It does not replace section 0: Context7 answers how a library API works, this section answers what the facts are that the build depends on.
