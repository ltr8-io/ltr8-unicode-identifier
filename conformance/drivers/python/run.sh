#!/usr/bin/env bash
#
# The Python port, as conformance/run.sh drives every port:
#
#   run.sh build              checks that the port can be imported
#   run.sh <mode> <output>    writes the port's answers for <mode>
#
# The port is PYTHON_PORT, or the sibling directory. The python of PYTHON, or the one on the path,
# is the host: its Unicode version, unicodedata's, is the one judged.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFORMANCE="$(cd "$HERE/../.." && pwd)"
PORT="${PYTHON_PORT:-$CONFORMANCE/../../ltr8-unicode-identifier-python}"
PYTHON="${PYTHON:-python3}"
# Nothing is written beside the port or here: the driver writes the output file alone.
export PYTHONDONTWRITEBYTECODE=1

if [ ! -d "$PORT/src/ltr8/unicode_identifier" ]; then
  echo "python: $PORT is no checkout of the port" >&2
  exit 2
fi

if [ "$1" = "build" ]; then
  "$PYTHON" -I -B -c 'import sys; sys.path.insert(0, sys.argv[1]); import ltr8.unicode_identifier' \
    "$PORT/src"
else
  "$PYTHON" -I -B "$HERE/driver.py" "$PORT" "$1" "$2" "$CONFORMANCE/corpus.txt" \
    "$CONFORMANCE/declarations.json" "$CONFORMANCE/lengths.json"
fi
