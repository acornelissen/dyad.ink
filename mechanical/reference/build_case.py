"""Write the Rev A print case into mechanical/exports/case (dip-3jm).

Run with `mise run case`. The files are build output for the printer and
are not committed: regenerate them after a change. Each STL is turned the
way it prints on the H2D, flat face on the bed:

- tray-a.stl, tray-b.stl: outer face down. Support under the barrel only.
- bezel-a.stl, bezel-b.stl: floor down, rim up. No support.
- lip-<height>.stl: one grip lip strip per height, flat side down.
- jig-<n>-<cut>.stl: one scoring bar per cut of the clear sheet, upside
  down so the hook prints on top. No support.

case-closed.step is the closed book with both boards and panels, for a look
in Fusion. inner-cover.dxf (cut two, 0.6 mm picture-frame acrylic) and
cover-window.dxf (the same sheet) are the clear sheet parts.
"""

from pathlib import Path

from build123d import Axis, Compound, ExportDXF, Location, export_step, export_stl

import case
import model
import params as p

OUT = Path(__file__).resolve().parents[1] / "exports" / "case"
STEP_TIMESTAMP = "2026-01-01T00:00:00"


def on_bed(shape):
    """Move a solid so its lowest point is on z = 0."""
    return shape.moved(Location((0, 0, -shape.bounding_box().min.Z)))


def print_piece(half, name):
    """A tray or bezel as it goes on the bed: as it lies in the open book.

    Half A's local frame is mirrored (model.panel_x_to_local), so its pieces
    are turned about the hinge first; printed in the local frame they would
    come out as their mirror image.
    """
    shape = case.tray(half) if name == "tray" else case.bezel(half)
    if half == "A":
        shape = case.place_a(shape, 180)
    return on_bed(shape)


def closed_book():
    solids = []
    for half in ("A", "B"):
        pieces = [case.tray(half), case.bezel(half), case.board_slab(half), model.panel(half)]
        for piece in pieces:
            placed = case.place_a(piece, 0) if half == "A" else piece
            placed.label = piece.label or f"board {half}"
            solids.append(placed)
    return Compound(children=solids, label="diptynch print case, closed")


def write_dxf(face, path):
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(face, layer="OUTLINE")
    dxf.write(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for half in ("A", "B"):
        for name in ("tray", "bezel"):
            export_stl(print_piece(half, name), OUT / f"{name}-{half.lower()}.stl", tolerance=0.01, angular_tolerance=0.1)
    for height in p.LIP_VARIANTS:
        export_stl(case.lip_strip(height), OUT / f"lip-{height:g}.stl", tolerance=0.01, angular_tolerance=0.1)
    for name, width, line in case.scoring_bars():
        bar = on_bed(case.scoring_bar(width, line).rotate(Axis.Y, 180))
        export_stl(bar, OUT / f"jig-{name}.stl", tolerance=0.01, angular_tolerance=0.1)
    write_dxf(case.cover_outline(), OUT / "inner-cover.dxf")
    write_dxf(case.window_outline(), OUT / "cover-window.dxf")
    export_step(closed_book(), OUT / "case-closed.step", timestamp=STEP_TIMESTAMP)
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")


if __name__ == "__main__":
    main()
