"""Write the M2 CNC case into mechanical/exports/cnc (dip-s5l).

Run with `mise run cnc`. Build output, not committed: regenerate after a
change. Each tray is written as it lies in the open book, outer face down,
with the two aluminium caps, standing on their outer ends: four of the page
cap and two of the round one. Each piece comes as STEP for Fusion
(dip-s5l.8), as STL for a look, and as 3MF for the FDM trial on the H2D,
which stands in for the MJF rehearsal (Albert, 2026-11-19, dip-org).
tray-a-with-pla-fill.3mf and tray-b-with-pla-fill.3mf are the ones to slice
for it: each tray and a solid PLA fill for its leather recess (and Half A's
window pocket), one object of two parts, so the face prints on solid. Not
yet orderable: the frame is still to come (dip-s5l.3).
"""

from pathlib import Path

from build123d import Location, Mesher, export_step, export_stl

import build_case
import case
import cnc_case

OUT = Path(__file__).resolve().parents[1] / "exports" / "cnc"


def piece(half):
    """A tray as it lies in the open book; Half A's frame is mirrored, so
    it is turned about the hinge first (build_case.print_piece)."""
    shape = cnc_case.tray(half)
    if half == "A":
        shape = cnc_case.place_a(shape, 180)
    return build_case.on_bed(shape)


def tray_with_fill(half):
    """(tray, PLA fill) as they go on the bed together for the FDM trial."""
    tray, fill = cnc_case.tray(half), cnc_case.recess_fill(half)
    if half == "A":
        tray, fill = cnc_case.place_a(tray, 180), cnc_case.place_a(fill, 180)
    drop = Location((0, 0, -tray.bounding_box().min.Z))
    return tray.moved(drop), fill.moved(drop)


def write_trial_tray(half, path):
    """The FDM trial's tray and its PLA fill, one object of two parts."""
    tray, fill = tray_with_fill(half)
    build_case.write_parts(path, [(f"tray {half}", tray), (f"PLA fill {half}", fill)])


def pieces():
    """(stem, piece) of everything written, each on the bed."""
    out = [(f"tray-{half.lower()}", piece(half)) for half in ("A", "B")]
    out += [(stem, build_case.on_bed(cnc_case.cap_local("A", name))) for stem, name in (("cap-page", "L-NEXT"), ("cap-round", "MENU"))]
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for stem, shape in pieces():
        export_step(shape, OUT / f"{stem}.step", timestamp=build_case.STEP_TIMESTAMP)
        export_stl(shape, OUT / f"{stem}.stl", tolerance=0.01, angular_tolerance=0.1)
        mesher = Mesher()
        mesher.add_shape(shape, linear_deflection=0.01, angular_deflection=0.1)
        mesher.write(OUT / f"{stem}.3mf")
    for half in ("A", "B"):
        write_trial_tray(half, OUT / f"tray-{half.lower()}-with-pla-fill.3mf")
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")


if __name__ == "__main__":
    main()
