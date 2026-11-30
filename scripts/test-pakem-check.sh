#!/usr/bin/env bash
# test-pakem-check.sh - verify scripts/pakem-check.sh against its fixtures.
# Each fixture is a tiny project dir under fixtures/. Expected exit codes:
# pass -> 0, fail-* -> 1 with FAIL [name], missing/no-checks/empty-checks -> 2.
# The built-in no-justification-comments check runs in every fixture, so
# the pass count is now 5 (4 declared + 1 built-in). The fail-lint fixture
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
check pass 0 "5 passed, 0 failed"
check pass-justification 0 "5 passed, 0 failed"
check fail-justification 1 "FAIL [no-justification-comments]"
check fail-test 1 "FAIL [test]"
check fail-lint 1 "FAIL [lint]"
check fail-format 1 "FAIL [format]"
check fail-build 1 "FAIL [build]"
check missing 2 "no pakem.yaml found"
check no-checks 2 "must have a top-level 'checks:' mapping"
check empty-checks 2 "declares no checks"
echo "test-pakem-check: $PASS passed, $FAIL failed"
[ "$FAIL" -eq 0 ]
