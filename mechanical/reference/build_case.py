"""Write the Rev A print case into mechanical/exports/case (dip-3jm).

Run with `mise run case`. The files are build output for the printer and
are not committed: regenerate them after a change. The case is the one
Albert chose (2026-11-29, dip-3jm.43): printed frames over the glass, no
leatherette recess, on the small pin hinge. Each printed piece is written
as an STL and a 3MF, turned the way it prints on the H2D, flat face on the
bed:

- tray-a, tray-b: outer face down, on 1.5 mm piano wire pins (Albert,
  2026-11-19). Support under the barrel only.
- bezel-a, bezel-b: floor down, rim up. No support.
- frame-a, frame-b: the inner frames, face down, so each countersink opens
  downwards and needs no support.
- frame-front: the frame round the cover window, face down.
- button-page (print four), button-top (print two): the plungers, standing
  on their caps. No support.
- jig-<n>-<cut>: one scoring bar per cut of the clear sheet, upside down so
  the hook prints on top. No support.
- jig-5-display: places the cover display on its pads, face down, legs up.
  No support.

case-closed.step is the closed book, with both boards and panels, for a
look in Fusion. inner-cover.dxf (two) and cover-window.dxf are the covers'
outlines: MEC-23's tempered glass, or 0.6 mm picture-frame acrylic cut to
it. leatherette-front.dxf (Half A's outer face, open round the front frame)
and leatherette-back.dxf (Half B's, open round the mark) are the 0.5 mm
leatherette on each flat outer face, seen from outside. rim-a and rim-b are
the rims glued round each face over the leatherette's edge, printed visible
face down, so the lip is the first two layers. No support.

leatherette-wrap.dxf is the alternative to those two (Albert, 2026-12-05):
back and front in one piece, seen from outside, joined by a tab across the
spine over the flex span, so closed it covers the hinge flex. Tape it on
each face only; the tab between the faces stays free. Its rims are
rim-a-wrap and rim-b-wrap, open where the tab crosses the spine edge.

With DYADINK_PROCESS=sla (`mise run case:sla`) the same case is written
for resin at JLC3DP into mechanical/exports/case-sla (dip-3jm.44): the
trays, bezels, frames, button-sprue (the six plungers on one runner) and
the closed book. The jigs and cut sheets are the FDM run's.

With DYADINK_FLEX_CLAMP=1 (`mise run case:clamp`) the trays clamp the hinge
flex just past its connectors (dip-3jm.39), into mechanical/exports/case-clamp
(case-sla-clamp with sla too). Only the trays and the bezels' board-mark
groove differ: cut 2 mm foam tape to the flex's width and about 1.5 mm
across, and stick it to each bezel's underside over the flex slot.
"""

from pathlib import Path

from build123d import Axis, Compound, ExportDXF, Location, Mesher, Plane, export_step, export_stl

import case
import model
import params as p

OUT = Path(__file__).resolve().parents[1] / "exports" / (
    "case" + ("-compact" if p.COMPACT else "") + ("-sla" if p.SLA else "") + ("-clamp" if p.FLEX_CLAMP else "")
)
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
    pieces = {
        "tray": lambda: case.tray(half),
        "bezel": lambda: case.bezel(half),
        "frame": lambda: case.frame(half),
        "frame-guard": lambda: case.guarded_frame(half),
    }
    shape = pieces[name]()
    if half == "A":
        shape = case.place_a(shape, 180)
    if name in ("frame", "frame-guard"):
        # Face down on the bed, for its finish and so each countersink opens
        # downwards and needs no support.
        shape = shape.rotate(Axis.Y, 180)
    return on_bed(shape)


def display_jig_piece():
    """The cover display's jig, face down: turned as tray-a is, so it is not
    printed as its mirror image, its legs up."""
    return on_bed(case.place_a(case.display_jig(), 180))


def front_frame_piece():
    """The front frame, face down, as it lies on the turned tray-a."""
    return on_bed(case.place_a(case.front_frame(), 180))


PLUNGER_KINDS = {"button-page": "fore", "button-top": "top"}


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
        pieces = [case.tray(half), case.bezel(half), case.frame(half), case.board_slab(half), case.panel(half)]
        pieces += [case.plunger(half, name) for name in p.SWITCHES[half]]
        if half == "A":
            pieces.append(case.front_frame())
            if not p.SLA:
                pieces.extend(case.usb_edge_masks())
        for piece in pieces:
            placed = case.place_a(piece, 0) if half == "A" else piece
            placed.label = piece.label or f"board {half}"
            solids.append(placed)
    return Compound(children=solids, label="dyadink print case, closed")


def write_print(shape, stem, out=OUT):
    """One printed piece as stem.stl and stem.3mf, meshed alike."""
    export_stl(shape, out / f"{stem}.stl", tolerance=0.01, angular_tolerance=0.1)
    mesher = Mesher()
    mesher.add_shape(shape, linear_deflection=0.01, angular_deflection=0.1)
    mesher.write(out / f"{stem}.3mf")


def write_dxf(face, path):
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(face, layer="OUTLINE")
    dxf.write(path)


def rim_piece(half, wrap=False):
    """A leatherette rim as it goes on the bed: its visible face down, so
    the lip is the first layers. Half A's local frame is mirrored, so its
    rim is mirrored back to come out true. With wrap, the rim open where
    the wrap's tab crosses the spine edge."""
    rim = case.leatherette_rim_wrap(half) if wrap else case.leatherette_rim(half)
    if half == "A":
        rim = rim.mirror(Plane.YZ)
    return on_bed(rim)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for half in ("A", "B"):
        for name in ("tray", "bezel", "frame"):
            write_print(print_piece(half, name), f"{name}-{half.lower()}")
    write_print(front_frame_piece(), "frame-front")
    export_step(closed_book(), OUT / "case-closed.step", timestamp=STEP_TIMESTAMP)
    if p.SLA:
        write_print(on_bed(case.plunger_sprue()), "button-sprue")
        print(f"wrote {sorted(f.name for f in OUT.iterdir())}")
        return
    for half in ("A", "B"):
        write_print(print_piece(half, "frame-guard"), f"frame-guard-{half.lower()}")
    for kind in PLUNGER_KINDS:
        write_print(plunger_piece(kind), kind)
    for name, width, line in case.scoring_bars():
        write_print(on_bed(case.scoring_bar(width, line).rotate(Axis.Y, 180)), f"jig-{name}")
    write_print(display_jig_piece(), "jig-5-display")
    write_dxf(case.cover_outline(), OUT / "inner-cover.dxf")
    write_dxf(case.window_outline(), OUT / "cover-window.dxf")
    write_dxf(case.leatherette_cut("A"), OUT / "leatherette-front.dxf")
    write_dxf(case.leatherette_cut("B"), OUT / "leatherette-back.dxf")
    write_dxf(case.leatherette_wrap(), OUT / "leatherette-wrap.dxf")
    write_dxf(case.leatherette_wrap(spine_only=True), OUT / "leatherette-wrap-spine.dxf")
    for half in ("A", "B"):
        write_print(rim_piece(half), f"rim-{half.lower()}")
        write_print(rim_piece(half, wrap=True), f"rim-{half.lower()}-wrap")
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")


if __name__ == "__main__":
    main()
