#!/usr/bin/env bash
#
# The Java port, as conformance/run.sh drives every port:
#
#   run.sh build              compiles the port
#   run.sh <mode> <output>    writes the port's answers for <mode>
#
# The port is JAVA_PORT, or the sibling directory. The java of JAVA_HOME, or the one on the path,
# is the host: its Unicode version is the one judged. The port compiles for Java 21 on any JDK. Its
# class path is the one its build resolves: the port's classes and ltr8-unicode-units, which it
# depends on.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFORMANCE="$(cd "$HERE/../.." && pwd)"
PORT="${JAVA_PORT:-$CONFORMANCE/../../ltr8-unicode-identifier-java}"
JAVA="${JAVA_HOME:+$JAVA_HOME/bin/}java"

# The port's runtime class path, as Gradle resolves it, so that its dependency is on it.
classpath() {
  local init
  init="$(mktemp)"
  cat > "$init" <<'GRADLE'
allprojects {
  afterEvaluate {
    tasks.register("conformanceClasspath") {
      doLast { println("CLASSPATH=" + project.sourceSets.main.runtimeClasspath.asPath) }
    }
  }
}
GRADLE
  (cd "$PORT" && ./gradlew --quiet --no-daemon -I "$init" conformanceClasspath) | sed -n 's/^CLASSPATH=//p'
  rm -f "$init"
}

if [ "$1" = "build" ]; then
  (cd "$PORT" && ./gradlew --quiet --no-daemon classes)
  exit 0
fi

CP="$(classpath)"
if [ -z "$CP" ]; then
  echo "java: no class path from the build of $PORT" >&2
  exit 2
fi

if [ "$1" = "parser" ]; then
  # A port with no parser of identifiers says so, in place of its answers.
  if [ -f "$PORT/build/classes/java/main/io/ltr8/unicode/identifier/IdentifierParser.class" ]; then
    "$JAVA" -cp "$CP" "$HERE/ParserDriver.java" \
      "$2" "$CONFORMANCE/corpus.txt" "$CONFORMANCE/lengths.json"
  else
    echo none > "$2"
  fi
else
  "$JAVA" -cp "$CP" "$HERE/Driver.java" \
    "$1" "$2" "$CONFORMANCE/corpus.txt" "$CONFORMANCE/declarations.json"
fi
