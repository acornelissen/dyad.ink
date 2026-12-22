"""The M2 CNC case's hinge (MEC-04, MEC-15, PHY-04, dip-s5l.19): the
print's small pin hinge in metal. Three knuckles at each end, a hardened
dowel through each end, pressed into one half's knuckles and running in the
other's; the barrel as small as its pin and MEC-07 allow, its axis as near
the spine as the other half's knuckles allow, so nothing turns inside the
spine face. Stop feet set 180 degrees and the rims 0 (dip-ctw).
"""

import functools
import math

import pytest

import case
import cnc_case
import model
import params as p
from test_cnc_case import inside, overlap

HALVES = ["A", "B"]
AX, AZ = cnc_case.AX, cnc_case.AZ
R = cnc_case.BARREL_R
W = p.MIN_WALL


@functools.cache
def tray(half):
    return cnc_case.tray(half)


@functools.cache
def bezel(half):
    return cnc_case.bezel(half)


@functools.cache
def frame(half):
    return cnc_case.frame(half)


@functools.cache
def whole(half):
    """Tray, bezel and inner frame together."""
    return tray(half) + bezel(half) + frame(half)


def test_barrel_is_as_small_as_its_pin_and_mec07_allow():
    """A 1.5 mm ISO 8734 dowel; MEC-07's 1.2 round the larger bore."""
    assert p.CNC_PIN[0] == 1.5
    assert p.CNC_PIN_BORE_PRESS <= p.CNC_PIN[0] < p.CNC_PIN_BORE_RUN
    assert R == pytest.approx(max(p.CNC_PIN_BORE_PRESS, p.CNC_PIN_BORE_RUN) / 2 + W)


def test_other_halfs_sweep_passes_through_each_rims_spine_corner():
    """MEC-04: the axis is as near the spine as it can be: the other half's
    knuckles turn CNC_SWEEP_GAP clear of the corner where the spine face
    meets the rim, CNC_HINGE_RAISE above the rim."""
    assert AZ == pytest.approx(cnc_case.Z_RIM + p.CNC_HINGE_RAISE)
    assert math.hypot(AX, cnc_case.Z_RIM - AZ) == pytest.approx(R + p.CNC_SWEEP_GAP)


def test_spine_stands_under_half_as_proud_closed():
    """Closed, the spine stands the axis offset and the barrel's radius past
    the spine edge, against PHY-01's 7.2 for the 11 mm barrel."""
    proud = -AX + R
    assert proud == pytest.approx(4.25, abs=0.01)
    assert proud < 7.2 * 0.6


def test_hinge_raise_lets_the_fore_rims_close():
    """The rims part 0.2 at the spine, so excess at a rim's spine corner up
    to that still lets the fore rims meet; at 0 any would prop it open by
    the lever from the axis to the fore-edge over that to the corner."""
    corner = math.hypot(AX, cnc_case.Z_RIM - AZ)
    lever = (cnc_case.FORE - AX) / corner
    assert lever > 30
    assert 2 * p.CNC_HINGE_RAISE >= 0.2
    assert cnc_case.closed_angle() < 0


@pytest.mark.parametrize("half", HALVES)
def test_nothing_is_cut_inside_the_spine_face(half):
    """MEC-04, MEC-15: no sweep inside x = 0, so the tray's spine wall, the
    bezel and the frame stand whole to the spine face, and the sandwich
    drops straight in."""
    f0, f1 = cnc_case.flex_span()
    for y in (-2.0, 5.0, 20.0, 60.0, 100.0, 118.0, 125.0):
        assert inside(frame(half), 0.05, y, (cnc_case.Z_RIM + cnc_case.lift(half)) - 0.05), y
        assert inside(bezel(half), 0.05, y, (cnc_case.Z_BEZEL_TOP + cnc_case.lift(half)) - 0.05), y
        assert inside(bezel(half), 0.05, y, case.Z_PCB_B + 0.05), y
        if not f0 - 0.5 < y < f1 + 0.5:
            assert inside(tray(half), 0.05, y, case.Z_PCB_B - 0.5), y
    assert inside(frame(half), 0.05, (f0 + f1) / 2, (cnc_case.Z_RIM + cnc_case.lift(half)) - 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_feet_stand_off_the_bezel_and_frame(half):
    """Above the walls the stop feet stand CNC_FRAME_GAP off the spine face,
    so the bezel and the frame go in past them at JLCCNC's tolerance."""
    for y in (5.0, 100.0):
        z = case.Z_PCB_B + 0.5
        assert inside(tray(half), -p.CNC_FRAME_GAP - 0.05, y, z), y
        assert not inside(tray(half), -p.CNC_FRAME_GAP + 0.05, y, z), y
        assert inside(tray(half), 0.5, y, case.Z_PCB_B - 0.5), y


def test_knuckles_are_the_prints_three_at_each_end():
    layout = cnc_case.knuckle_layout()
    own, oth = p.MIDDLE_KNUCKLE_HALF, case.other(p.MIDDLE_KNUCKLE_HALF)
    assert [k[0] for k in layout] == [own, oth, own, own, oth, own]
    assert layout[0][1] == pytest.approx(cnc_case.BOTTOM_Y)
    assert layout[-1][2] == pytest.approx(cnc_case.TOP_Y)
    f0, f1 = cnc_case.flex_span()
    assert layout[2][2] == pytest.approx(f0) and layout[3][1] == pytest.approx(f1)
    for (_, _, a1), (_, b0, _) in zip(layout, layout[1:]):
        assert b0 - a1 >= p.CNC_KNUCKLE_GAP - 1e-9 or b0 > f0


@pytest.mark.parametrize("half", HALVES)
def test_pin_runs_through_every_knuckle_it_spans(half):
    az = cnc_case.AZ + cnc_case.lift(half)
    for y0, y1 in cnc_case.pin_spans():
        for owner, k0, k1 in cnc_case.knuckle_layout():
            lo, hi = max(y0, k0), min(y1, k1)
            if owner == half and hi > lo:
                y = (lo + hi) / 2
                assert not inside(tray(half), AX, y, az), y
                assert inside(tray(half), AX, y, az + R - 0.2), y


def test_pins_press_into_the_owner_and_run_in_the_other():
    """MEC-04: the dowel is pressed into the end and middle knuckles of
    MIDDLE_KNUCKLE_HALF, and turns in the other's knuckle between them."""
    own, oth = p.MIDDLE_KNUCKLE_HALF, case.other(p.MIDDLE_KNUCKLE_HALF)
    d = p.CNC_PIN[0]
    for y0, y1 in cnc_case.pin_spans():
        spans = [(o, max(y0, k0), min(y1, k1)) for o, k0, k1 in cnc_case.knuckle_layout() if min(y1, k1) > max(y0, k0)]
        assert [o for o, _, _ in spans] == [own, oth, own] or [o for o, _, _ in spans] == [own, oth, own][::-1]
        pin = case.along_y(d / 2 - 0.005, y0, y1, AX, AZ + cnc_case.lift(oth))
        # It fills the press bore and clears the running bore.
        assert overlap(pin, tray(oth)) < 1e-6
        run = case.along_y(p.CNC_PIN_BORE_RUN / 2 - 0.01, y0, y1, AX, AZ + cnc_case.lift(oth))
        assert overlap(run, tray(oth)) < 1e-6
        press = case.along_y(p.CNC_PIN_BORE_PRESS / 2 + 0.05, y0, y1, AX, AZ + cnc_case.lift(own))
        assert overlap(press, tray(own)) > 0.01


def test_pins_show_only_their_ends_at_the_ends_of_the_spine():
    """MEC-15: each pin flush with its end face, blind inside the middle knuckle."""
    (a0, a1), (b0, b1) = cnc_case.pin_spans()
    assert a0 == pytest.approx(cnc_case.BOTTOM_Y) and b1 == pytest.approx(cnc_case.TOP_Y)
    own = p.MIDDLE_KNUCKLE_HALF
    assert inside(tray(own), AX, a1 + 1.0, AZ + cnc_case.lift(own))
    assert inside(tray(own), AX, b0 - 1.0, AZ + cnc_case.lift(own))


@pytest.mark.parametrize("angle", [0.0, 15, 45, 90, 135, 170, 180])
def test_halves_turn_clear_of_each_other(angle):
    """PHY-04: free from closed to flat. Every part of each half, at every
    angle from the closed stop to the flat one: nothing of one half meets
    the other."""
    angle = max(angle, cnc_case.closed_angle() + 0.02) if angle == 0.0 else angle
    angle = min(angle, 179.98)
    b = whole("B")
    for piece in (tray("A"), bezel("A"), frame("A"), cnc_case.front_frame()):
        moved = cnc_case.place_a(piece, angle)
        assert overlap(moved, b) < 1e-3, (angle, piece.label)


def test_rims_stop_the_book_closed():
    """The inner frames' rims meet, as the print's do."""
    assert overlap(cnc_case.place_a(frame("A"), cnc_case.closed_angle() - 0.1), frame("B")) > 1e-4


def test_feet_stop_the_book_flat():
    """dip-ctw: the stop feet meet on the axis plane at 180 degrees."""
    assert overlap(cnc_case.place_a(tray("A"), 180.5), tray("B")) > 0.01


@pytest.mark.parametrize("half", HALVES)
def test_feet_stay_off_the_flex_span(half):
    """dip-3jm.39: open flat the flex's spare loops down between the spine
    walls; feet meeting under it pinched it."""
    f0, f1 = cnc_case.flex_span()
    gap = case.box(AX - 1.0, -0.01, f0, f1, -1.0, (cnc_case.Z_RIM + cnc_case.lift(half)) + 1.0)
    assert overlap(tray(half), gap) < 1e-3
    for y in (f0 - 0.5, f1 + 0.5):
        assert inside(tray(half), AX + 0.05, y, 1.5), y


@pytest.mark.parametrize("half", HALVES)
def test_feet_stay_off_the_table_and_carry_the_face_chamfer(half):
    """MEC-22: each half has a flat outer face. At 180 degrees A extends
    0.50 mm below B. The barrel stays clear of both planes; MEC-24: along the spine the face's edge is the
    foot's, chamfered."""
    az = cnc_case.AZ + cnc_case.lift(half)
    c, d = p.FACE_CHAMFER, 0.1
    assert tray(half).bounding_box().min.Z == pytest.approx(0.0, abs=1e-6)
    assert az - R > 0.0
    assert not inside(tray(half), AX + c - d - 0.05, 20.0, d)
    assert inside(tray(half), AX + c - d + 0.05, 20.0, d)


@pytest.mark.parametrize("half", HALVES)
def test_flex_passes_the_spine_wall(half):
    z = model.hinge_flex_z()
    y0, y1 = cnc_case.flex_span()
    for y in (y0 + 0.1, (y0 + y1) / 2, y1 - 0.1):
        for x in (-0.5, 0.6, 1.25):
            assert not inside(tray(half), x, y, z), (x, y)
    assert inside(tray(half), 0.6, (y0 + y1) / 2, z - p.CNC_FLEX_SLOT_BELOW - 0.1)


def test_flex_covers_every_angle_with_slack():
    """CNC_HINGE_FLEX_LENGTH covers the shortest path at every angle with
    HINGE_FLEX_SLACK, and no more than a millimetre over that."""
    worst = max(cnc_case.flex_path(a / 10) for a in range(-2, 1801))
    assert p.CNC_HINGE_FLEX_LENGTH >= worst + p.HINGE_FLEX_SLACK
    assert p.CNC_HINGE_FLEX_LENGTH < worst + p.HINGE_FLEX_SLACK + 1.0
    run = 2 * (p.HINGE_CONN_FROM_SPINE + p.FH34_FPC_END)
    assert cnc_case.flex_path(180) == pytest.approx(run + math.hypot(2 * AX, p.CNC_A_LEDGE), abs=0.01)


def test_flex_loop_stays_inside_the_book_open_flat():
    """Open flat its spare stands between the spine faces, below the rim,
    with radius at least 30 times the trial thickness; it touches
    neither tray. Taken as one circular arc, it reaches a little inside each
    bezel's spine face, as the print's does (case.print_flex_loop), whose
    flex bends round them."""
    radius, height = cnc_case.flex_loop()
    z = model.hinge_flex_z()
    chord = math.hypot(2 * AX, p.CNC_A_LEDGE)
    cx = AX - (height - radius) * p.CNC_A_LEDGE / chord
    cz = z - p.CNC_A_LEDGE / 2 + (height - radius) * (-2 * AX) / chord
    assert cz + radius + p.HINGE_FLEX_THICKNESS / 2 < cnc_case.Z_RIM
    assert radius >= 30 * p.HINGE_FLEX_THICKNESS
    y0, y1 = cnc_case.flex_span()
    y0, y1 = y0 + p.CNC_FLEX_GAP, y1 - p.CNC_FLEX_GAP
    t = p.HINGE_FLEX_THICKNESS
    ring = case.along_y(radius + t / 2, y0, y1, cx, cz) - case.along_y(radius - t / 2, y0 - 1, y1 + 1, cx, cz)
    ring = ring & case.box(AX - 10, AX + 10, y0, y1, z + 0.2, cnc_case.Z_RIM + 5)
    assert overlap(ring, tray("B")) < 1e-3
    assert overlap(ring, cnc_case.place_a(tray("A"), 180)) < 1e-3


def test_wrap_covers_both_cable_exits_and_clears_the_feet():
    low, high = cnc_case.flex_span()
    a, b = cnc_case.wrap_tab()
    assert high - low == pytest.approx(14.1)
    assert b - a == pytest.approx(13.5)
    assert (a - low, high - b) == pytest.approx((0.3, 0.3))
    for y in p.HINGE_CONN_Y.values():
        assert a < y - p.HINGE_FLEX_WIDTH / 2 < y + p.HINGE_FLEX_WIDTH / 2 < b


@pytest.mark.parametrize("half", HALVES)
def test_wrap_channel_breaks_only_the_spine_border(half):
    a, b = cnc_case.wrap_tab()
    for y in (a, (a + b) / 2, b):
        for x in (0.8, 1.5, 2.1):
            assert not inside(tray(half), x, y, 0.59)
            assert inside(tray(half), x, y, 0.61)
    for y in (a - 1, b + 1):
        assert inside(tray(half), 1.5, y, 0.3)


def test_closed_sheet_is_continuous_and_clear_of_both_trays():
    sheet = cnc_case.closed_wrap()
    assert sheet.is_valid and len(sheet.solids()) == 1
    assert overlap(sheet, tray("B")) < 1e-4
    assert overlap(sheet, cnc_case.place_a(tray("A"), cnc_case.closed_angle())) < 1e-4
    assert sheet.volume == pytest.approx(cnc_case.wrap_pattern().area * 0.5, abs=0.01)


def test_offset_parallel_exits_use_internal_tangent():
    length = case._turns(0, 0, 0, 4.5456, 0.5, 0, 0.42)
    assert math.hypot(4.5456, 0.5) < length < 4.574


def test_flat_flex_has_a_tangent_route_between_both_bezels():
    """One possible U fold. The circular estimate above bulges into the bezels.
    Use two quarter turns into the slots and a rounded crown with a flat top.
    This checks space and developed length, not fatigue or the natural fold.
    """
    exit_r, crown_r, span = 0.55, 1.35, 2.15
    t = p.HINGE_FLEX_THICKNESS / 2
    assert min(exit_r, crown_r) >= p.HINGE_FLEX_MIN_BEND
    y0, y1 = cnc_case.flex_span()
    y0, y1 = y0 + p.CNC_FLEX_GAP, y1 - p.CNC_FLEX_GAP
    z_b = model.hinge_flex_z()
    z_a = z_b - cnc_case.lift("A")
    inset = span + exit_r + AX
    assert 0 < inset < p.MIN_WALL
    straight = p.HINGE_CONN_FROM_SPINE + p.FH34_FPC_END - inset
    top_run = 2 * (span - crown_r)
    legs = p.CNC_HINGE_FLEX_LENGTH - 2 * straight - math.pi * (exit_r + crown_r) - top_run
    shoulder = (legs + z_a + z_b) / 2 + exit_r
    peak = shoulder + crown_r
    assert shoulder > z_b + exit_r
    assert peak + t < cnc_case.Z_RIM

    def turn(x, z, radius, dx, dz):
        ring = case.along_y(radius + t, y0, y1, x, z) - case.along_y(radius - t, y0 - 1, y1 + 1, x, z)
        return ring & case.box(*sorted((x, x + 2 * dx)), y0, y1, *sorted((z, z + 2 * dz)))

    route = [case.box(AX - top_run / 2, AX + top_run / 2, y0, y1, peak - t, peak + t)]
    for side, z in ((-1, z_a), (1, z_b)):
        x = AX + side * span
        route.extend([
            turn(x + side * exit_r, z + exit_r, exit_r, -side, -1),
            case.box(x - t, x + t, y0, y1, z + exit_r, shoulder),
            turn(x - side * crown_r, shoulder, crown_r, side, 1),
        ])
    for metal in (whole("B"), cnc_case.place_a(whole("A"), 180)):
        for piece in route:
            assert overlap(piece, metal) < 1e-6


def test_closed_trial_flex_clears_leatherette_and_both_halves():
    lo, hi = cnc_case.flex_span()
    run = p.CNC_HINGE_FLEX_LENGTH - 2 * (p.HINGE_CONN_FROM_SPINE + p.FH34_FPC_END)
    flex = cnc_case.closed_bridge(
        model.hinge_flex_z(), p.HINGE_FLEX_THICKNESS, run, lo + p.CNC_FLEX_GAP, hi - p.CNC_FLEX_GAP
    )
    assert flex.is_valid
    assert flex.volume == pytest.approx(run * p.HINGE_FLEX_THICKNESS * (hi - lo - 2 * p.CNC_FLEX_GAP))
    assert flex.distance_to(cnc_case.closed_wrap()) > 0.1
    assert overlap(flex, whole("B")) < 1e-6
    assert overlap(flex, cnc_case.place_a(whole("A"), cnc_case.closed_angle())) < 1e-6
