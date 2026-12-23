"""FDM hinge with taped ends and the original one-piece cover."""

import math

import numpy as np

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


def trial_radius(angle):
    """The long open loop needs tighter bends to stay below the reading rim."""
    return np.interp(angle, [100, 150, 180], [R, 1.87, 1.80])


def rolling(angle):
    return hinge_route.rolling(
        angle,
        case.hinge_axis(),
        0,
        p.PRINT_HINGE_FLEX_LENGTH,
        min(0.70, p.PRINT_FLEX_RELEASE),
        trial_radius(angle),
    )


def wrap_path(angle):
    """One inward fold, with rounded shoulders to take up the bridge slack.

    Model two tangent arcs at each exit. They return to the original heading
    before the main fold starts. The schedule is a trial, not a prediction
    of the strip's springback or of the shape when resting on a table.
    """
    ax, az = case.hinge_axis()
    shoulder = 0.62
    turn = np.interp(angle, [55, 140, 180], [0, 1.45, 1.5])
    x = 2 * shoulder * math.sin(turn)
    drop = 2 * shoulder * (1 - math.cos(turn))
    radius = np.interp(
        angle,
        [0, 65, 85, 105, 125, 140, 150, 160, 170, 180],
        [4.5, 4, 3.65, 3.1, 2.65, 2.2, 1.95, 1.6, 1.16, 0.72],
    )
    path, crown, r, a = hinge_route.wrap_path(
        angle,
        (ax + x, az),
        0,
        MID - drop,
        case.leatherette_wrap_run() - 4 * shoulder * turn,
        [0] * 5,
        [radius] * 8,
    )
    if turn:
        phase = np.linspace(0, turn, 81)
        arc = shoulder * np.column_stack((-np.sin(phase), np.cos(phase) - 1))
        start = np.vstack((arc, 2 * arc[-1] - arc[-2:0:-1])) + [0, MID]
        # Reflect the shoulder about the same moving bisector as half A.
        t = math.radians(angle)
        rotation = np.array([[math.cos(t), math.sin(t)], [math.sin(t), -math.cos(t)]])
        axis = np.array([ax, az])
        end = axis + (start[::-1] - axis) @ rotation
        path = np.vstack((start, path - [x, 0], end))
    return path, crown, r, a


def route(angle):
    return rolling(angle), wrap_path(angle)[0]


def flex_envelope(angle):
    y0, y1 = case.flex_span()
    return hinge_route.flex_envelope(rolling(angle), y0 + p.FLEX_GAP, y1 - p.FLEX_GAP)
