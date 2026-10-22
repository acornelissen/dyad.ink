"""The book-spine coupon (dip-2w6): a test print, not the case.

Two pivots, one per half, with a spine plate between them, so a leatherette
cover can run unbroken over the spine. Stub halves on the full-length spine,
1.5 mm pins, knuckles sized for the ST-4A cartridge.

Everything is built open flat in Half A's local frame (model.py): A from its
spine edge at x = 0, the plate between the pivots, B beyond it, mirrored. y up
from the bottom edge, z from the covering's outside; the plastic faces sit at
PRINT_FACE_Z, as in the print case.
"""

import functools
import math

from build123d import Axis, Plane

import case
import model
import params as p

E = p.HINGE_CARTRIDGE["half_length"]
G = p.KNUCKLE_GAP
L = p.HALF_LENGTH
R = p.SPINE_KNUCKLE_RADIUS
S = p.SPINE_STUB_WIDTH
Z_FACE = p.PRINT_FACE_Z
Z_RIM = model.half_body_thickness()


def pivot_z():
    """Each knuckle meets the plastic face, so the covering runs over it."""
    return Z_FACE + R


def pivot_spacing():
    """Closed, each pivot sits pivot_z in from its own outer face."""
    return model.closed_body_thickness() - 2 * pivot_z()


def pivot_xz(joint):
    return (0.0 if joint == "A" else -pivot_spacing()), pivot_z()


def knuckles():
    """(owner, y0, y1) at each end, the same at both joints: half, plate,
    half, so each of two cartridges per end straddles its own split (MEC-04)."""
    out = []
    for a, b, c, d in ((0.0, E, 3 * E, 4 * E), (L - 4 * E, L - 3 * E, L - E, L)):
        out += [("half", a, b), ("plate", b + G, c - G), ("half", c, d)]
    return out


def spans(owner):
    return [(y0, y1) for o, y0, y1 in knuckles() if o == owner]


def leather_span():
    """The covering runs between the knuckles at each end, which stay bare."""
    return 4 * E + G, L - 4 * E - G


def flex_span():
    return case.flex_span()


def flex_z():
    """The flex's tunnel runs through the middle of the plate."""
    return (Z_FACE + pivot_z()) / 2


def flex_growth():
    """Closed, the flex wraps a quarter turn round each pivot, flex_z below it."""
    return 2 * (math.pi / 2) * (pivot_z() - flex_z())


def pin_bore_length():
    return p.SPINE_PIN_LENGTH + 0.5


def leather_length(kind):
    """Across the spine, fore-edge to fore-edge. Plain: unbonded over each
    joint, it spans the closed notch from the half's corner to the plate's.
    Pleated: it dives into each slot and back."""
    flat = 2 * S + pivot_spacing()
    if kind == "plain":
        return flat + 2 * math.sqrt(2) * R
    return flat + 4 * p.SPINE_PLEAT_DEPTH


def leather_rows(kind):
    """y span of each leather piece."""
    y0, y1 = leather_span()
    return (y0, p.SPINE_PLEAT_FROM) if kind == "plain" else (p.SPINE_PLEAT_FROM, y1)


def joint_marks(kind):
    """Along the leather piece from Half A's fore-edge: (bond, fold) lines.
    Bond lines are where the glue stops; folds are the bottom of each pleat."""
    w = pivot_spacing()
    if kind == "plain":
        a = math.sqrt(2) * R
        return [S, S + a, S + a + w, S + 2 * a + w], []
    # Up the half's spine face, over the slot's top, down the plate's end.
    d, s = p.SPINE_PLEAT_DEPTH, p.SPINE_PLEAT_SLOT
    return [], [S + d + s / 2, S + 3 * d + w - s / 2]


# --------------------------------------------------------------------------
# Pieces
# --------------------------------------------------------------------------


def knuckle_rods(x, owner, radius, grow=0.0):
    return [case.along_y(radius, y0 - grow, y1 + grow, x, pivot_z()) for y0, y1 in spans(owner)]


def pin_bores(x, diameter):
    b = pin_bore_length()
    return [case.along_y(diameter / 2, -1.0, b, x, pivot_z()), case.along_y(diameter / 2, L - b, L + 1.0, x, pivot_z())]


@functools.cache
def stub_a():
    shape = case.box(0.0, S, 0.0, L, Z_FACE, Z_RIM)
    for rod in knuckle_rods(0.0, "half", R):
        shape += rod
    for rod in knuckle_rods(0.0, "plate", R + p.SWEEP_GAP, G):
        shape -= rod
    for bore in pin_bores(0.0, p.PIN_BORE_PRESS):
        shape -= bore
    # Open-top pocket for the flex, so it can be seen and taped down.
    f0, f1 = flex_span()
    shape -= case.box(-1.0, p.SPINE_FLEX_POCKET, f0, f1, flex_z() - p.SPINE_FLEX_CHANNEL / 2, Z_RIM + 1.0)
    return shape


@functools.cache
def plate():
    w = pivot_spacing()
    shape = case.box(-w, 0.0, 0.0, L, Z_FACE, pivot_z())
    for x in (0.0, -w):
        for rod in knuckle_rods(x, "plate", R):
            shape += rod
        for rod in knuckle_rods(x, "half", R + p.SWEEP_GAP, G):
            shape -= rod
        for bore in pin_bores(x, p.PIN_BORE_RUN):
            shape -= bore
    f0, f1 = flex_span()
    h = p.SPINE_FLEX_CHANNEL / 2
    shape -= case.box(-w - 1.0, 1.0, f0, f1, flex_z() - h, flex_z() + h)
    # Pleat slots between each half's spine face and the plate's end.
    y0, y1 = leather_rows("pleated")
    top = Z_FACE + p.SPINE_PLEAT_DEPTH
    s = p.SPINE_PLEAT_SLOT
    shape -= case.box(-s, 1.0, y0, y1, Z_FACE - 1.0, top)
    shape -= case.box(-w - 1.0, -w + s, y0, y1, Z_FACE - 1.0, top)
    return shape


@functools.cache
def piece(name):
    """'A', 'plate' or 'B', open flat in Half A's frame."""
    if name == "A":
        shape = stub_a()
    elif name == "plate":
        shape = plate()
    else:
        shape = stub_a().mirror(Plane.YZ.offset(-pivot_spacing() / 2))
    shape.label = f"spine coupon {name}"
    return shape


def turn(shape, joint, angle):
    """Turn a solid about a pivot: positive closes the book."""
    x, z = pivot_xz(joint)
    return shape.rotate(Axis((x, 0, z), (0, 1, 0)), angle)


def place(alpha, beta):
    """(A, plate, B) with joint A at alpha and joint B at beta degrees:
    0 flat, 90 closed. A stays put."""
    b = turn(turn(piece("B"), "B", beta), "A", alpha)
    return piece("A"), turn(piece("plate"), "A", alpha), b
