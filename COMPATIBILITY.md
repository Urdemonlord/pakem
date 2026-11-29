# Pakem COMPATIBILITY

Draft v1.1, 28 Nov 2026. This document explains how a project uses one version of Pakem and how migration to a new version is done. It is a draft until v2.0, but the rules here already apply to projects using Pakem v1.x.

## Pin the version

- Every project uses Pakem with the version pinned in that project's `pakem.yaml`, for example `version: "1.1.0"`.
- A project does not change version automatically when Pakem releases a new version. The pin stays on the old version until the project consciously decides to migrate.
- `pakem.yaml` also declares the project's own check commands (test, lint, format, build). Pakem does not guess a project's commands.

## Semver for rules

Versions follow semver for rule documents, as in `CHANGELOG.md`:

- MAJOR: a Core rule is removed, reversed, or changed in meaning. A MAJOR migration needs Arya's decision and a review of the project supplement.
- MINOR: a new rule or section that is compatible with the previous version. Old projects stay conformant without changes, unless they want to use the new rule.
- PATCH: only a clarification, an example, or a wording fix with no change in meaning. No migration needed.

## Migration

- Migration is a conscious project decision, not automatic. The project reads the target version's CHANGELOG, checks which rules changed, adjusts the project supplement and the recorded exceptions, then changes the pin in `pakem.yaml`.
- Compatibility-breaking changes are explained in the CHANGELOG, with the old rule, the new rule, and the reason for the change.
- A project that has not migrated yet is judged against the version it pinned, not against the newest Pakem version.

## The public repo is not the source of truth for private runtime config

The public Pakem repository is a curated publication edition. The authorized private runtime copy is authoritative. Never make the public repository the source of truth for private runtime configuration.
