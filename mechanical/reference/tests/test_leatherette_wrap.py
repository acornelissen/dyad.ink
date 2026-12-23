"""The uncut field pattern bridges the open slot between the knuckles."""

from pathlib import Path

import ezdxf
import pytest
import shapely
from ezdxf.path import make_path

import build_case
import case
import params as p

HALVES = ["A", "B"]


def plan(face):
    vertices, tris = face.tessellate(0.005, 0.05)
    polys = [shapely.Polygon([(vertices[i].X, vertices[i].Y) for i in t]) for t in tris]
    return shapely.union_all(polys).buffer(0)


def test_wrap_is_one_piece_open_round_the_front_frame_and_the_mark():
    (face,) = case.leatherette_wrap().faces()
    assert len(face.inner_wires()) == 2


def test_tab_covers_the_flex_between_the_knuckles():
    # Inside the open span with the registration gap each side, so it never
    # rubs a knuckle's end as the halves turn.
    f0, f1 = case.flex_span()
    t0, t1 = case.leatherette_wrap_tab()
    assert t0 >= f0 + p.LEATHERETTE_REGISTRATION - 1e-9
    assert t1 <= f1 - p.LEATHERETTE_REGISTRATION + 1e-9
    assert t1 - t0 >= p.HINGE_FLEX_WIDTH


def test_original_pattern_matches_current_faces(tmp_path):
    def outline(path):
        return shapely.union_all(
            [
                shapely.LineString(
                    [(v.x, v.y) for v in make_path(entity).flattening(0.002)]
                )
                for entity in ezdxf.readfile(path).modelspace()
            ]
        )

    original = outline(Path(case.__file__).parent / "patterns/leatherette-wrap.dxf")
    path = tmp_path / "current.dxf"
    build_case.write_dxf(case.leatherette_wrap(), path)
    current = outline(path)
    assert original.hausdorff_distance(current) < 0.005
    assert abs(original.length - current.length) < 0.02


def test_tab_is_cut_to_its_run():
    # Between the two faces' leatherette, the tab adds its width by its run
    # plus the bare face it crosses each side, where the rim opens.
    t0, t1 = case.leatherette_wrap_tab()
    added = case.leatherette_wrap().area - sum(
        case.leatherette_face(h).area for h in HALVES
    )
    expect = (t1 - t0) * (case.leatherette_wrap_run() + 2 * p.LEATHERETTE_EDGE_INSET)
    assert added == pytest.approx(expect, rel=1e-3)


def test_wrap_lays_each_face_as_seen_from_outside():
    # Back on the left, front on the right, spines together in the middle.
    wrap = plan(case.leatherette_wrap())
    bb = case.leatherette_wrap().bounding_box()
    mid = (bb.min.X + bb.max.X) / 2
    front = plan(case.leatherette_cut("A"))
    back = plan(case.leatherette_cut("B"))
    fx = shapely.affinity.translate(front, xoff=bb.max.X - front.bounds[2])
    bx = shapely.affinity.translate(back, xoff=bb.min.X - back.bounds[0])
    assert fx.bounds[0] > mid and bx.bounds[2] < mid
    assert fx.difference(wrap).area < 0.05 and bx.difference(wrap).area < 0.05
    # Nothing fills the openings round the front frame and the mark.
    for piece in (fx, bx):
        (hole,) = piece.interiors
        assert wrap.intersection(shapely.Polygon(hole)).area < 0.05


@pytest.mark.parametrize("half", HALVES)
def test_wrap_rim_opens_where_the_tab_crosses(half):
    f0, f1 = case.flex_span()
    rim = case.leatherette_rim_wrap(half)
    assert len(rim.solids()) == 1
    crossing = case.box(-3, 3, f0, f1, case.Z_FACE - 2, case.Z_FACE)
    assert (rim & crossing).volume == pytest.approx(0.0, abs=1e-6)
    # Everywhere else it is the usual rim.
    full = case.leatherette_rim(half)
    assert (full - crossing).volume == pytest.approx(rim.volume, rel=1e-6)
    assert (full & crossing).volume > 1.0
