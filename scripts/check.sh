#!/usr/bin/env bash
# Run every hardware and mechanical check. Same entry point as CI.
set -euo pipefail
cd "$(dirname "$0")/.."

fail=0

for proj in hardware/main hardware/half-b hardware/hinge-flex; do
  sch="$proj/$(basename "$proj").kicad_sch"
  if [[ ! -f "$sch" ]]; then
    echo "skip: $proj (not captured yet)"
    continue
  fi
  echo "erc: $proj"
  kicad-cli sch erc --exit-code-violations "$sch" || fail=1
  echo "netlist: $proj"
  kicad-cli sch export netlist --format kicadxml -o "/tmp/$(basename "$proj").xml" "$sch"
done

echo "netcheck: golden netlist"
python3 -m kicad_forge.netcheck \
  --golden hardware/tests/golden-netlist.yaml \
  --netlist-dir /tmp || fail=1

if [[ -d mechanical/reference/tests ]]; then
  echo "mechanical: reference model tests"
  python3 -m pytest -q mechanical/reference/tests || fail=1
fi

exit $fail
