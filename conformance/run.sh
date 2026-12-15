#!/usr/bin/env bash
#
# Asks every port the same questions on hosts of one Unicode version, and compares the answers.
#
#   conformance/run.sh                 every port under drivers/
#   conformance/run.sh java typescript the ports named
#
# It ends 0 where the ports differ as docs/differences.md says they do, and only so, 1 where they
# do not, and 2 where the comparison could not be made: a port that does not build, or hosts
# of different Unicode versions, whose answers are not expected to agree.
#
# Each port's host is chosen by its own driver (drivers/<port>/run.sh): JAVA_HOME for the Java,
# the node on the path for the TypeScript, the go on the path for the Go, and the port's own
# tables, of 18.0, for the Rust. A run on any other version names its ports.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="$HERE/out"
MODES="texts incoherence codepoints parser"

if [ "$#" -gt 0 ]; then
  PORTS=("$@")
else
  PORTS=()
  for driver in "$HERE"/drivers/*/run.sh; do
    PORTS+=("$(basename "$(dirname "$driver")")")
  done
fi

if [ "${#PORTS[@]}" -lt 2 ]; then
  echo "a comparison takes two ports or more" >&2
  exit 2
fi

node "$HERE/corpus.mjs" --check || exit 2

rm -rf "$OUT"
mkdir -p "$OUT"

HOST=""
for port in "${PORTS[@]}"; do
  run="$HERE/drivers/$port/run.sh"
  if [ ! -x "$run" ]; then
    echo "$port: no driver at drivers/$port/run.sh" >&2
    exit 2
  fi
  echo "==> $port: building"
  "$run" build || exit 2
  "$run" version "$OUT/$port-version.out" || exit 2
  version="$(cat "$OUT/$port-version.out")"
  echo "==> $port: its host carries Unicode $version"
  if [ -n "$HOST" ] && [ "$version" != "$HOST" ]; then
    echo "the hosts carry different Unicode versions, $HOST and $version: choose hosts of one version" >&2
    exit 2
  fi
  HOST="$version"
done

for port in "${PORTS[@]}"; do
  for mode in $MODES; do
    echo "==> $port: $mode"
    "$HERE/drivers/$port/run.sh" "$mode" "$OUT/$port-$mode.out" || exit 2
  done
done

node "$HERE/compare.mjs" "$HOST" "$OUT" "${PORTS[@]}"
