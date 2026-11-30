# ADR 0002: v1.3 changes no rules, adaptation proposals are drafts only

## Status

Accepted. Decided by Arya on 30 November 2026 through the Pakem v1.3 grilling session.

## Context

Pakem follows adaptation without mutation: learning from failures without changing the foundation on the basis of a single occurrence (CODING-RULES.md section 9).

## Decision

v1.3 only collects findings and writes adaptation proposals as drafts. There is no change to `CODING-RULES.md`, adapters, templates, or checkers in v1.3. Application waits for v1.4, after validation and Arya's approval.

## Rejected alternatives

- Apply small adaptations directly in v1.3: rejected because it erases the v1.3/v1.4 split and violates the principle that one occurrence is not enough to make a rule.
- Postpone writing proposals until v1.4: rejected because a pattern already proven to repeat would wait with no written trace.

## Consequences

v1.3 directly fixes not a single violation it finds. The value of v1.3 is the evidence trail, not the fix.

## Three-criteria test note

This decision passes all three criteria. Criterion 1, hard to reverse: yes, a rule changed on the basis of one finding is expensive to undo after projects follow it. Criterion 2, surprising without context: yes, a reader will ask why a proposal already written is not applied right away. Criterion 3, a real trade-off result: yes, speed against Mahoraga's caution.
