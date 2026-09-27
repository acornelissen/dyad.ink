"""The hinge barrel (MEC-04, MEC-15), decided with Albert on 2026-09-27.

An 11 mm barrel whose axis lies on the closed book's mid-plane, 3 mm outside
the spine edge. On the mid-plane the two halves lie level when open flat; the
offset keeps the swept knuckles clear of both boards and both panels, so
neither board changes.
"""

import math

import pytest

import model
import params as p


def test_barrel_and_axis_are_as_decided():
    assert p.HINGE_BARREL_DIAMETER == pytest.approx(11.0)
    assert p.HINGE_AXIS_OFFSET == pytest.approx(3.0)
    # Each half's local frame: x from the spine edge, z from the outer face.
    x, z = model.hinge_axis()
    assert x == pytest.approx(-3.0)
    assert z == pytest.approx(model.half_body_thickness())


def test_axis_on_the_closed_mid_plane_lays_both_halves_level_open():
    # Closed, Half B's rim meets Half A's: the axis sits where they touch.
    _, z = model.hinge_axis()
    assert 2 * z == pytest.approx(model.closed_body_thickness())


def test_barrel_fits_within_the_closed_body():
    assert p.HINGE_BARREL_DIAMETER <= model.closed_body_thickness()


def test_closed_width_counts_the_barrel_beyond_the_spine():
    # Closed, the barrel stands offset + radius proud of the spine edge.
    assert model.closed_width() == pytest.approx(p.HALF_WIDTH + 3.0 + 5.5)


def test_sweep_reaches_2_5_mm_into_a_half_at_the_axis_height():
    # Both halves' knuckles sweep the circle round the axis as the book opens.
    assert model.hinge_sweep_x(model.half_body_thickness()) == pytest.approx(2.5)


def test_sweep_clears_the_panels_with_a_wall_to_spare():
    panel_zs = [model.panel_back_z(h) for h in "AB"]
    top = max(z + p.PANEL_THICKNESS for z in panel_zs)
    reach = max(model.hinge_sweep_x(z) for z in (min(panel_zs), top))
    assert reach + p.MIN_WALL <= p.PANEL_HINGE_MARGIN


@pytest.mark.parametrize("half", ["A", "B"])
def test_sweep_clears_each_board_at_pcb_height(half):
    # The PCB's top face is its highest point near the spine: parts hang
    # below it, towards the outer face (3.3). In Half B the board sits beside
    # the cell, no higher than the panel's back less the clearance.
    if half == "A":
        stack = p.STACK_HALF_A_MODULE
        pcb_top = stack["leather recess"] + stack["floor"] + stack["module"] + stack["pcb"]
    else:
        pcb_top = model.panel_back_z("B") - p.STACK_HALF_B["clearance"]
    board_edge = p.MIN_WALL + p.BOARD_TO_WALL  # the board's spine edge, from the spine
    assert model.hinge_sweep_x(pcb_top) < board_edge
    # And nothing below the PCB, down to the floor, reaches further.
    floor = p.STACK_HALF_B["leather recess"] + p.STACK_HALF_B["floor"]
    assert all(model.hinge_sweep_x(z) < board_edge for z in (floor, (floor + pcb_top) / 2))


def test_sweep_is_nothing_out_of_the_barrel_s_height():
    _, z = model.hinge_axis()
    assert model.hinge_sweep_x(z - 6.0) == -math.inf
