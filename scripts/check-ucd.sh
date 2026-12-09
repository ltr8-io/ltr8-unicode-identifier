#!/usr/bin/env bash
#
# Holds every copy of the Unicode data files to ucd/ here, file for file and byte for byte: the
# Java port's own, and the one the TypeScript port fetches. A port that reads ucd/ from a pinned
# commit of this repository has no copy, and is not checked.
#
# The ports are the sibling directories, or JAVA_PORT and TYPESCRIPT_PORT.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
JAVA_PORT="${JAVA_PORT:-$ROOT/../ltr8-unicode-identifier-java}"
TYPESCRIPT_PORT="${TYPESCRIPT_PORT:-$ROOT/../ltr8-unicode-identifier-typescript}"
CARRIED="src/tables/resources/io/ltr8/unicode/identifier/ucd"

failed=0
check() {
  local name="$1" copy="$2"
  if [ ! -d "$copy" ]; then
    echo "$name: no copy at $copy, not checked"
    return
  fi
  if diff -r "$ROOT/ucd" "$copy" >/dev/null; then
    echo "$name: its copy is ucd/"
  else
    echo "$name: its copy differs from ucd/:"
    diff -rq "$ROOT/ucd" "$copy" | sed 's/^/  /' || true
    failed=1
  fi
}

check "java" "$JAVA_PORT/$CARRIED"
check "typescript (the Java it pins)" "$TYPESCRIPT_PORT/.references/ltr8-unicode-identifier-java/$CARRIED"
exit "$failed"
