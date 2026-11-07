"""Write the Rev A print case into mechanical/exports/case (dip-3jm).

Run with `mise run case`. The files are build output for the printer and
are not committed: regenerate them after a change. Each printed piece is
written as an STL and a 3MF, turned the way it prints on the H2D, flat face
on the bed:

- tray-a, tray-b: outer face down. Support under the barrel only.
- tray-a-pockets, bezel-a-pockets, vinyl-a-pockets.dxf, vinyl-front-pockets.dxf:
  the alternative Half A with a straight bottom edge, a pocket for the
  USB-C plug and a thumb scoop for the card in place of the bays (dip-3jm.27).
- bezel-a, bezel-b: floor down, rim up. No support.
- button-page (print four), button-round (print two): the plungers, standing
  on their caps. No support.
- lip-<height>: one grip lip strip per height, flat side down.
- jig-<n>-<cut>: one scoring bar per cut of the clear sheet, upside down so
  the hook prints on top. No support.

case-closed.step is the closed book with both boards and panels, for a look
in Fusion. inner-cover.dxf (cut two, 0.6 mm picture-frame acrylic) and
cover-window.dxf (the same sheet) are the clear sheet parts. vinyl-a.dxf and
vinyl-b.dxf are the black vinyl masks for each bezel's inner face, as seen
from that face: cut them vinyl side up on the H2D's cutting module.
vinyl-front.dxf (Half A's outer face, open over the cover display, holding
its window) and vinyl-back.dxf (Half B's) are seen from outside. Each frame
round a window is cut as four strips, butted when laid; the back is one
sheet.
"""

from pathlib import Path

from build123d import Axis, Compound, ExportDXF, Location, Mesher, export_step, export_stl

import case
import model
import params as p

OUT = Path(__file__).resolve().parents[1] / "exports" / "case"
STEP_TIMESTAMP = "2026-01-01T00:00:00"


def on_bed(shape):
    """Move a solid so its lowest point is on z = 0."""
    return shape.moved(Location((0, 0, -shape.bounding_box().min.Z)))


def print_piece(half, name, edge="bays"):
    """A tray or bezel as it goes on the bed: as it lies in the open book.

    Half A's local frame is mirrored (model.panel_x_to_local), so its pieces
    are turned about the hinge first; printed in the local frame they would
    come out as their mirror image.
    """
    shape = case.tray(half, edge) if name == "tray" else case.bezel(half, edge)
    if half == "A":
        shape = case.place_a(shape, 180)
    return on_bed(shape)


PLUNGER_KINDS = {"button-page": "fore", "button-round": "top"}


def plunger_piece(kind):
    """One kind of plunger as it goes on the bed, cap down. Every switch of
    that kind takes the same one."""
    wall = PLUNGER_KINDS[kind]
    switches = [(half, name) for half in ("A", "B") for name, (w, _) in p.SWITCHES[half].items() if w == wall]
    depths = {round(case.plunger_frame(half, name)[1], 3) for half, name in switches}
    if len(depths) != 1:
        raise ValueError(f"{kind}: switches sit at different depths {depths}")
    return case.plunger_local(*switches[0])


def closed_book():
    solids = []
    for half in ("A", "B"):
        pieces = [case.tray(half), case.bezel(half), case.board_slab(half), case.panel(half)]
        pieces += [case.plunger(half, name) for name in p.SWITCHES[half]]
        for piece in pieces:
            placed = case.place_a(piece, 0) if half == "A" else piece
            placed.label = piece.label or f"board {half}"
            solids.append(placed)
    return Compound(children=solids, label="dyadink print case, closed")


def write_print(shape, stem):
    """One printed piece as stem.stl and stem.3mf, meshed alike."""
    export_stl(shape, OUT / f"{stem}.stl", tolerance=0.01, angular_tolerance=0.1)
    mesher = Mesher()
    mesher.add_shape(shape, linear_deflection=0.01, angular_deflection=0.1)
    mesher.write(OUT / f"{stem}.3mf")


def write_dxf(face, path):
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(face, layer="OUTLINE")
    dxf.write(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for half in ("A", "B"):
        for name in ("tray", "bezel"):
            write_print(print_piece(half, name), f"{name}-{half.lower()}")
    # The straight-edge alternative for Half A (dip-3jm.27).
    for name in ("tray", "bezel"):
        write_print(print_piece("A", name, "pockets"), f"{name}-a-pockets")
    for kind in PLUNGER_KINDS:
        write_print(plunger_piece(kind), kind)
    for height in p.LIP_VARIANTS:
        write_print(case.lip_strip(height), f"lip-{height:g}")
    for name, width, line in case.scoring_bars():
        write_print(on_bed(case.scoring_bar(width, line).rotate(Axis.Y, 180)), f"jig-{name}")
    write_dxf(case.cover_outline(), OUT / "inner-cover.dxf")
    write_dxf(case.window_outline(), OUT / "cover-window.dxf")
    for half in ("A", "B"):
        write_dxf(case.vinyl_cut(half), OUT / f"vinyl-{half.lower()}.dxf")
    write_dxf(case.outer_vinyl_cut("A"), OUT / "vinyl-front.dxf")
    write_dxf(case.outer_vinyl_cut("B"), OUT / "vinyl-back.dxf")
    write_dxf(case.vinyl_cut("A", "pockets"), OUT / "vinyl-a-pockets.dxf")
    write_dxf(case.outer_vinyl_cut("A", "pockets"), OUT / "vinyl-front-pockets.dxf")
    export_step(closed_book(), OUT / "case-closed.step", timestamp=STEP_TIMESTAMP)
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")


if __name__ == "__main__":
    main()
