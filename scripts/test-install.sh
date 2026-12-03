#!/usr/bin/env bash
# test-install.sh - end-to-end tests for scripts/install.sh.
#
# Usage: bash scripts/test-install.sh
#
# The tests use a Pakem source tree from PAKEM_SOURCE_DIR when it is set,
# else the repo root that holds this script (scripts/..). A scratch source
# tree built from the real repo files works too: it only needs
# scripts/pakem-check.sh, scripts/launch-check.py,
# templates/workflows/pakem-check.yml, and templates/PULL_REQUEST_TEMPLATE.md.
# All installs happen in temp dirs under TMPDIR. Nothing is written to the
# repo. Exit 0 when every check passes, 1 on the first failure.
#
# The llms.txt path check reads the repo tree from PAKEM_REPO_DIR, which
# defaults to the repo root holding this script. A scratch tree works there
# too, as long as it holds the files llms.txt points to.
#
# Requires: bash, mktemp, tar, python3 with PyYAML (the checker needs it).

set -u

# A PAKEM_VERSION exported by the caller would change the version the
# installer pins and break the version assertion below. The test must
# not depend on the caller's environment.
unset PAKEM_VERSION

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
INSTALL="$ROOT/scripts/install.sh"
SOURCE_DIR="${PAKEM_SOURCE_DIR:-$ROOT}"
REPO_DIR="${PAKEM_REPO_DIR:-$ROOT}"
T="$(mktemp -d "${TMPDIR:-/tmp}/pakem-test-install.XXXXXX")"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/logs"
PASS=0
FAIL=0

ok() { PASS=$((PASS + 1)); echo "PASS: $1"; }
not_ok() { FAIL=$((FAIL + 1)); echo "FAIL: $1"; }

# expect_exit <want> <description> <command...>
# Runs the command, logs its output, compares the exit code.
expect_exit() {
  local want="$1" desc="$2"; shift 2
  local log="$T/logs/$PASS-$FAIL.log"
  local got=0
  "$@" >"$log" 2>&1 || got=$?
  if [ "$got" -eq "$want" ]; then
    ok "$desc (exit $got)"
  else
    not_ok "$desc (want exit $want, got $got; log: $log)"
  fi
}

# expect_ok <description> <command...>
expect_ok() {
  local desc="$1"; shift
  local log="$T/logs/$PASS-$FAIL.log"
  if "$@" >"$log" 2>&1; then
    ok "$desc"
  else
    not_ok "$desc (log: $log)"
  fi
}

# expect_missing <description> <file>
expect_missing() {
  if [ ! -e "$2" ]; then ok "$1"; else not_ok "$1 ($2 exists)"; fi
}

expect_exit 0 "bash -n install.sh" bash -n "$INSTALL"
expect_exit 0 "install.sh --help" bash "$INSTALL" --help
expect_exit 1 "install.sh rejects an unknown option" bash "$INSTALL" --bogus "$T/target-bogus"
# The unknown option must not create a target dir.
if [ -e "$T/target-bogus" ]; then
  not_ok "unknown option created a target dir"
fi

# Local mode: fresh target.
expect_exit 0 "install local mode into a fresh target" \
  bash "$INSTALL" --source "$SOURCE_DIR" "$T/target1"
expect_ok "checker script landed and is executable" \
  test -x "$T/target1/scripts/pakem-check.sh"
expect_ok "launch checker landed" \
  test -f "$T/target1/scripts/launch-check.py"
expect_ok "pakem.yaml landed" \
  test -f "$T/target1/pakem.yaml"
expect_ok "pakem.yaml pinned to 2.4.1" \
  grep -q 'version: "2.4.1"' "$T/target1/pakem.yaml"
expect_ok "pakem.yaml has no active checks yet" \
  bash -c '! grep -q "^checks:" "$0"' "$T/target1/pakem.yaml"
expect_missing "no CI workflow without --ci" \
  "$T/target1/.github/workflows/pakem-check.yml"
expect_missing "no PR template without --pr-template" \
  "$T/target1/.github/PULL_REQUEST_TEMPLATE.md"

# Checker exit 2 before checks are filled in.
expect_exit 2 "checker exit 2 with empty checks" \
  bash "$T/target1/scripts/pakem-check.sh" "$T/target1"

# Fill in one trivial check, checker goes green.
printf '\nchecks:\n  test: "true"\n' >> "$T/target1/pakem.yaml"
expect_exit 0 "checker exit 0 after checks filled with test: true" \
  bash "$T/target1/scripts/pakem-check.sh" "$T/target1"

# Reinstall without --force keeps the filled-in pakem.yaml.
BEFORE="$(sha256sum "$T/target1/pakem.yaml" | cut -d' ' -f1)"
expect_exit 0 "reinstall without --force" \
  bash "$INSTALL" --source "$SOURCE_DIR" "$T/target1"
AFTER="$(sha256sum "$T/target1/pakem.yaml" | cut -d' ' -f1)"
if [ "$BEFORE" = "$AFTER" ]; then
  ok "reinstall without --force kept pakem.yaml"
else
  not_ok "reinstall without --force overwrote pakem.yaml"
fi
expect_exit 0 "checker still green after kept pakem.yaml" \
  bash "$T/target1/scripts/pakem-check.sh" "$T/target1"

# Reinstall with --force restores the template.
expect_exit 0 "reinstall with --force" \
  bash "$INSTALL" --source "$SOURCE_DIR" --force "$T/target1"
expect_ok "pakem.yaml back to template after --force" \
  bash -c '! grep -q "^checks:" "$0"' "$T/target1/pakem.yaml"
expect_exit 2 "checker exit 2 again after --force reset" \
  bash "$T/target1/scripts/pakem-check.sh" "$T/target1"

# --ci and --pr-template land in the right paths, and are kept on reinstall.
expect_exit 0 "install with --ci --pr-template" \
  bash "$INSTALL" --source "$SOURCE_DIR" --ci --pr-template "$T/target2"
expect_ok "CI workflow landed" \
  test -f "$T/target2/.github/workflows/pakem-check.yml"
expect_ok "PR template landed" \
  test -f "$T/target2/.github/PULL_REQUEST_TEMPLATE.md"
expect_exit 2 "checker exit 2 on the --ci target" \
  bash "$T/target2/scripts/pakem-check.sh" "$T/target2"
WF_BEFORE="$(sha256sum "$T/target2/.github/workflows/pakem-check.yml" | cut -d' ' -f1)"
expect_exit 0 "reinstall --ci without --force" \
  bash "$INSTALL" --source "$SOURCE_DIR" --ci --pr-template "$T/target2"
WF_AFTER="$(sha256sum "$T/target2/.github/workflows/pakem-check.yml" | cut -d' ' -f1)"
if [ "$WF_BEFORE" = "$WF_AFTER" ]; then
  ok "reinstall without --force kept the workflow"
else
  not_ok "reinstall without --force overwrote the workflow"
fi

# Tarball mode from a local tarball, GitHub layout (top dir pakem-2.4.1/).
mkdir -p "$T/tar-src/pakem-2.4.1"
cp -r "$SOURCE_DIR/scripts" "$T/tar-src/pakem-2.4.1/scripts"
cp -r "$SOURCE_DIR/templates" "$T/tar-src/pakem-2.4.1/templates"
tar -czf "$T/pakem-2.4.1.tar.gz" -C "$T/tar-src" "pakem-2.4.1"
expect_exit 0 "install from a local tarball path" \
  env PAKEM_TARBALL_URL="$T/pakem-2.4.1.tar.gz" bash "$INSTALL" "$T/target3"
expect_ok "checker landed from tarball" \
  test -x "$T/target3/scripts/pakem-check.sh"
expect_exit 2 "checker exit 2 on the tarball target" \
  bash "$T/target3/scripts/pakem-check.sh" "$T/target3"
expect_exit 0 "install from a file:// tarball URL" \
  env PAKEM_TARBALL_URL="file://$T/pakem-2.4.1.tar.gz" bash "$INSTALL" "$T/target4"
expect_exit 2 "checker exit 2 on the file:// target" \
  bash "$T/target4/scripts/pakem-check.sh" "$T/target4"

# Auto-detect local mode: install.sh run from a checkout that holds the
# checker next to it, no --source, no --download.
mkdir -p "$T/fake-checkout/scripts" "$T/fake-checkout/templates"
cp "$SOURCE_DIR/scripts/pakem-check.sh" "$T/fake-checkout/scripts/pakem-check.sh"
cp "$SOURCE_DIR/scripts/launch-check.py" "$T/fake-checkout/scripts/launch-check.py"
cp -r "$SOURCE_DIR/templates" "$T/fake-checkout/templates"
cp "$INSTALL" "$T/fake-checkout/scripts/install.sh"
(cd "$T/fake-checkout" && bash scripts/install.sh "$T/target5" >"$T/logs/autodetect.log" 2>&1)
if [ $? -eq 0 ] && [ -x "$T/target5/scripts/pakem-check.sh" ]; then
  ok "auto-detect local mode from a checkout"
else
  not_ok "auto-detect local mode from a checkout (log: $T/logs/autodetect.log)"
fi
expect_exit 2 "checker exit 2 on the auto-detect target" \
  bash "$T/target5/scripts/pakem-check.sh" "$T/target5"

# Installing into the source dir itself is refused.
expect_exit 1 "install refuses target == source dir" \
  bash "$INSTALL" --source "$SOURCE_DIR" "$SOURCE_DIR"
if [ -e "$SOURCE_DIR/pakem.yaml" ]; then
  not_ok "refused install still wrote pakem.yaml into the source dir"
fi

# SKILL.md frontmatter.
expect_ok "SKILL.md starts with a frontmatter fence" \
  bash -c 'test "$(head -n 1 "$0")" = "---"' "$ROOT/SKILL.md"
expect_ok "SKILL.md frontmatter has a name" \
  grep -q '^name: pakem$' "$ROOT/SKILL.md"
expect_ok "SKILL.md frontmatter has a description" \
  grep -q '^description: ' "$ROOT/SKILL.md"
expect_ok "SKILL.md frontmatter closes" \
  bash -c 'test "$(sed -n "2,10p" "$0" | grep -c "^---$")" -ge 1' "$ROOT/SKILL.md"

# Every path in llms.txt exists in the repo tree.
MISSING=0
while IFS= read -r line; do
  case "$line" in
    ''|'#'*) continue ;;
  esac
  path="${line#*\(}"
  path="${path%%\)*}"
  case "$path" in
    /*|http*) continue ;;
  esac
  if [ ! -e "$REPO_DIR/$path" ]; then
    echo "llms.txt path missing: $path" >&2
    MISSING=1
  fi
done < "$ROOT/llms.txt"
if [ "$MISSING" -eq 0 ]; then
  ok "every path in llms.txt exists in the repo tree"
else
  not_ok "some path in llms.txt is missing (see above)"
fi

echo "---"
echo "test-install: $PASS passed, $FAIL failed"
if [ "$FAIL" -ne 0 ]; then
  exit 1
fi
