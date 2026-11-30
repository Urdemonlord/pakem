# ADR 0001: Finding records as one markdown file per finding

## Status

Accepted. Decided by Arya on 30 November 2026 through the Pakem v1.3 grilling session.

## Context

Pakem validation found repeated violations without a fixed recording place, so the same pattern had to be rediscovered in every project.

## Decision

Every finding is recorded as one markdown file in the Pakem repo's `memory/incidents/`, with the fields problem, root cause, affected project and environment, evidence, and the rule version in force when the finding was found.

## Rejected alternatives

- Continue in `validation/iris.md` and `validation/gencv.md`: rejected because findings mix with validation reports and are hard to search by pattern.
- GitHub issue tracker of the Pakem repo: rejected because findings would live outside the rules repo and be separated from the version of the rule proposed to change.

## Consequences

The record format must be set before the first finding is written, otherwise the early files must be migrated.

## Three-criteria test note

This decision passes the three-criteria test with medium scores on criteria 1 and 2, per the honest assessment in the draft. Criterion 1, hard to reverse: medium; migrating the format after dozens of findings are recorded would be expensive, but not impossible. Criterion 2, surprising without context: medium; a future reader will ask why findings are not recorded in the issue tracker. Criterion 3, a real trade-off result: yes, there are three genuine alternatives: one file per finding, continuing in the validation files, or the GitHub issue tracker. The medium scores on criteria 1 and 2 are recorded here openly and not hidden.
