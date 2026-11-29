# Example for Section 2: Domain-Driven Design

Rule: [CODING-RULES.md](../CODING-RULES.md) Section 2.

## Correct, aggregate root and one apply path

Herd. `State` is the aggregate root. All persistent state changes go through `StateStore::apply`: snapshot, mutate, save, restore on failure. No handler mutates and then saves directly. `StateStore` is its repository: atomic writes (temp + fsync + rename), mode 0600, and a failed start when the file is corrupt.

## Correct, invariants in one place

WARAS. Penicillin allergy: Amoxicillin was auto-blocked for a patient with a penicillin allergy, verified live up to 422 BLOCKED (the 5th line that got blocked). The invariant was written first, tested, and guarded in one place, not scattered across handlers and UI.

## Incorrect

A handler that mutates state and then saves directly without going through `apply`, or an invariant that is only checked in the UI, so other paths (API, CLI, import) can violate it silently.

Source: `workspace/universal-herd/CODING-RULES.md`, the Aggregate and repository section; WARAS GOAL.md, Phase 1 and Phase A.
