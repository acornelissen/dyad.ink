"""The print case in resin at JLC3DP (dip-3jm.44), built with
DYADINK_PROCESS=sla: the frames case on the small pin hinge, held to
JLC3DP's resin rules (jlc3dp.com/help/article/3d-printing-design-guideline,
read 2026-11-28). These run only in that mode; scripts/check.sh runs them
with the tests that hold for both processes.
"""

import math

import pytest
from build123d import Mesher, Vector

import build_case
import case
import model
import params as p

pytestmark = pytest.mark.skipif(not p.SLA, reason="DYADINK_PROCESS=sla only")

HALVES = ["A", "B"]

# JLC3DP's resin rules.
ASSEMBLED = 0.2  # clearance between parts that fit together
MOVING = 0.5  # clearance between parts that move
FASTENER_WALL = 1.5  # round fasteners
THINNEST = 0.8  # quote page: thinnest part
SMALLEST_PART = 5.0  # 9600 resin: smallest part, each way


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


def test_screws_are_self_tappers_not_inserts():
    # Heat-set inserts crack resin (Albert, 2026-11-28): the screw cuts its
    # own thread in a pilot under an M2's major diameter.
    assert p.SCREW_HOLE == pytest.approx(p.SCREW_PILOT)
    assert p.SCREW_HOLE < 2.0


def test_fastener_walls_are_jlc3dps():
    assert p.SCREW_WALL >= FASTENER_WALL
    # The screws stay on the inserts' axes, so the outline doesn't move.
    assert case.W == pytest.approx(p.MIN_WALL)


@pytest.mark.parametrize("half", HALVES)
def test_pilot_takes_the_whole_screw(half):
    # The tip stops short of the pilot's bottom, the pilot short of the face.
    seat = case.Z_BEZEL_TOP - p.SCREW_HEAD_BORE[1]
    tip = seat - p.SCREW_LENGTH
    bottom = case.Z_PCB_B - p.INSERT_LENGTH - p.INSERT_HOLE_EXTRA
    assert tip > bottom
    assert case.Z_PCB_B - tip >= 2.5  # thread in the tray
    tray = case.tray(half)
    for x, y in case.screw_points(half):
        assert not inside(tray, x, y, bottom + 0.1)
        assert inside(tray, x, y, bottom - 0.1)


def test_clearances_are_jlc3dps():
    for name in ("BEZEL_GAP", "MAGNET_POCKET_GAP", "BOARD_LIP_GAP", "DISPLAY_GAP", "PRINT_GLASS_GAP"):
        assert getattr(p, name) >= ASSEMBLED - 1e-9, name
    for name in ("KNUCKLE_GAP", "SWEEP_GAP"):
        assert getattr(p, name) >= MOVING - 1e-9, name
    # The one exception: 0.5 round the plungers would leave the page pair's
    # bores under MEC-07 apart, and a square plunger free to turn.
    assert p.PLUNGER_BORE_GAP == pytest.approx(0.2)


def test_nothing_is_thinner_than_jlc3dps_minimum():
    assert p.PRINT_MIN_FEATURE >= THINNEST
    assert p.FLOOR_MIN >= THINNEST
    assert p.FRAME_THICKNESS >= THINNEST
    assert p.PRINT_BEZEL_FLOOR - p.BOARD_MARK[1] >= THINNEST


def test_faces_move_out_so_nothing_inside_moves():
    # The floor skins grow from 0.4 to 0.8 by moving the outer face, not by
    # moving anything the boards, panels or glass sit on.
    assert case.Z_FACE == pytest.approx(-0.1 - (p.FLOOR_MIN - 0.4))
    stack = p.STACK_HALF_A_MODULE
    assert case.Z_FLOOR == pytest.approx(stack["leather recess"] + stack["floor"])


@pytest.mark.parametrize("outline", [model.cover_glass, model.window_glass], ids=["cover", "window"])
def test_glass_pockets_take_jlc3dps_tolerance(outline):
    # A pocket printed as small as JLC3DP allow still takes the glass.
    small, span_limit, share = p.SLA_TOLERANCE
    bb = outline().bounding_box()
    for span in (bb.size.X, bb.size.Y):
        pocket = span + 2 * p.PRINT_GLASS_GAP
        shrink = small if pocket <= span_limit else share * pocket
        assert 2 * p.PRINT_GLASS_GAP > shrink, span


def test_knuckles_part_by_the_moving_clearance():
    spans = sorted((lo, hi) for half in HALVES for lo, hi in case.knuckle_spans(half))
    gaps = [b[0] - a[1] for a, b in zip(spans, spans[1:])]
    assert gaps and min(gaps) >= MOVING - 1e-6, gaps
    assert math.isclose(min(gaps), p.KNUCKLE_GAP, abs_tol=1e-6)


def test_the_wider_sweep_still_turns_outside_the_spine_face():
    # The axis moves out with SWEEP_GAP, so the other half's sweep still
    # passes through each rim's spine corner and nothing turns inside it.
    ax, az = case.hinge_axis()
    assert math.hypot(ax, az - case.Z_RIM) == pytest.approx(case.BARREL_R + p.SWEEP_GAP)


def test_frame_pilots_run_through_but_the_screws_stop_in_the_bezel():
    # A blind bottom would leave under FLOOR_MIN of bezel, so each pilot
    # runs through; the screw's tip still stops inside the bezel.
    assert case.frame_pilot_bottom() < case.Z_PCB_B
    assert case.Z_RIM - p.FRAME_SCREW_LENGTH > case.Z_PCB_B


# --------------------------------------------------------------------------
# Button sprue
# --------------------------------------------------------------------------


def test_sprue_is_one_part_over_jlc3dps_smallest():
    sprue = case.plunger_sprue()
    assert len(sprue.solids()) == 1
    size = sprue.bounding_box().size
    assert min(size.X, size.Y, size.Z) >= SMALLEST_PART


def test_sprue_carries_all_six_plungers():
    # Each plunger is whole on the sprue: the sprue is the plungers, the
    # gates and the rail, nothing taken off them.
    halves = {n: h for h in HALVES for n in p.SWITCHES[h]}
    plungers = sum(case.plunger_local(halves[n], n).volume for n in halves)
    d, run = p.SPRUE_GATE
    r = p.SPRUE_RAIL / 2
    rail = 6 * p.SPRUE_PITCH * p.SPRUE_RAIL**2
    gates = 6 * math.pi * (d / 2) ** 2 * run
    assert case.plunger_sprue().volume == pytest.approx(plungers + rail + gates, rel=0.02)
    assert r > d / 2  # the gate lands wholly on the rail


def test_gates_are_past_the_thinnest_post():
    assert p.SPRUE_GATE[0] >= THINNEST


def test_sprue_meshes_to_a_valid_3mf():
    Mesher().add_shape(build_case.on_bed(case.plunger_sprue()), linear_deflection=0.01, angular_deflection=0.1)


def test_sla_writes_its_own_folder():
    assert build_case.OUT.name == "case-sla"
