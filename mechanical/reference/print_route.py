"""FDM hinge with taped ends and the original one-piece cover."""

import math

import case
import hinge_route
import params as p

MID = case.Z_FACE - p.LEATHERETTE_TAPE - p.LEATHERETTE_THICKNESS / 2
R = 2.1


def closed_angle():
    """First contact at the fore end of the two flat frame lands."""
    ax, _ = case.hinge_axis()
    return -math.degrees(
        2 * math.atan(p.PRINT_HINGE_RAISE / (case.fore_face() - p.RIM_CHAMFER - ax))
    )


def rolling(angle):
    return hinge_route.rolling(
        angle, case.hinge_axis(), 0, p.PRINT_HINGE_FLEX_LENGTH, p.PRINT_FLEX_RELEASE, R
    )


def wrap_path(angle):
    """Trial schedule for the untaped 26.3 mm bridge."""
    return hinge_route.wrap_path(
        angle,
        case.hinge_axis(),
        0,
        MID,
        case.leatherette_wrap_run(),
        [0, 0, 1.2, 2.2, 2.6],
        [4, 4, 2.5, 2, 1.4, 1.2, 1, 0.7],
    )


def route(angle):
    return rolling(angle), wrap_path(angle)[0]


def flex_envelope(angle):
    y0, y1 = case.flex_span()
    return hinge_route.flex_envelope(rolling(angle), y0 + p.FLEX_GAP, y1 - p.FLEX_GAP)
