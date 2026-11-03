#!/usr/bin/env bash
# Build each board's SKiDL circuit and render its schematic.
# The .kicad_sch files under hardware/<board>/ are generated: change the
# circuit in hardware/circuits/ and re-run this, never edit the sheets.
set -euo pipefail
cd "$(dirname "$0")/.."
build=hardware/build
# Where the rendered sheets go: hardware/<board>/ unless a test points it at
# a scratch directory to compare against what is committed.
out="${CAPTURE_OUT:-hardware}"
mkdir -p "$build"
run=(uv run --quiet --only-group hardware)
for board in main half-b hinge-flex antenna-relay; do
  echo "capture: $board"
  # SKiDL writes logs into the working directory, so run it inside build/.
  ( cd "$build" && "${run[@]}" python ../circuits/board.py "$board" "$board.net" ) \
    2> >(grep -vE "fp-lib-table|SyntaxWarning|split_unquoted|_SYMBOL_DIR environment" >&2)
  mkdir -p "$out/$board"
  # Clear this board's previous output so a renamed sheet leaves nothing stale.
  # Only files the renderer marked as generated; anything else is left alone.
  grep -lE "Drawn by k?forge sch render" "$out/$board"/*.kicad_sch 2>/dev/null | xargs rm -f || true
  "${run[@]}" kforge sch render --netlist "$build/$board.net" --out "$out/$board" \
    --name "$board" --sym-lib "dyadink=hardware/lib/dyadink.kicad_sym"
done
