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


def test_one_wrap_with_a_single_window_on_the_right():
    sheet = cnc_case.wrap_pattern()
    assert len(sheet.faces()) == 1
    assert len(sheet.wires()) == 2
    bb = sheet.bounding_box()
    assert (bb.size.X, bb.size.Y) == pytest.approx((176.45, 125.9))
    window = sheet.faces()[0].inner_wires()[0].bounding_box()
    assert window.min.X > bb.size.X / 2
    assert window.size.X == pytest.approx(cnc_case.front_frame_outline().bounding_box().size.X + 0.8)


def test_approved_stock_and_magnet_skins():
    for side in ("a", "b"):
        frame = PIECES[f"frame-{side}"][0]
        assert frame.bounding_box().size.Z == pytest.approx(1.70, abs=1e-5)
        half = side.upper()
        skin = cnc_case.Z_RIM + cnc_case.lift(half) - cnc_case.magnet_top_z(half)
        assert skin == pytest.approx(0.80)
    assert cnc_case.lift("A") == pytest.approx(0.80)


@pytest.mark.parametrize("stem", sorted(set(PIECES) - {"plunger-sprue"}))
def test_opposing_cuts_keep_eight_tenths(stem):
    """Check actual material after all cuts, including the PCB groove and wrap."""
    from cnc_walls import thin_faces

    shape = PIECES[stem][0]
    patches = list(thin_faces(shape))
    if stem == "tray-a":
        # The enclosed microSD opening is the only approved exception.
        [(depth, area, centre, normal)] = patches
        assert depth == pytest.approx(0.565)
        assert area == pytest.approx(9.72 * 4.40)
        assert tuple(centre) == pytest.approx((-70.8456, -1.0, 6.0175), abs=0.0001)
        assert abs(normal.Z) == pytest.approx(1)
    else:
        assert not patches, patches
