"""Rev B's halves and boards (dip-lly), built with DYADINK_REV=B.

PHY-01 is 77.6 x 119.3 per half for Rev B (Albert, 2026-12-11), from the
size study (dip-lly.5): from the panel, the spine face 5.05, the fore face
10.15 and each end face 7.0. The half in the model is the MEC-07 box the
boards sit in; the CNC case's 4.4 mm end walls and its magnet strip along
the fore edge stand outside it, as on Rev A. These run only in that mode;
scripts/check.sh runs them with the tests that hold for both revisions.
"""

import math

import pytest
from build123d import Vector

import model
import params as p

pytestmark = pytest.mark.skipif(not p.REV_B, reason="DYADINK_REV=B only")

INSET = p.MIN_WALL + p.BOARD_TO_WALL
END_WALL = 4.4  # MEC-08: the CNC case's end walls, which take the frame's M1.6
CUT_EDGE = 43.89  # dip-lly.5, 2026-12-11 re-run: half-b's cut edge, from the bottom


def bounds(shape):
    bb = shape.bounding_box()
    return (bb.min.X, bb.min.Y, bb.max.X, bb.max.Y)


def test_the_case_round_the_half_is_phy01():
    width = p.HALF_WIDTH + p.REV_B_MAGNET_STRIP
    length = p.HALF_LENGTH + 2 * (END_WALL - p.MIN_WALL)
    assert (width, length) == pytest.approx((77.6, 119.3), abs=0.05)


@pytest.mark.parametrize("half", ["A", "B"])
def test_the_panel_sits_where_the_size_study_put_it(half):
    x0, y0, x1, y1 = bounds(model.panel(half))
    assert x0 == pytest.approx(5.05)  # the spine face to the panel
    assert p.HALF_WIDTH + p.REV_B_MAGNET_STRIP - x1 == pytest.approx(10.15)  # the fore face
    end = 7.0 - (END_WALL - p.MIN_WALL)
    assert (y0, p.HALF_LENGTH - y1) == pytest.approx((end, end))  # each end face, less the end wall


@pytest.mark.parametrize("half", ["A", "B"])
def test_the_board_keeps_rev_a_inset_from_every_wall(half):
    # Spine, bottom and top: MEC-07 and BOARD_TO_WALL, as Rev A. Fore: 5.5
    # inside the fore face, Rev A's 78.8 - 73.3, the room its fore screws
    # and the closure magnets take.
    x0, y0, x1, y1 = bounds(model.board_outline(half))
    assert (x0, y0) == pytest.approx((INSET, INSET))
    assert y1 == pytest.approx(p.HALF_LENGTH - INSET)
    assert p.HALF_WIDTH + p.REV_B_MAGNET_STRIP - x1 == pytest.approx(78.8 - (75.0 - INSET))


def test_rev_b_boards_are_smaller_than_rev_a():
    # dip-lly.5: about 1.3 at the spine and 2.5 at each end.
    x0, y0, x1, y1 = bounds(model.board_outline("A"))
    rev_a = (75.0 - 2 * INSET, 118.0 - 2 * INSET)
    assert rev_a[0] - (x1 - x0) == pytest.approx(1.23, abs=0.01)
    assert rev_a[1] - (y1 - y0) == pytest.approx(2 * 2.535, abs=0.01)


def test_half_b_is_cut_at_the_size_study_edge():
    # The cell moves down with the top wall: its far end still in the wall's
    # pocket, the board's cut edge 1.0 below its measured length.
    board = model.board_outline("B")
    right = p.HALF_WIDTH - INSET
    assert p.HALF_LENGTH - INSET - p.CELL_CUT[1] == pytest.approx(CUT_EDGE, abs=0.005)
    x = right - 1.0  # in the cell's column
    assert board.is_inside(Vector(x, CUT_EDGE - 0.05, 0))
    assert not board.is_inside(Vector(x, CUT_EDGE + 0.05, 0))
    assert board.is_inside(Vector(right - p.CELL_CUT[0] - 0.05, p.HALF_LENGTH - INSET - 1.0, 0))


def test_the_cell_is_clear_of_half_b():
    cell = model.cell_outline()
    assert (model.board_outline("B") & cell).area == pytest.approx(0, abs=1e-6)
    assert bounds(cell)[1] > CUT_EDGE


def test_half_b_hinge_connector_keeps_its_tab_off_the_cut_edge():
    # docs/schematic.md 3.7: J1's retention tab 0.5 from the cell cut-out.
    # The FH34D-30S's tab reaches 8.75 + 0.2 from its origin along y
    # (FH34 catalogue p10, dip-lly.25).
    tab = p.HINGE_CONN_Y["B"] + 8.75 + 0.4 / 2
    assert CUT_EDGE - tab >= 0.5
    assert CUT_EDGE - tab < 0.6  # as high as that allows, to the 0.1 mm


def test_j6_stands_clear_of_the_turned_module():
    # Albert, 2026-12-12: main's module turns 90 degrees to fit under the
    # display's 26.9 line, its courtyard up to 27.63 under J6. The FH34D-30S's
    # courtyard starts 9.25 below its origin, so J6 stands 2.5 above half-b's
    # J1 (Albert, 2026-12-18, dip-lly.25), not the FH34SRJ's 1.5.
    assert p.HINGE_CONN_Y["A"] - p.HINGE_CONN_Y["B"] == pytest.approx(2.5)
    assert p.HINGE_CONN_Y["A"] - 9.25 >= 27.63


def test_the_hinge_flex_is_the_30_way_width():
    # Hirose FH34 catalogue p10: G 16.5 +/-0.05 for the FH34D-30S
    # (dip-lly.25); the FH34SRJ-30S's was 15.5 (VERIFY 24).
    assert p.HINGE_FLEX_WIDTH == 16.5


def test_the_fold_pocket_leaves_mec07_at_the_outer_face():
    # dip-lly.23: the bottom end wall is pocketed behind the folds, at most
    # as deep as leaves MEC-07 between the pocket and the outer face.
    assert END_WALL - (p.MIN_WALL + p.FPC_FOLD_WALL_POCKET) >= p.MIN_WALL


def test_usb_c_face_meets_the_outer_face_through_a_thinned_wall():
    # dip-lly.8: the face stands 2.65 past the board edge, seated by its bumps
    # in the notch's reliefs (dip-lly.27), so the wall round the opening is
    # that less BOARD_TO_WALL: under the 4.4 end wall, and still MEC-07.
    wall = p.USB_FACE_REACH - p.BOARD_TO_WALL
    assert wall == pytest.approx(2.15)
    assert p.MIN_WALL <= wall < END_WALL


def j4_notch_box():
    face, lead_end, bottom = p.J4_NOTCH
    x0, x1 = sorted((p.HALF_WIDTH - face, p.HALF_WIDTH - lead_end))
    return x0, x1, bottom, CUT_EDGE


def test_j4_notch_takes_the_plug_beside_the_cell():
    # dip-lly.2: the 4PJK plug, 5.00 x 7.00, lies in a notch in the cut edge
    # with 0.5 round it, its lead end where the cell's leads leave the PCM
    # end, 30 from the spine (CELL_LEADS_FROM).
    x0, x1, y0, y1 = j4_notch_box()
    assert (x1 - x0, y1 - y0) == pytest.approx((5.5, 8.0))
    assert p.HALF_WIDTH - x0 == pytest.approx(30.0)
    board = model.board_outline("B")
    assert not board.is_inside(Vector((x0 + x1) / 2, (y0 + y1) / 2, 0))
    assert board.is_inside(Vector(x1 + 0.05, (y0 + y1) / 2, 0))  # J4 beside it
    assert board.is_inside(Vector((x0 + x1) / 2, y0 - 0.05, 0))


def test_j4_mates_at_the_notch_end_facing_the_spine():
    # The 4PWT's mating face is its footprint's +y 2.95 (the drawing's body
    # front, level with the tabs' ends); at rotation 270 it faces the fore
    # edge in half-b's view, so the plug heads for the spine. Its tabs end
    # level with that face, so it stands 0.5 back from the notch's end, the
    # board's copper-to-edge rule. Its contacts are centred on the notch.
    import tomllib
    from pathlib import Path

    place = tomllib.loads((Path(__file__).resolve().parents[3] / "hardware/half-b/place.toml").read_text())["place"]["J4"]
    x0, x1, y0, y1 = j4_notch_box()
    assert place["rot"] % 360 == 270
    assert place["x"] - 2.95 - 0.5 == pytest.approx(x1, abs=0.005)
    assert place["y"] == pytest.approx((y0 + y1) / 2, abs=0.005)


def test_usb_c_origin_sits_where_the_notch_puts_it():
    # C3020051 drawing, recommended layout: the notch's end is 1.65 behind
    # J1's origin. The pads start 0.2 past it (hardware/tests/test_apertures).
    import tomllib
    from pathlib import Path

    place = tomllib.loads((Path(__file__).resolve().parents[3] / "hardware/main/place.toml").read_text())["place"]["J1"]
    assert place["y"] + 1.65 == pytest.approx(INSET + p.USB_NOTCH_DEPTH, abs=0.005)


# J1's shell in the board view, from its centre line and the board edge
# (C3020051 drawing A0): 10.00 +/-0.15 wide, its rear 3.00 behind its bumps,
# which the layout centres 1.80 from the edge.
SHELL_HALF, SHELL_REAR = 10.00 / 2, 1.80 + 3.00
OUTLINE_TOLERANCE = 0.2  # JLCPCB's regular routed outline, no extra charge


def test_usb_c_shell_passes_a_notch_cut_to_the_regular_tolerance():
    assert p.USB_NOTCH_WIDTH - OUTLINE_TOLERANCE >= 2 * SHELL_HALF + 0.15
    # The maker's own opening over the bumps is 10.95.
    assert p.USB_SIDE_RELIEF_ACROSS - OUTLINE_TOLERANCE >= 10.95


def test_usb_c_notch_needs_no_cutter_under_one_millimetre():
    # JLCPCB's narrowest routed slot is 1.0, so every inner radius takes it.
    for diameter in (p.USB_SIDE_RELIEF_DIAMETER, p.USB_CORNER_RELIEF_DIAMETER):
        assert diameter >= 1.0
    radii = [e.radius for e in model.board_outline("A").edges() if e.geom_type.name == "CIRCLE"]
    assert min(radii) >= 0.5


@pytest.mark.parametrize("side", [-1, 1])
def test_usb_c_side_bumps_clear_the_notch(side):
    # C3020051 drawing: the shell is 10.80 over two side bumps 0.50 long with
    # half-round ends, which reach 0.40 below the lead plane, inside the
    # board (dip-lly.27). Its layout leaves 0.075 round each bump, for a
    # +/-0.05 outline. +/-0.2 takes 0.1 off each edge, and the part's own
    # +/-0.15 another 0.075, so leave 0.2 all round.
    board = model.board_outline("A")
    cx, y = p.USB_NOTCH_CENTRE_X, INSET + 1.80
    for deg in range(-90, 91, 15):  # the bump's outline, R0.25 about 5.15
        a = math.radians(deg)
        reach = 0.25 + 0.19
        bump = Vector(cx + side * (5.15 + reach * math.cos(a)), y + reach * math.sin(a), 0)
        assert not board.is_inside(bump)


@pytest.mark.parametrize("side", [-1, 1])
def test_usb_c_solder_legs_keep_the_board_under_them(side):
    # The legs are 0.80 wide and 11.80 across the pair, 2.30 and 3.70 from
    # the shell's rear: the left one 0.70 into the board from its bump, the
    # right one 0.70 toward the edge. A relief takes a corner at most: the
    # half of the leg away from the bump keeps its board, and so does its tip.
    board = model.board_outline("A")
    cx, y = p.USB_NOTCH_CENTRE_X, INSET + 1.80 - side * 0.70
    for dx in (5.25, 5.55, 5.85):
        for toward_bump in (-0.38, 0, 0.15):
            assert board.is_inside(Vector(cx + side * dx, y + side * toward_bump, 0))
    assert board.is_inside(Vector(cx + side * 5.65, y + side * 0.38, 0))


@pytest.mark.parametrize("side", [-1, 1])
def test_usb_c_shell_corners_clear_the_cutters_radius(side):
    # The shell's square rear corners stand 0.15 off the notch's end, where a
    # cutter would leave its radius. The maker relieves each inner corner
    # with a circle on the end wall, tangent to the side; so does this.
    board = model.board_outline("A")
    corner = Vector(p.USB_NOTCH_CENTRE_X + side * SHELL_HALF, INSET + SHELL_REAR, 0)
    assert not board.is_inside(corner)
    assert board.distance_to(corner) >= 0.15


def test_usb_c_sits_between_the_fpc_notch_and_the_fore_edge():
    # Albert, 2026-12-12: J1 leaves the module's corner for the bottom edge
    # right of the FPC notch. Its shell pads reach 6.31 from its centre; the
    # notch's side stands 0.52 clear of the one, the fore edge 0.5 of the other.
    assert p.USB_NOTCH_CENTRE_X == pytest.approx(64.78)
    board = model.board_outline("A")
    cx = p.USB_NOTCH_CENTRE_X
    assert not board.is_inside(Vector(cx, INSET + 1.0, 0))
    assert board.is_inside(Vector(cx - p.USB_NOTCH_WIDTH / 2 - 0.3, INSET + 1.0, 0))
    fpc_notch_side = max(bb.max.X for bb in [model.fpc_notch("A").bounding_box()])
    assert cx - 6.31 - fpc_notch_side >= 0.5


@pytest.mark.parametrize("half", ["A", "B"])
def test_the_hinge_flex_has_a_path_from_the_spine_edge_to_its_connector(half):
    # dip-lly.16 (8): the flex enters J6 (main) and J1 (half-b) from the
    # spine edge; no part may sit between the edge and the connector's
    # front, across the flex's 16.5 and FPC_CLEARANCE either side.
    (zone,) = model.board_layers(half)["KEEPOUT_HINGE_FLEX"]
    x0, y0, x1, y1 = bounds(zone)
    front = p.HINGE_CONN_FROM_SPINE - p.FH34_COURTYARD  # from the spine
    edge, reach = (x0, x1) if half == "A" else (p.HALF_WIDTH - x1, p.HALF_WIDTH - x0)
    assert (edge, reach) == pytest.approx((INSET, front))
    half_width = p.HINGE_FLEX_WIDTH / 2 + p.FPC_CLEARANCE
    assert (y0, y1) == pytest.approx((p.HINGE_CONN_Y[half] - half_width, p.HINGE_CONN_Y[half] + half_width))


def test_rev_b_keeps_rev_a_flex_path_across_the_spine():
    # The flex's path across the hinge depends only on the spine side: the
    # connector's origin from the board's spine edge, the board's inset, the
    # half's thickness and the hinge axis. Rev B moves the connectors down
    # (dip-lly.11) and widens the flex (dip-lly.7) but keeps every one of
    # these, so each case's flex length carries over from Rev A.
    assert (p.HINGE_CONN_FROM_SPINE, p.FH34_FPC_END, p.MIN_WALL + p.BOARD_TO_WALL) == (4.5, 1.25, 1.7)
    assert model.hinge_flex_run() == pytest.approx(8.75)
    assert model.half_body_thickness() == pytest.approx(8.6)
    assert model.hinge_axis() == pytest.approx((-3.0, 8.6))


def test_rev_b_study_keeps_its_own_cable_lengths():
    # Rev B connector layout study, independent of both Rev A hinge sweeps.
    assert p.REV_B_HINGE_FLEX_LENGTHS == (20.5, 27.0)


@pytest.mark.parametrize("length", [20.5, 27.0])
def test_rev_b_flex_fingers_sit_on_each_connector_centre_line(length):
    # P2 (half-b's J1) at the x = 0 tip on its centre line, P1 (main's J6)
    # at the far tip, 2.5 higher: the jog between the two connectors.
    fingers = model.hinge_flex_fingers(length)
    w = p.HINGE_FLEX_WIDTH / 2
    assert fingers["P2"] == pytest.approx((0.0, w, 90))
    assert fingers["P1"] == pytest.approx((length, w + 2.5, 270))
    bb = model.hinge_flex_outline(length).bounding_box()
    assert (bb.min.Y, bb.max.Y) == pytest.approx((0.0, 16.5 + 2.5), abs=1e-6)


@pytest.mark.parametrize("length", [20.5, 27.0])
def test_rev_b_flex_ends_have_the_fh34d_notches(length):
    # Hirose FH34 catalogue p10 (dip-lly.25): each side of each tip is cut
    # 0.73 +/-0.05 deep from 0.65 to 1.17 back from the tip, for the FH34D's
    # lock contacts; the ear between the notch and the tip stays. 0.70 leaves
    # JLCPCB's 0.2 from the outer finger to the edge.
    assert p.HINGE_FLEX_NOTCH[0] == pytest.approx(0.73, abs=0.05)
    face = model.hinge_flex_outline(length)
    w = p.HINGE_FLEX_WIDTH
    jog = p.HINGE_CONN_Y["A"] - p.HINGE_CONN_Y["B"]
    mid = (0.65 + 1.17) / 2
    for x, y0 in [(mid, 0.0), (length - mid, jog)]:
        for y, inward in [(y0, 1), (y0 + w, -1)]:
            assert not face.is_inside(Vector(x, y + inward * 0.68))  # notch
            assert face.is_inside(Vector(x, y + inward * 0.72))  # past its floor
            assert face.is_inside(Vector(0.4 if x < 2 else length - 0.4, y + inward * 0.3))  # ear
            assert face.is_inside(Vector(1.5 if x < 2 else length - 1.5, y + inward * 0.3))  # behind it


def _place(board, ref):
    import tomllib
    from pathlib import Path

    path = Path(__file__).resolve().parents[3] / "hardware" / board / "place.toml"
    return tomllib.loads(path.read_text())["place"][ref]


# dip-lly.24: the case reads these positions, so each follows the Rev B
# placement rather than Rev A's.
def test_hall_sensor_is_u8_on_main():
    u8 = _place("main", "U8")
    assert p.HALL_SENSOR_XY == pytest.approx((u8["x"], u8["y"]))


def test_reset_hole_is_sw4_on_main():
    assert p.RESET_X == pytest.approx(_place("main", "SW4")["x"])


def test_ufl_follows_the_module():
    # Rev A had U1 at (12.5, 20.4) turned 180 and the U.FL at (6.5, 13.27):
    # (6.0, 7.13) from the module's origin in its own frame. Rev B turns U1
    # to 90, which carries that offset to (-7.13, 6.0).
    u1 = _place("main", "U1")
    assert u1["rot"] % 360 == 90
    assert p.UFL_CENTRE == pytest.approx((u1["x"] - 7.13, u1["y"] + 6.0))


def test_tall_parts_cover_their_parts():
    (ax0, ax1, ay0, ay1), a_height, _ = p.TALL_PARTS["A"][0]
    u1 = _place("main", "U1")
    assert ax0 < u1["x"] < ax1 and ay0 < u1["y"] < ay1
    assert ax0 < p.UFL_CENTRE[0] < ax1 and ay0 < p.UFL_CENTRE[1] < ay1
    assert a_height == pytest.approx(3.35)
    (bx0, bx1, by0, by1), b_height, _ = p.TALL_PARTS["B"][0]
    j4 = _place("half-b", "J4")
    assert bx0 < j4["x"] < bx1 and by0 < j4["y"] < by1
    assert b_height == pytest.approx(3.35)  # Megastar ZX-SH1.0-4PWT v2.0: 3.15 +/- 0.2


def test_sd_slot_is_in_the_fore_wall_not_the_bottom():
    assert p.SD_CENTRE_X is None
    assert p.SD_FORE_Y == pytest.approx(_place("main", "J2")["y"])


def test_usb_c_shell_and_ring_heights():
    """SHOU HAN C3020051 drawing A0 p1. Bound both sides of the PCB."""
    import tomllib
    from pathlib import Path

    from build123d import import_step

    repo = Path(__file__).resolve().parents[3]
    path = next((repo / "hardware/lib/dyadink.3dshapes").glob("*SHOUHAN*.step"))
    model_j1 = import_step(path)
    sizes = [solid.bounding_box().size for solid in model_j1.solids()]
    assert any((s.X, s.Z) == pytest.approx((9.64, 3.86)) for s in sizes)
    assert any((s.X, s.Z) == pytest.approx((10.04, 4.26)) for s in sizes)
    body = tomllib.loads((repo / "kforge.facts/bodies/ShouHan__TYPE-C_16PFS_2JCB0.8-H7.45_IPX8.toml").read_text())
    bounds = model_j1.bounding_box()
    assert bounds.max.Z == pytest.approx(body["height_above_mm"])
    assert -bounds.min.Z == pytest.approx(body["height_below_mm"])


def test_usb_c_ring_and_plug_clear_both_prints():
    import revb_case as c

    j1 = c.usb_connector().bounding_box()
    # 10.80 over the side bumps; the 7.45 shell seated 0.15 off the notch's end.
    assert (j1.min.X, j1.min.Y, j1.min.Z) == pytest.approx((59.38, 3.05, 2.34))
    assert (j1.max.X, j1.max.Y, j1.max.Z) == pytest.approx((70.18, 10.50, 6.60))
    # The side view does not dimension the step from rear shell to nose.
    # Sweep the centre 0.30 mm towards the display from the flush assumption.
    for part in (c.shell("A"), c.carrier("A")):
        ring = c.box(59.76, 69.80, 3.7, 4.7, 2.34, 6.90)
        assert part.distance_to(ring) >= 0.40 - 1e-6
        plug = c.box(57.78, 71.78, -3, 2.6, 0.97, 8.27)
        assert part.distance_to(plug) >= 0.15 - 1e-6
