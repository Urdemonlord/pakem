# Project Supplement: <project name>

Pakem v1.1 template. Fill in the empty parts, delete unused example lines, do not change the section structure. What is not yet known, write as `TBD`, do not invent it. This document completes the global `CODING-RULES.md`, it does not replace it. Where the two conflict, the global rules win, unless Arya explicitly approves the exception.

- Project: <name>
- Repo: <url>
- Pakem version: <for example v1.1.0, pinned in `pakem.yaml`>
- Stack: <languages, frameworks, runtimes>
- Owner: <name>
- Last updated: <date>

## 1. Ubiquitous language

One term, one meaning, in conversation, in code, and in the UI. When a term is not yet in the table, define it in the PR body first, before using it in code. Do not use two names for one thing.

| Term | Meaning | Name in code |
|---|---|---|
| <term> | <meaning in one sentence> | `<NameInCode>` |

## 2. Bounded context

Each context has its own owner, boundary, and language. Contexts communicate through defined types, not through free strings or raw JSON.

| Context | Holds | Location |
|---|---|---|
| <name> | <what it owns> | `<path>` |

Boundary rules for this project:

- <for example: the state layer must not know about the UI, and the UI must not know how state is stored>

## 3. Aggregate root and repository

- Aggregate root: `<AggregateName>`, in `<path>`. All persistent state changes go through the same single apply path: snapshot, mutate, save, restore on failure. No handler mutates and then saves directly.
- Repository: `<RepositoryName>`, in `<path>`. Writes atomically (temp + fsync + rename), restrictive mode, fails to start when the file is corrupt or its version is unknown. Never reset silently.
- Entities and their identities: `<Entity>` is recognized by `<its identity>`. A read model, not an entity: `<ReadModelName>`.
- Domain services (pure functions): `<functionName>`, `<functionName>`. Decision logic lives in pure functions that are easy to test, not in handlers.
- When this project has no persistent state (a static website, a stateless library, a simple stateless CLI), write it here: no aggregate root, and why.

## 4. Concrete invariants

Invariants are written first, tested, and guarded in one place, not scattered across handlers and UI.

- <for example: a service name is `[a-z0-9-], 1 to 64 characters, unique>
- <for example: one pin per path; re-pinning overwrites>

## 5. Test, linter, formatter, and build commands

The exact commands follow the project stack. All of them must be green before a PR opens, or the exceptions are recorded in the PR body.

| Command | Purpose |
|---|---|
| `<test command>` | Tests |
| `<linter command>` | Linter |
| `<formatter command>` | Formatter |
| `<build command>` | Build |

Docs updated on change: <for example: the protocol document for a new method or endpoint, the design document for a UI change>.

## 6. Approved exceptions

Filing format: which rule, reason, project, validity period. Who approves: Arya. Recorded here and in the project CHANGELOG.

| Rule | Reason | Approved | Validity period |
|---|---|---|---|
| <for example: green PRs may auto-merge without asking> | <reason> | <date, by Arya> | <until when, or without limit> |

Exceptions that no longer apply are removed from this table, not left to pile up.
