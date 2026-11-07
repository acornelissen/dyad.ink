"""Alternative 2 hinge (dip-3jm.29): a flex hidden in a closed barrel,
on the Rev A boards as ordered."""

import math

import pytest

import case
import hinge_alt2 as alt
import model
import params as p


def test_helix_bends_within_the_dynamic_rule_and_the_bore():
    # Every radius it takes from closed to open flat.
    widest, tightest = alt.helix_wraps()
    for wrap in (widest, tightest):
        r = alt.helix_radius(wrap)
        assert r >= alt.DYNAMIC_BEND - 1e-9
        assert r + alt.T / 2 <= alt.bore_radius() - alt.HELIX_BORE_GAP + 1e-9


def test_helix_takes_half_a_turn_between_closed_and_open():
    widest, tightest = alt.helix_wraps()
    assert tightest - widest == pytest.approx(math.pi)


def test_helix_turns_never_ride_on_each_other():
    r_min, _, a, _, _ = alt.helix()
    assert 2 * math.pi * r_min * math.sin(a) >= alt.WIDTH + alt.HELIX_TURN_GAP - 1e-9


def test_each_half_enters_a_knuckle_of_its_own():
    # The point of alternative 2: no flex passes through the other half's wall.
    for half in "AB":
        y0, y1 = alt.entry_span(half)
        owners = {alt.owner_at(y) for y in (y0 - p.FLEX_GAP, y1 + p.FLEX_GAP)}
        assert owners == {half}, half


def test_barrel_is_closed_from_end_to_end():
    # Knuckles abut with only the axial gap between them: no flex span left open.
    layout = alt.knuckle_layout()
    assert layout[0][1] == case.BOTTOM and layout[-1][2] == case.TOP
    for (o0, _, end), (o1, start, _) in zip(layout, layout[1:]):
        assert o0 != o1
        assert start - end == pytest.approx(p.KNUCKLE_GAP)


def test_bottom_pin_runs_inside_the_helix():
    y0, y1 = alt.bottom_pin()
    assert y1 < alt.entry_span("A")[0]
    r_min = alt.helix()[0]
    assert p.PIN_BORE_RUN / 2 < r_min - alt.T / 2


def test_b_entry_clears_the_bottom_knuckles():
    # B's own end knuckle is where its entry is, and the axial run fits.
    b0, _ = alt.entry_span("B")
    assert b0 - p.FLEX_GAP > case.BOTTOM + p.HINGE_CARTRIDGE["half_length"] + p.KNUCKLE_GAP


def test_u_turns_bend_within_the_static_rule():
    assert alt.u_turn_radius() >= alt.STATIC_BEND


def test_middle_layer_passes_under_j1():
    _, middle, _ = alt.layer_z()
    j1_bottom = case.Z_PCB_F - alt.j1_box()[4]
    assert middle + alt.T / 2 + alt.PART_GAP <= j1_bottom


def test_b_route_clears_every_part_on_half_b():
    for name, _, x0, x1, y0, y1, z in alt.b_route():
        for bx0, bx1, by0, by1, h in alt.board_part_boxes("B"):
            if (bx0, bx1, by0, by1, h) == alt.j1_box() and name in ("U-turn 2", "stiffened end"):
                continue  # into J1's mouth
            overlap = bx0 < x1 and x0 < bx1 and by0 < y1 and y0 < by1
            if overlap:
                assert case.Z_PCB_F - h >= z + alt.T / 2 + alt.PART_GAP, (name, (bx0, by0))


def test_b_route_stays_below_the_cell():
    across, down = p.REV_A_CELL_CUT
    cut = p.HALF_LENGTH - p.MIN_WALL - p.BOARD_TO_WALL - down
    assert max(seg[5] for seg in alt.b_route()) < cut


def test_b_route_stays_inside_the_tray():
    inside = p.MIN_WALL + p.BOARD_TO_WALL
    for name, _, x0, *_ in alt.b_route():
        assert x0 >= 0.0, name
    assert alt.b_route()[1][2] >= inside


def test_fingers_meet_the_pins_the_straight_strip_does():
    # The boards are ordered for finger n of P1 on J1 pin 25 - n
    # (test_golden_netlist); a single-layer strip cannot swap conductors.
    assert alt.conductor_direction() == 1


def test_b_entry_is_below_j1_by_the_helix_run():
    _, _, _, d, _ = alt.helix()
    a0, _ = alt.entry_span("A")
    b0, _ = alt.entry_span("B")
    # Rounded down: at least the helix's run, under half a millimetre more.
    assert d <= a0 - b0 < d + 0.5


def test_flex_is_longer_than_the_straight_strip():
    # Sanity on the sum: the Z path is several times the straight crossing.
    assert alt.flex_length() > 3 * model.hinge_flex_paths()[0]
