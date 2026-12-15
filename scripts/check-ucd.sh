#!/usr/bin/env bash
#
# Holds ucd/ to its own account, and every port to a commit of it.
#
# A port carries no copy of the data files: its scripts/fetch-references.sh fetches this repository
# at a pinned commit and reads ucd/ there. So what is checked is:
#
#   - every file under ucd/<version>/ has its row in ucd/SOURCES.txt, and every row its file;
#   - each port's pin is a full SHA and a commit of main here, as the remote has it: a port fetches
#     from the remote, and a commit of no branch can be collected;
#   - what ucd/ holds here that the pin does not is listed. That is not a failure: a port moves its
#     pin when it reads a file the pin lacks.
#
# The ports are the sibling directories, or JAVA_PORT, TYPESCRIPT_PORT, PYTHON_PORT, GO_PORT and
# RUST_PORT.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
JAVA_PORT="${JAVA_PORT:-$ROOT/../ltr8-unicode-identifier-java}"
TYPESCRIPT_PORT="${TYPESCRIPT_PORT:-$ROOT/../ltr8-unicode-identifier-typescript}"
PYTHON_PORT="${PYTHON_PORT:-$ROOT/../ltr8-unicode-identifier-python}"
GO_PORT="${GO_PORT:-$ROOT/../ltr8-unicode-identifier-go}"
RUST_PORT="${RUST_PORT:-$ROOT/../ltr8-unicode-identifier-rust}"
MAIN="refs/remotes/origin/main"

failed=0

listed="$(grep -E '^[0-9]+\.[0-9]+\.[0-9]+/' "$ROOT/ucd/SOURCES.txt" | awk '{print $1}' | sort)"
held="$(cd "$ROOT/ucd" && find . -mindepth 2 -type f | sed 's|^\./||' | sort)"
if [ "$listed" = "$held" ]; then
  echo "ucd: $(echo "$held" | wc -l | tr -d ' ') files, each with its row in SOURCES.txt"
else
  echo "ucd: the files and the rows of SOURCES.txt differ:"
  diff <(echo "$listed") <(echo "$held") |
    sed -e 's/^</  a row with no file:/' -e 's/^>/  a file with no row:/' |
    grep '^  ' || true
  failed=1
fi

check() {
  local name="$1" script="$2/scripts/fetch-references.sh"
  if [ ! -f "$script" ]; then
    echo "$name: no $script"
    failed=1
    return
  fi

  local pins pin
  pins="$(grep -E '^[A-Z_]*PIN="[0-9a-f]{40}"$' "$script" | sed -E 's/.*"([0-9a-f]{40})"/\1/' ||
    true)"
  if [ "$(echo "$pins" | grep -c .)" != 1 ]; then
    echo "$name: $script states no one pin as a full SHA"
    failed=1
    return
  fi
  pin="$pins"

  if ! git -C "$ROOT" merge-base --is-ancestor "$pin" "$MAIN" 2>/dev/null; then
    echo "$name: its pin $pin is no commit of main here: fetch, or the pin is wrong"
    failed=1
    return
  fi

  local behind
  behind="$(git -C "$ROOT" diff --name-status "$pin" "$MAIN" -- ucd)"
  if [ -z "$behind" ]; then
    echo "$name: pins ${pin:0:7}, whose ucd/ is main's"
  else
    echo "$name: pins ${pin:0:7}, since which ucd/ on main has:"
    echo "$behind" | sed 's/^/  /'
  fi
}

check "java" "$JAVA_PORT"
check "typescript" "$TYPESCRIPT_PORT"
check "python" "$PYTHON_PORT"
check "go" "$GO_PORT"
check "rust" "$RUST_PORT"
exit "$failed"
