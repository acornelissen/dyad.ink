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


def test_cartridge_is_southco_st_4a_3s():
    # Southco J-ST-4A rev G: 0.3 in-lbf both ways, 7 mm long in two keyed
    # halves, cavity a 4.0 mm bore with a 1.47 mm key slot reaching 3.7 mm
    # from the axis. Chosen with Albert 2026-10-07: the 8S was out of stock,
    # the 3S shares its cross-section and is the part TD-ST-4-J tested.
    c = p.HINGE_CARTRIDGE
    assert c["part"] == "Southco ST-4A-3S-33"
    assert c["torque_nm"] == pytest.approx(0.3 * 0.112985, abs=1e-4)
    assert (c["half_length"], c["bore"], c["key_width"], c["key_reach"]) == pytest.approx(
        (3.5, 4.0, 1.47, 3.7)
    )


def test_cartridge_matches_southco_trade_drawing_j_st_4a():
    # Southco J-ST-4A rev G (2022-01-25): +/- 0.2 in-lbf; for the 3S, pockets
    # no deeper than 3.40 for the adapter and the housing alike (note E).
    # Polymer prep: 4.0 bore and 1.47 key slot, both +/-0.03, key reaching
    # 3.7. Metal prep: 3.96 bore with crush ribs, key reaching 3.8 +/-0.1.
    c = p.HINGE_CARTRIDGE
    assert c["torque_tol_nm"] == pytest.approx(0.2 * 0.112985, abs=1e-4)
    assert (c["adapter_depth_max"], c["housing_depth_max"]) == pytest.approx((3.40, 3.40))
    assert c["metal_key_reach"] == pytest.approx(3.8)
    assert p.HINGE_BARREL_DIAMETER / 2 - c["metal_key_reach"] >= p.MIN_WALL


def test_cartridge_key_slot_leaves_the_minimum_wall_in_the_barrel():
    c = p.HINGE_CARTRIDGE
    assert p.HINGE_BARREL_DIAMETER / 2 - c["key_reach"] >= p.MIN_WALL


def test_two_binned_cartridges_per_end_meet_mec04():
    # MEC-04: 0.1 to 0.2 N.m, twice the ~0.05 N.m that holds a 125 g half
    # flat. Four 3S sit in the band at nominal, but the catalogue's +/-67%
    # spread lets four from the bottom give 0.045, the reason the 3S was
    # dropped on 2026-10-04. So only cartridges measured at fit_min_nm or
    # more are fitted, and four of those keep the 0.1 floor.
    c = p.HINGE_CARTRIDGE
    n = 2 * p.HINGE_CARTRIDGES_PER_END
    assert p.HINGE_CARTRIDGES_PER_END == 2
    assert 0.1 <= n * c["torque_nm"] <= 0.2
    assert n * (c["torque_nm"] - c["torque_tol_nm"]) < 0.1  # why binning is needed
    assert c["torque_nm"] - c["torque_tol_nm"] < c["fit_min_nm"] <= c["torque_nm"]
    assert n * c["fit_min_nm"] >= 0.1


def test_worn_binned_cartridges_still_hold_a_half_at_any_angle():
    # Southco, 2026-10-06: ST-4A torque stays within +/-20% of the static
    # spec over 20,000 cycles. Read it as 20% off each part's own torque, so
    # four worn cartridges at the binning floor still hold a 125 g half flat
    # 40 mm from the axis (PHY-04).
    c = p.HINGE_CARTRIDGE
    n = 2 * p.HINGE_CARTRIDGES_PER_END
    hold = 0.125 * 9.80665 * 0.040
    assert c["cycles"] == 20000
    assert c["torque_life_tol"] == pytest.approx(0.20)
    assert n * c["fit_min_nm"] * (1 - c["torque_life_tol"]) >= hold


def test_cartridge_turns_a_full_turn_so_the_case_sets_the_stops():
    # Southco, 2026-10-06: the ST-4A turns 360 degrees, so it does not limit
    # PHY-04's 180 degree range. Pressed in, a cartridge is single-use.
    c = p.HINGE_CARTRIDGE
    assert c["rotation_deg"] == 360
    assert c["single_use"] is True


def test_cartridge_knuckles_leave_the_middle_of_the_spine_for_the_flex():
    # Two cartridges per end, each in two keyed halves across its own split
    # between the halves' knuckles: 14 mm of knuckles at each end of the
    # spine, the rest free for the flex (spec 4.7).
    ends = model.hinge_end_length()
    assert ends == pytest.approx(14.0)
    assert p.HALF_LENGTH - 2 * ends >= 80.0


def test_middle_knuckle_is_hollow_for_the_flex_with_a_mec07_wall():
    # The flex crosses the spine coiled inside the hollow middle knuckle
    # (decided with Albert, 2026-09-27); MEC-07 sets its wall.
    wall = (p.HINGE_BARREL_DIAMETER - p.HINGE_FLEX_BORE) / 2
    assert wall >= p.MIN_WALL
    assert p.HINGE_FLEX_BORE == pytest.approx(8.6)
