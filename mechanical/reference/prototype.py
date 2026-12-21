"""Rear-loading Rev A study (dip-3jm.52). All dimensions in the print case frame."""

from functools import cache

import case as c
import params as p
from build123d import Axis, Location, Plane, Polygon, chamfer, extrude
from case import box, rect, slab
from case import magnet_solid as post

BOTTOM = -1.0
INSERT_Z = 4.9
HEAD_Z = 1.9
CARRIER = (4.0, 71.0, 2.25, 121.25)
PLAY = 0.35
KEY_X = 74.5
KEY_Y = (23, 99)
KEY_HEIGHT = 1.8
KEY_WIDTH = 1.8
KEY_LENGTH = 6.0
KEY_PLAY = 0.45
KEY_DEPTH = 1.2


def bolts():
    return [(c.insert_x(), y) for y in p.FORE_SCREWS_Y]


def spans():
    f0, f1 = c.flex_span()
    return [(BOTTOM, f0), (f1, c.TOP)]


def glass():
    return slab(c.cover_outline(), c.cover_ledge_z(), c.cover_ledge_z() + 0.3)


def lock_y(name):
    return {"lower": BOTTOM + 5, "upper": c.TOP - 5}[name]


def lock_bore(name, diameter):
    # Short offcut of the same piano wire across the rail and back tongue.
    return post(0, 0, -3, diameter, 3.55).rotate(Axis.Y, 90).moved(Location((0, lock_y(name), 3.4)))


def lock_pin(name):
    """3 mm wire, recessed just inside the flat stop face."""
    start = c.hinge_axis()[0] + 0.1
    return post(0, 0, start, 1.5, 3).rotate(Axis.Y, 90).moved(Location((0, lock_y(name), 3.4)))


def rails(half):
    """C section. The return on the reading side slides into a longitudinal groove."""
    added, removed = c.hinge(half, BOTTOM)
    for name, (y0, y1) in zip(("lower", "upper"), spans()):
        rail = box(c.hinge_axis()[0], 0, y0, y1, c.Z_FACE, c.Z_RIM)
        for barrel in added:
            if y0 <= barrel.center().Y <= y1 and barrel.bounding_box().min.X < c.hinge_axis()[0] - 1:
                rail += barrel
        for tool in removed:
            rail -= tool
        rail -= c.spine_round()
        rail -= box(-1.6, 1, y0 - 1, y1 + 1, 1.1, 5.95)
        rail += box(0, 2.5, y0, y1, 9.1, c.Z_RIM)
        rail += box(1.55, 2.5, y0, y1, 7.9, 9.1)
        yield rail - lock_bore(name, p.PIN_BORE_RUN)


def carrier(half):
    """The glass recess, panel ledge and notched backing lift out together."""
    shape = slab(rect(*CARRIER), c.Z_PCB_B, c.Z_BEZEL_TOP)
    shape -= slab(rect(*c.panel_pocket()), c.Z_PANEL_BACK, c.cover_ledge_z())
    shape -= slab(rect(*c.cover_pocket()), c.cover_ledge_z(), 10)
    for zone in c.model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        f = p.FPC_FOLD_GAP
        shape -= box(bb.min.X - f, bb.max.X + f, bb.min.Y - f, bb.max.Y + f, 5, c.Z_PANEL_FRONT)
    if half == "A":
        for face in c.usb_leg_reliefs():
            shape -= slab(face, 5, c.Z_PANEL_BACK - p.FLOOR_MIN)
    return shape


def shell(half):
    shape = slab(c.outer_outline(BOTTOM), c.Z_PCB_B, c.Z_RIM)
    x0, x1, y0, y1 = CARRIER
    shape -= slab(rect(x0 - PLAY, x1 + PLAY, y0 - PLAY, y1 + PLAY), 5, c.Z_BEZEL_TOP)
    shape -= slab(rect(*c.frame_window()), 9, 11)
    shape -= c.opening_chamfer(c.frame_window(), c.Z_RIM, 1)
    shape -= c.bevel(c.Z_RIM, p.RIM_CHAMFER, False, x_min=3, bottom=BOTTOM)
    for y0, y1 in spans():
        shape -= box(-1, 2.5 + PLAY, y0 - PLAY, y1 + PLAY, 9.1 - PLAY, 11)
        shape -= box(1.55 - PLAY, 2.5 + PLAY, y0 - PLAY, y1 + PLAY, 7.9 - PLAY, 9)
        shape -= box(-1, PLAY, y0 - PLAY, y1 + PLAY, 5, 9)
    shape += c.frame_guard()
    for x, y in bolts():
        shape += post(x, y, INSERT_Z, 5.6, c.Z_PCB_B - INSERT_Z)
        shape -= post(x, y, 4, p.INSERT_HOLE, INSERT_Z + p.INSERT_LENGTH + p.INSERT_HOLE_EXTRA - 4)
    for _, y in c.closure_magnet_centres():
        shape -= c.closure_magnet_pocket(75, y)
    for y in KEY_Y:
        if half == "A":
            key = slab(
                rect(KEY_X - KEY_WIDTH / 2, KEY_X + KEY_WIDTH / 2, y - KEY_LENGTH / 2, y + KEY_LENGTH / 2),
                c.Z_RIM,
                c.Z_RIM + KEY_HEIGHT,
            )
            shape += chamfer(key.edges().group_by(Axis.Z)[-1], 0.2)
        else:
            w, h = KEY_WIDTH / 2 + KEY_PLAY, KEY_LENGTH / 2 + KEY_PLAY
            shape -= box(KEY_X - w, KEY_X + w, y - h, y + h, c.Z_RIM - KEY_DEPTH, 11)
    if half == "A":
        shape -= c.usb_opening(bottom=BOTTOM)
    return shape


def grip():
    """Relieve the grip between the button and screw lands, ramping into the outer edge."""
    for start, end in [(18, 34), (59, 67), (78, 104)]:
        path = Polygon((65, -2), (81, -2), (81, 0.7), (74, 0.7), (65, -0.1), align=None)
        tool = extrude(Plane.XZ * path, end - start, dir=(0, 1, 0)).moved(Location((0, start, 0)))
        ramp = Polygon((start, -2), (end, -2), (end, -0.1), (end - 3, 0.7), (start + 3, 0.7), (start, -0.1), align=None)
        yield tool & extrude(Plane.YZ * ramp, 82, dir=(1, 0, 0))


def back(half):
    shape = slab(c.outer_outline(BOTTOM), c.Z_FACE, c.Z_PCB_B) - slab(c.cavity_outline(), c.Z_FLOOR, 7)
    for support in c.ledges(half):
        shape += support
    if half == "A":
        shape += c.display_guides()
        shape -= c.usb_opening(bottom=BOTTOM)
        for cut in c.sd_openings(BOTTOM) + c.antenna_cable_cuts():
            shape -= cut
        shape -= c.reset_hole(BOTTOM)
    else:
        x, y = p.HALL_SENSOR_XY
        d, t = p.PRINT_TRIGGER_MAGNET
        top = c.trigger_magnet_top_z()
        shape += post(x, y, c.Z_FLOOR - 0.01, 2 * c.trigger_boss_radius(), top - c.Z_FLOOR + 0.01)
        shape -= post(x, y, top - t, d + 2 * p.MAGNET_POCKET_GAP, t + 0.1)
        shape -= c.cell_wall_pocket()
        for face in c.cell_lead_pockets():
            shape -= slab(face, c.Z_FACE + p.FLOOR_MIN, c.Z_FLOOR + 0.1)
        shape -= slab(c.mark_face(), -1, c.Z_FACE + p.MARK_DEPTH)
        for cut in grip():
            shape -= cut
    for pocket in c.floor_pockets(half):
        shape -= pocket
    for name in p.SWITCHES[half]:
        for cut in c.plunger_cuts(half, name):
            shape -= cut
    shape -= c.scallop(half)
    for x, y in bolts():
        shape -= post(x, y, -1, p.SCREW_CLEARANCE, 8)
        shape -= post(x, y, -1, p.SCREW_HEAD_BORE[0], HEAD_Z + 1)
        shape -= post(x, y, INSERT_Z - PLAY, 5.6 + 2 * PLAY, 2)
    for y0, y1 in spans():
        shape += box(-1.25, 0, y0, y1, 1.1 + PLAY, c.Z_PCB_B)
    for name in ("lower", "upper"):
        shape -= lock_bore(name, p.PIN_BORE_PRESS)
    for cut in c.flex_slot_cuts():
        shape -= cut
    return shape - c.bevel(c.Z_FACE, p.FACE_CHAMFER, True, x_min=0.5, bottom=BOTTOM)


@cache
def parts(half):
    if p.SLA or p.COMPACT or p.FLEX_CLAMP:
        raise ValueError("Use the Rev A FDM heat-set profile")
    lower, upper = rails(half)
    return {"lower": lower, "upper": upper, "shell": shell(half), "carrier": carrier(half), "back": back(half)}
