#!/usr/bin/env bash
# Run the hardware and mechanical checks. Same entry point as CI.
#
#   scripts/check.sh              everything
#   scripts/check.sh hardware     ERC, kforge gates, golden netlist tests
#   scripts/check.sh mechanical   parametric reference model tests
#
# kforge's schematic gates run ERC (SCH-ERC) and assert the exported netlist
# against hardware/tests/golden-netlist.yaml (SCH-GOLDEN), because ERC passing
# proves a net exists, not that the right pins are on it. The hardware pytest
# run asserts the golden file against itself, and checks the committed
# schematics are what the circuits in hardware/circuits/ render to.
set -euo pipefail
cd "$(dirname "$0")/.."

scope="${1:-all}"
case "$scope" in
  all | hardware | mechanical) ;;
  *) echo "usage: $0 [all|hardware|mechanical]" >&2; exit 2 ;;
esac

fail=0

check_hardware() {
  # --only-group keeps build123d out: this half runs in the KiCad container.
  local run=(uv run --quiet --only-group hardware)

  for board in $(cat scripts/schematics.txt); do
    local proj="hardware/$board"
    local sch="$proj/$(basename "$proj").kicad_sch"
    if [[ ! -f "$sch" ]]; then
      echo "missing schematic: $sch" >&2
      fail=1
      continue
    fi

    echo "gate: $proj"
    # The sch stage runs KiCad's ERC (SCH-ERC) and the golden netlist
    # (SCH-GOLDEN). Both refuse anything wrong but tolerate what partial
    # capture looks like: a net whose other end is on a sheet not drawn yet.
    # FAB-ERC and FAB-GOLDEN refuse that too, at --stage fab.
    "${run[@]}" kforge gate --stage sch --repo . --sch "$sch" || fail=1
  done

  [[ -s scripts/schematics.txt ]] || fail=1

  echo "tests: golden netlist"
  "${run[@]}" python -m pytest -q hardware/tests || fail=1
}

check_mechanical() {
  if [[ ! -d mechanical/reference/tests ]]; then
    echo "skip: mechanical reference model (no tests yet)"
    return
  fi
  echo "tests: mechanical reference model"
  uv run --quiet --only-group mechanical python -m pytest -q mechanical/reference/tests || fail=1
  # Rev B's halves and boards (params.REV): the tests of the model that
  # apply to both board revisions, followed by the two-part Rev B fit checks.
  echo "tests: Rev B"
  DYADINK_REV=B uv run --quiet --only-group mechanical python -m pytest -q \
    mechanical/reference/tests/test_boards.py \
    mechanical/reference/tests/test_cover_display_fpc.py \
    mechanical/reference/tests/test_exports.py \
    mechanical/reference/tests/test_fpc.py \
    mechanical/reference/tests/test_hinge_flex.py \
    mechanical/reference/tests/test_layout.py \
    mechanical/reference/tests/test_placeholders.py \
    mechanical/reference/tests/test_revb.py || fail=1
  DYADINK_REV=B uv run --quiet --only-group mechanical python mechanical/reference/check_revb.py || fail=1
}

[[ "$scope" == all || "$scope" == hardware ]] && check_hardware
[[ "$scope" == all || "$scope" == mechanical ]] && check_mechanical

exit $fail
