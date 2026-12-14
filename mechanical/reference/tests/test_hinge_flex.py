"""The hinge flex: from main's J6, through the hollow middle knuckle, to
half-b's J1 (spec 4.7).

Open, both halves lie level and the flex runs straight under the axis.
Closed, Half B has turned 180 degrees about the axis and the flex wraps half
a turn round the bore. Its length has to cover the closed path; the spare
length when open coils inside the bore. The printed prototype sets the real
slack (MEC-09), so three lengths are made.
"""

import math
import tomllib
from pathlib import Path

import pytest

import model
import params as p

REPO = Path(__file__).resolve().parents[3]


def test_flex_leaves_each_connector_level_with_the_bore_floor():
    """The connector's slot and the bore's floor line up within half a
    millimetre, so the flex runs into the knuckle without a kink."""
    _, az = model.hinge_axis()
    floor = az - p.HINGE_FLEX_BORE / 2
    assert model.hinge_flex_z() == pytest.approx(floor, abs=0.5)


def test_every_length_covers_the_closed_path_with_slack():
    open_path, closed = model.hinge_flex_paths()
    lengths = model.hinge_flex_lengths()
    assert lengths[0] >= closed + p.HINGE_FLEX_SLACK
    assert lengths == [lengths[0] + extra for extra in (0.0, 2.0, 4.0)]
    assert open_path < lengths[0]


def test_spare_length_coils_inside_the_bore_when_open():
    """Open, the longest flex's spare length forms one loop in the bore,
    at least a millimetre inside its wall and no tighter than JLCPCB's
    single-layer bend limit."""
    open_path, _ = model.hinge_flex_paths()
    loop_diameter = (max(model.hinge_flex_lengths()) - open_path) / math.pi
    assert loop_diameter <= p.HINGE_FLEX_BORE - 2.0
    assert min(model.hinge_flex_wrap_radius(), loop_diameter / 2) >= p.HINGE_FLEX_MIN_BEND


@pytest.mark.parametrize("length", model.hinge_flex_lengths())
def test_outline_is_the_hirose_width_and_the_length(length):
    face = model.hinge_flex_outline(length)
    bb = face.bounding_box()
    shift = p.HINGE_CONN_Y["A"] - p.HINGE_CONN_Y["B"]
    assert (bb.min.X, bb.max.X) == pytest.approx((0, length))
    assert bb.max.Y - bb.min.Y == pytest.approx(p.HINGE_FLEX_WIDTH + abs(shift))


@pytest.mark.skipif(p.REV != p.PLACE_REV, reason="place.toml holds the other revision's layout")
@pytest.mark.parametrize(
    "board, ref, half", [("main", "J6", "A"), ("half-b", "J1", "B")]
)
def test_connectors_are_where_the_flex_expects_them(board, ref, half):
    """Main's J6 opens towards the spine on the left of main's board view
    (rotation 270); half-b's J1 towards its spine on the right (rotation 90).
    The first layout had both turned away from the spine."""
    place = tomllib.loads((REPO / "hardware" / board / "place.toml").read_text())["place"][ref]
    x = p.HINGE_CONN_FROM_SPINE if half == "A" else p.HALF_WIDTH - p.HINGE_CONN_FROM_SPINE
    rot = 270 if half == "A" else 90
    assert (place["x"], place["y"], place["rot"] % 360) == pytest.approx((x, p.HINGE_CONN_Y[half], rot))


@pytest.mark.skipif(p.REV_B, reason="Rev A's flex boards")
def test_rev_a_fingers_are_where_the_flex_boards_have_them():
    # board:flex placed Rev A's fingers at these by hand before the model
    # gave them; the model must give the same.
    assert model.hinge_flex_fingers(27.0) == {"P2": (0.0, 6.25, 90), "P1": (27.0, 6.85, 270)}
