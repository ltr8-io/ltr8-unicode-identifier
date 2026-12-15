#!/usr/bin/env bash
#
# The Rust port, as conformance/run.sh drives every port:
#
#   run.sh build              builds the driver against the port
#   run.sh <mode> <output>    writes the port's answers for <mode>
#
# The port is RUST_PORT, or the sibling directory. The port's own tables are the host, so its
# Unicode version is the newest it carries, whatever the compiler. The cargo on the path builds it.
# The driver is built in the port's target/, from a manifest written there, so that nothing is
# written here and the port's path is the one given.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFORMANCE="$(cd "$HERE/../.." && pwd)"
PORT="$(cd "${RUST_PORT:-$CONFORMANCE/../../ltr8-unicode-identifier-rust}" && pwd)"
BUILD="$PORT/target/conformance-driver"
# The port's path as a TOML string: a backslash and a quotation mark escaped.
TOML_PORT="${PORT//\\/\\\\}"
TOML_PORT="${TOML_PORT//\"/\\\"}"

if [ "$1" = "build" ]; then
  mkdir -p "$BUILD/src"
  cp "$HERE/main.rs" "$BUILD/src/main.rs"
  # A workspace of its own, so that the port's manifest above it is not taken for its root.
  cat > "$BUILD/Cargo.toml" <<MANIFEST
[package]
name = "driver"
version = "0.0.0"
edition = "2024"
publish = false

[dependencies]
ltr8-unicode-identifier = { path = "$TOML_PORT" }
# The version the port's own lock holds, since this manifest has no lock of its own.
unicode-normalization = "=0.1.26"

[workspace]
MANIFEST
  (cd "$BUILD" && cargo build --release --quiet)
else
  "$BUILD/target/release/driver" "$1" "$2" "$CONFORMANCE/corpus.txt" \
    "$CONFORMANCE/declarations.json" "$CONFORMANCE/lengths.json"
fi
