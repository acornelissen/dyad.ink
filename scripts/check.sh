#!/usr/bin/env bash
# Run the hardware and mechanical checks. Same entry point as CI.
#
#   scripts/check.sh              everything
#   scripts/check.sh hardware     ERC, forge gates, golden netlist tests
#   scripts/check.sh mechanical   parametric reference model tests
#
# Two things run here that ERC cannot do. forge's SCH-GOLDEN asserts the
# exported netlist against hardware/tests/golden-netlist.yaml, because ERC
# passing proves a net exists, not that the right pins are on it. The hardware
# pytest run asserts the golden file against itself, so an authoring mistake
# in it surfaces before any sheet is drawn.
set -euo pipefail
cd "$(dirname "$0")/.."

scope="${1:-all}"
case "$scope" in
  all | hardware | mechanical) ;;
  *) echo "usage: $0 [all|hardware|mechanical]" >&2; exit 2 ;;
esac

# macOS installs nothing on PATH; mise.toml sets KICAD_CLI to the binary inside
# KiCad.app. The CI container has it on PATH.
KICAD_CLI="${KICAD_CLI:-kicad-cli}"

fail=0

check_hardware() {
  # --only-group keeps build123d out: this half runs in the KiCad container.
  local run=(uv run --quiet --only-group hardware)
  local captured=0

  for proj in hardware/main hardware/half-b hardware/hinge-flex; do
    local sch="$proj/$(basename "$proj").kicad_sch"
    if [[ ! -f "$sch" ]]; then
      echo "skip: $proj (not captured yet)"
      continue
    fi
    captured=$((captured + 1))

    echo "erc: $proj"
    # forge has no ERC gate, so this stays a direct kicad-cli call. The exit
    # status is taken from kicad-cli itself, never from a pipe: filtering the
    # macOS fontconfig chatter through grep would report a clean ERC with no
    # other output as a failure, since grep exits 1 when it prints nothing.
    local log="/tmp/erc-$(basename "$proj").log"
    "$KICAD_CLI" sch erc --exit-code-violations -o "/tmp/erc-$(basename "$proj").rpt" \
      "$sch" >"$log" 2>&1 || fail=1
    grep -vi fontconfig "$log" || true

    echo "gate: $proj"
    # SCH-GOLDEN exports its own netlist, so nothing is exported here first.
    # It refuses wrong connections but tolerates nets not captured yet;
    # FAB-GOLDEN demands completeness, and only at --stage fab.
    "${run[@]}" forge gate --stage sch --repo . --sch "$sch" || fail=1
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
}

[[ "$scope" == all || "$scope" == hardware ]] && check_hardware
[[ "$scope" == all || "$scope" == mechanical ]] && check_mechanical

exit $fail
