#!/usr/bin/env bash
# test-pakem-check.sh - verify scripts/pakem-check.sh against its fixtures.
# Each fixture is a tiny project dir under fixtures/. Expected exit codes:
# pass -> 0, fail-* -> 1 with FAIL [name], missing/no-checks/empty-checks -> 2.
# The built-in no-justification-comments check runs in every fixture, so
# the pass count is now 5 (4 declared + 1 built-in). Fixtures that declare
# a `launch:` section also run the launch-web check, so their pass count
# is 6 (4 declared + 2 built-in). The fail-lint fixture
# writes `lint: false` as a bare YAML boolean on purpose:
# it proves the script coerces it to the shell command `false` instead of
# treating it as no command (the bug found 28 Nov 2026).
# Run: bash scripts/test-pakem-check.sh
set -u
cd "$(dirname "$0")"
CHECK="./pakem-check.sh"
FIX="fixtures"
PASS=0
FAIL=0
check() { # name, expected_exit, expected_marker
  local name="$1" want="$2" marker="$3"
  local out rc
  out="$("$CHECK" "$FIX/$name" 2>&1)"; rc=$?
  if [ "$rc" -eq "$want" ] && printf '%s' "$out" | grep -qF "$marker"; then
    echo "PASS $name (exit $rc)"
    PASS=$((PASS + 1))
  else
    echo "FAIL $name: want exit $want + '$marker', got exit $rc"
    printf '%s\n' "$out"
    FAIL=$((FAIL + 1))
  fi
}
check_absent() { # name, expected_exit, present_marker, absent_marker
  local name="$1" want="$2" present="$3" absent="$4"
  local out rc
  out="$("$CHECK" "$FIX/$name" 2>&1)"; rc=$?
  if [ "$rc" -eq "$want" ] && printf '%s' "$out" | grep -qF "$present" && ! printf '%s' "$out" | grep -qF "$absent"; then
    echo "PASS $name (exit $rc, no '$absent')"
    PASS=$((PASS + 1))
  else
    echo "FAIL $name: want exit $want + '$present' without '$absent', got exit $rc"
    printf '%s\n' "$out"
    FAIL=$((FAIL + 1))
  fi
}
check pass 0 "5 passed, 0 failed"
check pass-justification 0 "5 passed, 0 failed"
check pass-negated-good-enough 0 "5 passed, 0 failed"
check pass-string-url 0 "5 passed, 0 failed"
# Launch DoD fixtures: launch-pass is a Next.js-style app dir, launch-pass-html
# is a static HTML site (the second stack). Each fail fixture breaks exactly
# one launch sub-check; the others still pass.
check launch-pass 0 "6 passed, 0 failed"
check launch-pass-html 0 "6 passed, 0 failed"
check launch-fail-robots 1 "FAIL [launch-web]"
check launch-fail-sitemap 1 "FAIL [launch-web]"
check launch-fail-meta-duplicate 1 "FAIL [launch-web]"
check launch-fail-meta-missing 1 "FAIL [launch-web]"
check launch-fail-favicon 1 "FAIL [launch-web]"
check launch-fail-404 1 "FAIL [launch-web]"
check launch-fail-og 1 "FAIL [launch-web]"
check launch-fail-html-build-nometa 1 "FAIL [launch-web]"
# Round 2 regressions (cron review of PR #2): inherited literal titles
# count toward M5 uniqueness, a page's own literal wins over the layout
# for that half only, and og:image needs a real meta tag, not a mention.
check launch-fail-meta-inherited-duplicate 1 "FAIL [launch-web]"
check launch-fail-meta-inherited-partial 1 "duplicate title 'Home'"
check launch-fail-og-comment 1 "FAIL [launch-web]"
check launch-pass-og-meta 0 "6 passed, 0 failed"
# Round 2b (cron follow-up): metadata merges per field up the layout
# chain, og:image also counts from openGraph.images, and a const title
# declared after the metadata does not count as the inherited title.
check launch-pass-meta-partial 0 "6 passed, 0 failed"
check launch-pass-og-opengraph 0 "6 passed, 0 failed"
check launch-pass-layout-const-trap 0 "6 passed, 0 failed"
# Round 2c (cron follow-up): a page title from a module-level const
# declared before the metadata counts as the page's own title, not the
# layout's; two pages with different const titles must not be reported
# as duplicates of the inherited layout title.
check launch-pass-page-const-title 0 "6 passed, 0 failed"
# Round 3 (group C, rules C1-C2): JSON-LD must parse and carry @context
# and @type, and a declared programmatic route must carry noindex. The
# pass fixtures use the "launch-web: 8 passed, 0 failed" marker, proving
# both new sub-checks ran and passed; the fail fixtures use the failing
# sub-check's own line as the marker.
check launch-pass-jsonld-noindex 0 "launch-web: 8 passed, 0 failed"
check launch-pass-noindex-robots-string 0 "launch-web: 8 passed, 0 failed"
check launch-pass-noindex-html 0 "launch-web: 8 passed, 0 failed"
check launch-pass-noindex-dynamic 0 "launch-web: noindex: skipped"
check launch-pass-jsonld-js 0 "launch-web: json-ld: skipped"
check launch-fail-jsonld 1 "launch-web: json-ld FAIL"
check launch-fail-jsonld-nocontext 1 "launch-web: json-ld FAIL"
check launch-fail-noindex 1 "launch-web: noindex FAIL"
# Round 4 (CodeRabbit triage on PR #2, 2 Dec 2026): a duplicate launch key
# and a non-mapping launch section fail instead of skipping; og:image
# needs property= (a name-only tag, or a // comment mentioning it, does
# not count); a // comment mentioning generateMetadata does not mark a
# page dynamic; an empty JSON-LD block fails; JSON string values that
# contain JSON.stringify or ${} are validated, not skipped; noindex
# resolves page-over-layout, and unresolvable robots fail closed.
check launch-fail-launch-duplicate-key 1 "FAIL [launch-web]"
check launch-fail-launch-false 1 "FAIL [launch-web]"
check launch-fail-og-name-only 1 "FAIL [launch-web]"
check launch-fail-og-line-comment 1 "FAIL [launch-web]"
check launch-fail-meta-generateMetadata-line-comment 1 "duplicate title 'Home'"
check launch-fail-jsonld-empty 1 "launch-web: json-ld FAIL"
check launch-fail-noindex-opengraph-index 1 "launch-web: noindex FAIL"
check launch-fail-noindex-page-overrides-layout 1 "launch-web: noindex FAIL"
check launch-fail-noindex-unresolvable 1 "launch-web: noindex FAIL"
check launch-pass-noindex-layout-applies 0 "launch-web: 8 passed, 0 failed"
check_absent launch-pass-jsonld-string 0 "launch-web: 8 passed, 0 failed" "launch-web: json-ld: skipped"
# Round 5 (cron follow-up): a // comment mentioning a robots meta tag
# does not count as noindex, and a // comment containing a script
# block is not a JSON-LD block on the page.
check launch-fail-noindex-line-comment 1 "launch-web: noindex FAIL"
check_absent launch-pass-jsonld-line-comment 0 "launch-web: 8 passed, 0 failed" "launch-web: json-ld: skipped"
# Round 4 (cron follow-up): a generateMetadata mention inside a comment
# does not mark a page dynamic. The noindex fixture has no noindex signal
# and must FAIL, the meta fixture has a literal duplicate title and must
# FAIL it, instead of both being silently skipped.
check launch-fail-noindex-generateMetadata-comment 1 "launch-web: noindex FAIL"
check launch-fail-meta-generateMetadata-comment 1 "duplicate title 'Home'"
# Follow-up (2 Dec 2026): `export const metadata2` must not match the
# metadata marker (word boundary after the name), and a Google Search
# Console verification file (google<hex>.html) is not a page.
check launch-fail-meta-metadata2 1 "no literal title and description in metadata"
check launch-pass-metadata2 0 "6 passed, 0 failed"
check launch-pass-gsc 0 "6 passed, 0 failed"
# Round 5 (v2.3.0, 3 Dec 2026): readiness_doc declares a launch readiness
# document; the launch-web check verifies it exists and names all five
# operational areas (H10-H14). A missing area, a missing file, or an empty
# value fails.
check launch-pass-readiness 0 "launch-web: 8 passed, 0 failed"
check launch-pass-readiness-setext 0 "launch-web: 8 passed, 0 failed"
check launch-fail-readiness 1 "launch-web: readiness FAIL"
check launch-fail-readiness-missing 1 "launch-web: readiness FAIL"
check launch-fail-readiness-combined 1 "launch-web: readiness FAIL"
check launch-fail-readiness-fenced 1 "launch-web: readiness FAIL"
check launch-fail-readiness-empty 1 "launch-web: FAIL: launch.readiness_doc must be a non-empty path string"
check fail-justification 1 "FAIL [no-justification-comments]"
check fail-good-enough 1 "FAIL [no-justification-comments]"
check fail-string-then-comment 1 "FAIL [no-justification-comments]"
check fail-block-continuation 1 "FAIL [no-justification-comments]"
check fail-test 1 "FAIL [test]"
check fail-lint 1 "FAIL [lint]"
check fail-format 1 "FAIL [format]"
check fail-build 1 "FAIL [build]"
check missing 2 "no pakem.yaml found"
check no-checks 2 "must have a top-level 'checks:' mapping"
check empty-checks 2 "declares no checks"
# Regression for the scanner fix, 30 Nov 2026: fixture dirs must be skipped
# in git mode as well as walk mode, so a flagged file under fixtures/
# never fails the run. Built in a temp dir because the fixtures above
# cannot carry a .git of their own.
check_skip() { # mode: git or walk
  local mode="$1" tmp out rc
  tmp="$(mktemp -d)"
  mkdir -p "$tmp/fixtures"
  cp "$FIX/fail-justification/pakem.yaml" "$tmp/pakem.yaml"
  printf '// good enough for now\n' > "$tmp/fixtures/flagged.rs"
  printf 'fn f() {}\n' > "$tmp/main.rs"
  if [ "$mode" = git ]; then
    ( cd "$tmp" && git init -q . && git -c user.email=t@t -c user.name=t add -A && git -c user.email=t@t -c user.name=t commit -qm init )
  fi
  out="$("$CHECK" "$tmp" 2>&1)"; rc=$?
  if [ "$rc" -eq 0 ] && printf '%s' "$out" | grep -qF "5 passed, 0 failed"; then
    echo "PASS skip-fixtures-$mode (exit $rc)"
    PASS=$((PASS + 1))
  else
    echo "FAIL skip-fixtures-$mode: want exit 0 + '5 passed, 0 failed', got exit $rc"
    printf '%s\n' "$out"
    FAIL=$((FAIL + 1))
  fi
  rm -rf "$tmp"
}
check_skip git
check_skip walk
echo "test-pakem-check: $PASS passed, $FAIL failed"
[ "$FAIL" -eq 0 ]
