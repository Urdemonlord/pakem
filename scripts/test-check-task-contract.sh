#!/usr/bin/env bash
# test-check-task-contract.sh - verify scripts/check-task-contract.py.
# Each case writes a tiny contract to a temp dir. Expected exit codes:
# filled contract -> 0, shape errors -> 1 with FAIL, missing file and
# invalid YAML -> 2.
# Run: bash scripts/test-check-task-contract.sh
set -u
cd "$(dirname "$0")"
CHECK="python3 ./check-task-contract.py"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
PASS=0
FAIL=0

check() { # name, expected_exit, expected_marker, file
  local name="$1" want="$2" marker="$3" file="$4"
  local out rc
  out="$($CHECK "$file" 2>&1)"; rc=$?
  if [ "$rc" -eq "$want" ] && printf '%s' "$out" | grep -qF "$marker"; then
    echo "PASS $name (exit $rc)"
    PASS=$((PASS + 1))
  else
    echo "FAIL $name: want exit $want + '$marker', got exit $rc"
    printf '%s\n' "$out"
    FAIL=$((FAIL + 1))
  fi
}

cat > "$TMP/filled.yaml" <<'YAML'
task: new store template in the universal cashier
repo: example/meow-pos, feature branch
requires:
  - APP-MAP.md read, the screen that owns templates is identified
ensures:
  - the template appears in the universal store template choices
  - the dedicated client variant keeps its current behavior
never:
  - client data and client profiles
proof:
  - command: the repo test suite passes
  - visual: screenshot of the template choices at a phone viewport
unproven:
  - how it feels on the owner's phone
YAML
check filled 0 "PASS" "$TMP/filled.yaml"

cat > "$TMP/missing-section.yaml" <<'YAML'
task: example task
repo: example/repo, branch
requires:
  - one requirement
ensures:
  - one promise
never:
  - one boundary
proof:
  - command: tests pass
YAML
check missing-unproven 1 "unproven section is missing" "$TMP/missing-section.yaml"

cat > "$TMP/empty-section.yaml" <<'YAML'
task: example task
repo: example/repo, branch
requires: []
ensures:
  - one promise
never:
  - one boundary
proof:
  - command: tests pass
unproven:
  - owner device check
YAML
check empty-requires 1 "requires section is empty" "$TMP/empty-section.yaml"

cat > "$TMP/placeholder.yaml" <<'YAML'
task: <task name>
repo: example/repo, branch
requires:
  - one requirement
ensures:
  - one promise
never:
  - one boundary
proof:
  - command: tests pass
unproven:
  - owner device check
YAML
check placeholder 1 "placeholder" "$TMP/placeholder.yaml"

cat > "$TMP/proof-short.yaml" <<'YAML'
task: example task
repo: example/repo, branch
requires:
  - one requirement
ensures:
  - first promise
  - second promise
never:
  - one boundary
proof:
  - command: tests pass
unproven:
  - owner device check
YAML
check proof-short 1 "every ensures line needs at least one proof" "$TMP/proof-short.yaml"

cat > "$TMP/proof-kind.yaml" <<'YAML'
task: example task
repo: example/repo, branch
requires:
  - one requirement
ensures:
  - one promise
never:
  - one boundary
proof:
  - vibes: it felt right
unproven:
  - owner device check
YAML
check proof-kind 1 "expected one of command, live, visual" "$TMP/proof-kind.yaml"

printf 'task: [unclosed\n' > "$TMP/invalid.yaml"
check invalid-yaml 2 "not valid YAML" "$TMP/invalid.yaml"

check missing-file 2 "no contract file" "$TMP/does-not-exist.yaml"

echo "passed $PASS, failed $FAIL"
[ "$FAIL" -eq 0 ]
