# Launch Checklist (Pakem section 5, Launch DoD)

For a web project facing the public. Copy this file into the project, fill in the evidence column, and attach it to the launch PR. A checked box without evidence is a claim, not a pass. Items marked machine are checked by `scripts/pakem-check.sh` (the `launch-web` check) in a project that declares a `launch:` section in `pakem.yaml`. Items marked manual are proven with a screenshot or a browser smoke test.

Declare the launch in `pakem.yaml`:

```yaml
launch:
  web_root: apps/web/public   # dir served at / (static files)
  pages_dir: apps/web/app     # Next.js app dir, or a dir of .html pages
  live_url: https://example.com  # optional; enables HTTP status checks
  readiness_doc: docs/launch-readiness.md  # optional; the machine check verifies the file exists and names all five operational areas (H10-H14), one markdown heading per area
  programmatic_routes:  # optional; routes generated at scale or published by users
    - "resep/[slug]"    # each must carry a noindex signal until human review (rule C2); a reviewed route is removed from this list, curated job-board routes are never listed
```

## Machine-checked

| # | Item | Evidence |
| --- | --- | --- |
| M1 | A missing page returns HTTP 404 and shows a custom 404 page with a way back | `launch-web` output for the file, plus the live smoke test for the HTTP 404 status and a screenshot of the way back link |
| M2 | `robots.txt` exists | `launch-web` output |
| M3 | `sitemap.xml` exists and parses as XML, with at least one URL | `launch-web` output; a `sitemap.ts` generator passes on file presence alone, so fetch the live `/sitemap.xml` in the smoke test and confirm at least one `<loc>` entry |
| M4 | A favicon exists | `launch-web` output |
| M5 | Every page has a title and a description, and no two pages share one | `launch-web` output (the checker scans all route pages and compares inherited layout metadata too; a page with `generateMetadata` is listed as skipped, not scanned, and is verified in the live smoke test) |
| M6 | An `og:image` exists for link previews | `launch-web` output |
| M7 | Any JSON-LD on a page parses and carries `@context` and `@type` (rule C1) | `launch-web` output; a page with no JSON-LD passes vacuously, a block built by a JS expression is listed as skipped and verified in the live smoke test |
| M8 | Every route declared in `programmatic_routes:` carries a `noindex` signal until human review (rule C2) | `launch-web` output; a route using `generateMetadata` is listed as skipped and verified in the live smoke test |
| M9 | When `readiness_doc:` is declared, the document names all five operational areas: capacity, failover, monitoring, rollout, rollback | `launch-web` output; enforced only when the key is declared, omitting it skips the check; the check verifies the five sections exist as headings, not that their contents are true |

Notes: a Next.js generator file (`robots.ts`, `sitemap.ts`) counts where a static file would, because that is what the framework serves. A page with `generateMetadata` is listed as skipped by the checker, not failed, and its title and description are verified in the live smoke test instead. `robots.txt` controls crawling, not indexing; a page must stay out of the index with `noindex`, not with `robots.txt`. Curated job-board pages are the exception to C2: GenCV job pages stay indexed, because indexing them is the product, not user-published pages (Google user-generated spam guidance, 26 Oct 2026).

## Manual

| # | Item | Evidence |
| --- | --- | --- |
| H1 | Loading states: every async action shows a loading state, no dead click | Screenshot or smoke test recording |
| H2 | Form error states: a failed submit shows which field failed and why | Screenshot or smoke test recording |
| H3 | Thank you page: a successful submit lands on a thank you page, so refresh does not resubmit | Screenshot or smoke test recording |
| H4 | Mobile breakpoints: layout holds at a phone viewport, no horizontal scroll, no clipped text | Screenshot at a phone viewport |
| H5 | Alt-text audit: every meaningful image has a description, every decorative image has an empty `alt` | Audit list, per image |
| H6 | Structured data matches the visible page: for each page carrying JSON-LD, the markup describes what the page actually shows (rule C1) | Spot check per page, in the launch PR |
| H7 | Core Web Vitals on field data (75th percentile, via PageSpeed Insights): LCP at most 2.5 s, INP at most 200 ms, CLS at most 0.1 | PageSpeed Insights report for the launch URL; if PSI has no field data yet, record "field data unavailable" in the launch PR and re-measure within 28 days of launch |
| H8 | No programmatic or user-generated page is indexed without a recorded human review naming the page, the reviewer, and the date (rule C2); a reviewed route is removed from `programmatic_routes:` | Review record, per page |
| H9 | Privacy policy and terms pages exist, when the project collects data or takes payment; text adapted from `templates/PRIVACY_ID.md` and `templates/TERMS_ID.md` and reviewed before use | Links to the live pages, plus the review note |
| H10 | Volume and capacity estimates: expected traffic, peak, and per-datacenter capacity, with a load test behind the numbers | Estimate and load test result, in the readiness document |
| H11 | Behavior when a backend dies: how the failure is detected, what the user sees, how to restart without affecting clients, data backup and restore | Failover description and test, in the readiness document |
| H12 | End-to-end monitoring: internal state and user-facing behavior, alerts, and monitoring of the monitoring itself | Monitoring and alert list, in the readiness document |
| H13 | Staged rollout plan: canary, staged rollout, and the criteria to proceed or stop | Rollout steps and stop criteria, in the readiness document |
| H14 | Rollback plan: how to roll back, how long it takes, who decides, and whether data written after launch stays readable | Rollback steps and decision owner, in the readiness document |

## Out of this checklist, by decision

- CTA placement above the fold and a sticky mobile CTA are conversion opinions, not standards. They are a per-project product decision, not a Core rule.
- Privacy policy, terms, and cookie banner contents are legal text, not code. This checklist does not judge their wording. When H9 applies (the project collects data or takes payment), the pages are required, not optional; the recorded product decision covers their contents, and whether a project outside H9 needs them. The Bahasa Indonesia templates above are a starting point, not legal advice.
- A Lighthouse CI gate for Core Web Vitals is stronger than the manual item H7, but it adds load to every web PR. Manual first, gate later only if it proves necessary.
