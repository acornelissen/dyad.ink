"""The print case's leatherette wrap (Albert, 2026-12-05): the front and
back leatherette cut as one piece, joined by a tab across the spine over the
open flex span, so closed it covers the hinge flex. The tab is cut long
enough to go round the barrels closed, so it never holds the book open, and
the rims open where it crosses.
"""

import math

import pytest
import shapely
from scipy.optimize import brentq

import case
import model
import params as p

HALVES = ["A", "B"]


def plan(face):
    vertices, tris = face.tessellate(0.005, 0.05)
    polys = [shapely.Polygon([(vertices[i].X, vertices[i].Y) for i in t]) for t in tris]
    return shapely.union_all(polys).buffer(0)


def over_the_flex_closed():
    """The leatherette's mid-plane, taut from one face's spine edge to the
    other's, closed, over the hinge flex: no barrel lies under the tab, only
    the flex, its spare bowed out of the spine as one circular arc between
    its slots. The convex hull of both edges and the flex, less the straight
    run between the edges."""
    ax, az = case.hinge_axis()
    z = case.Z_FACE - p.LEATHERETTE_TAPE - p.LEATHERETTE_THICKNESS / 2
    p1, p2 = (0.0, z), (0.0, 2 * az - z)
    fz = model.hinge_flex_z()
    chord = 2 * (az - fz)
    arc = p.PRINT_HINGE_FLEX_LENGTH - 2 * (p.HINGE_CONN_FROM_SPINE + p.FH34_FPC_END)
    th = brentq(lambda t: t / math.sin(t) - arc / chord, 1e-6, math.pi - 1e-6)
    r = arc / (2 * th)
    cx = r * math.cos(th)
    out = r + p.HINGE_FLEX_THICKNESS / 2 + p.LEATHERETTE_THICKNESS / 2
    flex = [(cx - out * math.cos(a), az + out * math.sin(a)) for a in [th * (2 * i / 400 - 1) for i in range(401)]]
    hull = shapely.MultiPoint([p1, p2, *flex]).convex_hull
    return hull.length - math.dist(p1, p2)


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


def test_tab_runs_taut_over_the_flex_closed():
    # Albert, 2026-12-12: cut round the barrels, the tab looped out of the
    # spine closed, as no barrel lies under it. Shorter than this it presses
    # the flex or holds the book open; longer and it loops out.
    assert case.leatherette_wrap_run() == pytest.approx(over_the_flex_closed(), abs=0.05)


def test_tab_is_cut_to_its_run():
    # Between the two faces' leatherette, the tab adds its width by its run
    # plus the bare face it crosses each side, where the rim opens.
    t0, t1 = case.leatherette_wrap_tab()
    added = case.leatherette_wrap().area - sum(case.leatherette_face(h).area for h in HALVES)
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


def test_spine_strip_covers_flex_and_fits_bare_faces():
    strip = case.leatherette_wrap(spine_only=True)
    t0, t1 = case.leatherette_wrap_tab()
    length = over_the_flex_closed() + 2 * 5.0
    assert strip.bounding_box().size.X == pytest.approx(length, abs=0.01)
    assert strip.bounding_box().size.Y == pytest.approx(t1 - t0)
    assert strip.area == pytest.approx(length * (t1 - t0), abs=0.01)
    pad = shapely.box(0, t0, 5.0, t1)
    for obstacle in (case.front_frame_outline(), case.mark_window()):
        assert pad.distance(plan(obstacle)) >= p.LEATHERETTE_REGISTRATION
