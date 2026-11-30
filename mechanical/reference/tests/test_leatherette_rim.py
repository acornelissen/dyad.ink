"""The print case's leatherette rim (Albert, 2026-11-30): printed apart and
glued on to each outer face's flat round its edge, with a lip lapping the
leatherette's cut edge so it never shows. Only the outer edge: the front
frame's opening and the mark's keep their registration gap.
"""

import pytest
import shapely
from build123d import Vector

import build_case
import case
import params as p

HALVES = ["A", "B"]
LINE = 0.4  # the H2D's 0.4 mm nozzle
LAYER = 0.2


def plan(face):
    vertices, tris = face.tessellate(0.005, 0.05)
    polys = [shapely.Polygon([(vertices[i].X, vertices[i].Y) for i in t]) for t in tris]
    return shapely.union_all(polys).buffer(0)


def footprint(shape, z):
    """In plan, where shape is solid at height z."""
    bb = shape.bounding_box()
    sliced = shape & case.slab(case.rect(bb.min.X - 1, bb.max.X + 1, bb.min.Y - 1, bb.max.Y + 1), z - 0.01, z + 0.01)
    faces = [f for f in sliced.faces() if abs(f.center().Z - (z + 0.01)) < 1e-6]
    return shapely.union_all([plan(f) for f in faces]).buffer(0)


def face(half):
    return plan(case.face_outline(half))


def test_rim_is_two_mm_with_a_one_mm_lip():
    assert p.LEATHERETTE_RIM_WIDTH == 2.0
    assert p.LEATHERETTE_RIM_LAP == 1.0


def test_rim_prints_on_a_point_four_nozzle():
    # The glued body and the lip each two lines wide, the lip two layers.
    assert p.LEATHERETTE_RIM_WIDTH - p.LEATHERETTE_RIM_LAP >= 2 * LINE
    assert p.LEATHERETTE_RIM_LAP >= 2 * LINE
    assert p.LEATHERETTE_RIM_LIP >= 2 * LAYER - 1e-9


def test_lip_clears_the_leatherette_and_its_tape():
    assert case.leatherette_rim_height() == pytest.approx(p.LEATHERETTE_THICKNESS + p.LEATHERETTE_TAPE + p.LEATHERETTE_RIM_LIP)
    assert p.LEATHERETTE_TAPE >= 0.1


@pytest.mark.parametrize("half", HALVES)
def test_rim_is_one_piece_on_the_faces_flat(half):
    rim = case.leatherette_rim(half)
    assert len(rim.solids()) == 1
    bb = rim.bounding_box()
    assert bb.max.Z == pytest.approx(case.Z_FACE, abs=1e-6)
    assert bb.min.Z == pytest.approx(case.Z_FACE - case.leatherette_rim_height(), abs=1e-6)
    # Never past the flat's edge, where the face's chamfer starts.
    assert face(half).buffer(0.01).contains(footprint(rim, case.Z_FACE - 0.05))
    assert sum(x.volume for x in (rim & case.tray(half)).solids()) == pytest.approx(0.0, abs=1e-4)


@pytest.mark.parametrize("half", HALVES)
def test_only_the_body_is_glued_and_the_lip_stands_off(half):
    rim = case.leatherette_rim(half)
    body = face(half).difference(face(half).buffer(-(p.LEATHERETTE_RIM_WIDTH - p.LEATHERETTE_RIM_LAP), join_style="round"))
    glued = footprint(rim, case.Z_FACE - 0.05)
    assert glued.symmetric_difference(body).area == pytest.approx(0.0, abs=0.05 * body.area)
    lip = face(half).difference(face(half).buffer(-p.LEATHERETTE_RIM_WIDTH, join_style="round"))
    top = case.Z_FACE - case.leatherette_rim_height() + p.LEATHERETTE_RIM_LIP / 2
    assert footprint(rim, top).symmetric_difference(lip).area == pytest.approx(0.0, abs=0.05 * lip.area)


@pytest.mark.parametrize("half", HALVES)
def test_lip_hides_the_leatherettes_edge_however_it_is_laid(half):
    # Laid by hand up to LEATHERETTE_REGISTRATION off true: its edge never
    # meets the rim's body and always lies under the lip.
    leather = plan(case.leatherette_face(half))
    outer = shapely.Polygon(leather.exterior) if leather.geom_type == "Polygon" else shapely.Polygon(max(leather.geoms, key=lambda g: g.area).exterior)
    body_inner = face(half).buffer(-(p.LEATHERETTE_RIM_WIDTH - p.LEATHERETTE_RIM_LAP), join_style="round")
    lip_inner = face(half).buffer(-p.LEATHERETTE_RIM_WIDTH, join_style="round")
    r = p.LEATHERETTE_REGISTRATION
    assert body_inner.buffer(1e-3).contains(outer.buffer(r - 1e-3, join_style="round"))
    assert outer.buffer(-r, join_style="round").contains(lip_inner.buffer(-0.05))


@pytest.mark.parametrize("half", HALVES)
def test_rim_clears_the_front_frame_and_the_mark(half):
    rim = footprint(case.leatherette_rim(half), case.Z_FACE - case.leatherette_rim_height() + 0.05)
    other = plan(case.front_frame_outline()) if half == "A" else plan(case.mark_window())
    assert rim.distance(other) >= 1.0


@pytest.mark.parametrize("angle", [20, 90, 160, 175, 180])
def test_halves_turn_clear_with_their_rims(angle):
    a = case.tray("A") + case.leatherette_rim("A")
    b = case.tray("B") + case.leatherette_rim("B") + case.bezel("B") + case.frame("B")
    for piece in (case.leatherette_rim("A"), a):
        moved = case.place_a(piece, angle)
        assert sum(s.volume for s in (moved & b).solids()) == pytest.approx(0.0, abs=1e-3), angle


@pytest.mark.parametrize("half", HALVES)
def test_rim_prints_face_down(half):
    # The visible face goes on the bed, so the lip is the first two layers
    # and nothing overhangs. Half A's local frame is mirrored
    # (build_case.print_piece), so its rim is mirrored back to print true.
    piece = build_case.rim_piece(half)
    bb = piece.bounding_box()
    assert bb.min.Z == pytest.approx(0.0, abs=1e-6)
    assert bb.max.Z == pytest.approx(case.leatherette_rim_height(), abs=1e-6)
    fb = case.face_outline(half).bounding_box()
    x = fb.max.X - (p.LEATHERETTE_RIM_WIDTH - p.LEATHERETTE_RIM_LAP / 2)
    y = (fb.min.Y + fb.max.Y) / 2
    if half == "A":
        x = -x
    assert piece.is_inside(Vector(x, y, p.LEATHERETTE_RIM_LIP / 2))
    assert not piece.is_inside(Vector(x, y, p.LEATHERETTE_RIM_LIP + 0.1))
