"""Rev B sketch, not the build: the hinge flex replaced by a bundle of fine
stranded wires along the hinge axis (Albert, 2026-11-30).

Run with `uv run --only-group mechanical python sketch_wire_spine.py` from
mechanical/reference. It writes to mechanical/exports/sketch-wire-spine and
changes nothing case.py builds.

On the print case: the steel pins stay at the ends, as built. The open flex
span closes. The middle of the spine becomes three hollow knuckles, A, B, A,
with a bore on the axis for the bundle, in a barrel grown from 5.0 to 5.4.
The bundle runs round along the axis and fans out flat where it leaves the
bore: into Half A at Half A's hinge connector, into Half B through a slot in
Half B's knuckle further along the spine. Opening the book twists the round
run half a turn; nothing in it bends.
"""

import math
from pathlib import Path

from build123d import Align, Axis, Box, Compound, Cylinder, Location, export_step, export_stl

import case
import params as p

OUT = Path(__file__).resolve().parents[1] / "exports" / "sketch-wire-spine"

# The wires (dip-4ag sourcing): 18 signals in CnC Tech 10064-34 FEP, 0.33 mm
# across, and 4 power in 10064-30, 0.50 mm.
SIGNAL_WIRES, SIGNAL_OD = 18, 0.33
POWER_WIRES, POWER_OD = 4, 0.50
BUNDLE_DIAMETER = 2.0  # round, along the axis
RIBBON = SIGNAL_WIRES * SIGNAL_OD + POWER_WIRES * POWER_OD  # fanned flat, side by side
RIBBON_THICKNESS = POWER_OD
BORE = 2.6  # radial play 0.3 round the bundle
# The barrel grown 0.4 for the bore's wall and a thicker stop foot over the
# exit slots (Albert, 2026-11-30). case.py reads BARREL_R when it builds, so
# this sketch sets it for everything it draws.
BARREL_DIAMETER = 5.4
case.BARREL_R = BARREL_DIAMETER / 2
EXIT_WIDTH = math.ceil(RIBBON + 0.5)  # along the spine, the fanned wires and play
EXIT_Y = {"A": p.HINGE_CONN_Y["A"], "B": 96.0}  # Half B's Rev B connector moves here
# Middle knuckles: Half A's runs on from the bottom pin's knuckle past its
# exit, Half B's holds its exit, Half A's again runs to the top pin's.
SPLIT = (66.0, 108.0)


def layout():
    e = p.HINGE_CARTRIDGE["half_length"]
    g = p.KNUCKLE_GAP
    b, t = case.BOTTOM, case.TOP
    s0, s1 = SPLIT
    return [
        ("A", b, b + e),
        ("B", b + e + g, b + 3 * e - g),
        ("A", b + 3 * e, s0),
        ("B", s0 + g, s1 - g),
        ("A", s1, t - 3 * e),
        ("B", t - 3 * e + g, t - e - g),
        ("A", t - e, t),
    ]


def spans(half):
    return [(y0, y1) for owner, y0, y1 in layout() if owner == half]


def leg_z():
    """The ribbon's centre under the board, 0.1 clear of its underside."""
    return case.board_slab("B").bounding_box().min.Z - RIBBON_THICKNESS / 2 - 0.1


CUT_CLEAR = 0.1  # round the wires, in their slots
# Where each leg turns straight down, in the half's local (x, z): 1.19 mm of
# skin to the spine's outside and about 1 mm to the foot's inner face, so
# both print solid. search_leg_turn finds 1.33 outside, but only by leaving
# a sliver on the inner face.
LEG_TURN = (-1.4, 8.8)


def leg_path():
    """(x, z) points of the fanned wires' centre line in their own half: from
    the axis down and inwards to LEG_TURN, straight down inside the stop
    foot, then in under the board. Nothing of it opens on the spine's
    outside, and it stays wholly on its own side of the axis, where the
    other half's stop foot lies open flat."""
    ax, az = case.hinge_axis()
    x, z = LEG_TURN
    return [(ax, az), (x, z), (x, leg_z()), (p.HINGE_CONN_FROM_SPINE + 1.7, leg_z())]


def skin(turn=None):
    """The thinnest wall, in section, between an exit slot and the spine's
    outside: every face of the knuckle and stop foot but the foot's inner
    face, x = 0, which looks into the half."""
    import shapely
    from shapely.geometry import LineString, Point, box

    ax, az = case.hinge_axis()
    outer = Point(ax, az).buffer(case.BARREL_R, 256).union(box(ax, case.Z_FACE, 0.0, case.Z_RIM))
    visible = outer.boundary.difference(LineString([(0, case.Z_FACE - 1), (0, case.Z_RIM + 1)]).buffer(1e-6))
    pts = leg_path() if turn is None else [(ax, az), turn, (turn[0], leg_z()), (6.0, leg_z())]
    r = RIBBON_THICKNESS / 2 + CUT_CLEAR
    cut = shapely.union_all([LineString([a, b]).buffer(r, 64) for a, b in zip(pts, pts[1:])])
    return cut.distance(visible)


def search_leg_turn():
    ax, az = case.hinge_axis()
    # The slot stays inside the foot: past x = 0 it would cut into the bezel's place.
    x_max = -(RIBBON_THICKNESS / 2 + CUT_CLEAR)
    tries = [(ax + 0.05 * i, z / 10) for i in range(1, 60) if ax + 0.05 * i <= x_max for z in range(60, int(az * 10))]
    return max(tries, key=skin)


def rod(a, b, r, y):
    """A cylinder from a to b, points (x, z) at y."""
    (x0, z0), (x1, z1) = a, b
    length = math.hypot(x1 - x0, z1 - z0)
    c = Cylinder(r, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return c.rotate(Axis.Y, math.degrees(math.atan2(x1 - x0, z1 - z0))).moved(Location((x0, y, z0)))


def bar(a, b, r, y, width):
    """A slot from a to b, points (x, z), 2r across and width along y, with
    round ends so the bundle can turn at each point."""
    (x0, z0), (x1, z1) = a, b
    length = math.hypot(x1 - x0, z1 - z0)
    slot = Box(length, width, 2 * r).rotate(Axis.Y, math.degrees(math.atan2(-(z1 - z0), x1 - x0)))
    slot = slot.moved(Location(((x0 + x1) / 2, y, (z0 + z1) / 2)))
    for x, z in (a, b):
        slot += case.along_y(r, y - width / 2, y + width / 2, x, z)
    return slot


def exit_cut(half):
    """The slot the wires leave the bore by, fanned flat: EXIT_WIDTH along
    the spine, a ribbon's thickness across."""
    r = RIBBON_THICKNESS / 2 + CUT_CLEAR
    pts = leg_path()
    return [bar(a, b, r, EXIT_Y[half], EXIT_WIDTH) for a, b in zip(pts, pts[1:])]


def wire_hinge(half):
    """case.hinge with the flex span closed, bored and slotted."""
    ax, az = case.hinge_axis()
    added = [case.knuckle(y0, y1) for y0, y1 in spans(half)]
    added.append(case.box(ax, 0.0, case.BOTTOM, case.TOP, case.Z_FACE, case.Z_RIM))  # stop feet, full length
    removed = []
    g = p.KNUCKLE_GAP
    for y0, y1 in spans(case.other(half)):
        removed.append(case.along_y(case.BARREL_R + p.SWEEP_GAP, y0 - g, y1 + g, ax, az))
    bore = p.PIN_BORE_PRESS if half == p.MIDDLE_KNUCKLE_HALF else p.PIN_BORE_RUN
    r = case.pin_reach()
    removed += [case.along_y(bore / 2, case.BOTTOM - 1.0, case.BOTTOM + r, ax, az), case.along_y(bore / 2, case.TOP - r, case.TOP + 1.0, ax, az)]
    y0, y1 = sorted(EXIT_Y.values())
    removed.append(case.along_y(BORE / 2, y0 - EXIT_WIDTH, y1 + EXIT_WIDTH, ax, az))
    removed += exit_cut(half)
    return added, removed


def bundle(half_a_angle=None):
    """The wires as solids: Half B's fanned leg, the round run along the
    axis, Half A's fanned leg (in Half A's local frame; placed if an angle is given)."""
    ax, az = case.hinge_axis()
    rb = BUNDLE_DIAMETER / 2

    def leg(y):
        pts = leg_path()
        out = bar(pts[0], pts[1], RIBBON_THICKNESS / 2, y, RIBBON)
        for a, b in zip(pts[1:], pts[2:]):
            out += bar(a, b, RIBBON_THICKNESS / 2, y, RIBBON)
        return out

    y0, y1 = sorted(EXIT_Y.values())
    run = case.along_y(rb, y0, y1, ax, az)
    a, b = leg(EXIT_Y["A"]), leg(EXIT_Y["B"])
    if half_a_angle is not None:
        a = case.place_a(a, half_a_angle)
    return run + b + a


def twist_strain(radius, length, turn=math.pi):
    """Peak stretch of a wire at radius from the axis, twisted turn over length."""
    return math.hypot(length, radius * turn) / length - 1


def main():
    case.hinge = wire_hinge  # case.tray looks it up at call time
    OUT.mkdir(parents=True, exist_ok=True)
    trays = {h: case.tray(h) for h in "AB"}

    run = abs(EXIT_Y["B"] - EXIT_Y["A"])
    outer = BUNDLE_DIAMETER / 2 - SIGNAL_OD / 2
    print(f"barrel {BARREL_DIAMETER}, bore {BORE}, bore wall {(BARREL_DIAMETER - BORE) / 2:.2f}; ribbon {RIBBON:.2f} x {RIBBON_THICKNESS}, slot {EXIT_WIDTH} along the spine")
    print(f"thinnest skin over the exit slots {skin():.2f} mm")
    print(f"twisting run {run:.1f} mm; outer wire stretch {100 * twist_strain(outer, run):.3f}%")
    for angle in (0, 20, 90, 160, 180):
        clash = case.place_a(trays["A"], angle) & trays["B"]
        v = sum(s.volume for s in clash.solids())
        print(f"{angle:3d} deg: tray overlap {v:.4f} mm3")
    for angle in (0, 90, 180):
        wires = bundle(angle)
        others = [case.place_a(trays["A"], angle), trays["B"], case.board_slab("B"), case.place_a(case.board_slab("A"), angle)]
        v = [sum(s.volume for s in (wires & o).solids()) for o in others]
        print(f"{angle:3d} deg: bundle overlap with tray A, tray B, board B, board A {[round(x, 4) for x in v]} mm3")
    print(f"leg centre z {leg_z():.2f}, floor z {case.Z_FLOOR:.2f}, axis {case.hinge_axis()}")

    for angle, name in ((0, "closed"), (180, "open-flat")):
        parts = [case.place_a(trays["A"], angle), trays["B"], bundle(angle)]
        for h in "AB":
            for piece in (case.board_slab(h), case.panel(h)):
                parts.append(case.place_a(piece, angle) if h == "A" else piece)
        export_step(Compound(children=parts), OUT / f"wire-spine-{name}.step")
    for h in "AB":
        shape = trays[h]
        if h == "A":
            shape = case.place_a(shape, 180)
        export_stl(shape.moved(Location((0, 0, -shape.bounding_box().min.Z))), OUT / f"tray-{h.lower()}.stl", tolerance=0.01, angular_tolerance=0.1)
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")


if __name__ == "__main__":
    main()
