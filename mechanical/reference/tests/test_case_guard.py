"""Printed guards for the Rev A flex opening (dip-3jm.50)."""

import math

import pytest
from build123d import Mesher, Vector

import build_case
import case
import model
import params as p

pytestmark = pytest.mark.skipif(p.SLA, reason="FDM guards")
AX, AZ = case.hinge_axis()


@pytest.mark.parametrize("half", ["A", "B"])
def test_guard_is_one_piece_with_the_frame(half):
    frame = case.guarded_frame(half)
    assert frame.is_valid and len(frame.solids()) == 1
    f0, f1 = case.flex_span()
    for y in (f0 + 1.2, (f0 + f1) / 2, f1 - 1.2):
        for x in (AX + 0.6, AX + 1.5, 0.0):
            assert frame.is_inside(Vector(x, y, case.Z_RIM - 0.3))
    piece = build_case.print_piece(half, "frame-guard")
    assert piece.bounding_box().min.Z == pytest.approx(0.0, abs=1e-6)
    Mesher().add_shape(piece, linear_deflection=0.01, angular_deflection=0.1)


def test_guards_clear_each_other_and_both_knuckles():
    guard = case.frame_guard()
    b = guard.bounding_box()
    f0, f1 = case.flex_span()
    assert min(b.min.Y - f0, f1 - b.max.Y) >= 0.4 - 1e-6
    # In each half the guard lies below the axis and on its own side.
    # The smallest separation is at one of the two stops.
    assert 2 * min(b.min.X - AX, AZ - b.max.Z) >= 0.5 - 1e-6
    for angle in range(0, 181, 5):
        assert case.place_a(guard, angle).distance_to(guard) >= 0.5 - 1e-6


def test_outward_bow_clears_the_guard_through_the_turn():
    # Extend the closed circular-arc estimate to every degree. The arc
    # bows away from the screens. By symmetry one guard checks both ends.
    b = case.frame_guard().bounding_box()
    half_run = p.PRINT_HINGE_FLEX_LENGTH / 2 - p.HINGE_CONN_FROM_SPINE - p.FH34_FPC_END
    height = AZ - model.hinge_flex_z()
    for angle in range(181):
        t = math.radians(angle / 2)
        dx = -AX * math.cos(t) - height * math.sin(t)
        chord = -AX * math.sin(t) + height * math.cos(t)
        lo, hi = 0.0, math.pi
        for _ in range(50):
            mid = (lo + hi) / 2
            if mid / math.sin(mid) < half_run / chord:
                lo = mid
            else:
                hi = mid
        r = half_run / mid
        centre = dx + r * math.cos(mid)
        for i in range(-100, 101):
            a = t + mid * i / 100
            x = AX + centre * math.cos(t) - r * math.cos(a)
            z = AZ + centre * math.sin(t) - r * math.sin(a)
            gap = math.hypot(max(0, b.min.X - x, x - b.max.X), max(0, b.min.Z - z, z - b.max.Z))
            assert gap - p.HINGE_FLEX_THICKNESS / 2 >= 0.5, (angle, x, z)


def test_both_pins_find_the_press_bores_without_losing_their_grip():
    owner = p.MIDDLE_KNUCKLE_HALF
    tray = case.tray(owner)
    spans = case.knuckle_spans(owner)
    for y0, y1 in spans:
        y, sign = (y0, 1) if y1 <= case.flex_span()[0] else (y1, -1)
        probe = AZ + p.PIN_BORE_PRESS / 2 + 0.1
        assert not tray.is_inside(Vector(AX, y + sign * 0.05, probe))
        assert tray.is_inside(Vector(AX, y + sign * 0.3, probe))


@pytest.mark.parametrize("half", ["A", "B"])
def test_cable_turns_over_a_rounded_slot_floor(half):
    y = p.HINGE_CONN_Y[half]
    z = model.hinge_flex_z() - (p.HINGE_FLEX_THICKNESS if p.FLEX_CLAMP else p.FLEX_SLOT_HEIGHT) / 2
    tray = case.tray(half)
    assert not tray.is_inside(Vector(0.05, y, z - 0.05))
    assert tray.is_inside(Vector(0.6, y, z - 0.05))
    assert tray.is_inside(Vector(0.05, y, z - 0.6))


def test_guard_keeps_clear_with_frame_play_and_print_error():
    b = case.frame_guard().bounding_box()
    f0, f1 = case.flex_span()
    growth = 0.15
    assert b.min.X - AX - p.FRAME_PLAY - growth >= 0.1 - 1e-6
    end = min(b.min.Y - f0, f1 - b.max.Y)
    assert end - p.KNUCKLE_GAP - p.FRAME_PLAY - 2 * growth >= 0.1 - 1e-6
