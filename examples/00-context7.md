# Example for Section 0: Context7 first

Rule: [CODING-RULES.md](../CODING-RULES.md) Section 0.

## Correct

IRIS, deploy PR #40 (10 Nov 2026). The first build used the pattern `VAR=x cmd1 && cmd2`. The variable only reached `cmd1`, not `cmd2`, so the shipped bundle had no Turnstile site key, even though the build exited 0 and was CSP-clean. The fix: `export VAR=...` first, then run the build, then verify the key is in the bundle (check the token length only, not its value) BEFORE rsync.

The lesson: do not assume how a tool behaves from memory. Check the documentation and the build evidence for the version used, then verify the result before deploying.

## Incorrect

Writing a library API call from memory without checking, or assuming the env prefix `VAR=x` is passed to every command on one shell line. A green build is not proof that the configuration is correct.

Source: AGENTS.md, "Build web di VPS" and "IRIS deploy Turnstile key".
