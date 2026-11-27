"""The print case's small hinge (Albert, 2026-11-27), built with
DYADINK_HINGE=small on a frames variant: a barrel as small as the 1.5 mm
pins allow, its axis as near the spine as the other half's knuckles allow,
so nothing of the hinge turns inside the spine face. The frames run out to
it and take two screws along the spine, where they bulged and kept the book
from closing. These run only in that mode (scripts/check.sh runs it for
both frames variants, with the tests that hold for every variant).
"""

import math

import pytest
from build123d import Vector

import build_case
import case
import params as p

pytestmark = pytest.mark.skipif(not p.SMALL_HINGE, reason="DYADINK_HINGE=small only")

HALVES = ["A", "B"]
LINE = 0.4  # the H2D's 0.4 mm nozzle
AX, AZ = case.hinge_axis()
R = case.BARREL_R


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


def test_barrel_is_five_mm_with_four_lines_round_the_run_bore():
    assert p.PRINT_BARREL_DIAMETER == 5.0
    assert (p.PRINT_BARREL_DIAMETER - p.PIN_BORE_RUN) / 2 >= 4 * LINE


def test_other_halfs_sweep_passes_through_each_rims_spine_corner():
    """The axis is as near the spine as it can be: the other half's knuckles
    turn SWEEP_GAP clear of the corner where the spine face meets the rim,
    and further from everything else of the half."""
    assert AZ == pytest.approx(case.Z_RIM + p.PRINT_HINGE_RAISE)
    assert math.hypot(AX, case.Z_RIM - AZ) == pytest.approx(R + p.SWEEP_GAP)
    assert AX < -(R + p.SWEEP_GAP) * 0.9


def test_spine_stands_half_as_proud_closed():
    standard = p.HINGE_AXIS_OFFSET + p.HINGE_BARREL_DIAMETER / 2
    assert -AX + R == pytest.approx(5.24, abs=0.01)
    assert -AX + R < standard * 0.65


@pytest.mark.parametrize("half", HALVES)
def test_nothing_is_cut_inside_the_spine_face(half):
    """No sweep, crest cut or arc inside x = 0, so the tray's spine wall,
    the bezel and the frame stand whole to the spine face."""
    tray, bezel, frame = case.tray(half), case.bezel(half), case.frame(half)
    f0, f1 = case.flex_span()
    for y in (5.0, 20.0, 60.0, 100.0, 118.0):
        assert inside(frame, 0.05, y, case.Z_RIM - 0.05), y
        assert inside(bezel, 0.05, y, case.Z_BEZEL_TOP - 0.05), y
        if not f0 - 1.0 < y < f1 + 1.0:
            assert inside(tray, 0.05, y, case.Z_PCB_B - 0.05), y
    assert inside(frame, 0.05, (f0 + f1) / 2, case.Z_RIM - 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_frame_screws_along_the_spine(half):
    pts = case.frame_screw_points(half)
    x0 = case.cover_pocket()[0]
    spine = [(x, y) for x, y in pts if x < x0]
    assert [y for _, y in spine] == list(p.FRAME_SCREW_SPINE_Y)
    f0, f1 = case.flex_span()
    head = p.FRAME_COUNTERSINK / 2
    for x, y in spine:
        assert x - head == pytest.approx(p.MIN_WALL)  # MEC-07's wall to the spine face
        assert x + p.SCREW_CLEARANCE / 2 <= x0 - 0.3  # hole in the bezel, off the glass
        assert y + head + 2.0 <= f0 or y - head - 2.0 >= f1  # off the flex's bay
        frame, bezel = case.frame(half), case.bezel(half)
        assert not inside(frame, x, y, case.Z_RIM - 0.1)
        assert not inside(bezel, x, y, case.Z_BEZEL_TOP - 0.5)
        # The pilot stands in solid bezel all round, down to its bottom.
        wall = p.FRAME_SCREW_PILOT / 2 + 0.3
        for z in (case.frame_pilot_bottom() + 0.1, case.Z_BEZEL_TOP - 0.5):
            for dx, dy in ((wall, 0), (-wall, 0), (0, wall), (0, -wall)):
                assert inside(bezel, x + dx, y + dy, z), (x, y, z, dx, dy)
        assert inside(bezel, x, y, case.frame_pilot_bottom() - 0.1)


@pytest.mark.parametrize("angle", [20, 45, 70, 90, 110, 135, 160, 180])
def test_halves_turn_clear_of_each_other(angle):
    """Every piece of each half, at every angle: nothing of one half meets
    the other."""
    a = [case.tray("A"), case.bezel("A"), case.frame("A")]
    b = case.tray("B") + case.bezel("B") + case.frame("B")
    for piece in a:
        moved = case.place_a(piece, angle)
        assert sum(s.volume for s in (moved & b).solids()) == pytest.approx(0.0, abs=1e-3), (angle, piece.label)


def test_no_st5a_trays_on_a_small_barrel():
    """An ST-5A's 5.5 mm body is wider than the barrel."""
    assert p.CNC_HINGE_CARTRIDGE["body"] > p.PRINT_BARREL_DIAMETER
    stems = [stem for half in HALVES for stem, _ in build_case.tray_pieces(half)]
    assert not any("st5a" in s for s in stems)
