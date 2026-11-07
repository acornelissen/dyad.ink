"""Alternative 2 hinge (dip-3jm.29): the flex hidden in a closed barrel.

A study, not a case. It changes nothing in case.py; it takes the Rev A
print case's frame, barrel and boards as ordered, and asks whether a flex
wound round the axis, flip-phone style, can cross the hinge with nothing
of it in sight at any angle.

Why the flex has to run along the axis (dip-1qi): the flex is fixed to
both halves. Where it passes from one half into a barrel wall owned by the
other, that point sweeps half a turn of the wall as the book opens, so the
wall needs a window. A crossing that hides nothing is one that leaves a
knuckle axially, through the plain joint between two knuckles, inside the
bore. So Half A's flex enters a knuckle of A's, Half B's enters a knuckle
of B's further along the spine, and between them the flex winds round the
axis as a helix. Opening the book winds or unwinds the helix by half a
turn; its radius changes, its angle does not.

The boards set the rest. J6 and J1 sit at the same height along the spine,
so one end has to jog along it. Half A's floor carries the antenna cable up
its spine wall, and Half B's cell sits beside the spine above J1, so Half
B's end jogs down, across B's tray floor: Half B's entry sits below J1.
Only 3 mm stand between J1's mouth and the spine, too little for a 12.5 mm
strip to turn in, so B's end reaches J1 by two U-turns, folded once (the
flex is then a "Z" laid flat). Each U-turn keeps every conductor's height
along the spine, and the jog's two turns cancel, so finger n of P1 still
meets J1 pin 25 - n, as on the straight strip.

Same frame as case.py: each half's local x from the spine, y up from the
bottom edge, z from the outer face. Values marked "study" are this study's
choices, not settled.
"""

import json
import math
from pathlib import Path

import case
import model
import params as p

T = p.HINGE_FLEX_THICKNESS
WIDTH = p.HINGE_FLEX_WIDTH

# NextPCB's rule for 10,000 or more dynamic cycles, 30 x thickness
# (NextPCB, 2026-10-09; docs/schematic.md 3.7). JLCPCB gives only its
# static rule, HINGE_FLEX_MIN_BEND (6 x thickness).
DYNAMIC_BEND = 30 * T
STATIC_BEND = p.HINGE_FLEX_MIN_BEND

# study: radial gap between the helix and the bore wall at its widest.
HELIX_BORE_GAP = 0.2
# study: axial gap between turns of the helix, so neighbouring turns never ride on each other.
HELIX_TURN_GAP = 0.5
# study: clearance from the flex to anything hanging from Half B's board.
PART_GAP = 0.2
# study: inner radius of each in-plane turn of the outline, at the strip's inner edge.
OUTLINE_INNER_RADIUS = 1.0


# --------------------------------------------------------------------------
# The helix in the bore
# --------------------------------------------------------------------------


def bore_radius():
    """The barrel's bore with MEC-07's wall: 4.3 mm."""
    return case.BARREL_R - p.MIN_WALL


def helix_max_radius():
    """The flex's mid-plane at its widest, clear of the bore wall."""
    return bore_radius() - HELIX_BORE_GAP - T / 2


def helix_for(r_min):
    """The helix that turns half a turn between r_min and the bore.

    Laid flat, the helix is a straight band at a fixed angle to the
    circumference: its length S and axial run D never change, so neither
    does the circumferential run C = S cos(alpha), and the radius is C over
    the angle it wraps. Half a turn more wrap takes it from the widest
    radius to r_min. The band's turns stay apart while one turn's
    circumference, across the band, is wider than the band.

    Returns (C, alpha, D, S)."""
    c = math.pi / (1 / r_min - 1 / helix_max_radius())
    sin_a = (WIDTH + HELIX_TURN_GAP) / (2 * math.pi * r_min)
    if sin_a >= 1:
        return None
    a = math.asin(sin_a)
    return c, a, c * math.tan(a), c / math.cos(a)


def helix():
    """The helix with the shortest axial run, over the radii the dynamic
    rule allows: (r_min, C, alpha, D, S)."""
    best = None
    steps = 400
    lo, hi = DYNAMIC_BEND, helix_max_radius()
    for i in range(steps):
        r = lo + (hi - lo) * i / steps
        h = helix_for(r)
        if h and (best is None or h[2] < best[3]):
            best = (r, *h)
    return best


def helix_radius(wrap):
    """The helix's radius when it wraps `wrap` radians."""
    _, c, _, _, _ = helix()
    return c / wrap


def helix_wraps():
    """(widest, tightest) wrap, half a turn apart."""
    r_min, c, _, _, _ = helix()
    return c / helix_max_radius(), c / r_min


# --------------------------------------------------------------------------
# Along the spine: entries and knuckles
# --------------------------------------------------------------------------


def entry_span(half):
    """(y0, y1) where each half's flex enters its own knuckle. Half A's
    runs straight out of J6, as the straight strip does. Half B's sits the
    helix's axial run below it, rounded down to the half millimetre."""
    w = WIDTH / 2
    ya = p.HINGE_CONN_Y["A"]
    if half == "A":
        return ya - w, ya + w
    _, _, _, d, _ = helix()
    yb = math.floor((ya - d) * 2) / 2
    return yb - w, yb + w


def knuckle_layout():
    """(owner, y0, y1) of every knuckle along the spine, as
    case.knuckle_layout, but closed across the flex: Half B's bottom end
    knuckle grows up past B's entry, and Half A's middle knuckle runs from
    there past A's entry to the top end, as one tube. Their joint sits
    midway between the two entries. The top end is case.py's."""
    e = p.HINGE_CARTRIDGE["half_length"]
    g = p.KNUCKLE_GAP
    b0, b1 = entry_span("B")
    a0, a1 = entry_span("A")
    joint = (b1 + a0) / 2
    bottom, top = case.BOTTOM, case.TOP
    return [
        ("A", bottom, bottom + e),
        ("B", bottom + e + g, joint - g / 2),
        ("A", joint + g / 2, top - 3 * e),
        ("B", top - 3 * e + g, top - e - g),
        ("A", top - e, top),
    ]


def owner_at(y):
    for owner, y0, y1 in knuckle_layout():
        if y0 <= y <= y1:
            return owner
    return None


def bottom_pin():
    """(y0, y1) of the bottom pin: pressed into A's end knuckle, running in
    B's, pressed PIN_DEPTH into A's long knuckle. It passes through the
    helix on the axis."""
    _, long_knuckle_start, _ = knuckle_layout()[2]
    return case.BOTTOM, long_knuckle_start + p.PIN_DEPTH


# --------------------------------------------------------------------------
# Half B's end: across the tray floor and back under J1
# --------------------------------------------------------------------------


def board_part_boxes(half):
    """board_parts.json's boxes in the half's local frame:
    (x0, x1, y0, y1, height below the component face)."""
    raw = json.loads((Path(__file__).resolve().parent / "board_parts.json").read_text())[half]
    out = []
    for bx0, bx1, y0, y1, h in raw:
        x0, x1 = sorted((model.to_board_x(half, bx0), model.to_board_x(half, bx1)))
        out.append((x0, x1, y0, y1, h))
    return out


def j1_box():
    """J1's body: the part box round its origin."""
    x, y = p.HINGE_CONN_FROM_SPINE, p.HINGE_CONN_Y["B"]
    hits = [b for b in board_part_boxes("B") if b[0] <= x <= b[1] and b[2] <= y <= b[3]]
    return min(hits, key=lambda b: (b[1] - b[0]) * (b[3] - b[2]))


def layer_z():
    """(floor, middle, top): mid-plane heights of the three layers of B's
    end. The floor layer lies on the tray floor, the top layer is J1's
    slot, and the middle one sits halfway, so both U-turns share a radius."""
    floor = case.Z_FLOOR + T / 2
    top = model.hinge_flex_z()
    return floor, (floor + top) / 2, top


def u_turn_radius():
    floor, middle, _ = layer_z()
    return (middle - floor) / 2


def outline_turn_radius():
    """Centre-line radius of each in-plane turn on B's floor."""
    return WIDTH / 2 + OUTLINE_INNER_RADIUS


def b_route():
    """Half B's end, from the spine wall to J1's tip, as named centre-line
    segments: (name, length, x0, x1, y0, y1, z) footprints in B's frame.

    On the floor: in from the spine at B's entry, a left turn up the spine,
    a right turn back across under J1, then the first U-turn up to the
    middle layer, back to just short of J1's mouth, and the second U-turn
    up into J1. The last HINGE_FLEX_END_LENGTH is straight, stiffened."""
    floor, middle, top = layer_z()
    w = WIDTH / 2
    rc = outline_turn_radius()
    ru = u_turn_radius()
    b0, b1 = entry_span("B")
    yb = (b0 + b1) / 2
    yj = p.HINGE_CONN_Y["B"]
    x_in = p.MIN_WALL + p.BOARD_TO_WALL  # the tray's inside face, at the board's edge
    leg_x = x_in + rc  # centre line of the leg up the spine
    across = leg_x + rc  # where the floor run under J1 starts
    tip = p.HINGE_CONN_FROM_SPINE + p.FH34_FPC_END
    u2 = tip - p.HINGE_FLEX_END_LENGTH  # the second U-turn's start
    u1 = max(across, j1_box()[1] + PART_GAP)  # the first, past J1's back
    quarter = math.pi / 2 * rc
    return [
        ("in", x_in, 0.0, x_in, yb - w, yb + w, floor),
        ("turn left", quarter, x_in, leg_x + w, yb - w, yb + rc + w, floor),
        ("up the spine", yj - yb - 2 * rc, leg_x - w, leg_x + w, yb + rc, yj - rc, floor),
        ("turn right", quarter, leg_x - w, across, yj - rc - w, yj + w, floor),
        ("under J1", u1 - across, across, u1, yj - w, yj + w, floor),
        ("U-turn 1", math.pi * ru, u1, u1 + ru, yj - w, yj + w, middle),
        ("back", u1 - u2, u2, u1, yj - w, yj + w, middle),
        ("U-turn 2", math.pi * ru, u2 - ru, u2, yj - w, yj + w, top),
        ("stiffened end", tip - u2, u2, tip, yj - w, yj + w, top),
    ]


def conductor_direction():
    """The direction across the strip in which finger number rises, at J1,
    for a conductor that starts at J6 with it pointing +y. In-plane turns
    rotate it with the strip; a U-turn about an axis along y leaves it
    alone; the helix keeps it along the spine. +1: finger n of P1 meets
    J1's pin at the same side as on the straight strip (pin 25 - n)."""
    b = (0.0, 1.0)  # (x, y) in B's frame, along the conductors' order

    def turn(v, sign):  # +1 left, -1 right, by 90 degrees
        return (-sign * v[1], sign * v[0])

    for name, *_ in b_route():
        if name == "turn left":
            b = turn(b, 1)
        elif name == "turn right":
            b = turn(b, -1)
    return round(b[1])


# --------------------------------------------------------------------------
# Lengths
# --------------------------------------------------------------------------


def a_run():
    """From J6's tip to the bore wall under the axis, as the straight
    strip's run plus the climb from the slot into the bore."""
    ax, az = case.hinge_axis()
    climb = (az - helix_max_radius()) - model.hinge_flex_z()
    return p.HINGE_CONN_FROM_SPINE + p.FH34_FPC_END - ax + climb


def b_drop():
    """From the bore wall to B's spine at floor height: across under the
    axis and down."""
    ax, az = case.hinge_axis()
    return -ax + (az - helix_max_radius()) - layer_z()[0]


def flex_length():
    """Tip to tip along the centre line, the in-plane turns at their
    centre-line radius."""
    _, _, _, _, s = helix()
    return a_run() + s + b_drop() + sum(seg[1] for seg in b_route())


def report():
    r_min, c, a, d, s = helix()
    wraps = helix_wraps()
    lines = [
        f"bore {bore_radius():.2f}, helix radius {r_min:.2f} to {helix_max_radius():.2f} (dynamic rule {DYNAMIC_BEND:.2f})",
        f"helix: {math.degrees(a):.0f} deg to the circumference, {wraps[0] / 2 / math.pi:.2f} to {wraps[1] / 2 / math.pi:.2f} turns, run {d:.1f}, length {s:.1f}",
        f"entries: A {entry_span('A')[0]:.2f} to {entry_span('A')[1]:.2f}, B {entry_span('B')[0]:.2f} to {entry_span('B')[1]:.2f}",
        "knuckles: " + ", ".join(f"{o} {y0:.1f}-{y1:.1f}" for o, y0, y1 in knuckle_layout()),
        f"bottom pin {bottom_pin()[0]:.1f} to {bottom_pin()[1]:.1f}",
        f"B's end: U-turns at radius {u_turn_radius():.2f} (static rule {STATIC_BEND:.2f}), layers at z " + ", ".join(f"{z:.2f}" for z in layer_z()),
    ]
    lines += [f"  {n:14} {length:6.2f}" for n, length, *_ in b_route()]
    lines.append(f"flex length {flex_length():.1f} tip to tip (straight print strip {p.PRINT_HINGE_FLEX_LENGTH})")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
