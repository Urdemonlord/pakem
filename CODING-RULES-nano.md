# Pakem Nano (v2.5.0)
A 15-line version of `CODING-RULES.md` v2.5.0. Where it conflicts with the full version, the full version wins.
1. Ponytail: the best code is the code never written, YAGNI, stdlib, native, one line, only then the minimum code.
2. Context7 first before using a new library API, record library, version, source in the PR body.
3. TDD: tests first, a green test proves nothing until it has gone red because of an injected bug (`injected -> RED`).
4. DDD: one aggregate root per bounded context with persistent state, one apply path, atomic repository.
5. Domain invariants are guarded in one place, written first, tested.
6. Security: never commit or show a secret, PR body uses --body-file, do not store credentials without Arya's approval. App security A1-A10: validate input, parameterized queries, server auth every request, Argon2id passwords, random session IDs with HttpOnly + Secure + SameSite cookies, reset that leaks nothing, allowlisted uploads, rate limit auth, generic errors, private databases.
7. Clean Code and KISS: the smallest correct change, do not `unwrap()` on user input, per-language style lives in that language's adapter.
8. Honest data: do not present mockup as real data, do not state status from an old summary. Research first when the work depends on facts outside the repo: one research file per task, one named source plus URL and access date per claim, build only from that file.
9. Evidence: CLAIM, VERDICT, EVIDENCE (exact commands), UNVERIFIED, a claim is downgraded when its evidence is weaker.
10. DoD: tests green and able to go red, tests/linter/formatter/build green, live verification, Ponytail review (`net: -N lines possible` or `Lean already. Ship.`). Launch (public web): robots, sitemap, favicon, 404, unique meta, og:image, valid JSON-LD, programmatic pages default noindex until human review (a reviewed route leaves the list; curated job-board routes never listed), operational readiness written down before launch (capacity, failover, monitoring, rollout, rollback; optional `readiness_doc:` in pakem.yaml, the check verifies the sections exist, not their truth), Core Web Vitals manual (LCP 2.5 s, INP 200 ms, CLS 0.1; no field data yet: record it, re-measure within 28 days).
11. One PR, one workflow, merge only on Arya's order.
12. Adaptation: adaptive in application, conservative in rule changes, Core is never changed automatically.
13. Exceptions: only Arya approves one, recorded in the project supplement and CHANGELOG, a validity period is mandatory.
