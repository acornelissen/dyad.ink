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
from build123d import Box, Location, export_step, Compound

NOTCH_END, EDGE = -1.65, 3.30
BELOW, ABOVE = 0.80, 2.86  # side view: 3.66, 0.80 below the leads
NOSE_LEN, NOSE = 2.50, (9.64, BELOW + ABOVE)  # behind the ring; the ring (10.04 x 4.26) is not
# modelled: the drawing does not place it vertically
mid = (ABOVE - BELOW) / 2
body = Box(10.00, EDGE - NOTCH_END, BELOW + ABOVE).moved(Location((0, -(NOTCH_END + EDGE) / 2, mid)))
nose = Box(NOSE[0], NOSE_LEN, NOSE[1]).moved(Location((0, -(EDGE + NOSE_LEN / 2), mid)))
shape = Compound(children=[body, nose], label="SHOU HAN TYPE-C 16PFS 2JCB0.8-H7.45 (box model)")
export_step(shape, sys.argv[1], timestamp="2026-01-01T00:00:00")
bb = shape.bounding_box()
print("bbox", [round(v, 3) for v in (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)])
