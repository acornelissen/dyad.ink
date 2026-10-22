"""The book-spine coupon (dip-2w6).

Two pivots, one per half, with a spine plate between them. Built open flat in
Half A's local frame: A from its spine edge at x = 0, the plate between the
pivots, B beyond it. Each joint turns 0 (flat) to 90 degrees (closed) on its
own, since nothing links them.
"""

import functools
import math

import pytest
from build123d import Vector

import model
import params as p
import spine

ANGLES = [0, 30, 60, 90]


def overlap(a, b):
    common = a & b
    return sum(s.volume for s in common.solids())


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


@functools.cache
def placed(alpha, beta):
    """(A, plate, B) with joint A at alpha and joint B at beta degrees."""
    return spine.place(alpha, beta)


# --------------------------------------------------------------------------
# Geometry
# --------------------------------------------------------------------------


def test_knuckle_takes_the_cartridge_body_with_a_mec07_wall():
    c = p.HINGE_CARTRIDGE
    assert p.SPINE_KNUCKLE_RADIUS - c["bore"] / 2 >= p.MIN_WALL
    assert p.SPINE_KNUCKLE_RADIUS * 2 >= c["min_boss"]


def test_pivots_sit_one_knuckle_radius_above_the_plastic_face():
    # Each knuckle meets the plastic face, so the leather runs over it.
    assert spine.pivot_z() == pytest.approx(p.PRINT_FACE_Z + p.SPINE_KNUCKLE_RADIUS)


def test_pivots_are_the_closed_body_less_both_pivot_heights_apart():
    # Closed, each pivot sits its height in from its own outer face.
    assert spine.pivot_spacing() == pytest.approx(model.closed_body_thickness() - 2 * spine.pivot_z())


def test_knuckles_of_the_two_pivots_never_meet():
    assert spine.pivot_spacing() > 2 * (p.SPINE_KNUCKLE_RADIUS + p.SWEEP_GAP)


# --------------------------------------------------------------------------
# Pieces
# --------------------------------------------------------------------------


@pytest.mark.parametrize("piece", ["A", "plate", "B"])
def test_each_piece_prints_as_one_solid(piece):
    assert len(spine.piece(piece).solids()) == 1


# --------------------------------------------------------------------------
# Motion
# --------------------------------------------------------------------------


@pytest.mark.parametrize("alpha", ANGLES)
@pytest.mark.parametrize("beta", ANGLES)
def test_joints_turn_without_collision(alpha, beta):
    a, plate, b = placed(alpha, beta)
    assert overlap(a, plate) < 1e-3
    assert overlap(plate, b) < 1e-3
    assert overlap(a, b) < 1e-3


@pytest.mark.parametrize("past", [-4, 94])
def test_each_joint_stops_at_flat_and_closed(past):
    a, plate, _ = placed(past, 0)
    assert overlap(a, plate) > 0.5
    _, plate, b = placed(0, past)
    assert overlap(plate, b) > 0.5


def test_closed_the_halves_meet_rim_to_rim():
    a, plate, b = placed(90, 90)
    bb_a, bb_b = a.bounding_box(), b.bounding_box()
    assert bb_a.max.Z == pytest.approx(model.half_body_thickness(), abs=1e-3)
    assert bb_b.min.Z == pytest.approx(model.half_body_thickness(), abs=1e-3)
    # B's plastic face, its covering's thickness in from the closed book's outside.
    assert bb_b.max.Z == pytest.approx(model.closed_body_thickness() - p.PRINT_FACE_Z, abs=1e-3)


def test_open_flat_nothing_stands_above_the_rim():
    # The barrel's 5.5 mm ridge is what this is for.
    a, plate, b = placed(0, 0)
    rim = model.half_body_thickness()
    assert max(s.bounding_box().max.Z for s in (a, plate, b)) <= rim + 1e-6


def test_closed_the_spine_stands_one_knuckle_radius_proud():
    a, plate, b = placed(90, 90)
    proud = -min(s.bounding_box().min.X for s in (a, plate, b))
    assert proud == pytest.approx(p.SPINE_KNUCKLE_RADIUS, abs=1e-3)


def test_open_flat_the_outer_faces_are_level():
    a, plate, b = placed(0, 0)
    for s in (a, plate, b):
        assert s.bounding_box().min.Z == pytest.approx(p.PRINT_FACE_Z, abs=1e-3)


# --------------------------------------------------------------------------
# Pins
# --------------------------------------------------------------------------


@pytest.mark.parametrize("joint", ["A", "B"])
def test_pin_bores_run_through_every_knuckle_at_each_end(joint):
    x, z = spine.pivot_xz(joint)
    for owner, y0, y1 in spine.knuckles():
        shape = spine.piece(joint if owner == "half" else "plate")
        y = (y0 + y1) / 2
        assert not inside(shape, x, y, z), (owner, y)
        assert inside(shape, x, y, z + p.SPINE_KNUCKLE_RADIUS - 0.4), (owner, y)


def test_pins_stop_inside_the_last_knuckle():
    # Each end's knuckles run half, plate, half over four cartridge half-lengths;
    # the pin reaches into the last one and its bore stops short of the far face.
    e = p.HINGE_CARTRIDGE["half_length"]
    assert 3 * e < p.SPINE_PIN_LENGTH < spine.pin_bore_length() < 4 * e


# --------------------------------------------------------------------------
# Flex
# --------------------------------------------------------------------------


def test_flex_tunnel_runs_through_the_plate():
    z = spine.flex_z()
    y0, y1 = spine.flex_span()
    plate = spine.piece("plate")
    w = spine.pivot_spacing()
    for y in (y0 + 0.2, (y0 + y1) / 2, y1 - 0.2):
        for x in (-0.1, -w / 2, -w + 0.1):
            assert not inside(plate, x, y, z), (x, y)
    # Roofed: covered from the reading side when open.
    assert inside(plate, -w / 2, (y0 + y1) / 2, z + p.SPINE_FLEX_CHANNEL / 2 + 0.3)


@pytest.mark.parametrize("half", ["A", "B"])
def test_flex_leaves_each_stub_through_its_spine_face(half):
    z = spine.flex_z()
    y0, y1 = spine.flex_span()
    shape = spine.piece(half)
    edge = 0.0 if half == "A" else -spine.pivot_spacing()
    sign = 1 if half == "A" else -1
    for d in (0.1, 5.0, p.SPINE_FLEX_POCKET - 0.1):
        assert not inside(shape, edge + sign * d, (y0 + y1) / 2, z), d


def test_flex_crosses_in_the_plain_section():
    _, y1 = spine.flex_span()
    assert y1 + p.FLEX_GAP <= p.SPINE_PLEAT_FROM


def test_flex_needs_more_length_closed_than_flat():
    # It passes each pivot flex_z below it, so closing wraps a quarter turn
    # round each.
    d = spine.pivot_z() - spine.flex_z()
    assert spine.flex_growth() == pytest.approx(2 * (math.pi / 2) * d)


# --------------------------------------------------------------------------
# Leather
# --------------------------------------------------------------------------


@pytest.mark.parametrize("joint", ["A", "B"])
def test_pleat_slot_only_in_the_pleated_section(joint):
    x_half = 0.0 if joint == "A" else -spine.pivot_spacing()
    sign = -1 if joint == "A" else 1  # from the half's spine face towards the plate
    x = x_half + sign * p.SPINE_PLEAT_SLOT / 2
    z = p.PRINT_FACE_Z + p.SPINE_PLEAT_DEPTH / 2
    plate = spine.piece("plate")
    assert not inside(plate, x, (p.SPINE_PLEAT_FROM + spine.leather_span()[1]) / 2, z)
    assert inside(plate, x, (spine.leather_span()[0] + spine.flex_span()[0]) / 2, z)


def test_leather_runs_between_the_knuckle_ends():
    y0, y1 = spine.leather_span()
    end = 4 * p.HINGE_CARTRIDGE["half_length"]
    assert y0 == pytest.approx(end + p.KNUCKLE_GAP)
    assert y1 == pytest.approx(p.HALF_LENGTH - end - p.KNUCKLE_GAP)


def test_each_leather_piece_reaches_round_the_closed_spine():
    # Plain: unbonded across each joint, it spans the closed notch from the
    # half's corner to the plate's. Pleated: it dives into each slot and back.
    r = p.SPINE_KNUCKLE_RADIUS
    flat = 2 * p.SPINE_STUB_WIDTH + spine.pivot_spacing()
    assert spine.leather_length("plain") == pytest.approx(flat + 2 * math.sqrt(2) * r)
    assert spine.leather_length("pleated") == pytest.approx(flat + 4 * p.SPINE_PLEAT_DEPTH)
