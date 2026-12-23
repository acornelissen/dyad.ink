"""FDM rolling fold, sampled every tenth of a degree plus the fore-rim stop."""

import math

import numpy as np
from shapely import LineString, box

import case
import params as p
import print_route as c
from print_route import MID, route


def endpoint(angle, x, z):
    axis = np.array(case.hinge_axis())
    t = math.radians(angle)
    return axis + (np.array([x, z]) - axis) @ np.array(
        [[math.cos(t), math.sin(t)], [math.sin(t), -math.cos(t)]]
    )


def test_fixed_length_rolling_route():
    ax, az = case.hinge_axis()
    assert math.isclose(-2 * ax, 5.47, abs_tol=0.001)
    assert p.PRINT_HINGE_FLEX_LENGTH == 25
    assert p.PRINT_FLEX_RELEASE == 0.85
    obstacles = [
        box(0, case.Z_FACE, 1.5, model_slot_floor()),
        box(0, case.Z_PCB_B, 10, case.Z_RIM),
        box(1.7, case.Z_PCB_F, 10, case.Z_PCB_B),
    ]
    ft, wt = p.HINGE_FLEX_THICKNESS / 2, p.LEATHERETTE_THICKNESS / 2
    for angle in [c.closed_angle(), *np.arange(-8, 1801) / 10]:
        flex, wrap = route(angle)
        for path, length, x, z, half in [
            (
                flex,
                25,
                p.REV_A_HINGE_TIP,
                case.hinge_cable_z(),
                ft,
            ),
            (wrap, 26.301055, 0, MID, wt),
        ]:
            line = LineString(path)
            assert line.is_simple, angle
            assert abs(line.length - length) < 0.002, angle
            assert np.allclose(path[0], [x, z])
            assert np.allclose(path[-1], endpoint(angle, x, z), atol=1e-7, rtol=0), (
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
            for local in (line, local_a):
                assert all(local.distance(solid) > half for solid in obstacles), angle
        assert LineString(flex).distance(LineString(wrap)) > ft + wt + 0.30, angle
        # A full-length loop must store the slack. The shortest-path
        # calculation alone cannot demonstrate a 2.10 mm radius flat.
        release = flex[1, 0]
        assert 0 <= release <= p.PRINT_FLEX_RELEASE
        shortest = (
            case.print_flex_path(angle, (ax - release, az), bend_radius=2.1)
            - 2 * release
        )
        assert 25 - shortest > 0.70, angle
        # Fit circumcircles through consecutive samples on the free cable.
        v = np.diff(flex, axis=0)
        a, b = v[:-1], v[1:]
        twice_area = abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
        sides = (
            np.linalg.norm(a, axis=1)
            * np.linalg.norm(b, axis=1)
            * np.linalg.norm(a + b, axis=1)
        )
        minimum = 2.1 if angle <= 100 else 1.8
        assert np.all(2 * twice_area * (minimum - 1e-6) <= sides), angle
    assert max(flex[:, 1]) + ft < case.Z_RIM - 0.08
    # A single centre peak with one shallow outward shoulder on either side.
    z = wrap[:, 1]
    assert MID - min(z) < 1.2
    peak = np.argmax(z)
    left = np.argmin(z[:peak])
    right = peak + np.argmin(z[peak:])
    assert 0 < left < peak < right < len(z) - 1
    assert np.all(np.diff(z[:left + 1]) <= 1e-8)
    assert np.all(np.diff(z[left:peak + 1]) >= -1e-8)
    assert np.all(np.diff(z[peak:right + 1]) <= 1e-8)
    assert np.all(np.diff(z[right:]) >= -1e-8)
    assert wrap[peak, 1] > case.hinge_cable_z()


def model_slot_floor():
    import model

    return model.hinge_flex_z() - p.HINGE_FLEX_THICKNESS / 2


def test_flex_clears_printed_solids_and_boards():
    from test_case import overlap

    angles = [c.closed_angle(), 0, 34.3, 90, 100, 150, 162.2, 180]
    cables = [(angle, c.flex_envelope(angle)) for angle in angles]
    for half in ("A", "B"):
        for make in (case.board_slab, case.tray, case.bezel, case.frame):
            part = make(half)
            for angle, flex in cables:
                assert flex.is_valid
                solid = case.place_a(part, angle) if half == "A" else part
                assert overlap(flex, solid) < 1e-6, (angle, half, make.__name__)
