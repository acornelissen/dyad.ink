"""The flex clamp variant (2026-12-05, dip-3jm.39): the hinge flex kept
working out of its connectors. Each tray's flex slot gets a floor at the
flex's underside, just past the connector, and a strip of foam tape on the
flex fills the gap to the bezel's flat underside, which presses it down.

Run with DYADINK_FLEX_CLAMP=1 (scripts/check.sh does).
"""

import pytest
from build123d import Vector

import case
import model
import params as p

pytestmark = pytest.mark.skipif(not p.FLEX_CLAMP, reason="DYADINK_FLEX_CLAMP=1 only")

HALVES = ["A", "B"]
FLEX_Z = model.hinge_flex_z()
T = p.HINGE_FLEX_THICKNESS


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


def flex_ys(half):
    """y across this half's flex, edge to edge, with points between."""
    w = p.HINGE_FLEX_WIDTH / 2
    c = p.HINGE_CONN_Y[half]
    return [c - w + 0.1, c, c + w - 0.1]


def board_edge_x(half):
    return case.board_local(half).bounding_box().min.X


@pytest.mark.parametrize("half", HALVES)
def test_slot_floor_meets_the_flex_underside_across_its_width(half):
    tray = case.tray(half)
    floor = FLEX_Z - T / 2
    for y in flex_ys(half):
        for x in (0.6, 1.2, board_edge_x(half) - p.BOARD_LIP_GAP - 0.1):
            assert inside(tray, x, y, floor - 0.05), (x, y)
            assert not inside(tray, x, y, floor + 0.02), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_floor_stops_short_of_the_board_and_the_connector(half):
    # The board sits in its lip BOARD_LIP_GAP off its outline; the floor
    # stays outside that, so the sandwich still drops in.
    tray = case.tray(half)
    y = p.HINGE_CONN_Y[half]
    edge = board_edge_x(half)
    assert not inside(tray, edge - p.BOARD_LIP_GAP + 0.05, y, FLEX_Z - T / 2 - 0.05)
    hinge_conn = [b for b in case.part_boxes(half) if b[0] < edge + 3 and b[2] < y < b[3]]
    assert hinge_conn, "no hinge connector found by the spine"
    assert edge - p.BOARD_LIP_GAP < min(b[0] for b in hinge_conn)


@pytest.mark.parametrize("half", HALVES)
def test_bezel_underside_is_the_clamps_upper_jaw(half):
    # Flat and whole over the floor: the foam presses against it.
    bezel = case.bezel(half)
    for y in flex_ys(half):
        for x in (0.1, 0.75, board_edge_x(half) - p.BOARD_LIP_GAP - 0.1):
            assert inside(bezel, x, y, case.Z_PCB_B + 0.05), (x, y)
            assert not inside(bezel, x, y, case.Z_PCB_B - 0.05), (x, y)


def test_foam_squeezes_by_about_a_third():
    # Too little and print tolerance lets it go slack; too much and it
    # pushes the bezel's spine edge up.
    gap = case.Z_PCB_B - (FLEX_Z - T / 2) - T
    squeeze = 1 - gap / p.FLEX_CLAMP_FOAM
    assert 0.25 <= squeeze <= 0.45, squeeze


@pytest.mark.parametrize("half", HALVES)
def test_floors_outer_edge_is_rounded_for_the_flex(half):
    # Open flat the flex turns down out of the slot round this edge.
    assert p.FLEX_CLAMP_EDGE_RADIUS >= p.HINGE_FLEX_MIN_BEND
    tray = case.tray(half)
    floor = FLEX_Z - T / 2
    r = p.FLEX_CLAMP_EDGE_RADIUS
    y = p.HINGE_CONN_Y[half]
    assert not inside(tray, 0.05, y, floor - 0.05)
    assert inside(tray, r, y, floor - 0.05)
    assert inside(tray, 0.05, y, floor - r - 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_nothing_new_outside_the_spine_wall(half):
    # The flex's bow, closed and open, lives outside x = 0: the clamp
    # leaves it as it was.
    ax, _ = case.hinge_axis()
    f0, f1 = case.flex_span()
    gap = case.box(ax - 1.0, -0.01, f0, f1, case.Z_FACE - 1.0, case.Z_RIM + 1.0)
    assert (case.tray(half) & gap).volume < 1e-3
