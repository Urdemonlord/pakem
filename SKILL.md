---
name: pakem
description: Use when a project adopts or follows the Pakem engineering standard, runs the Pakem checker, writes a Pakem PR, or asks what Pakem requires. Covers installing Pakem into a project, choosing the full, mini, or nano rules, running pakem-check, using the PR template, and judging claims with the Engineering Evidence format.
---

# Pakem

Pakem is an engineering standard for software projects. Read the rulebook before writing code in a project that uses it. Install it first when the project does not have it yet.

## Install Pakem in a project

From a Pakem checkout:

```bash
bash scripts/install.sh --ci --pr-template /path/to/project
```

Without a checkout, download the installer first, read it, then run it. See README.md for the commands.

What the installer copies: `scripts/pakem-check.sh` and `scripts/launch-check.py` (the checker), a `pakem.yaml` pinned to the installed version, and with the flags above, the CI workflow and the PR template. It never overwrites an existing `pakem.yaml` without `--force`.

Then fill in `pakem.yaml`. Pakem never guesses commands. Uncomment the `checks:` lines and write the project's real test, lint, format, and build commands. At least one check is required. Until the checks are filled in, the checker exits 2. That is the expected result, not a failed install.

## Which rules to read

- `CODING-RULES.md`: the full standard. Read it before writing code in a Pakem project. It is the source of truth.
- `CODING-RULES-mini.md`: the short form, for a medium context window.
- `CODING-RULES-nano.md`: the shortest form, for a very small context window. It keeps security, invariants, and proof discipline.
- `adapters/rust.md`, `adapters/typescript.md`, `adapters/python.md`, `adapters/deploy.md`: the adapter for the project's stack.
- `GLOSSARY.md`: read it before arguing about a term.
- `COMPATIBILITY.md`: read it before upgrading a pinned version.
- `CONFORMANCE.md`: how to judge whether a project applied Pakem.

## Run the checker

```bash
bash scripts/pakem-check.sh .
```

Exit 0 is all green, 1 is a check failed, 2 is no valid `pakem.yaml`. CI runs the same script local runs use. For a public web project, declare a `launch:` section in `pakem.yaml` with `web_root`, and the checker also runs the launch checks. `templates/LAUNCH_CHECKLIST.md` is the manual part of the launch check.

## Write a Pakem PR

Use `templates/PULL_REQUEST_TEMPLATE.md` when the project has it. It carries the Definition of Done and the Engineering Evidence format. Do not delete its checklists. Do not add a rule to `CODING-RULES.md` inside a feature PR. Record a failure as a finding in `memory/incidents/`, wait for a second finding with the same root cause, write the adaptation proposal as a draft, and get Arya's approval.

## Judge a claim with Engineering Evidence

One block per claim. A claim is downgraded when its evidence is weaker than its words. Exit code 0 alone is not evidence.

```text
CLAIM: <one sentence, an observable behavior>

VERDICT: VERIFIED | PARTIAL | FAILED

EVIDENCE:
- <the exact command run, and its result>
- <the exact command run, and its result>

UNVERIFIED:
- <what is not yet proven, and why>
```
