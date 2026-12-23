"""Verify board_parts.json: every part's footprint and height on each board.

Run with `mise run case:parts`, using the pinned Rev A boards. It reads the STEP
that `kforge board step` writes for each board and records, for each solid
on the component side, its extent in the board view (mm, origin at the
bottom left of the half's outline) and its height above the PCB's
component face. The print case keeps clear of these boxes, and its tests
check it, without the 30 MB of STEP.

Only the component side is recorded: nothing on the panel side reaches
past the stack's 0.3 mm clearance (J1's model was 0.79 mm too deep until
2026-10-20, dip-nj4).
"""

import json
import sys
from pathlib import Path

from build123d import import_step

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model  # noqa: E402
import params as p  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BOARDS = {"A": "main", "B": "half-b"}
OUT = Path(__file__).resolve().parent / "board_parts.json"


def boxes(half, step_path):
    solids = import_step(step_path).solids()
    # The PCB is the solid with the largest footprint.
    pcb = max(solids, key=lambda s: s.bounding_box().size.X * s.bounding_box().size.Y)
    pb = pcb.bounding_box()
    want = model.board_outline(half).bounding_box()
    dx, dy = want.min.X - pb.min.X, want.min.Y - pb.min.Y
    # KiCad's STEP board body leaves out the copper and mask (0.71 of the
    # 0.8 mm), but parts sit on the 0.8 mm surface: measure from that.
    face = pb.min.Z + p.STACK_HALF_A_MODULE["pcb"]
    out = []
    for solid in solids:
        if solid is pcb:
            continue
        b = solid.bounding_box()
        if b.max.Z <= face + 1e-6:
            continue
        out.append([round(v, 2) for v in (b.min.X + dx, b.max.X + dx, b.min.Y + dy, b.max.Y + dy, b.max.Z - face)])
    return sorted(out)


def verify(data, saved):
    expected = json.loads(saved.read_text())
    for half, name in BOARDS.items():
        if data[half] != expected[half]:
            raise ValueError(f"{name}: STEP differs from the Rev A capture. Review before changing either case.")


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    data = {half: boxes(half, directory / f"{name}.step") for half, name in BOARDS.items()}
    verify(data, OUT)
    print("Verified Rev A: " + ", ".join(f"{h} {len(v)} boxes" for h, v in data.items()))
