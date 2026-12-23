#!/usr/bin/env bash
# Check the Rev B component envelopes against the routed boards. Use
# --write to refresh after reviewing a PCB or component model change.
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  ''|--write) ;;
  *) echo "usage: bash scripts/revb-parts.sh [--write]" >&2; exit 2 ;;
esac
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
for board in main half-b; do
  uv run --locked --only-group hardware kforge board step \
    --pcb "hardware/$board/$board.kicad_pcb" --out "$scratch/$board.step"
done
# Includes kforge's U1 antenna plug. No mated battery plug or leads in
# the STEP. Check those separately against the cutout and cell.
DYADINK_REV=B uv run --locked --only-group mechanical python - "$scratch" "${1:-}" <<'PY'
import json
import sys
from pathlib import Path

ref = Path("mechanical/reference")
sys.path.insert(0, str(ref))
from board_parts import BOARDS, boxes

out = ref / "revb_parts.json"
data = {h: boxes(h, Path(sys.argv[1]) / f"{name}.step") for h, name in BOARDS.items()}
if sys.argv[2] == "--write":
    out.write_text(json.dumps(data, indent=0) + "\n")
if json.loads(out.read_text()) != data:
    sys.exit("Rev B STEP differs from revb_parts.json. Review before refreshing.")
print("Verified Rev B: " + ", ".join(f"{h} {len(rows)} boxes" for h, rows in data.items()))
PY
