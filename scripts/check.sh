#!/usr/bin/env bash
# Run the hardware and mechanical checks. Same entry point as CI.
#
#   scripts/check.sh              everything
#   scripts/check.sh hardware     ERC, forge gates, golden netlist tests
#   scripts/check.sh mechanical   parametric reference model tests
#
# forge's schematic gates run ERC (SCH-ERC) and assert the exported netlist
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
  local captured=0

  for proj in hardware/main hardware/half-b hardware/hinge-flex hardware/antenna-relay; do
    local sch="$proj/$(basename "$proj").kicad_sch"
    if [[ ! -f "$sch" ]]; then
      echo "skip: $proj (not captured yet)"
      continue
    fi
    captured=$((captured + 1))

    echo "gate: $proj"
    # The sch stage runs KiCad's ERC (SCH-ERC) and the golden netlist
    # (SCH-GOLDEN). Both refuse anything wrong but tolerate what partial
    # capture looks like: a net whose other end is on a sheet not drawn yet.
    # FAB-ERC and FAB-GOLDEN refuse that too, at --stage fab.
    "${run[@]}" kforge gate --stage sch --repo . --sch "$sch" || fail=1
  done

  if [[ "$captured" == 0 ]]; then
    echo "note: no schematics captured yet, so no board was checked against the golden netlist"
  fi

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
  # The print case again as its MJF variant (params.PROCESS): the tests that
  # hold for both processes, and the variant's own.
  echo "tests: print case, MJF variant"
  DYADINK_PROCESS=mjf uv run --quiet --only-group mechanical python -m pytest -q \
    mechanical/reference/tests/test_case.py \
    mechanical/reference/tests/test_case_st5a.py \
    mechanical/reference/tests/test_case_mjf.py || fail=1
  # And as its resin variant for JLC3DP, which takes MJF's geometry.
  echo "tests: print case, SLA variant"
  DYADINK_PROCESS=sla uv run --quiet --only-group mechanical python -m pytest -q \
    mechanical/reference/tests/test_case.py \
    mechanical/reference/tests/test_case_st5a.py \
    mechanical/reference/tests/test_case_mjf.py \
    mechanical/reference/tests/test_case_sla.py || fail=1
  # And as the frames variant (params.COVERS), for each process: the tests
  # that hold for every variant, and the frames' own.
  echo "tests: print case, frames variant"
  DYADINK_COVERS=frame uv run --quiet --only-group mechanical python -m pytest -q \
    mechanical/reference/tests/test_case.py \
    mechanical/reference/tests/test_case_st5a.py \
    mechanical/reference/tests/test_cover_glass.py \
    mechanical/reference/tests/test_case_frame.py || fail=1
  echo "tests: print case, frames variant, FDM recess"
  DYADINK_COVERS=frame-recess uv run --quiet --only-group mechanical python -m pytest -q \
    mechanical/reference/tests/test_case_frame.py || fail=1
  echo "tests: print case, frames variant, MJF"
  DYADINK_PROCESS=mjf DYADINK_COVERS=frame uv run --quiet --only-group mechanical python -m pytest -q \
    mechanical/reference/tests/test_case_mjf.py \
    mechanical/reference/tests/test_case_frame.py || fail=1
  # And on the small pin hinge (params.HINGE), for both frames variants.
  echo "tests: print case, frames variant, small hinge"
  DYADINK_COVERS=frame DYADINK_HINGE=small uv run --quiet --only-group mechanical python -m pytest -q \
    mechanical/reference/tests/test_case.py \
    mechanical/reference/tests/test_cover_glass.py \
    mechanical/reference/tests/test_case_frame.py \
    mechanical/reference/tests/test_case_small_hinge.py || fail=1
  echo "tests: print case, frames variant, FDM recess, small hinge"
  DYADINK_COVERS=frame-recess DYADINK_HINGE=small uv run --quiet --only-group mechanical python -m pytest -q \
    mechanical/reference/tests/test_case_frame.py \
    mechanical/reference/tests/test_case_small_hinge.py || fail=1
}

[[ "$scope" == all || "$scope" == hardware ]] && check_hardware
[[ "$scope" == all || "$scope" == mechanical ]] && check_mechanical

exit $fail
