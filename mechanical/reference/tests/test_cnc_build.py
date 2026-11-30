"""mise run cnc (build_cnc.py): each part lies as it does in the open book,
on the bed, one solid each."""

import pytest

import build_cnc
import cnc_case

PIECES = {stem: (shape, step) for stem, shape, step in build_cnc.pieces()}


def test_every_part_is_written():
    """The print's three parts a half, the front frame and the plungers; no
    panel jigs, since the bezel's pocket places each panel."""
    assert set(PIECES) == {"tray-a", "tray-b", "bezel-a", "bezel-b", "frame-a", "frame-b", "frame-front", "plunger-sprue"}
    assert all(step for _, step in PIECES.values())


@pytest.mark.parametrize("stem", sorted(PIECES))
def test_each_piece_is_one_solid_on_the_bed(stem):
    shape, _ = PIECES[stem]
    assert len(shape.solids()) == 1
    assert shape.bounding_box().min.Z == pytest.approx(0.0, abs=1e-6)


def test_half_a_lies_turned_about_the_hinge():
    """Not its local frame's mirror image: open flat, it lies spine side of
    the axis, as the open book does."""
    a, _ = PIECES["tray-a"]
    b, _ = PIECES["tray-b"]
    assert a.bounding_box().min.X == pytest.approx(2 * cnc_case.AX - cnc_case.FORE, abs=1e-3)
    assert a.bounding_box().max.X == pytest.approx(cnc_case.AX + cnc_case.BARREL_R, abs=1e-3)
    assert b.bounding_box().max.X == pytest.approx(cnc_case.FORE, abs=1e-3)


def test_coverings_fit_their_recesses():
    """MEC-14: one piece each, the recess's size, Half A's open round the
    front frame."""
    for half in ("A", "B"):
        face = build_cnc.covering(half)
        rec = cnc_case.recess().bounding_box()
        bb = face.bounding_box()
        assert (bb.size.X, bb.size.Y) == pytest.approx((rec.size.X, rec.size.Y), abs=1e-3)
    assert len(build_cnc.covering("A").faces()) == 1
    assert build_cnc.covering("A").area < cnc_case.recess().area - cnc_case.front_frame_outline().area
