# Finding 013: Stored XSS through unsanitized Markdown, Paws

- Source: `~/workspace/pakem-reels-3/strategi-3-reel.md`, sections 3.1, 5.4, and 6.1 (survey 2 Dec 2026, from the Paws PR #21 review); verified live again on the VPS checkout by the v2.1.0 implementer on 2 Dec 2026
- Validation date: 2 Dec 2026
- Pakem version at finding: v2.0.0
- Evaluated repo: Paws, checkout `/home/meowlabs/meow-project-paws` at `6412df2`
- Related rule: Pakem section 10 Security, rule A2 (new in v2.1.0)
- Related finding: none with the same root cause; this is one case, so the 2-finding confidence threshold is not met for a universal rule from this finding alone. Rule A2 is grounded in OWASP A03, and this finding is its supporting evidence.
- Terminology note: The canonical term in this file is "Finding" (Indonesian: temuan). The storage directory (`memory/incidents/`) keeps the PLAN section 4 name, decided by Arya 30 Nov 2026.

## Problem

Paws renders user-written Markdown to HTML and inserts it into the page with Leptos `inner_html`, with no sanitizer in between. A note body or task description containing raw HTML passes through the Markdown renderer and lands in the DOM as markup. Any user who can write a note or a task description can store markup that runs in another user's browser when that note or task is viewed. This is stored XSS.

## Root cause

The render path treats "rendered from Markdown" as "safe". `render_markdown_simple` and `render_markdown_with_links` call pulldown-cmark `Parser::new` with no filter and pass the events straight to `html::push_html`. pulldown-cmark passes raw HTML through as `Event::Html` by default, so raw HTML in the input survives rendering unchanged. The wiki-link replacer escapes its own inserted titles with `escape_html`, but the body itself is never escaped or sanitized. No sanitizer dependency (ammonia or equivalent) exists in the workspace `Cargo.toml`; the only Markdown dependency is `pulldown-cmark = "0.13"`. The rendered string is then inserted with `inner_html`, which sets the DOM content verbatim.

## Affected project and environment

- Project: Paws, checkout `/home/meowlabs/meow-project-paws` at `6412df2`
- Environment: production web code, Leptos client (`rust/crates/paws-app/src/`)
- `rust/crates/paws-app/src/pages/notes.rs:197`: `render_markdown_with_links(&doc.body, &all_docs)`, inserted at `:311` with `inner_html=html.clone()`
- `rust/crates/paws-app/src/pages/board.rs:783`: `render_markdown_simple(&description)`, inserted at `:1027` with `inner_html=desc_html.clone()`
- `rust/crates/paws-app/src/markdown.rs:5-9`: `render_markdown_simple` builds `Parser::new(md)` and `push_html` with no `Event::Html` filter and no sanitizer. `render_markdown_with_links` at `:143-165` does the same after wiki-link replacement.
- `rust/Cargo.toml:17`: `pulldown-cmark = "0.13"` is the only Markdown dependency; no sanitizer is declared anywhere in the workspace.

## Tried solutions

Nothing has been tried; the survey and the PR #21 review were observation only. The fix recommended is rule A2: run the rendered HTML through a sanitizer (such as ammonia) before insertion, and block unsafe link destinations. Filtering `Event::Html` out of the parser stream is not enough on its own: inline HTML arrives as `Event::InlineHtml` and survives that filter, and Markdown links can still carry unsafe URL schemes. Choosing the library needs a Context7 check first, per section 0; that choice is not made here.

## Test evidence

- Both render sites and both `inner_html` insertions confirmed at `6412df2` by reading the files.
- `markdown.rs` read in full: no filter on `Event::Html`, no sanitizer call, only `escape_html` applied to wiki-link titles the code inserts itself.
- Workspace `Cargo.toml` read: no sanitizer dependency.
- Library behavior: pulldown-cmark passes raw HTML through as `Event::Html` by default and documents filtering it out for untrusted input.
- Not tested: no payload was executed against a running Paws instance, so this finding is code-level, not a demonstrated exploit. The stored-XSS label follows from the render path plus the library default, not from a live proof.

## Side effects

No side effects were observed, because no change was applied. Threshold consequence: one case only, so this finding does not alone create a universal rule. It is recorded as supporting evidence for A2, which is grounded in OWASP A03. Status: one case, waiting for a second case.

## Changed rule version

v2.1.0: new rule A2 in section 10 Security (parameterized queries, output encoded for its context) cites this finding as supporting evidence. The rule itself rests on OWASP A03, not on this finding alone.

## Rollback way

Not applicable; no change was applied. Rule A2 is a new compatible rule; removing it is a one-section revert with no Core rule affected.
