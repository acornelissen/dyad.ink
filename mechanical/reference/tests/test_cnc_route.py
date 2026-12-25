"""CNC rolling fold, sampled every tenth of a degree plus the fore-rim stop."""

import math

import numpy as np
from shapely import LineString, box

import case
import cnc_case as c
import params as p
from cnc_route import MID, bend_radius, endpoint, route, wrap_path


def wrap_mid(half):
    return c.recess_z(half) - p.LEATHERETTE_TAPE - p.LEATHERETTE_THICKNESS / 2


def test_wrap_starts_at_b_recess():
    assert abs(MID - wrap_mid("B")) < 1e-7


def test_fixed_length_rolling_route():
    assert abs(-2 * c.AX - 4.546) < 0.0005
    assert p.CNC_HINGE_FLEX_LENGTH == 22.1
    assert p.CNC_WRAP_RUN == 22.85
    assert p.CNC_FLEX_RADIUS >= 30 * p.HINGE_FLEX_THICKNESS - 1e-9
    assert p.REV_A_HINGE_TIP - p.CNC_FLEX_RELEASE >= 2.8
    # Conservative rectangular sections over the full free width of the slot.
    # The steel, knuckles and feet lie outside it. The Rev A PCB starts at 1.7.
    obstacles = {
        half: [
            box(0, c.recess_z(half), 1.5, model_slot_floor()),
            box(1.5, -2, 5, model_slot_floor()),
            box(0, c.Z_PCB_B, 10, c.Z_RIM + c.lift(half)),
            box(1.7, c.Z_PCB_F, 10, c.Z_PCB_B),
        ]
        for half in "AB"
    }
    ft, wt = p.HINGE_FLEX_THICKNESS / 2, p.LEATHERETTE_THICKNESS / 2
    for angle in [c.closed_angle(), -0.1, *np.arange(1801) / 10]:
        flex, wrap = route(angle)
        assert wrap_path(angle)[2] >= 0.40 - 1e-7, angle
        for path, length, x, z_b, z_a, half in [
            (
                flex,
                p.CNC_HINGE_FLEX_LENGTH,
                p.REV_A_HINGE_TIP,
                case.hinge_cable_z(),
                case.hinge_cable_z(),
                ft,
            ),
            (wrap, p.CNC_WRAP_RUN, 0, wrap_mid("B"), wrap_mid("A"), wt),
        ]:
            line = LineString(path)
            assert line.is_simple, angle
            assert abs(line.length - length) < 0.002, angle
            assert np.allclose(path[0], [x, z_b])
            assert np.allclose(path[-1], endpoint(angle, x, z_a), atol=1e-7, rtol=0), (
                angle
            )
            # A folded ribbon overlapping itself loses area in the union.
            assert (
                line.buffer(half, cap_style="flat").area
                > 2 * half * line.length - 0.002
            ), angle
            t = math.radians(angle)
            inverse = np.array(
                [[math.cos(t), math.sin(t)], [math.sin(t), -math.cos(t)]]
            )
            local_a = LineString((path - endpoint(angle, 0, 0)) @ inverse)
            for side, local in (("B", line), ("A", local_a)):
                assert all(
                    local.distance(solid) > half + 0.09 for solid in obstacles[side]
                ), angle
        assert LineString(flex).distance(LineString(wrap)) > ft + wt + 0.06, angle
        # Fit circumcircles through consecutive samples on the free cable.
        v = np.diff(flex, axis=0)
        a, b = v[:-1], v[1:]
        twice_area = abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
        sides = (
            np.linalg.norm(a, axis=1)
            * np.linalg.norm(b, axis=1)
            * np.linalg.norm(a + b, axis=1)
        )
        # The final 30 degrees take a tighter bend. Do not claim R2.10
        # compliance from the shortest-path calculation in test_cnc_hinge.
        assert bend_radius(angle) >= (2.10 if angle <= 150 else 1.789)
        assert np.all(2 * twice_area * (bend_radius(angle) - 1e-6) <= sides), angle
        assert flex[1, 0] <= p.CNC_FLEX_RELEASE
    assert max(flex[:, 1]) + ft < c.Z_RIM - 0.06
    # Single inward fold flat. No centre valley or secondary crest.
    rise = np.diff(wrap[:, 1])
    peak = np.argmax(wrap[:, 1])
    assert np.all(rise[:peak] >= -1e-8) and np.all(rise[peak:] <= 1e-8)
    assert wrap[peak, 1] > case.hinge_cable_z()
    assert min(wrap[:, 1]) - wt >= c.outer_z("A") - c.lift("A") - 1e-6


def model_slot_floor():
    import model

    return model.hinge_flex_z() - p.CNC_FLEX_SLOT_BELOW
