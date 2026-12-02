# Finding 014: Login without rate limiting, IRIS

- Source: `~/workspace/pakem-reels-3/strategi-3-reel.md`, sections 5.1 and 6.1 (survey 2 Dec 2026); verified live again on the VPS checkout by the v2.1.0 implementer on 2 Dec 2026
- Validation date: 2 Dec 2026
- Pakem version at finding: v2.0.0
- Evaluated repo: IRIS, checkout `/home/meowlabs/projects/irisproject` at `cff3ba0`
- Related rule: Pakem section 10 Security, rule A8 (new in v2.1.0)
- Related finding: 012 (same root cause, first occurrence, in Paws)
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

IRIS does not rate limit its login endpoint. An attacker can try mailbox passwords without any per-IP attempt limit, backoff, or lockout in the application. IRIS already has rate limiting infrastructure, but none of it sits on the login path, so the pattern "rate limit exists somewhere in the service" was mistaken for "login is rate limited".

## Root cause

The login handler was written without attempt counting, while rate limiting was built for other actions. Temp-inbox creation and send dispatch have limits; `/auth/login` has none. The gap is the same root cause as finding 012 in Paws: no rate limit on the login path.

## Affected project and environment

- Project: IRIS, checkout `/home/meowlabs/projects/irisproject` at `cff3ba0`
- Environment: production login code, `apps/api/src/main.rs:468`, route `/auth/login`.
- A grep for rate limiting in `apps/api/src/` finds limits only for temp-inbox creation (`apply.rs`, `TempCreateLimit::RateLimited`) and send dispatch (`pending_sends.rs`, `rate_limit_events` with `action='send'`), none for login.

## Tried solutions

Nothing has been tried; the survey was observation only. The fix recommended is rule A8: limit attempts per IP on login, reset, and registration (starting point 5 attempts per minute per IP), with backoff and a generic error message. The existing `rate_limit_events` table is the natural place to record login attempts, following the send-dispatch pattern already in the code.

## Test evidence

- IRIS `/auth/login` route confirmed at `main.rs:468` at `cff3ba0`.
- Grep for rate limiting in `apps/api/src/`: limits exist for temp-create and send only.
- Not tested: no login attempts were sent to a running IRIS instance, so this finding is code-level, not a demonstrated brute force.

## Side effects

No side effects were observed, because no change was applied. Threshold consequence: this is the second finding with the same root cause as 012 (no rate limit on the login path), so the v1.3 confidence threshold (2 findings, same root cause) is met. Rule A8 in section 10 (v2.1.0) is written from findings 012 and 014 together, decided by Arya 2 Dec 2026 ("gas strategi tiga reel").

## Changed rule version

v2.1.0: new rule A8 in section 10 Security, rate limit every auth endpoint.

## Rollback way

Not applicable; no change was applied. Rule A8 is a new compatible rule; removing it is a one-section revert with no Core rule affected.
