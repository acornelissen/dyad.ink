"""Write the M2 CNC case into mechanical/exports/cnc (dip-s5l).

Run with `mise run cnc`. Build output, not committed: regenerate after a
change. Each tray is written as it lies in the open book, outer face down,
with the two aluminium caps, standing on their outer ends: four of the page
cap and two of the square top one. Each piece comes as STEP for Fusion
(dip-s5l.8), as STL for a look, and as 3MF for the FDM trial on the H2D,
which stands in for the MJF rehearsal (Albert, 2026-11-19, dip-org).
tray-a-fdm-trial.3mf and tray-b-fdm-trial.3mf are the ones to slice for it:
each tray with its leather recess printed solid, so the whole face lies on
the bed (cnc_case.trial_tray). The inner frames (dip-s5l.3) are written as
they lie in the open book too, and as frame-a-fdm-trial.3mf and
frame-b-fdm-trial.3mf face down, the way to print them.
"""

from pathlib import Path

from build123d import Axis, Mesher, export_step, export_stl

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


def trial_piece(half):
    """The FDM trial's tray, its recess solid, as it lies in the open book."""
    shape = cnc_case.trial_tray(half)
    if half == "A":
        shape = cnc_case.place_a(shape, 180)
    return build_case.on_bed(shape)


def frame_piece(half):
    """An inner frame as it lies in the open book, on its tray."""
    shape = cnc_case.frame(half)
    if half == "A":
        shape = cnc_case.place_a(shape, 180)
    return build_case.on_bed(shape)


def frame_trial_piece(half):
    """An inner frame face down, for the FDM trial: its face is one flat."""
    return build_case.on_bed(cnc_case.frame(half).rotate(Axis.X, 180))


def pieces():
    """(stem, piece) of everything written, each on the bed."""
    out = [(f"tray-{half.lower()}", piece(half)) for half in ("A", "B")]
    out += [(f"frame-{half.lower()}", frame_piece(half)) for half in ("A", "B")]
    out += [(stem, build_case.on_bed(cnc_case.cap_local("A", name))) for stem, name in (("cap-page", "L-NEXT"), ("cap-top", "MENU"))]
    return out


def write_mesh(shape, stem):
    """stem.stl and stem.3mf, meshed alike."""
    export_stl(shape, OUT / f"{stem}.stl", tolerance=0.01, angular_tolerance=0.1)
    mesher = Mesher()
    mesher.add_shape(shape, linear_deflection=0.01, angular_deflection=0.1)
    mesher.write(OUT / f"{stem}.3mf")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for stem, shape in pieces():
        export_step(shape, OUT / f"{stem}.step", timestamp=build_case.STEP_TIMESTAMP)
        write_mesh(shape, stem)
    for half in ("A", "B"):
        write_mesh(trial_piece(half), f"tray-{half.lower()}-fdm-trial")
        write_mesh(frame_trial_piece(half), f"frame-{half.lower()}-fdm-trial")
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")


if __name__ == "__main__":
    main()
