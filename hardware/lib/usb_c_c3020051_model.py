"""Writes the box model of SHOU HAN TYPE-C 16PFS 2JCB0.8-H7.45 IPX8 (C3020051), from its
drawing A0 (2021-10-27), in KiCad model coordinates: origin at the footprint
origin, y = -footprint y, z = 0 on the board's top face (the lead plane).

Footprint frame (USB-C-SMD_SHOUHAN_TYPE-C-16PFS-2JCB0.8-H7.45): the board
notch's end at y -1.65 (the signal pads' inner ends, which the drawing puts
at the notch's end), its edge 4.95 out at y 3.30; the nose 2.50 past it.

    uv run --only-group mechanical python hardware/lib/usb_c_c3020051_model.py \
        hardware/lib/dyadink.3dshapes/USB-C-SMD_SHOUHAN_TYPE-C-16PFS-2JCB0.8-H7.45.step
"""
import sys
from pathlib import Path
from build123d import Box, Location, export_step, Compound

NOTCH_END, EDGE = -1.65, 3.30
# A0 p1 dimensions the nose and ring, but not the step between the rear
# wall and nose. Bound the rear body with the full nose height. Align the
# board-side faces for maximum projection above the leads. The printed
# case also checks a 0.30 mm shift in the opposite direction.
BELOW, SHELL, RING = 0.80, 3.86, 4.26
FACE = EDGE + 2.50
mid = SHELL / 2 - BELOW


def segment(width, height, start, end):
    return Box(width, end - start, height).moved(Location((0, -(start + end) / 2, mid)))


shape = Compound(children=[
    segment(10.00, SHELL, NOTCH_END, EDGE),
    segment(9.64, SHELL, EDGE, FACE - 1.50),
    segment(10.04, RING, FACE - 1.50, FACE - 0.50),
    segment(9.64, SHELL, FACE - 0.50, FACE),
], label="SHOU HAN TYPE-C 16PFS 2JCB0.8-H7.45 (fit envelope)")
export_step(shape, sys.argv[1], timestamp="2026-01-01T00:00:00")
# OCCT wraps STEP entities with trailing spaces. Keep the tracked text clean.
out = Path(sys.argv[1])
out.write_text("".join(line.rstrip() + "\n" for line in out.read_text().splitlines()))
bb = shape.bounding_box()
print("bbox", [round(v, 3) for v in (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)])
