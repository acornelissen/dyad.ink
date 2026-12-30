"""Build the current PETG-CF case with mise run case.

Tray, bezel, frame and plunger meshes are placed on the print bed.
The glass DXFs describe the stock protector sizes. The one-piece wrap is a
fixed pattern, checked against the model by tests/test_leatherette_wrap.py;
leave its 26.3 mm bridge unbonded.
"""

import shutil
from pathlib import Path

from build123d import (
    Axis,
    Compound,
    ExportDXF,
    Location,
    Mesher,
    Plane,
    export_step,
)

import case
import params as p
import print_route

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
    pieces = {
        "tray": lambda: case.tray(half),
        "bezel": lambda: case.bezel(half),
        "frame": lambda: case.frame(half),
    }
    shape = pieces[name]()
    if half == "A":
        shape = case.place_a(shape, 180)
    if name == "frame":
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
    angle = print_route.closed_angle()
    solids = [print_route.flex_envelope(angle)]
    for half in ("A", "B"):
        pieces = [case.tray(half), case.bezel(half), case.frame(half), case.board_slab(half), case.panel(half)]
        z = case.cover_ledge_z() + p.PRINT_COVER_TAPE
        cover = case.slab(case.cover_outline(), z, z + p.PRINT_COVER_SHEET)
        cover.label = f"tempered glass {half}"
        pieces.extend([cover, case.leatherette_rim_wrap(half)])
        pieces += [case.plunger(half, name) for name in p.SWITCHES[half]]
        if half == "A":
            pieces.append(case.front_frame())
            z = case.window_seat_z() - p.PRINT_COVER_TAPE
            window = case.slab(case.window_outline(), z - p.PRINT_WINDOW_SHEET, z)
            window.label = "tempered cover window"
            pieces.append(window)
        for piece in pieces:
            placed = case.place_a(piece, angle) if half == "A" else piece
            placed.label = piece.label or f"board {half}"
            solids.append(placed)
    return Compound(children=solids, label="dyadink print case, closed")


def write_print(shape, stem):
    """One printed piece as stem.stl and stem.3mf, meshed alike."""
    mesher = Mesher()
    mesher.add_shape(shape, linear_deflection=0.01, angular_deflection=0.1)
    # Mesher skips collapsed triangles when it merges coincident vertices.
    mesher.write(OUT / f"{stem}.stl")
    mesher.write(OUT / f"{stem}.3mf")


def write_dxf(face, path):
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(face, layer="OUTLINE")
    dxf.write(path)


def rim_piece(half):
    """A leatherette rim as it goes on the bed: its visible face down, so
    the lip is the first layers. Half A's local frame is mirrored, so its
    rim is mirrored back to come out true. With wrap, the rim open where
    the wrap's tab crosses the spine edge."""
    rim = case.leatherette_rim_wrap(half)
    if half == "A":
        rim = rim.mirror(Plane.YZ)
    return on_bed(rim)


def print_pieces():
    """Every printed piece as it goes on the bed, by its file's stem."""
    pieces = {f"{name}-{half.lower()}": print_piece(half, name) for half in "AB" for name in ("tray", "bezel", "frame")}
    pieces["frame-front"] = front_frame_piece()
    pieces |= {kind: plunger_piece(kind) for kind in PLUNGER_KINDS}
    pieces["jig-5-display"] = display_jig_piece()
    pieces |= {f"rim-{half.lower()}-wrap": rim_piece(half) for half in "AB"}
    return pieces


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for stem, shape in print_pieces().items():
        write_print(shape, stem)
    export_step(closed_book(), OUT / "case-closed.step", timestamp=STEP_TIMESTAMP)
    write_dxf(case.cover_outline(), OUT / "inner-cover.dxf")
    write_dxf(case.window_outline(), OUT / "cover-window.dxf")
    shutil.copyfile(Path(__file__).parent / "patterns/leatherette-wrap.dxf", OUT / "leatherette-wrap.dxf")
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")


if __name__ == "__main__":
    main()
