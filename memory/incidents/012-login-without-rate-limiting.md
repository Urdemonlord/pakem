# Finding 012: Login without rate limiting, Paws

- Source: `~/workspace/pakem-reels-3/strategi-3-reel.md`, sections 5.4 and 6.1 (survey 2 Dec 2026); verified live again on the VPS checkout by the v2.1.0 implementer on 2 Dec 2026
- Validation date: 2 Dec 2026
- Pakem version at finding: v2.0.0
- Evaluated repo: Paws, checkout `/home/meowlabs/meow-project-paws` at `6412df2`
- Related rule: Pakem section 10 Security, rule A8 (new in v2.1.0)
- Related finding: 014 (same root cause, second occurrence, in IRIS)
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

Paws does not rate limit its login endpoint. An attacker can try passwords without any per-IP attempt limit, backoff, or lockout in the application. The only thing that stopped a brute-force-shaped burst was fail2ban at the firewall layer, and it banned the owner: on 1 Dec 2026 fail2ban banned the owner's own IP after 5 failed `POST /api/login` attempts (401) within 10 minutes. A firewall ban cannot tell the owner from an attacker, so the missing application rate limit produced both a security gap and a self-inflicted lockout.

## Root cause

The login handler was written with a generic error message but no attempt counting. Paws `login` returns one generic 401 for an unknown user and a wrong password, then creates a session on success, with no counter, window, or backoff anywhere on the path.

## Affected project and environment

- Project: Paws, checkout `/home/meowlabs/meow-project-paws` at `6412df2`
- Environment: production login code, `rust/crates/paws-server/src/main.rs`: route `POST /api/login` at line 4689, handler `login` at lines 696-724. A repo-wide grep for rate limiting finds only one hit, `rust/crates/paws-core/src/phase11.rs:48`, which matches the string "429" in a response, it enforces no limit.
- Incident: 1 Dec 2026, fail2ban banned the owner's IP after 5x `POST /api/login` 401 within 10 minutes (reported in the strategy survey; the fail2ban log itself was not re-read in this pass).

## Tried solutions

Nothing has been tried; the survey was observation only. The fix recommended is rule A8: limit attempts per IP on login, reset, and registration (starting point 5 attempts per minute per IP), with backoff and the generic error message Paws already returns. The application limit alone does not prevent the fail2ban lockout described in Side effects; the firewall policy for the login path needs separate review.

## Test evidence

- Paws `login` handler read at `6412df2`: generic error, no counter, no window, no backoff. Route confirmed at `main.rs:4689`.
- Paws repo-wide grep for `rate.limit`/`ratelimit`/`RateLimit` in `rust/`: one hit, the `phase11.rs:48` string match, no enforcement.
- The fail2ban ban of the owner's IP is the live consequence: the firewall did the application's job and locked out the owner.

## Side effects

No side effects were observed, because no change was applied. Two notes for the fix. First, the application limit alone does not prevent the lockout: 5 failed logins spaced 2 minutes apart pass the proposed 5-per-minute limit, but still trip a 5-in-10-minutes fail2ban rule, so the firewall policy needs separate review. Second, threshold consequence: this is the same root cause (no rate limit on the login path) as finding 014 in IRIS, so the v1.3 confidence threshold (2 findings, same root cause) is met. Rule A8 in section 10 (v2.1.0) is written from findings 012 and 014 together, decided by Arya 2 Dec 2026 ("gas strategi tiga reel").

## Changed rule version

v2.1.0: new rule A8 in section 10 Security, rate limit every auth endpoint.

## Rollback way

Not applicable; no change was applied. Rule A8 is a new compatible rule; removing it is a one-section revert with no Core rule affected.
