# Example for Section 10: Security, application rules A1-A10

Rule: [CODING-RULES.md](../CODING-RULES.md) Section 10.

## Correct

Paws, login handler (`rust/crates/paws-server/src/main.rs`, `login`): one generic error, "Nama atau kata sandi salah", for an unknown user and for a wrong password alike. The caller cannot tell which half failed. That is the A8 and A9 half that Paws already does right. What it still lacks is the other half: no attempt limit, so the generic message alone does not stop brute force (finding 012).

Paws, password storage (`auth.rs`): Argon2id hashing with a signed HttpOnly session cookie. That is A4 done right, and the reason A4 is written as a rule instead of a suggestion.

IRIS, error mapping (`apps/api/src/main.rs`): `ApiError` maps to a generic "internal_error" for the client, with detail kept in the server log. That is A9 done right before any rule required it.

IRIS, attachment upload (`compose.rs`, `clean_attachments`): size limit, count limit, name length limit, and a guard against CR/LF header injection. That is the bounded half of A7, on a product where attachments are forwarded to a mail server and never executed as web files.

## Incorrect

Paws, login without rate limiting (finding 012): `POST /api/login` has no attempt limit, no backoff, no per-IP counter. On 1 Dec 2026 fail2ban banned the owner's own IP after 5 failed logins in 10 minutes. The firewall did the job the application should have done, and it locked out the owner. A8 exists because of this: rate limit in the application, with a generic error, instead of a ban that cannot tell owner from attacker. The same gap was found in IRIS (finding 014): no login rate limit in `apps/api/src`, while temp-inbox creation and send dispatch already have one.

Paws, stored XSS through Markdown (finding 013): note bodies and task descriptions are rendered with pulldown-cmark and inserted with Leptos `inner_html` (`notes.rs:197` rendered, `:311` inserted; `board.rs:783` rendered, `:1027` inserted). pulldown-cmark passes raw HTML through as `Event::Html` by default, and no sanitizer (no ammonia or equivalent) sits between the render and the page. A2 is violated at the output step: the Markdown was trusted as if rendering it made it safe. The fix is output encoding or sanitization of the rendered HTML, not "sanitizing the input".

## Incorrect: "sanitize the input, then trust the output"

"Sanitasi input" as a general strategy is fragile, and OWASP does not teach it. Validation rejects what does not match an allowlist at the boundary (A1). SQL injection is stopped by parameterized queries (A2), not by stripping characters from input. XSS is stopped by encoding or sanitizing the rendered output for its context (A2), not by cleaning the input once and assuming every later use is safe. A value that is safe in one context (a database row) is not automatically safe in another (an HTML page).

Source: OWASP Top 10 2021 (A01, A02, A03, A05); OWASP Authentication Cheat Sheet and Session Management Cheat Sheet; OWASP File Upload Cheat Sheet; CWE-434; findings 012 and 013 in `memory/incidents/`; OWASP ASVS 5.0.0 (V1, V2, V3, V5, V6, V7, V8, V11, V13, V16).
