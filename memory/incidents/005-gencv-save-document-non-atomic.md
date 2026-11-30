# Finding 005: GenCV saveDocument is non-atomic

- Source: `~/workspace/validation/gencv.md` section 3.1
- Validation date: 29 Nov 2026, around 18:50-19:15 WIB
- Pakem version at finding: v1.2.0
- Evaluated repo: `Urdemonlord/GenCV`, clone `~/workspace/gencv-sandbox`, branch `main`, commit `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Related rule: Pakem section 2 DDD
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

`saveDocument` writes the document and then writes the index in two separate steps, without a snapshot and without recovery if the second step fails. `deleteDocument` follows the same pattern, deleting the document and then rewriting the index. There is no aggregate root or repository type in `apps/web/lib/cv/`. Local storage is free functions `saveDocument`, `loadDocument`, `listDocuments`. This is the most important violation in the GenCV validation because section 2 is Conditional and its condition is met (GenCV has a domain and persistent state), and because Ponytail explicitly forbids cutting repository atomicity.

## Root cause

Local storage was written as two-step free functions without a single atomic apply path. The correct pattern is already known on the server side: `apps/web/lib/billing/server.ts:9-11` uses a conditional UPDATE inside a transaction so a webhook arriving twice credits only once, but that pattern was not applied to local storage.

## Affected project and environment

- Project: GenCV, repo `Urdemonlord/GenCV`, main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`
- Environment: local CV storage in the browser (localStorage), `apps/web/lib/cv/`
- Frequency: every save, duplicate, and delete of a local CV through this path

## Tried solutions

Nothing has been tried; the validation was observation only. No fix was applied during the validation, and no specific fix recommendation had been executed when this file was written.

## Test evidence

- `apps/web/lib/cv/storage.ts:96-101`, `saveDocument` writes the document and then writes the index in two separate steps, without a snapshot and without recovery if the second step fails: `storage.setItem(docKey(id), JSON.stringify(cv));` then `writeIndex(storage, [summarize(id, cv, updatedAt), ...index]);`
- `apps/web/lib/cv/storage.ts:117-120`, `deleteDocument` deletes the document and then rewrites the index, the same pattern
- No aggregate root or repository type in `apps/web/lib/cv/`
- Server-side comparison: `apps/web/lib/billing/server.ts:9-11`, conditional UPDATE inside a transaction
- Claim verdict in the validation report: FAILED

## Side effects

No side effects were observed, because no change was applied. Whether a corrupt index or a full localStorage ever damaged a user document in production is unknown; there is no evidence of an occurrence, only the shape of the code, which does not survive a failure halfway through (status UNVERIFIED in the validation report).

## Changed rule version

None; the rule version at the finding is Pakem v1.2.0, no adaptation yet.

## Rollback way

Not applicable; no change was applied.
