"""Write the M2 CNC case into mechanical/exports/cnc (dip-s5l.18).

Run with `mise run cnc`. Build output, not committed: regenerate after a
change. Each part is written as STEP, for Fusion's brushed finish, the
MEC-02 drawing and the JLCCNC order, and as STL for a look or a print:

- tray-a, tray-b: as each lies in the open book, outer face down. Half A's
  local frame is its mirror image, so it is turned about the hinge first
  (build_case.print_piece).
- frame-a, frame-b: the inner frames, as each lies on its tray in the open
  book.
- frame-front: the front frame, as it lies on tray-a.
- plunger-sprue: the six plungers on one runner, for JLC3DP resin.
- jig-panel-a, jig-panel-b: the printed jigs that place each panel on its
  tape on the board, registered on the tray's walls (cnc_case.panel_jig).
  STL only; print them face down on the H2D.

case-closed.step is the closed book with both boards, panels, covers,
plungers and the pins, for a look in Fusion. leather-front.dxf and
leather-back.dxf are the coverings for the recesses (MEC-14), seen from
outside: Half A's open round the front frame.
"""

from pathlib import Path

from build123d import ExportDXF, Location, Plane, export_step, export_stl, offset

import build_case
import cnc_case

OUT = Path(__file__).resolve().parents[1] / "exports" / "cnc"
# MEC-14: the covering's aperture this far clear of the front frame.
COVERING_CLEARANCE = 0.4


def book_piece(shape, half):
    """A part as it lies in the open book, on the bed."""
    if half == "A":
        shape = cnc_case.place_a(shape, 180)
    return build_case.on_bed(shape)


def pieces():
    """(stem, piece, as STEP too) of everything written, each on the bed."""
    out = []
    for half in ("A", "B"):
        out.append((f"tray-{half.lower()}", book_piece(cnc_case.tray(half), half), True))
        out.append((f"frame-{half.lower()}", book_piece(cnc_case.frame(half), half), True))
    out.append(("frame-front", book_piece(cnc_case.front_frame(), "A"), True))
    out.append(("plunger-sprue", build_case.on_bed(cnc_case.plunger_sprue()), True))
    for half in ("A", "B"):
        out.append((f"jig-panel-{half.lower()}", book_piece(cnc_case.panel_jig(half), half), False))
    return out


def covering(half):
    """The covering for a half's recess, face up, seen from outside, at the
    origin (as case.leatherette_cut)."""
    face = cnc_case.recess()
    if half == "A":
        face -= offset(cnc_case.front_frame_outline(), COVERING_CLEARANCE)
    else:
        face = face.mirror(Plane.YZ)
    bb = face.bounding_box()
    return face.moved(Location((-bb.min.X, -bb.min.Y, 0)))


def write_dxf(face, path):
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(face, layer="OUTLINE")
    dxf.write(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for stem, shape, step in pieces():
        if step:
            export_step(shape, OUT / f"{stem}.step", timestamp=build_case.STEP_TIMESTAMP)
        export_stl(shape, OUT / f"{stem}.stl", tolerance=0.01, angular_tolerance=0.1)
    export_step(cnc_case.closed_book(), OUT / "case-closed.step", timestamp=build_case.STEP_TIMESTAMP)
    write_dxf(covering("A"), OUT / "leather-front.dxf")
    write_dxf(covering("B"), OUT / "leather-back.dxf")
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")


if __name__ == "__main__":
    main()
