"""Section normal to the CNC pin. Coordinates are (x, z) on B, from B to A."""

from math import cos, radians, sin

import numpy as np

import cnc_case as c
import hinge_route
import params as p

MID = c.Z_RECESS - p.LEATHERETTE_TAPE - p.LEATHERETTE_THICKNESS / 2
R = p.CNC_FLEX_RADIUS


def endpoint(angle, x, z):
    t = radians(angle)
    dx, dz = x - c.AX, c.AZ + c.lift("A") - z
    return np.array(
        [c.AX + dx * cos(t) - dz * sin(t), c.AZ + dx * sin(t) + dz * cos(t)]
    )


def rolling(angle):
    return hinge_route.rolling(angle, (c.AX,c.AZ), c.lift("A"), p.CNC_HINGE_FLEX_LENGTH, p.CNC_FLEX_RELEASE-0.25, R)


def wrap_path(angle):
    return hinge_route.wrap_path(angle, (c.AX,c.AZ), c.lift("A"), MID, p.CNC_WRAP_RUN,
                                 [0, 0, 1, 1.65, 1.85], [3, 3, 2.5, 2, 1.4, 1.2, 1, 0.8])


def route(angle):
    return rolling(angle), wrap_path(angle)[0]


def flex_envelope(angle):
    y0,y1 = c.flex_span()
    return hinge_route.flex_envelope(rolling(angle),y0+p.CNC_FLEX_GAP,y1-p.CNC_FLEX_GAP)
