# Example for Section 1: XP, TDD and Proof Discipline

Rule: [CODING-RULES.md](../CODING-RULES.md) Section 1.

## Correct

A green test proves nothing until that test has gone red because of an injected bug. Report it as `injected -> RED with this message`, not just "tests pass". Tests must prove rejections, not only acceptance, and prove contracts (arity, columns, call shape), not only values.

## Incorrect

Herd PR #7, `refreshLists()` in `apps/desktop/ui/src/App.svelte`. Its catch only set `error`, it did not clear `connected`, `daemonProtocol`, projects, runtimes, services, and domains, unlike the catch in `refresh()`. As a result the UI said connected with stale data when the daemon died mid-refresh. Cubic P2 finding, 28 Nov 2026 11:54 WIB. Local fix commit `81de61c` (+6 lines, catch aligned with `refresh()`), `npm run build` and `npm run check` clean.

The green tests did not catch this failure path, because there was no test for the refresh failure path. The lesson: tests that only prove the success path prove nothing about the failure path.

Source: Herd PR #7, commit `81de61c`; CODING-RULES.md Section 1 and Section 8 (test-proof-discipline, verifier-mode).
