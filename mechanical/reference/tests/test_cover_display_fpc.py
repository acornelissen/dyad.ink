"""The cover display's FPC tail: from the LS032B7DD02's glass edge, folded
back under the display, to J5 on main (dip-d9r).

Sharp LD-29205C Figure 14-1: the tail runs 13.63 +/-0.5 mm past the glass,
9.47 wide and centred on it, its last 4.5 mm stiffened. J5 sits where the
shortest tail still runs DSP-11's 0.8 mm past the glass before it bends; a longer
tail takes up its spare length in the loop, which must stay inside the
loop's keep-out.
"""

import math
import tomllib
from pathlib import Path

import pytest

import model
import params as p

REPO = Path(__file__).resolve().parents[3]


def lengths():
    tol = p.COVER_DISPLAY_FPC_LENGTH_TOL
    return [p.COVER_DISPLAY_FPC_LENGTH - tol, p.COVER_DISPLAY_FPC_LENGTH, p.COVER_DISPLAY_FPC_LENGTH + tol]


def test_shortest_tail_runs_straight_past_the_glass_before_it_bends():
    shortest = min(lengths())
    assert model.cover_display_fpc_drop(shortest) == pytest.approx(p.COVER_DISPLAY_FPC_STRAIGHT)


@pytest.mark.parametrize("length", lengths())
def test_every_tail_length_folds_at_the_recommended_radius_and_reaches_j5(length):
    """The tail's length is the straight run out, the half turn and the run
    back to the connector, whatever the tolerance does to it."""
    drop = model.cover_display_fpc_drop(length)
    assert drop <= p.COVER_DISPLAY_FPC_BEND_MAX  # DSP-11
    arc = math.pi * (p.COVER_DISPLAY_FPC_BEND_RADIUS + p.FPC_THICKNESS / 2)
    back = model.cover_display_fpc_end() - p.COVER_DISPLAY_BOTTOM_STRIP
    assert drop >= p.COVER_DISPLAY_FPC_STRAIGHT - 1e-9
    assert drop + arc + drop + back == pytest.approx(length)


def test_the_stiffened_end_lies_straight_on_the_return_run():
    """The last 4.5 mm (+0.5) cannot bend, so it must sit wholly between the
    fold and the connector, even for the shortest tail."""
    shortest = min(lengths())
    straight_back = model.cover_display_fpc_drop(shortest) + (
        model.cover_display_fpc_end() - p.COVER_DISPLAY_BOTTOM_STRIP
    )
    assert straight_back >= p.COVER_DISPLAY_FPC_STIFFENER + p.COVER_DISPLAY_FPC_LENGTH_TOL


def test_connector_is_on_the_tail_centre_line_under_the_display():
    x, y = model.cover_display_connector()
    bb = model.cover_display().bounding_box()
    assert x == pytest.approx((bb.min.X + bb.max.X) / 2)
    assert y - p.FH34_COURTYARD > bb.min.Y
    assert model.cover_display_fpc_end() == pytest.approx(y + p.FH34_FPC_END)


def test_loop_zone_holds_the_longest_tails_fold():
    """Below the display edge, the loop of the longest tail, its bend and
    FPC_CLEARANCE all fall inside the zone that has to stay free of parts."""
    zone = model.cover_display_fpc_zone().bounding_box()
    longest = max(lengths())
    reach = model.cover_display_fpc_drop(longest) + p.COVER_DISPLAY_FPC_BEND_RADIUS + p.FPC_THICKNESS
    assert zone.min.Y == pytest.approx(p.COVER_DISPLAY_BOTTOM_STRIP - reach - p.FPC_CLEARANCE)
    x, _ = model.cover_display_connector()
    half = p.COVER_DISPLAY_FPC_WIDTH / 2 + p.FPC_CLEARANCE
    assert (zone.min.X, zone.max.X) == pytest.approx((x - half, x + half))
    assert zone.max.Y == pytest.approx(model.cover_display_connector()[1] - p.FH34_COURTYARD)


@pytest.mark.skipif(p.REV != p.PLACE_REV, reason="place.toml holds the other revision's layout")
def test_main_places_j5_where_the_tail_ends():
    """The rough placement had J5 at y 33.5, which left the tail looping
    3.7 mm out over panel A's booster caps (dip-d9r)."""
    place = tomllib.loads((REPO / "hardware" / "main" / "place.toml").read_text())["place"]
    x, y = model.cover_display_connector()
    got = place["J5"]
    assert (got["x"], got["y"], got.get("rot", 0)) == pytest.approx((x, y, 0), abs=0.01)


def test_main_keeps_parts_out_of_the_tails_zone():
    """Main's board carries the zone on its own layer, as a parts keep-out;
    half-b has no cover display."""
    layers = model.board_layers("A")
    assert [r.bounding_box().min.Y for r in layers["KEEPOUT_LCD_FPC"]] == pytest.approx(
        [model.cover_display_fpc_zone().bounding_box().min.Y]
    )
    assert "KEEPOUT_LCD_FPC" not in model.board_layers("B")
