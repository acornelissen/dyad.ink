"""Write the M2 CNC case into mechanical/exports/cnc (dip-s5l).

Run with `mise run cnc`. Build output, not committed: regenerate after a
change. Each tray is written as it lies in the open book, outer face down,
as STEP for Fusion (dip-s5l.8) and STL for a look. The printed antenna
window goes with them, outer face down, and the two aluminium caps: four of
the page cap and two of the round one. Not yet orderable: the frame is still to
come (dip-s5l.3).
"""

from pathlib import Path

from build123d import export_step, export_stl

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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for half in ("A", "B"):
        shape = piece(half)
        stem = f"tray-{half.lower()}"
        export_step(shape, OUT / f"{stem}.step", timestamp=build_case.STEP_TIMESTAMP)
        export_stl(shape, OUT / f"{stem}.stl", tolerance=0.01, angular_tolerance=0.1)
    window = build_case.on_bed(cnc_case.antenna_window())
    export_step(window, OUT / "antenna-window.step", timestamp=build_case.STEP_TIMESTAMP)
    export_stl(window, OUT / "antenna-window.stl", tolerance=0.01, angular_tolerance=0.1)
    for stem, name in (("cap-page", "L-NEXT"), ("cap-round", "MENU")):
        shape = cnc_case.cap_local("A", name)
        export_step(shape, OUT / f"{stem}.step", timestamp=build_case.STEP_TIMESTAMP)
        export_stl(shape, OUT / f"{stem}.stl", tolerance=0.01, angular_tolerance=0.1)
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")


if __name__ == "__main__":
    main()
