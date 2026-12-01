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

## Reconcile status (test run, 1 Dec 2026)

- Status: still open.
- Checked at: GenCV main 3d5395f (origin/main, unchanged from validation). saveDocument still writes the document then the index in two separate steps (storage.ts:96-101); deleteDocument follows the same pattern.
- Note: test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: retired. Fixed by GenCV PR #93, squash 741c133b492916eb8d382194d5262b94f29aadbe.
- Checked at: GenCV main a8d27a0a8161a772806360c719702c5af1812718. storage.ts now has a single apply path: applyDocumentChange snapshots both keys first (snapshotDocument) and restores both on any failure (restoreDocument); saveDocument (155) and deleteDocument (182) run through it.
- Residual, documented in the code itself: a tab or browser crash between the two synchronous writes is not covered (orphan document or stale index entry); the delete case is reconciled one layer up in lib/sync/local.ts. A crash-proof store would need IndexedDB transactions, not localStorage.
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS at the checked ref. No git command was run in any local or VPS clone.
