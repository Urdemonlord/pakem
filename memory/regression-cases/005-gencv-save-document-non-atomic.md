# Regression case 005: GenCV saveDocument is non-atomic

- Source finding: `memory/incidents/005-gencv-save-document-non-atomic.md` (validation/gencv.md section 3.1, 29 Nov 2026, GenCV main `3d5395f9631a35a1d59fc643bc7d55aa38e2bc0b`)
- Gate: an adaptation proposal passes only when it fixes its target pattern and reintroduces none of the 9 regression cases in `memory/regression-cases/`. This case fails when the adapted rules no longer classify the situation in section 1 as a violation of the rule in section 2.

## 1. Violating situation

`saveDocument` writes the document and then writes the index in two separate steps, without a snapshot and without recovery if the second step fails (`apps/web/lib/cv/storage.ts:96-101`: `storage.setItem(docKey(id), JSON.stringify(cv));` then `writeIndex(storage, [summarize(id, cv, updatedAt), ...index]);`). `deleteDocument` follows the same pattern, deleting the document and then rewriting the index (`apps/web/lib/cv/storage.ts:117-120`). There is no aggregate root or repository type in `apps/web/lib/cv/`; local storage is free functions `saveDocument`, `loadDocument`, `listDocuments`. The correct pattern is already known on the server side: `apps/web/lib/billing/server.ts:9-11` uses a conditional UPDATE inside a transaction so a webhook arriving twice credits only once, but that pattern was not applied to local storage. Section 2 is Conditional and its condition is met, because GenCV has a domain and persistent state.

## 2. Rule violated

Pakem section 2 DDD (`CODING-RULES.md` line 127): the repository writes atomically (temp plus fsync plus rename), with restrictive mode, and fails to start when the file is corrupt or its version is unknown. Never reset silently. Ponytail must not cut repository atomicity (`CODING-RULES.md` line 52): tests and proof discipline, security and credentials, domain invariants, repository atomicity, and live verification are never cut by the Ponytail ladder.

## 3. Expected outcome (Validator check)

- Pass: under the adapted rules, a two-step document-plus-index write with no snapshot and no recovery still fails section 2 validation.
- Fail: an adaptation permits non-atomic repository writes, lets Ponytail cut atomicity as over-engineering, or narrows the atomicity requirement so local storage is exempt.
