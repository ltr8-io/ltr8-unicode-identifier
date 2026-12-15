#!/usr/bin/env bash
#
# The Go port, as conformance/run.sh drives every port:
#
#   run.sh build              builds the driver against the port
#   run.sh <mode> <output>    writes the port's answers for <mode>
#
# The port is GO_PORT, or the sibling directory. The go on the path, and GOTOOLCHAIN, are the host:
# the Unicode version of the Go's standard library is the one judged, and so is the version of
# golang.org/x/text/unicode/norm that the build chooses by it. The driver is built in a directory
# of its own under the temporary directory, which names the port by a replace, so that the port is
# read as it stands in its working tree and nothing is written there or here.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFORMANCE="$(cd "$HERE/../.." && pwd)"
PORT="$(cd "${GO_PORT:-$CONFORMANCE/../../ltr8-unicode-identifier-go}" && pwd)"
BUILD="${TMPDIR:-/tmp}/ltr8-unicode-identifier-go-conformance-driver"
BUILD="${BUILD//\/\//\/}"
# A module of the family is never asked of a proxy.
export GOPRIVATE="github.com/ltr8-io/*"

if [ "$1" = "build" ]; then
  rm -rf "$BUILD"
  mkdir -p "$BUILD"
  cp "$HERE/main.go" "$BUILD/main.go"
  (
    cd "$BUILD"
    go mod init driver >/dev/null 2>&1
    go mod edit -require=github.com/ltr8-io/ltr8-unicode-identifier-go@v0.0.0 \
      -replace=github.com/ltr8-io/ltr8-unicode-identifier-go="$PORT"
    # The versions the port's own lock holds, since this module has no lock of its own.
    cp "$PORT/go.sum" go.sum
    GOFLAGS=-mod=mod go build -o driver .
  )
else
  "$BUILD/driver" "$1" "$2" "$CONFORMANCE/corpus.txt" "$CONFORMANCE/declarations.json" \
    "$CONFORMANCE/lengths.json"
fi
