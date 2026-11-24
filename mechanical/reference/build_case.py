"""Write the Rev A print case into mechanical/exports/case (dip-3jm).

Run with `mise run case`. The files are build output for the printer and
are not committed: regenerate them after a change. Each printed piece is
written as an STL and a 3MF, turned the way it prints on the H2D, flat face
on the bed:

- tray-a, tray-b: outer face down, on 1.5 mm piano wire pins (Albert,
  2026-11-19: the ST-5A hinges have too much torque for the plastic).
  Support under the barrel only.
- tray-a-st5a, tray-b-st5a: the same, for Southco ST-5A-10S-33 hinges, not
  pins. Still written, not the ones to print.
- bezel-a, bezel-b: floor down, rim up. No support.
- button-page (print four), button-round (print two): the plungers, standing
  on their caps. No support.
- hinge-plug (print two, with the ST-5A trays only): closes each ST-5A lug's
  outer end, keyed, pressed in flush once the hinge is in, standing on its
  outer face. No support.
- jig-<n>-<cut>: one scoring bar per cut of the clear sheet, upside down so
  the hook prints on top. No support.

With DYADINK_PROCESS=mjf (`mise run case:mjf`) the same pieces are written
for MJF PA12 at 3DPeople into mechanical/exports/case-mjf: the trays, bezels,
buttons and closed book only, since the jigs and the cut sheets do not change.

With DYADINK_COVERS=frame (`mise run case:frame`, `case:mjf-frame`) the case
has printed frames screwed over the glass in place of the vinyl
(dip-3jm.36), into case-frame and case-mjf-frame: frame-a and frame-b, the
inner frames, and frame-front, round the cover window, each face down. No
bezel vinyl is cut. Each outer face has a raised border round a recess for
0.5 mm leatherette. On FDM, tray-a-with-pla-fill.3mf and tray-b-with-pla-fill.3mf
add a solid PLA fill for that recess (tray-<half>-pla-fill.stl alone), so
the face prints on it: leatherette-front.dxf (one piece, open round the front
frame) and leatherette-back.dxf (open round the mark) take the vinyl's place.

case-closed.step is the closed book on the pin trays, with both boards and
panels, for a look in Fusion. inner-cover.dxf (two) and cover-window.dxf are
the covers' outlines: MEC-23's tempered glass, or 0.6 mm picture-frame
acrylic cut to it. vinyl-a.dxf and
vinyl-b.dxf are the black vinyl masks for each bezel's inner face, as seen
from that face: cut them vinyl side up on the H2D's cutting module.
vinyl-front.dxf (Half A's outer face, open over the cover display, holding
its window) and vinyl-back.dxf (Half B's) are seen from outside. Each is
one piece, open round its window (Albert, 2026-11-17); vinyl-a-strips.dxf,
vinyl-b-strips.dxf and vinyl-front-strips.dxf cut the same frames as four
strips, butted when laid, should one piece prove hard to lay.
"""

import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from build123d import Axis, Compound, ExportDXF, Location, Mesher, export_step, export_stl

import case
import model
import params as p

OUT = Path(__file__).resolve().parents[1] / "exports" / ("case" + ("-mjf" if p.MJF else "") + ("-frame" if p.FRAMED else ""))
STEP_TIMESTAMP = "2026-01-01T00:00:00"


def on_bed(shape):
    """Move a solid so its lowest point is on z = 0."""
    return shape.moved(Location((0, 0, -shape.bounding_box().min.Z)))


def print_piece(half, name, st5a=False):
    """A tray or bezel as it goes on the bed: as it lies in the open book.

    Half A's local frame is mirrored (model.panel_x_to_local), so its pieces
    are turned about the hinge first; printed in the local frame they would
    come out as their mirror image.
    """
    pieces = {"tray": lambda: case.tray(half, st5a=st5a), "bezel": lambda: case.bezel(half), "frame": lambda: case.frame(half)}
    shape = pieces[name]()
    if half == "A":
        shape = case.place_a(shape, 180)
    if name == "frame":
        # Face down on the bed, for its finish and so each countersink opens
        # downwards and needs no support.
        shape = shape.rotate(Axis.Y, 180)
    return on_bed(shape)


def tray_pieces(half):
    """(stem, piece) of each tray written for a half: on pins, the ones to
    print (Albert, 2026-11-19), and for ST-5A hinges."""
    stem = f"tray-{half.lower()}"
    return [(stem, print_piece(half, "tray")), (f"{stem}-st5a", print_piece(half, "tray", st5a=True))]


def tray_with_fill(half):
    """(tray, PLA fill): the pin tray and its recess fill as they go on the
    bed together, the tray's face on the fill."""
    tray, fill = case.tray(half), case.recess_fill(half)
    if half == "A":
        tray, fill = case.place_a(tray, 180), case.place_a(fill, 180)
    drop = Location((0, 0, -tray.bounding_box().min.Z))
    return tray.moved(drop), fill.moved(drop)


def front_frame_piece():
    """The front frame, face down, as it lies on the turned tray-a."""
    return on_bed(case.place_a(case.front_frame(), 180))


def plug_piece():
    """An ST-5A lug's end plug standing on its outer face, which shows. One
    part for both ends: print two."""
    return on_bed(case.st5a_plug().rotate(Axis.X, 90))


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
        if p.FRAMED:
            pieces.append(case.frame(half))
            if half == "A":
                pieces.append(case.front_frame())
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


def write_parts(path, named):
    """[(name, shape), ...] as one 3MF object whose components are the
    shapes, so the slicer loads one object with a part each (Bambu Studio
    refuses two objects on one footprint) and each part takes its own
    filament."""
    core = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    m = f"{{{core}}}"
    mesher = Mesher()
    for _, shape in named:
        mesher.add_shape(shape, linear_deflection=0.01, angular_deflection=0.1)
    mesher.write(path)
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n) for n in z.namelist()}
    text = files["3D/3dmodel.model"].decode()
    for prefix, uri in re.findall(r'xmlns:(\w+)="([^"]+)"', text):
        ET.register_namespace(prefix, uri)
    ET.register_namespace("", core)
    root = ET.fromstring(text)
    resources, build = root.find(f"{m}resources"), root.find(f"{m}build")
    meshes = [item.get("objectid") for item in build.findall(f"{m}item")]
    if len(meshes) != len(named):
        raise ValueError(f"{path.name}: {len(meshes)} build items for {len(named)} shapes")
    by_id = {o.get("id"): o for o in resources.findall(f"{m}object")}
    for o in list(by_id.values()):
        if o.get("id") not in meshes:
            resources.remove(o)
    for (name, _), oid in zip(named, meshes):
        by_id[oid].set("name", name)
    whole = ET.SubElement(resources, f"{m}object", id=str(max(int(i) for i in by_id) + 1), type="model", name=path.stem)
    parts = ET.SubElement(whole, f"{m}components")
    for oid in meshes:
        ET.SubElement(parts, f"{m}component", objectid=oid)
    for item in build.findall(f"{m}item"):
        build.remove(item)
    ET.SubElement(build, f"{m}item", objectid=whole.get("id"))
    files["3D/3dmodel.model"] = ET.tostring(root, xml_declaration=True, encoding="UTF-8")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in files.items():
            z.writestr(n, data)


def write_dxf(face, path):
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(face, layer="OUTLINE")
    dxf.write(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = ("bezel", "frame") if p.FRAMED else ("bezel",)
    for half in ("A", "B"):
        for stem, piece in tray_pieces(half):
            write_print(piece, stem)
        if p.FRAMED and not p.MJF:
            # The pin tray again with its PLA fill, one object of two parts,
            # the one to slice: fill in PLA, tray in PETG.
            tray, fill = tray_with_fill(half)
            stem = f"tray-{half.lower()}"
            export_stl(fill, OUT / f"{stem}-pla-fill.stl", tolerance=0.01, angular_tolerance=0.1)
            write_parts(OUT / f"{stem}-with-pla-fill.3mf", [(f"tray {half}", tray), (f"PLA fill {half}", fill)])
        for name in names:
            write_print(print_piece(half, name), f"{name}-{half.lower()}")
    if p.FRAMED:
        write_print(front_frame_piece(), "frame-front")
    for kind in PLUNGER_KINDS:
        write_print(plunger_piece(kind), kind)
    if p.PRINT_ST5A["plug"] > 0:
        write_print(plug_piece(), "hinge-plug")
    export_step(closed_book(), OUT / "case-closed.step", timestamp=STEP_TIMESTAMP)
    if p.MJF:
        print(f"wrote {sorted(f.name for f in OUT.iterdir())}")
        return
    for name, width, line in case.scoring_bars():
        write_print(on_bed(case.scoring_bar(width, line).rotate(Axis.Y, 180)), f"jig-{name}")
    write_dxf(case.cover_outline(), OUT / "inner-cover.dxf")
    write_dxf(case.window_outline(), OUT / "cover-window.dxf")
    if not p.FRAMED:
        # One piece first (Albert, 2026-11-17); the strips are the fallback.
        for half in ("A", "B"):
            write_dxf(case.vinyl_cut(half), OUT / f"vinyl-{half.lower()}.dxf")
            write_dxf(case.vinyl_cut(half, strips=True), OUT / f"vinyl-{half.lower()}-strips.dxf")
        write_dxf(case.outer_vinyl_cut("A", strips=True), OUT / "vinyl-front-strips.dxf")
    # frame: the outer faces take leatherette in their recesses, one piece each.
    outer = "leatherette" if p.FRAMED else "vinyl"
    write_dxf(case.outer_vinyl_cut("A"), OUT / f"{outer}-front.dxf")
    write_dxf(case.outer_vinyl_cut("B"), OUT / f"{outer}-back.dxf")
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")


if __name__ == "__main__":
    main()
