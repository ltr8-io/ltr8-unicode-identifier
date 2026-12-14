#!/usr/bin/env bash
#
# The Java port, as conformance/run.sh drives every port:
#
#   run.sh build              compiles the port
#   run.sh <mode> <output>    writes the port's answers for <mode>
#
# The port is JAVA_PORT, or the sibling directory. The java of JAVA_HOME, or the one on the path,
# is the host: its Unicode version is the one judged. The port compiles for Java 21 on any JDK.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFORMANCE="$(cd "$HERE/../.." && pwd)"
PORT="${JAVA_PORT:-$CONFORMANCE/../../ltr8-unicode-identifier-java}"
JAVA="${JAVA_HOME:+$JAVA_HOME/bin/}java"

if [ "$1" = "build" ]; then
  (cd "$PORT" && ./gradlew --quiet classes)
elif [ "$1" = "parser" ]; then
  # A port with no parser of identifiers says so, in place of its answers.
  if [ -f "$PORT/build/classes/java/main/io/ltr8/unicode/identifier/IdentifierParser.class" ]; then
    "$JAVA" -cp "$PORT/build/classes/java/main" "$HERE/ParserDriver.java" \
      "$2" "$CONFORMANCE/corpus.txt" "$CONFORMANCE/lengths.json"
  else
    echo none > "$2"
  fi
else
  "$JAVA" -cp "$PORT/build/classes/java/main" "$HERE/Driver.java" \
    "$1" "$2" "$CONFORMANCE/corpus.txt" "$CONFORMANCE/declarations.json"
fi
