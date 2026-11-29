# Example for Section 4: KISS, living inside Ponytail

Rule: [CODING-RULES.md](../CODING-RULES.md) Section 4 and the Ponytail soul.

## Correct, spike first before building big

Herd, spike PR-0 DNS+proxy (28 Nov 2026). Before building the proxy and DNS in the daemon, the spike proved the approach first: bind 53/80/443 proven as nobody + cap_net_bind_service, hickory 0.26.3 answering `*.test` over TCP, forward median 1 ms, hyper + TLS 1.3 working, 14 tests green. Only then was it decided GO with a condition, that PR-2 must not merge before live verification per OS on a real machine.

## Correct, Ponytail review in a PR

Every PR goes through a Ponytail review: look for what can be deleted, stdlib that is reinvented, a dependency doing what the platform already does, speculative abstraction, and dead flexibility. One line per finding: location, what is cut, what replaces it. Closed with `net: -N lines possible`, or `Lean already. Ship.` when nothing can be cut.

## Incorrect

Adding a dependency for something the platform already does, for example a date picker library when `<input type="date">` is enough, or CSS instead of JS. Making an interface with one implementation, a factory for one product, or a config for a value that never changes. Building a server, proxy, or large integration before a spike proves the approach.

Source: `workspace/universal-herd/spike-pr0/SPIKE-REPORT.md`; CODING-RULES.md Section 4.
