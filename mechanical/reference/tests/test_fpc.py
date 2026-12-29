"""The panel and frontlight FPCs, from the glass edge to their connectors.

Each tail leaves the glass's bottom edge, folds 180 degrees through a notch
in the board, and lies over the component side up to its FH34SRJ. The fold
axis runs along the glass edge, so every contact keeps its x: the pin-1 check
(docs/schematic.md VERIFY 7 and 8) is that the connector's pad 1 sits on the
same side as the tail's pin 1. The tail's end is fixed by its length, so the
connector's y is too; the fold's straight drop takes up the bend radius,
anywhere from Good Display's 1 mm minimum (MEC-06) to FPC_BEND_RADIUS_MAX.

The board-view frame is the one in test_boards.py.
"""

import math
import tomllib
from pathlib import Path

import pytest
from build123d import Vector

import model
import params as p

HALVES = ["A", "B"]
REPO = Path(__file__).resolve().parents[3]

# Each half's panel and frontlight connectors, by board and reference.
CONNECTORS = {
    "A": ("main", {"panel": "J3", "frontlight": "J4"}),
    "B": ("half-b", {"panel": "J2", "frontlight": "J3"}),
}


def bounds(shape):
    bb = shape.bounding_box()
    return (bb.min.X, bb.min.Y, bb.max.X, bb.max.Y)


def board_x(half, x_glass):
    return model.to_board_x(half, model.panel_x_to_local(half, x_glass))


@pytest.mark.parametrize("half", HALVES)
def test_notch_lets_both_fpcs_through_the_board(half):
    """Both tails fold through one notch from the bottom edge up past the
    glass edge, FPC_CLEARANCE clear of each side."""
    outline = model.board_outline(half)
    x0, y0, x1, y1 = bounds(model.fpc_notch(half))
    xs = [board_x(half, x) for x in (*p.PANEL_FPC_X, *p.FL_FPC_X)]
    assert x0 == pytest.approx(min(xs) - p.FPC_CLEARANCE)
    assert x1 == pytest.approx(max(xs) + p.FPC_CLEARANCE)
    assert y1 == pytest.approx(p.PANEL_BOTTOM_MARGIN + p.FPC_CLEARANCE)
    assert y0 < p.MIN_WALL + p.BOARD_TO_WALL

    def inside(x, y):
        return outline.is_inside(Vector(x, y, 0))

    for x in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05):
        assert not inside(x, y1 - 0.05)
        assert inside(x, y1 + 0.05)
    assert inside(x0 - 0.05, y1 - 1.0)
    assert inside(x1 + 0.05, y1 - 1.0)


def test_main_board_area_loses_exactly_the_two_notches():
    inset = p.MIN_WALL + p.BOARD_TO_WALL
    full = (p.HALF_WIDTH - 2 * inset) * (p.HALF_LENGTH - 2 * inset)
    corners = (4 - math.pi) * p.BOARD_CORNER_RADIUS**2
    x0, _, x1, y1 = bounds(model.fpc_notch("A"))
    fpc = (x1 - x0) * (y1 - inset)
    usb = p.USB_NOTCH_WIDTH * p.USB_NOTCH_DEPTH
    if p.REV_B:
        # The reliefs: on each side the part of a 1.10 circle that stands
        # past the notch, centred 0.15 inside it, and half of a 1.10 circle
        # at the corner.
        r, d = 0.55, 0.15
        segment = r**2 * math.acos(d / r) - d * math.sqrt(r**2 - d**2)
        usb += 2 * (segment + math.pi * r**2 / 2)
    assert model.board_outline("A").area == pytest.approx(full - corners - usb - fpc)


@pytest.mark.parametrize("half", HALVES)
def test_fpc_pin_1_is_on_the_right_in_the_board_view(half):
    """The drawing's front view has pin 1 on the left of both tails. Seen
    from the outer face that is the right, the side of an FH34SRJ's pad 1
    at rotation 0 (Hirose FH34 catalogue p6: contact 1 on the right, leads
    at the back)."""
    pin_1, pin_24 = p.PANEL_FPC_TAIL_X
    assert board_x(half, pin_1) > board_x(half, pin_24)
    fl_pin_1, fl_pin_6 = p.FL_FPC_X
    assert board_x(half, fl_pin_1) > board_x(half, fl_pin_6)


@pytest.mark.parametrize("radius", [p.FPC_BEND_RADIUS, 1.5, 2.0, p.FPC_BEND_RADIUS_MAX])
@pytest.mark.parametrize("length", [p.PANEL_FPC_LENGTH, p.FL_FPC_LENGTH])
def test_tail_reaches_its_connector_at_every_bend_radius(radius, length):
    """The fold drops straight a little before it turns. Its drop is never
    negative, and the fold stays FPC_CLEARANCE inside the case wall, or
    the pocket in it behind the folds (Rev B, dip-lly.23)."""
    drop = model.fpc_drop(length, radius)
    assert drop >= -1e-9
    lowest = p.PANEL_BOTTOM_MARGIN - drop - radius - p.FPC_THICKNESS
    assert lowest >= p.MIN_WALL - p.FPC_FOLD_WALL_POCKET + p.FPC_CLEARANCE


@pytest.mark.skipif(p.REV != p.PLACE_REV, reason="place.toml holds the other revision's layout")
@pytest.mark.parametrize("half", HALVES)
def test_placement_matches_the_model(half):
    """place.toml puts each FPC connector where its tail ends. The first
    layout had all four at y 9, some 13 mm short of where the tails reach,
    and J3 1.4 mm off its tail's centre."""
    board, refs = CONNECTORS[half]
    place = tomllib.loads((REPO / "hardware" / board / "place.toml").read_text())["place"]
    for which, (x, y) in model.fpc_connectors(half).items():
        got = place[refs[which]]
        assert (got["x"], got["y"], got.get("rot", 0)) == pytest.approx((x, y, 0), abs=0.01)


@pytest.mark.parametrize("half", HALVES)
def test_corridors_keep_parts_off_each_tail(half):
    """No part under a tail between the notch and its connector (Hirose FH34
    catalogue p18), up to the connector's courtyard, which owns the strip in
    front of its housing. One loop per section: the wide part of the panel FPC,
    its narrow tail, and the frontlight tail."""
    rects = sorted(bounds(r) for r in model.board_layers(half)["KEEPOUT_FPC_TAIL"])
    conn = model.fpc_connectors(half)
    notch_top = p.PANEL_BOTTOM_MARGIN + p.FPC_CLEARANCE
    c = p.FPC_CLEARANCE
    wide = sorted(board_x(half, x) for x in p.PANEL_FPC_X)
    narrow = sorted(board_x(half, x) for x in p.PANEL_FPC_TAIL_X)
    fl = sorted(board_x(half, x) for x in p.FL_FPC_X)
    panel_end = conn["panel"][1] + p.FH34_FPC_END
    wide_top = panel_end - (p.PANEL_FPC_LENGTH - p.PANEL_FPC_WIDE_LENGTH)
    expected = sorted(
        [
            (wide[0] - c, notch_top, wide[1] + c, wide_top),
            (narrow[0] - c, wide_top, narrow[1] + c, conn["panel"][1] - p.FH34_COURTYARD),
            (fl[0] - c, notch_top, fl[1] + c, conn["frontlight"][1] - p.FH34_COURTYARD),
        ]
    )
    assert rects == [pytest.approx(r) for r in expected]


def test_wide_section_keepout_covers_the_taper():
    """The wide part of the tail keep-out reaches past where the panel FPC's
    taper ends (Good Display's DWG), by at least the drawing's general
    tolerance, so the wide section never lies over a part."""
    assert p.PANEL_FPC_WIDE_LENGTH >= p.PANEL_FPC_TAPER_END + p.PANEL_DRAWING_TOLERANCE
