"""The cover display's placing jig (case.display_jig, params DISPLAY_JIG_*).

Albert, 2026-11-25: two displays lost to fatigued or torn ribbons. The
display rests on foam pads stuck to the board and rode on its ribbon while
the sandwich was handled. The jig sits on the sandwich, board side up, and
puts the display where the floor's guides expect it, so it is stuck down in
place and never slid or pushed afterwards. In Half A's local frame: the
board's component face at Z_PCB_F, the display towards smaller z.
"""

import math

import pytest
from build123d import Mesher, Vector

import build_case
import case
import model
import params as p

JIG = case.display_jig()
BOARD = case.board_local("A").bounding_box()
DISPLAY = model.cover_display().bounding_box()
G = p.DISPLAY_GAP
FACE = case.Z_PCB_F - p.DISPLAY_JIG_HEIGHT
UNDER = case.Z_PCB_F - p.DISPLAY_JIG_UNDER


def inside(x, y, z):
    return JIG.is_inside(Vector(x, y, z))


def legs():
    """(wall, x, y) of a point on each leg's face towards the board."""
    e = p.DISPLAY_JIG_EDGE_GAP
    out = [("fore", BOARD.max.X + e, y) for y in p.DISPLAY_JIG_LEGS["fore"]]
    out += [("top", x, BOARD.max.Y + e) for x in p.DISPLAY_JIG_LEGS["top"]]
    out += [("spine", BOARD.min.X - e, y) for y in p.DISPLAY_JIG_LEGS["spine"]]
    return out


def test_jig_is_one_valid_solid():
    assert JIG.is_valid
    assert len(JIG.solids()) == 1


def test_window_is_the_display_and_the_guides_gap():
    # The floor's guides stand DISPLAY_GAP off the glass; so does the jig.
    z = UNDER - 0.3
    cx, cy = (DISPLAY.min.X + DISPLAY.max.X) / 2, (DISPLAY.min.Y + DISPLAY.max.Y) / 2
    for x in (DISPLAY.min.X - G, DISPLAY.max.X + G):
        sign = 1 if x > cx else -1
        assert not inside(x - sign * 0.05, 80.0, z)
        assert inside(x + sign * 0.05, 80.0, z)
    assert not inside(cx, DISPLAY.max.Y + G - 0.05, z)
    assert inside(cx, DISPLAY.max.Y + G + 0.05, z)
    # The bottom wall, fore of the ribbon's fold.
    assert not inside(52.0, DISPLAY.min.Y - G + 0.05, z)
    assert inside(52.0, DISPLAY.min.Y - G - 0.05, z)
    assert not inside(cx, cy, z)


@pytest.mark.parametrize("clear", [0.1, 0.3])
def test_straight_wall_spans_the_display_edge_on_its_pads(clear):
    # The pads hold the display 0.1 to 0.3 clear of the floor's ledge
    # (assembly guide, step 5), so its edge is caught at either height.
    front = DISPLAY.min.Z + clear  # the model's display lies on the ledge
    back = front + p.COVER_DISPLAY_THICKNESS
    straight_from = FACE + p.DISPLAY_JIG_LEAD
    assert straight_from <= front - 0.05
    assert UNDER >= back + 0.05
    for z in (front, back):
        assert inside(DISPLAY.max.X + G + 0.05, 80.0, z)


def test_display_rests_where_the_assembly_guide_says():
    # Its front on the pads: the ledge 4.6 below the board's back face, the
    # board, the display and 0.1 to 0.3 of clearance (step 5).
    ledge = case.Z_PCB_B - 4.6
    assert DISPLAY.min.Z == pytest.approx(ledge, abs=0.05)


def test_jig_clears_every_part():
    c = p.PART_CLEARANCE
    for x0, x1, y0, y1, h in case.part_boxes("A"):
        keep = case.box(x0 - c, x1 + c, y0 - c, y1 + c, case.Z_PCB_F - h - c, case.Z_PCB_F + 0.01)
        assert sum(s.volume for s in (JIG & keep).solids()) == pytest.approx(0.0, abs=1e-4), (x0, y0, h)


def test_jig_stays_off_the_board_and_the_ribbons_fold():
    board = case.board_slab("A")
    assert sum(s.volume for s in (JIG & board).solids()) == pytest.approx(0.0, abs=1e-4)
    zone = model.cover_display_fpc_zone().bounding_box()
    fold = case.box(zone.min.X, zone.max.X, zone.min.Y, DISPLAY.min.Y, FACE - 1.0, case.Z_PCB_F)
    assert sum(s.volume for s in (JIG & fold).solids()) == pytest.approx(0.0, abs=1e-4)


def test_j5_is_reached_through_the_window():
    x, y = model.cover_display_connector()
    for dy in (-p.FH34_COURTYARD, 0.0, 2.5):
        assert not inside(x, y + dy, UNDER - 0.3)


@pytest.mark.parametrize("wall, x, y", legs())
def test_legs_register_on_the_board_edges(wall, x, y):
    z = case.Z_PCB_F + 0.4  # beside the board's edge
    out = {"fore": (1, 0), "top": (0, 1), "spine": (-1, 0)}[wall]
    assert inside(x + out[0] * 0.05, y + out[1] * 0.05, z), (wall, x, y)
    assert not inside(x - out[0] * 0.05, y - out[1] * 0.05, z), (wall, x, y)


def test_fore_and_top_legs_stand_on_the_bezel_floor():
    for wall, x, y in legs():
        if wall == "spine":
            continue
        out = {"fore": (1, 0), "top": (0, 1)}[wall]
        assert inside(x + out[0] * 1.0, y + out[1] * 1.0, case.Z_PCB_B - 0.05)
    assert JIG.bounding_box().max.Z == pytest.approx(case.Z_PCB_B, abs=1e-6)


def test_legs_keep_off_the_screws_the_magnets_and_the_hinge_flex():
    length, thick = p.DISPLAY_JIG_LEG
    reach = math.hypot(length / 2, thick) + p.SCREW_CLEARANCE / 2
    for _, x, y in legs():
        for sx, sy in case.screw_points("A"):
            assert math.dist((x, y), (sx, sy)) > reach + 1.0, (x, y, sx, sy)
        for m in case.closure_magnet_centres():
            assert math.dist((x, y), m) > reach + p.CLOSURE_MAGNET[0] / 2, (x, y, m)
    f0, f1 = case.flex_span()
    for y in p.DISPLAY_JIG_LEGS["spine"]:
        assert y - p.DISPLAY_JIG_LEG[0] / 2 > f1 or y + p.DISPLAY_JIG_LEG[0] / 2 < f0


def test_jig_prints_face_down_as_one_piece():
    piece = build_case.display_jig_piece()
    bb = piece.bounding_box()
    assert bb.min.Z == pytest.approx(0.0, abs=1e-6)
    assert bb.size.Z == pytest.approx(case.Z_PCB_B - FACE, abs=1e-6)
    # Its face is the widest layer: the plate lies on the bed.
    low = piece & case.box(bb.min.X - 1, bb.max.X + 1, bb.min.Y - 1, bb.max.Y + 1, 0.0, 0.05)
    assert sum(f.area for f in low.faces() if abs(f.normal_at().Z) > 0.99) > 2000.0
    Mesher().add_shape(piece, linear_deflection=0.01, angular_deflection=0.1)
