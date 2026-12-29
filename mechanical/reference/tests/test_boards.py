"""Board outlines and keep-outs, as KiCad will import them.

Each board is drawn seen from its half's outer face, which is the component
side: the 3.3 stack puts the parts between the PCB and the floor, and only a
0.3 mm clearance between the PCB and the panel. Origin at the bottom-left
corner of the half's outline. Half A's spine is on the left in this view,
Half B's on the right.
"""

import tomllib
from pathlib import Path

import pytest

import model
import params as p

REPO = Path(__file__).resolve().parents[3]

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


def test_main_board_has_the_usb_c_notch():
    # J1 is a mid-mount receptacle made for a 0.8 mm board: it sits in a
    # notch in the bottom edge. Rev A: SHOU HAN TYPE-C 16P CB0.8 drawing,
    # recommended PCB layout: 9.24 wide, and 2.10 + 4.60 = 6.70 deep from
    # the PCB edge, its face flush with the edge. Rev B: SHOU HAN TYPE-C
    # 16PFS 2JCB0.8-H7.45 IPX8 (C3020051) drawing: 10.20 wide, 4.95 deep,
    # opened to 10.40 so JLCPCB's ordinary +/-0.2 outline still passes it.
    from build123d import Vector

    outline = model.board_outline("A")
    inset = p.MIN_WALL + p.BOARD_TO_WALL
    cx = p.USB_NOTCH_CENTRE_X
    width, depth = (10.40, 4.95) if p.REV_B else (9.24, 6.70)
    assert (p.USB_NOTCH_WIDTH, p.USB_NOTCH_DEPTH) == pytest.approx((width, depth))

    def inside(x, y):
        return outline.is_inside(Vector(x, y, 0))

    assert not inside(cx, inset + 0.1)
    assert not inside(cx, inset + depth - 0.05)
    assert inside(cx, inset + depth + 0.05)
    assert inside(cx - width / 2 - 0.05, inset + 1.0)
    assert inside(cx + width / 2 + 0.05, inset + 1.0)
    assert not inside(cx - width / 2 + 0.05, inset + 1.0)
    # The board's area, with this and the FPC notch, is asserted in test_fpc.py.


def test_main_board_has_the_cover_display_keep_out():
    # 3.3 layout rule: only parts 1 mm or lower under the 47.0 x 76.0 mm
    # display. DSP-05 gives the outline as 47.02 x 76.00. 3.1 (v0.29): centred
    # across, bottom edge 30 mm up, leaving the strip below it; Rev B 26.9
    # (dip-lly.22).
    (keep_out,) = model.board_layers("A")["KEEPOUT_COVER_DISPLAY"]
    x0 = (p.HALF_WIDTH - 47.02) / 2
    y0 = 26.9 if p.REV_B else 30.0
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


def test_half_b_cell_sits_in_the_top_spine_corner():
    # PWR-01 (decided 2026-09-27): the cell stands portrait against the top
    # wall and the spine wall. Half B's spine is on the right in board view.
    # Its top end sits in a CELL_WALL_POCKET pocket in the top wall, PART_CLEARANCE
    # short of the pocket's face (dip-3jm.8).
    width, length, _ = p.CELL_SIZE
    right = p.HALF_WIDTH - p.MIN_WALL - p.BOARD_TO_WALL
    top = p.HALF_LENGTH - p.MIN_WALL + p.CELL_WALL_POCKET - p.PART_CLEARANCE
    assert bounds(model.cell_outline()) == pytest.approx(
        (right - width, top - length, right, top)
    )


@pytest.mark.skipif(p.REV_B, reason="Rev A's L as ordered; test_revb.py has Rev B's")
def test_half_b_board_is_the_l_as_ordered():
    # Rev A's half-b was ordered round the datasheet cell (51.5 x 66.0) with
    # a 1.0 mm gap. The measured cell must not move the board's outline. It
    # still reaches the bottom edge (FPCs, hinge flex), the fore-edge (page
    # pair) and the top edge by the fore-edge corner (SELECT).
    from build123d import Vector

    board = model.board_outline("B")
    inset = p.MIN_WALL + p.BOARD_TO_WALL
    right, top = p.HALF_WIDTH - inset, p.HALF_LENGTH - inset
    cut = model.rect_between(right - 52.5 + 1e-6, right, top - 67.0 + 1e-6, top)
    assert (board & cut).area == pytest.approx(0, abs=1e-6)
    assert board.is_inside(Vector(right - 52.5 - 0.01, top - 1.0, 0))
    assert board.is_inside(Vector(right - 1.0, top - 67.0 - 0.01, 0))
    inset = p.MIN_WALL + p.BOARD_TO_WALL

    def inside(x, y):
        return board.is_inside(Vector(x, y, 0))

    buttons = model.button_positions("B")
    x, y = buttons["R-PAGE"]
    assert inside(x + inset + 1.0, y)
    x, y = buttons["SELECT"]
    assert inside(x, y - inset - 1.0)
    assert inside(p.HALF_WIDTH - inset - 1.0, inset + 1.0)  # spine, bottom


def _grow(box, d):
    x0, y0, x1, y1 = box
    return (x0 - d, x1 + d, y0 - d, y1 + d)


@pytest.mark.skipif(p.REV != p.PLACE_REV, reason="place.toml holds the other revision's layout")
def test_usb_notch_is_centred_on_j1_in_the_routed_layout():
    # The notch follows J1 in main's place.toml, the position the board is
    # routed with. Moving one means moving the other.
    place = tomllib.loads((REPO / "hardware" / "main" / "place.toml").read_text())["place"]
    assert place["J1"]["x"] == pytest.approx(p.USB_NOTCH_CENTRE_X)
