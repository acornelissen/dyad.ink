#!/usr/bin/env bash
# The board models corrected after rev-a.2 in dip-hkf produced the saved boxes.
set -euo pipefail
cd "$(dirname "$0")/.."
source_commit=25ba6f07b4fc13539348ac79ad1966a46944d92d
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git archive "$source_commit" hardware | tar -x -C "$scratch"
for board in main half-b; do
  uv run --locked --only-group hardware kforge board step --no-plugs \
    --pcb "$scratch/hardware/$board/$board.kicad_pcb" --out "$scratch/$board.step"
done
DYADINK_REV=A uv run --locked --only-group mechanical python mechanical/reference/board_parts.py "$scratch"
