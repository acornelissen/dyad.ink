"""Board outlines and keep-outs, as KiCad will import them.

Each board is drawn seen from its half's outer face, which is the component
side: the 3.3 stack puts the parts between the PCB and the floor, and only a
0.3 mm clearance between the PCB and the panel. Origin at the bottom-left
corner of the half's outline. Half A's spine is on the left in this view,
Half B's on the right.
"""

import pytest

import model
import params as p

HALVES = ["A", "B"]

EPS = 1e-9


def bounds(shape):
    bb = shape.bounding_box()
    return (bb.min.X, bb.min.Y, bb.max.X, bb.max.Y)


@pytest.mark.parametrize("half", HALVES)
def test_board_outline_clears_the_mec07_wall(half):
    inset = p.MIN_WALL + p.BOARD_TO_WALL
    assert bounds(model.board_outline(half)) == pytest.approx(
        (inset, inset, p.HALF_WIDTH - inset, p.HALF_LENGTH - inset)
    )


def test_main_board_has_the_cover_display_keep_out():
    # 3.3 layout rule: only parts 1 mm or lower under the 47.0 x 76.0 mm
    # display. DSP-05 gives the outline as 47.02 x 76.00. 3.1 (v0.29): centred
    # across, bottom edge 30 mm up, leaving the strip below it.
    (keep_out,) = model.board_layers("A")["KEEPOUT_COVER_DISPLAY"]
    x0 = (p.HALF_WIDTH - 47.02) / 2
    y0 = 30.0
    assert bounds(keep_out) == pytest.approx((x0, y0, x0 + 47.02, y0 + 76.00))


def test_half_b_board_has_no_cover_display_keep_out():
    assert "KEEPOUT_COVER_DISPLAY" not in model.board_layers("B")


@pytest.mark.parametrize("half", HALVES)
def test_fpc_fold_keep_outs_match_the_fold_zones(half):
    # The fold reaches through the PCB's height (3.3), so the board must
    # stay out of it. Seen from outside, Half B is mirrored left to right.
    got = sorted(bounds(k) for k in model.board_layers(half)["KEEPOUT_FPC_FOLD"])
    expected = []
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        x0, x1 = bb.min.X, bb.max.X
        if half == "B":
            x0, x1 = p.HALF_WIDTH - x1, p.HALF_WIDTH - x0
        expected.append((x0, bb.min.Y, x1, bb.max.Y))
    # approx compares flat sequences only.
    flat = [v for b in got for v in b]
    assert flat == pytest.approx([v for b in sorted(expected) for v in b])


def test_fpc_fold_reaches_through_the_pcb():
    # Why the fold is a board keep-out: its height spans the PCB layer.
    stack = p.STACK_HALF_A_MODULE
    pcb_bottom = stack["floor"] + stack["leather recess"] + stack["module"]
    pcb_top = pcb_bottom + stack["pcb"]
    for zone in model.fpc_fold_zones("A"):
        bb = zone.bounding_box()
        assert bb.min.Z < pcb_top and bb.max.Z > pcb_bottom


def test_main_board_has_the_antenna_keep_out():
    # MCU-03: no metal within 10 mm of the antenna face, which lies on the
    # inside of the window in Half A's top wall.
    (keep_out,) = model.board_layers("A")["KEEPOUT_ANTENNA"]
    window = model.antenna_window().bounding_box()
    face_y = p.HALF_LENGTH - p.MIN_WALL
    assert bounds(keep_out) == pytest.approx(
        (window.min.X - 10.0, face_y - 10.0, window.max.X + 10.0, face_y)
    )


@pytest.mark.parametrize("half", HALVES)
def test_magnet_keep_outs_sit_at_the_fore_edge_corners(half):
    # MEC-17: near the fore-edge corners. MEC-18: 10 mm from the inductors.
    keep_outs = model.board_layers(half)["KEEPOUT_MAGNET"]
    assert len(keep_outs) == 2
    fore_edge_x = p.HALF_WIDTH if half == "A" else 0.0
    radius = p.MAGNET_DIAMETER / 2 + 10.0
    for k in keep_outs:
        bb = k.bounding_box()
        assert bb.size.X == pytest.approx(2 * radius)
        assert abs(bb.center().X - fore_edge_x) == pytest.approx(p.MAGNET_INSET)
    ys = sorted(k.bounding_box().center().Y for k in keep_outs)
    assert ys == pytest.approx([p.MAGNET_INSET, p.HALF_LENGTH - p.MAGNET_INSET])


def test_button_positions_follow_erg01_and_erg02():
    # ERG-01: page pairs on the outer edges, MENU on A's top edge, SELECT on
    # B's. ERG-02: pairs centred 60% down; MENU and SELECT 10 to 15 mm in
    # from the outer top corner. Board view: A's fore-edge is x = 75, B's x = 0.
    a = model.button_positions("A")
    b = model.button_positions("B")
    page_y = p.HALF_LENGTH * (1 - 0.60)
    assert a["L-PAGE"] == pytest.approx((p.HALF_WIDTH, page_y))
    assert b["R-PAGE"] == pytest.approx((0.0, page_y))
    assert a["MENU"][1] == pytest.approx(p.HALF_LENGTH)
    assert b["SELECT"][1] == pytest.approx(p.HALF_LENGTH)
    assert 10.0 <= p.HALF_WIDTH - a["MENU"][0] <= 15.0
    assert 10.0 <= b["SELECT"][0] <= 15.0


def test_menu_is_clear_of_the_antenna_keep_out():
    # ERG-02: MENU clear of the antenna window. MCU-03: no metal within 10 mm.
    (keep_out,) = model.board_layers("A")["KEEPOUT_ANTENNA"]
    menu_x = model.button_positions("A")["MENU"][0]
    assert menu_x > keep_out.bounding_box().max.X + EPS
