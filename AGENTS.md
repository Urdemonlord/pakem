# AGENTS.md

Two kinds of agents come here. Both read this file first.

## Working in this repo

Read `CODING-RULES.md` before writing code. It is the source of truth. For a small context window, read `CODING-RULES-mini.md`, or `CODING-RULES-nano.md` when the window is very small. Both keep security, invariants, and proof discipline.

Do not add a rule to `CODING-RULES.md` inside a feature PR. Record the failure as a finding in `memory/incidents/`, wait for a second finding with the same root cause, write the adaptation proposal as a draft, and get Arya's approval. Read `CONFORMANCE.md` before judging whether a project applied Pakem.

Run the checker before finishing: `bash scripts/pakem-check.sh .` Run the installer tests after touching the installer: `bash scripts/test-install.sh`.

## Adopting Pakem in another project

Run the installer, do not copy files by hand:

```bash
bash scripts/install.sh --ci --pr-template /path/to/project
```

Without a checkout, download it first, read it, then run it. See README.md for the commands. Then fill in `pakem.yaml`: Pakem never guesses commands, so the checks stay empty until the project writes its own. Until then the checker exits 2, which is the expected result, not a failed install.
