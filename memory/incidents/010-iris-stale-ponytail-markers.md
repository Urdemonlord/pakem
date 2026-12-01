# Finding 010: IRIS three stale `ponytail:` markers invisible to the v5.3 debt ledger

- Source: `~/workspace/skill-proof/ponytail-v53-live-test.md`, section N-IRIS-1 (live test of upstream Ponytail v5.3 against IRIS)
- Validation date: 1 Dec 2026
- Pakem version at finding: v1.3
- Evaluated repo: `Urdemonlord/irisproject`, clone `~/workspace/iris-work/irisproject`, main `6e903c7d` (v0.5.0)
- Related rule: Pakem section 3 Clean Code (a comment must never justify a shortcut); related draft proposal P5 (adapted `shortcut:` rule) in `~/workspace/skill-proof/ponytail-v53-vs-pakem.md`
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

Three deferred shortcuts in IRIS use the old marker word `ponytail:` instead of upstream v5.3's `shortcut:`. Each comment is in the complete two-part form upstream requires (limit plus when to upgrade), but `/ponytail-debt` in v5.3 harvests only `shortcut:`, so all three are invisible to the ledger. None of them has a section 7 exception record, and none has a failing test behind its limit. Pakem's own scanner does not flag them either, because none contains a justification phrase, so the `no-justification-comments` check passes silently.

## Root cause

The marker word drifted when upstream renamed `ponytail:` to `shortcut:` in v5.3. The three comments were written against the old word and never renamed, and no ledger or exception record tracks markers by word, so the drift was invisible until the live test read the upstream skill text and the code side by side.

## Affected project and environment

- Project: IRIS (self-hosted email), repo `Urdemonlord/irisproject`, main `6e903c7d`
- Environment: production code, 3 sites
- `apps/api/src/temp.rs:308`: `// ponytail: one session lookup per request; cache the account id if this gets hot.`
- `crates/mail/src/lib.rs:362`: `// ponytail: posts to {base}/jmap/ instead of session.apiUrl ...; switch to apiUrl if API and mail server get split.`
- `crates/mail/src/lib.rs:644`: `// ponytail: matches the To: header only, so Bcc'd mail is invisible; switch to the envelope recipient ... if that matters.`

## Tried solutions

Nothing has been tried; the live test was observation only. The fix the test recommends is to rename the three markers to `shortcut:` with the same limit and upgrade text. That fix has not been done when this file was written.

## Test evidence

- All three sites read in full in the live test; each names a limit and an upgrade trigger in the exact two-part form upstream requires.
- Upstream v5.3 `/ponytail-debt` harvests only `shortcut:` (verified from the upstream README and SKILL.md at commit `ebd8654`).
- Pakem scanner does not flag them: no justification phrase in any of the three comments.
- What happens if skipped: the session lookup stays uncached, the JMAP base-URL assumption is never revisited, and Bcc mail stays invisible.

## Side effects

No side effects were observed, because no change was applied. This finding is the strongest live evidence for draft proposal P5: under P5's adapted rule all three are violations today (unregistered markers), which is exactly the enforcement P5 adds over upstream's visibility-only ledger. The regression-suite check still holds: no 9-case outcome changes under P5, because this finding is about markers, not about literal secrets (002) or `!` assertions (008).

## Changed rule version

None; the rule version at the finding is Pakem v1.3, no adaptation yet. Draft proposal P5 is held as a draft, accepted by Arya 1 Dec 2026, not applied.

## Rollback way

Not applicable; no change was applied.

## Reconcile status (test run, 1 Dec 2026)

- Status: still open.
- Checked at: IRIS main 6e903c7d (unchanged from validation). All three `ponytail:` markers confirmed at the exact cited lines (temp.rs:308, lib.rs:362, 644).
- Note: test run of draft P6; the v1.3 observation window has not ended (ends about 6 Dec 2026). This is not the official end-of-window reconcile.

## Reconcile status (official, 1 Dec 2026)

- Status: retired. Fixed by IRIS PR #66, squash 2590c7250f88e371b6ef936c5af03f1b7a3f521a.
- Checked at: IRIS main d63bdf5d560be01a40e1eb84a9e2c9a3bc9c2375. All three markers now read `shortcut:` at the same lines: temp.rs:308, lib.rs:362, lib.rs:644. No `ponytail:` marker remains in either file (grep for both words returns only the three `shortcut:` lines).
- Note: official end-of-window reconcile, 1 Dec 2026, per Arya's order to cut the v1.3 observation window short and accelerate Pakem v2.0. Verified via GitHub API from the VPS at the checked ref. No git command was run in any local or VPS clone.
