# Example for Section 3: Clean Code

Rule: [CODING-RULES.md](../CODING-RULES.md) Section 3.

## Correct

Herd, a JSON-RPC handler: only validates input, calls the domain service, saves through `apply`, returns the response. Errors are honest and distinguishable: the existing RPC error codes (-32700, -32600, -32601, -32602, -32001, -32010), a human-readable message. `Result` is returned to the caller, not `unwrap()` on user input.

## Incorrect

The case Arya raised on 28 Nov 2026: a Rust project had recurring bugs from `unwrap()` on the request path that receives external input. The root cause was not one unlucky line of `unwrap()`, but the pattern: a panic on the runtime path, instead of validation and a returned error. The proposed rule: avoid `unwrap()` on runtime paths that can receive external input, into the Rust Adapter once proven through a regression test.

Source: `workspace/universal-herd/CODING-RULES.md`; CODING-RULES-PLAN.md Section 15 (the adaptation cycle example).

## Incorrect: a comment justifying a shortcut

Lauren Tan, Principal Engineer at SpaceX, in her talk "All Code Is Slop (Except Mine)" at AI Engineer Code Summit (Nov 2026): agents wrote code comments explaining why a quick fix was justified. The comments piled up, timers spread everywhere (183 timers), and app performance suffered. Her team banned 99% of comments, from 65,824 down to 1,229, because comments go stale, humans do not read them, and a comment is not enforceable, so it gives an agent an escape hatch to justify not doing the right thing. The correct move is the fix itself, or a test that fails when the shortcut is repeated, never a comment that excuses it.
