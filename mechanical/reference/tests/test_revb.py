"""The Rev B size study (dip-lly.5) holds to the CNC case's own rules."""

import pytest

import cnc_case
import model
import params as p
import revb


def test_spine_margin_clears_the_other_halfs_knuckles():
    # The cover pocket's frame wall stands outside the knuckles' sweep at
    # the rim, as MEC-04's barrel turns.
    margin, _ = revb.spine_margin()
    _, az = model.hinge_axis()
    frame_outside = margin - revb.pocket_reach()[0] - revb.FRAME
    assert frame_outside >= model.hinge_sweep_x(az) - 1e-9
    assert margin < revb.today()[0]


def test_bottom_margin_clears_the_panel_fpc_fold():
    margin, _ = revb.bottom_margin()
    _, _, y0, _ = revb.panel_box()
    for zone in model.fpc_fold_zones("A"):
        below = y0 - zone.bounding_box().min.Y
        assert margin >= below + p.FPC_FOLD_GAP + p.MIN_WALL


def test_fore_margin_with_magnets_is_todays():
    # Rev B keeps the closure magnets where the CNC case has them.
    margin, _ = revb.fore_margin()
    assert margin == pytest.approx(revb.today()[1])


def test_rev_b_is_smaller_than_today_and_phy01():
    width, length = revb.size()
    assert width <= cnc_case.FORE
    assert length < cnc_case.L
    assert length < 121.5  # PHY-01


def test_cell_still_fits_under_the_panel():
    # Its far end in the top wall's pocket, its near end above the panel's
    # bottom edge, so half-b keeps its board below it.
    top = revb.size()[1] - p.MIN_WALL + p.CELL_WALL_POCKET
    _, _, y0, _ = revb.panel_box()
    assert revb.cell_cut_edge() > y0
    assert top - revb.cell_cut_edge() == pytest.approx(p.CELL_SIZE[1] + 1.0)
