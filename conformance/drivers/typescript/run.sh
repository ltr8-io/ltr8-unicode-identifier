#!/usr/bin/env bash
#
# The TypeScript port, as conformance/run.sh drives every port:
#
#   run.sh build              builds the port
#   run.sh <mode> <output>    writes the port's answers for <mode>
#
# The port is TYPESCRIPT_PORT, or the sibling directory. The node on the path is the host: its
# Unicode version is the one judged.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFORMANCE="$(cd "$HERE/../.." && pwd)"
PORT="${TYPESCRIPT_PORT:-$CONFORMANCE/../../ltr8-unicode-identifier-typescript}"

if [ ! -d "$PORT/node_modules" ]; then
  echo "typescript: $PORT has no node_modules: run npm ci there" >&2
  exit 2
fi

if [ "$1" = "build" ]; then
  (cd "$PORT" && npm run --silent build >/dev/null)
else
  node "$HERE/driver.mjs" "$PORT" "$1" "$2" "$CONFORMANCE/corpus.txt" "$CONFORMANCE/declarations.json" \
    "$CONFORMANCE/lengths.json"
fi
