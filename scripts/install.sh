#!/usr/bin/env bash
# install.sh - install Pakem into a project.
#
# Usage:
#   bash install.sh [--source DIR] [--download] [--ci] [--pr-template] [--force] [target-dir]
#
# What it copies into the target dir:
#   scripts/pakem-check.sh, scripts/launch-check.py (the checker, same paths
#   the CI workflow uses)
#   pakem.yaml, pinned to the installed version, checks left for the project
#   .github/workflows/pakem-check.yml (only with --ci)
#   .github/PULL_REQUEST_TEMPLATE.md (only with --pr-template)
#
# Where the files come from, in order:
#   1. --source DIR, or PAKEM_SOURCE_DIR: a local Pakem checkout.
#   2. The checkout this script lives in, when scripts/pakem-check.sh sits
#      next to it (running bash scripts/install.sh from a Pakem checkout).
#   3. Download: the release tarball from GitHub. PAKEM_TARBALL_URL overrides
#      the URL. A local file path works too, which is how the download path
#      is tested without network.
#   --download forces mode 3.
#
# pakem.yaml, the CI workflow, and the PR template are never overwritten
# without --force: a project may have edited them after install. The two
# checker scripts are Pakem-owned copies and are overwritten on reinstall.
#
# At the end the installer runs the checker in the target and reports its
# exit code as-is. Exit 2 right after install is the expected result: the
# fresh pakem.yaml has no checks yet, the project still has to fill them in.
#
# The only write outside the target dir is a staging dir under TMPDIR,
# removed on exit. The installer never pushes, and never edits anything
# outside the target dir.
#
# Requires: bash, cp, mkdir, mktemp. Download mode also needs curl and tar.
# The checker itself needs python3 with PyYAML; the installer reports the
# checker's complaint when that is missing instead of guessing.

set -u

PAKEM_VERSION="${PAKEM_VERSION:-2.3.1}"
PAKEM_REPO="${PAKEM_REPO:-Urdemonlord/pakem}"
PAKEM_TARBALL_URL="${PAKEM_TARBALL_URL:-https://github.com/${PAKEM_REPO}/archive/refs/tags/v${PAKEM_VERSION}.tar.gz}"

die() {
  echo "install: $*" >&2
  exit 1
}

usage() {
  cat <<'EOF'
Usage: install.sh [--source DIR] [--download] [--ci] [--pr-template] [--force] [target-dir]

Install Pakem into target-dir (default: the current directory).
  --source DIR    copy from a local Pakem checkout instead of downloading
  --download      download the release tarball even when a checkout is present
  --ci            also copy the CI workflow to .github/workflows/
  --pr-template   also copy the PR template to .github/
  --force         overwrite pakem.yaml, the workflow, and the PR template
                  when they already exist

Env overrides: PAKEM_SOURCE_DIR, PAKEM_TARBALL_URL, PAKEM_VERSION, PAKEM_REPO.
EOF
}

SOURCE_DIR="${PAKEM_SOURCE_DIR:-}"
FORCE=0
WITH_CI=0
WITH_PR_TEMPLATE=0
DOWNLOAD=0
TARGET_DIR=""

while [ $# -gt 0 ]; do
  case "$1" in
    --source)
      [ $# -ge 2 ] || die "--source needs a directory"
      SOURCE_DIR="$2"
      shift 2
      ;;
    --source=*)
      SOURCE_DIR="${1#--source=}"
      shift
      ;;
    --download)
      DOWNLOAD=1
      shift
      ;;
    --ci)
      WITH_CI=1
      shift
      ;;
    --pr-template)
      WITH_PR_TEMPLATE=1
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    -*)
      die "unknown option: $1 (see --help)"
      ;;
    *)
      if [ -n "$TARGET_DIR" ]; then
        die "only one target dir is allowed: $TARGET_DIR, $1"
      fi
      TARGET_DIR="$1"
      shift
      ;;
  esac
done

TARGET_DIR="${TARGET_DIR:-.}"
mkdir -p "$TARGET_DIR" || die "cannot create target dir: $TARGET_DIR"
TARGET_DIR="$(cd "$TARGET_DIR" && pwd)" || die "cannot resolve target dir: $TARGET_DIR"

# The checkout this script lives in, when the checker sits next to it.
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)" || die "cannot resolve script dir"
if [ -z "$SOURCE_DIR" ] && [ "$DOWNLOAD" -eq 0 ] && [ -f "$SCRIPT_DIR/pakem-check.sh" ]; then
  SOURCE_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
fi

if [ "$DOWNLOAD" -eq 1 ] || [ -z "$SOURCE_DIR" ]; then
  command -v curl >/dev/null 2>&1 || die "download mode needs curl"
  command -v tar >/dev/null 2>&1 || die "download mode needs tar"
  STAGE="$(mktemp -d "${TMPDIR:-/tmp}/pakem-install.XXXXXX")" || die "cannot create staging dir"
  trap 'rm -rf "$STAGE"' EXIT
  TARBALL="$STAGE/pakem.tar.gz"
  case "$PAKEM_TARBALL_URL" in
    file://*) TARBALL_SRC="${PAKEM_TARBALL_URL#file://}" ;;
    *) TARBALL_SRC="$PAKEM_TARBALL_URL" ;;
  esac
  if [ -f "$TARBALL_SRC" ]; then
    cp "$TARBALL_SRC" "$TARBALL" || die "cannot read tarball: $PAKEM_TARBALL_URL"
  else
    curl -fsSL -o "$TARBALL" "$PAKEM_TARBALL_URL" || die "cannot download tarball: $PAKEM_TARBALL_URL"
  fi
  mkdir -p "$STAGE/unpack" || die "cannot create unpack dir"
  tar -xzf "$TARBALL" -C "$STAGE/unpack" || die "cannot unpack the tarball"
  if [ -f "$STAGE/unpack/scripts/pakem-check.sh" ]; then
    SOURCE_DIR="$STAGE/unpack"
  elif [ -f "$STAGE/unpack/pakem-$PAKEM_VERSION/scripts/pakem-check.sh" ]; then
    SOURCE_DIR="$STAGE/unpack/pakem-$PAKEM_VERSION"
  else
    SUB="$(find "$STAGE/unpack" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
    if [ -n "$SUB" ] && [ -f "$SUB/scripts/pakem-check.sh" ]; then
      SOURCE_DIR="$SUB"
    else
      die "tarball has no scripts/pakem-check.sh at the top level or one level down"
    fi
  fi
else
  [ -d "$SOURCE_DIR" ] || die "source dir does not exist: $SOURCE_DIR"
  SOURCE_DIR="$(cd "$SOURCE_DIR" && pwd)" || die "cannot resolve source dir: $SOURCE_DIR"
fi

if [ "$TARGET_DIR" = "$SOURCE_DIR" ]; then
  die "target dir is the Pakem source dir itself: $TARGET_DIR"
fi

for f in scripts/pakem-check.sh scripts/launch-check.py; do
  [ -f "$SOURCE_DIR/$f" ] || die "source is missing $f: $SOURCE_DIR"
done
if [ "$WITH_CI" -eq 1 ]; then
  [ -f "$SOURCE_DIR/templates/workflows/pakem-check.yml" ] || die "source is missing templates/workflows/pakem-check.yml: $SOURCE_DIR"
fi
if [ "$WITH_PR_TEMPLATE" -eq 1 ]; then
  [ -f "$SOURCE_DIR/templates/PULL_REQUEST_TEMPLATE.md" ] || die "source is missing templates/PULL_REQUEST_TEMPLATE.md: $SOURCE_DIR"
fi

mkdir -p "$TARGET_DIR/scripts" || die "cannot create $TARGET_DIR/scripts"
cp "$SOURCE_DIR/scripts/pakem-check.sh" "$TARGET_DIR/scripts/pakem-check.sh" || die "cannot copy pakem-check.sh"
cp "$SOURCE_DIR/scripts/launch-check.py" "$TARGET_DIR/scripts/launch-check.py" || die "cannot copy launch-check.py"
chmod +x "$TARGET_DIR/scripts/pakem-check.sh"
echo "installed scripts/pakem-check.sh"
echo "installed scripts/launch-check.py"

# A protected file is copied unless it already exists and --force is absent.
# pakem.yaml, the workflow, and the PR template are protected: a project
# may have edited them after install.
install_protected() {
  local src="$1" dest="$2" label="$3"
  if [ -f "$dest" ] && [ "$FORCE" -eq 0 ]; then
    echo "kept existing $label (use --force to overwrite)"
    return 0
  fi
  mkdir -p "$(dirname "$dest")" || die "cannot create $(dirname "$dest")"
  cp "$src" "$dest" || die "cannot copy $label"
  echo "installed $label"
}

if [ -f "$TARGET_DIR/pakem.yaml" ] && [ "$FORCE" -eq 0 ]; then
  echo "kept existing pakem.yaml (use --force to overwrite)"
else
  cat > "$TARGET_DIR/pakem.yaml" <<YAML
# pakem.yaml - Pakem $PAKEM_VERSION. Pin the version, declare the project's own checks.
# Pakem never guesses commands. Fill in the real commands, then run:
#   bash scripts/pakem-check.sh .
pakem:
  version: "$PAKEM_VERSION"
# checks:
#   test: <the project's test command>
#   lint: <the project's linter command>
#   format: <the project's formatter command>
#   build: <the project's build command>
# Uncomment the lines the project needs and fill in the commands.
# At least one check is required. Delete the lines that do not apply.
# For a public web project, add a launch: section with web_root.
# launch:
#   web_root: public
YAML
  echo "installed pakem.yaml (version $PAKEM_VERSION, checks still to fill in)"
fi

if [ "$WITH_CI" -eq 1 ]; then
  install_protected "$SOURCE_DIR/templates/workflows/pakem-check.yml" "$TARGET_DIR/.github/workflows/pakem-check.yml" ".github/workflows/pakem-check.yml"
fi
if [ "$WITH_PR_TEMPLATE" -eq 1 ]; then
  install_protected "$SOURCE_DIR/templates/PULL_REQUEST_TEMPLATE.md" "$TARGET_DIR/.github/PULL_REQUEST_TEMPLATE.md" ".github/PULL_REQUEST_TEMPLATE.md"
fi

echo "---"
echo "verifying: bash $TARGET_DIR/scripts/pakem-check.sh $TARGET_DIR"
bash "$TARGET_DIR/scripts/pakem-check.sh" "$TARGET_DIR"
CHECK_RC=$?
echo "---"
echo "pakem-check exit code: $CHECK_RC"
case "$CHECK_RC" in
  0)
    echo "checker is green."
    ;;
  2)
    echo "exit 2 is the expected result right after install: pakem.yaml has no checks yet."
    echo "Fill in the checks: lines, then run the checker again."
    ;;
  *)
    echo "the checker ran and reported $CHECK_RC. See its output above."
    ;;
esac
echo "installed Pakem $PAKEM_VERSION into $TARGET_DIR"
