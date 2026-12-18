"""Writes box models of Hirose FH34SRJ-6S and -10S (dip-lly.20) and FH34D-30S
(dip-lly.25), in KiCad model coordinates at their footprints' origin.

The body's depth, height and place come from the 24S model, whose extents
match Hirose's drawing (FH34 catalogue, FH34SRJ Connector Dimensions: A 14.0
for 24 positions, 3.8 deep, 1.0 tall) and whose footprint shares the 6S and
10S frame (contacts at y -1.25, tabs at y 1.25, centred in x). Only the
length changes: A from the same table, 5.0 for 6 positions and 7.0 for 10.
The FH34D is as deep and tall (FH34D Connector Dimensions, p7) and its
footprint shares the frame; A is 18.0 for 30 positions.

    uv run --only-group mechanical python hardware/lib/fh34srj_box_model.py
"""

from pathlib import Path

from build123d import Box, Location, export_step, import_step

SHAPES = Path(__file__).parent / "dyadink.3dshapes"
A = {6: 5.0, 10: 7.0, 24: 14.0}  # FH34 catalogue, FH34SRJ Connector Dimensions

ref = import_step(SHAPES / "FFC-SMD_24P-P0.50_FH34SRJ-24S-0.5SH-H1.0.step").bounding_box()
assert abs(ref.size.X - A[24]) < 0.01, f"24S model is {ref.size.X} long, not A {A[24]}"
assert abs(ref.min.X + ref.max.X) < 0.01, "24S model is not centred in x"

BOXES = [
    (A[6], "Hirose FH34SRJ-6S-0.5SH", "FFC-SMD_6P-P0.50_FH34SRJ-6S-0.5SH-H1.0.step"),
    (A[10], "Hirose FH34SRJ-10S-0.5SH", "FFC-SMD_10P-P0.50_FH34SRJ-10S-0.5SH-H1.0.step"),
    (18.0, "Hirose FH34D-30S-0.5SH", "FPC-SMD_30P-P0.50_FH34D-30S-0.5SH-50-H1.0.step"),
]

for length, name, filename in BOXES:
    body = Box(length, ref.size.Y, ref.size.Z).moved(
        Location((0, (ref.min.Y + ref.max.Y) / 2, (ref.min.Z + ref.max.Z) / 2))
    )
    body.label = f"{name} (box model)"
    path = SHAPES / filename
    export_step(body, path, timestamp="2026-01-01T00:00:00")
    bb = body.bounding_box()
    print(path.name, [round(v, 3) for v in (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)])
