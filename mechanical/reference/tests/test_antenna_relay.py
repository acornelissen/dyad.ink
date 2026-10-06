"""The antenna relay board (dip-4dx): M2's U.FL-to-U.FL board between the
module's lead and the antenna's 100 mm cable. Fusion places it; the model
only draws the outline KiCad reads.
"""

import pytest

import model
import params as p


def test_outline_is_the_relay_board_size_from_the_origin():
    bb = model.relay_board_outline().bounding_box()
    assert (bb.min.X, bb.min.Y) == pytest.approx((0.0, 0.0))
    assert (bb.size.X, bb.size.Y) == pytest.approx(p.RELAY_BOARD_SIZE)


def test_outline_has_the_boards_corner_radius():
    # A square-cornered rectangle has 4 edges; filleting adds one arc per corner.
    assert len(model.relay_board_outline().edges()) == 8
