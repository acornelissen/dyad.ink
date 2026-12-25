"""Section normal to the CNC pin. Coordinates are (x, z) on B, from B to A."""

from math import cos, radians, sin

import numpy as np

import cnc_case as c
import hinge_route
import params as p

MID = c.recess_z("B") - p.LEATHERETTE_TAPE - p.LEATHERETTE_THICKNESS / 2
R = p.CNC_FLEX_RADIUS


def endpoint(angle, x, z):
    t = radians(angle)
    dx, dz = x - c.AX, c.AZ + c.lift("A") - z
    return np.array(
        [c.AX + dx * cos(t) - dz * sin(t), c.AZ + dx * sin(t) + dz * cos(t)]
    )


def bend_radius(angle):
    """The narrow spine cannot store the full 22.1 mm flex at R2.10 flat."""
    return np.interp(angle, [150, 180], [R, p.CNC_FLAT_FLEX_RADIUS])


def rolling(angle):
    # The trial bend rolls back towards the lip as the gap closes up flat.
    limit = np.interp(angle, [150, 180], [1.25, 0.94])
    return hinge_route.rolling(
        angle, (c.AX, c.AZ), c.lift("A"), p.CNC_HINGE_FLEX_LENGTH, limit, bend_radius(angle)
    )


def wrap_path(angle):
    # The bridge runs between the two outer recesses. The cable above
    # only sees the ledge offset because the boards retain their datum.
    offset = c.lift("A") + c.recess_z("B") - c.recess_z("A")
    return hinge_route.wrap_path(
        angle,
        (c.AX, c.AZ),
        offset,
        MID,
        p.CNC_WRAP_RUN,
        [0, 1.25, 1.65, 1.96, 1.47],
        [3, 3, 2.5, 2, 1.7, 1.4, 1, 0.4],
    )


def route(angle):
    return rolling(angle), wrap_path(angle)[0]


def flex_envelope(angle):
    y0, y1 = c.flex_span()
    return hinge_route.flex_envelope(rolling(angle), y0 + p.CNC_FLEX_GAP, y1 - p.CNC_FLEX_GAP)
