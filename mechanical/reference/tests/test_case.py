"""The Rev A print case (dip-3jm).

Each half is a tray and a bezel. These tests hold them to the boards, the
panels and the parts on them (board_parts.json), to each other, and to the
other half as the hinge turns.
"""

import functools
import math

import pytest
from build123d import Location, Mesher, Vector, offset

import build_case
import case
import model
import params as p

HALVES = ["A", "B"]


@functools.cache
def tray(half):
    return case.tray(half)


@functools.cache
def bezel(half):
    return case.bezel(half)


def overlap(a, b):
    """Volume two solids share, in mm^3."""
    common = a & b
    return sum(s.volume for s in common.solids())


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


# --------------------------------------------------------------------------
# Printable as one piece each
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_tray_and_bezel_each_print_as_one_solid(half):
    assert len(tray(half).solids()) == 1
    assert len(bezel(half).solids()) == 1


@pytest.mark.parametrize("half", HALVES)
def test_tray_and_bezel_do_not_overlap(half):
    assert overlap(tray(half), bezel(half)) < 1e-3


# --------------------------------------------------------------------------
# Clear of everything inside
# --------------------------------------------------------------------------


def obstacles(half):
    """What the case must never touch, in the half's local frame."""
    out = {"board": case.board_slab(half), "panel": case.panel_worst_case(half)}
    for zone in model.fpc_fold_zones(half):
        out[zone.label] = zone
    out["parts"] = case.parts_solid(half)
    if half == "A":
        out["cover display"] = model.cover_display()
    else:
        out["cell"] = case.cell_solid()
    return out


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("piece", ["tray", "bezel"])
def test_case_clears_board_panel_and_parts(half, piece):
    shape = tray(half) if piece == "tray" else bezel(half)
    hits = {name: v for name, solid in obstacles(half).items() if (v := overlap(shape, solid)) > 1e-3}
    assert hits == {}


def test_cell_pocket_keeps_the_top_wall():
    # dip-3jm.8: the measured cell is longer than the room the Rev A board
    # left it, so its end sits in a pocket in the top wall. The top wall
    # stands out that much further, so MEC-07's wall stays behind the pocket
    # (dip-3jm.13).
    bb = case.cell_solid().bounding_box()
    x = (bb.min.X + bb.max.X) / 2
    z = (bb.min.Z + bb.max.Z) / 2
    end = case.cell_wall_pocket().bounding_box().max.Y
    assert not inside(tray("B"), x, end - 0.05, z)
    for y in (end + 0.05, end + p.MIN_WALL - 0.05):
        assert inside(tray("B"), x, y, z)


def test_cell_clears_the_board_edge():
    # Room at the board end for the leads, and to tip the cell in.
    cell = case.cell_solid().bounding_box()
    board = case.board_slab("B")
    probe = case.box(cell.min.X, cell.max.X, cell.min.Y - p.PART_CLEARANCE, cell.min.Y, cell.min.Z, case.Z_PCB_B)
    assert overlap(probe, board) < 1e-6


def test_cell_leads_lie_flat_past_the_ledge():
    # dip-3jm.10: the leads and the NTC's leave the PCM end on its far side
    # from the spine. No ledge there, so they lie flat on the floor; the
    # spine side keeps its ledge under the board's cut edge.
    cell = case.cell_solid().bounding_box()
    y = cell.min.Y - p.PART_CLEARANCE - 0.5
    z = (case.Z_FLOOR + case.Z_PCB_F) / 2
    for x in (p.CELL_LEADS_FROM + 0.1, 40.0, cell.max.X - 0.1):
        assert not inside(tray("B"), x, y, z), x
    assert inside(tray("B"), 10.0, y, z)


# --------------------------------------------------------------------------
# Stack (3.3, MEC-19)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_rim_is_the_half_body_thickness(half):
    # The tray's walls and the bezel both end at the rim plane.
    rim = model.half_body_thickness()
    assert inside(tray(half), case.fore_face() - 0.6, 80.0, rim - 0.05)
    assert inside(bezel(half), p.HALF_WIDTH - p.MIN_WALL - 1.0, 80.0, rim - 0.05)
    assert not inside(bezel(half), p.HALF_WIDTH - p.MIN_WALL - 1.0, 80.0, rim + 0.05)


def test_spec_cover_sits_below_the_rim():
    # MEC-19: about 0.2 mm below the rim, with the panel at nominal.
    top = case.Z_PANEL_FRONT + p.STACK_HALF_A_MODULE["inner cover"]
    assert model.half_body_thickness() - top == pytest.approx(p.COVER_BELOW_RIM)


def test_print_cover_stays_below_the_rim_on_the_thickest_panel():
    # The closed covers must never meet (MEC-19), even with the 0.7 mm glass.
    top = case.Z_PANEL_BACK + p.PANEL_THICKNESS + p.PANEL_THICKNESS_TOL + p.COVER_GLASS_THICKNESS
    assert top < model.half_body_thickness()


@pytest.mark.parametrize("half", HALVES)
def test_outer_face_takes_the_coverings_place(half):
    # dip-3jm.11: no leatherette on the print. Both faces reach the covering's
    # plane and 0.1 past it for the glass window's ledge (dip-s5l.10), so the
    # halves lie level open flat, and the floor's inside stays where the
    # stack puts it.
    assert tray(half).bounding_box().min.Z == pytest.approx(p.PRINT_FACE_Z)
    assert p.PRINT_FACE_Z <= 0.0
    assert inside(tray(half), p.HALF_WIDTH - 3.0, 60.0, p.PRINT_FACE_Z + 0.05)
    stack = p.STACK_HALF_A_MODULE
    assert case.Z_FLOOR == pytest.approx(stack["leather recess"] + stack["floor"])


@pytest.mark.parametrize("half", HALVES)
def test_board_drops_straight_in(half):
    # dip-3jm.15: the board had to bend under the magnet corner blocks and
    # past the knuckle barrels. Nothing of the tray stands over its outline.
    board = case.slab(case.board_local(half), case.Z_PCB_F, case.Z_RIM + 10.0)
    assert overlap(tray(half), board) < 1e-3


@pytest.mark.parametrize("half", HALVES)
def test_bezel_drops_straight_in(half):
    # Nothing of the tray stands over the bezel either, so it goes in after
    # the board without hooking under a knuckle (dip-3jm.15).
    plate = offset(case.cavity_outline(), -p.BEZEL_GAP)
    assert overlap(tray(half), case.slab(plate, case.Z_PCB_B, case.Z_RIM + 10.0)) < 1e-3


@pytest.mark.parametrize("half", HALVES)
def test_board_is_clamped_between_ledge_and_rib(half):
    # On a free stretch of the fore-edge: ledge under the board's component
    # face, the bezel's rib on its other face.
    x = p.HALF_WIDTH - p.MIN_WALL - p.BOARD_TO_WALL - 0.5
    assert inside(tray(half), x, 85.0, case.Z_PCB_F - 0.05)
    assert inside(bezel(half), x, 85.0, case.Z_PCB_B + 0.05)


# --------------------------------------------------------------------------
# Snaps
# --------------------------------------------------------------------------


def test_snap_bead_is_a_line_wide_and_engages_past_print_error():
    # FDM at 0.4 mm holds about 0.15 mm, so the bead must reach well past it.
    assert p.SNAP_BEAD >= p.PRINT_NOZZLE
    assert p.SNAP_BEAD - p.BEZEL_GAP >= 0.3


@pytest.mark.parametrize("half", HALVES)
def test_snap_bead_seats_in_its_groove(half):
    for wall, c in p.SNAPS:
        _, inner, _, sign = case.wall_frame(wall)
        tip = inner + sign * (p.SNAP_BEAD - p.BEZEL_GAP)

        def at(n):
            return (n, c, case.SNAP_Z) if case.wall_frame(wall)[0] == "y" else (c, n, case.SNAP_Z)

        assert inside(bezel(half), *at(tip - sign * 0.05))
        assert not inside(tray(half), *at(tip + sign * 0.05))
        # Behind the groove, the wall stays at least one and a half lines thick.
        assert inside(tray(half), *at(inner + sign * (p.SNAP_GROOVE + 0.05)))
        assert p.MIN_WALL - p.SNAP_GROOVE >= 1.5 * p.PRINT_NOZZLE


# --------------------------------------------------------------------------
# Hinge
# --------------------------------------------------------------------------


@functools.cache
def half_a_at(angle):
    return case.place_a(tray("A"), angle), case.place_a(bezel("A"), angle)


@pytest.mark.parametrize("angle", [0, 45, 90, 135, 180])
def test_hinge_turns_without_collision(angle):
    a_parts = half_a_at(angle)
    hits = [overlap(a, b) for a in a_parts for b in (tray("B"), bezel("B"))]
    assert max(hits) < 1e-3


def test_stop_feet_meet_past_flat():
    # dip-ctw: the case sets the 180 degree stop.
    a_tray, _ = half_a_at(190)
    assert overlap(a_tray, tray("B")) > 1.0


@pytest.mark.parametrize("half", HALVES)
def test_stop_feet_reach_the_barrel(half):
    # dip-3jm.9: no crevice between the stop foot and the barrel to dig
    # support out of. Between the axis and the spine the foot runs up to its
    # own knuckle or to the other half's sweep, at every y but the flex span.
    ax, az = model.hinge_axis()
    r = p.HINGE_BARREL_DIAMETER / 2 + p.SWEEP_GAP
    f0, f1 = case.flex_span()
    for y in (2.0, 7.0, 20.0, 60.0, 111.0, 116.0):
        assert not f0 <= y <= f1
        for x in (ax + 0.2, ax / 2, -0.2):
            top = az - math.sqrt(r**2 - (x - ax) ** 2) - 0.05
            for z in (p.STOP_FOOT_TOP + 0.05, top):
                assert inside(tray(half), x, y, z), (x, y, z)


@pytest.mark.parametrize("half", HALVES)
def test_pin_runs_through_every_knuckle(half):
    x, z = model.hinge_axis()
    r = p.HINGE_BARREL_DIAMETER / 2
    for y0, y1 in case.pinned_spans(half):
        y = (y0 + y1) / 2
        assert not inside(tray(half), x, y, z), f"no bore at y {y}"
        assert inside(tray(half), x, y, z + r - 0.5), f"no knuckle at y {y}"


def test_pin_reaches_the_middle_knuckle():
    x, z = model.hinge_axis()
    owner = p.MIDDLE_KNUCKLE_HALF
    for y in case.pin_ends():
        assert not inside(tray(owner), x, y, z)


@pytest.mark.parametrize("half", HALVES)
def test_hinge_flex_passes_the_spine_wall(half):
    # The flex leaves its connector towards the spine at hinge_flex_z.
    z = model.hinge_flex_z()
    y0, y1 = case.flex_span()
    for y in (y0 + p.FLEX_GAP + 0.1, (y0 + y1) / 2, y1 - p.FLEX_GAP - 0.1):
        for x in (-0.5, 0.6, 1.5):
            assert not inside(tray(half), x, y, z), (x, y)


# --------------------------------------------------------------------------
# Buttons (ERG-01 to 05)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_each_nub_rests_just_off_its_knob(half):
    for name, gap in case.knob_gaps(half).items():
        assert 0.0 < gap <= p.KNOB_GAP + 0.05, name


@pytest.mark.parametrize("half", HALVES)
def test_each_tongue_is_free_on_three_sides(half):
    for name, points in case.tongue_slot_points(half).items():
        assert not any(inside(tray(half), *pt) for pt in points), name


@pytest.mark.parametrize("half", HALVES)
def test_each_nub_moves_freely(half):
    # Nothing of the tray but the nub itself within 0.3 mm of it, from the
    # knob to the tongue, so the tongue can flex. A ledge sliver left beside
    # the knobs would hold it (dip-3jm.15).
    n = p.NUB_SIZE / 2
    c = 0.3
    z = case.switch_z()
    for name, t in case.tongues(half).items():
        wall, pos = t["wall"], t["pos"]
        _, _, outer, sign = case.wall_frame(wall)
        tip = case.knob_tip(half, wall, pos) + sign * p.KNOB_GAP
        back = outer - sign * (p.TONGUE_THICKNESS + 0.05)
        around = case.wall_box(wall, pos - n - c, pos + n + c, z - n - c, z + n + c, tip, back)
        nub = case.wall_box(wall, pos - n, pos + n, z - n, z + n, tip - sign * 0.01, back + sign * 0.01)
        assert overlap(tray(half), around - nub) < 1e-3, name


# --------------------------------------------------------------------------
# Openings, Half A
# --------------------------------------------------------------------------


def test_usb_opening_lines_up_with_the_receptacle():
    z = case.usb_centre_z()
    for y in (0.1, 0.6, 1.1, 1.6):
        assert not inside(tray("A"), p.USB_NOTCH_CENTRE_X, y, z)


def test_sd_slot_and_finger_notch_are_open():
    z = case.sd_slot_centre_z()
    for y in (0.1, 0.6, 1.1):
        assert not inside(tray("A"), p.SD_CENTRE_X, y, z)
        assert not inside(tray("A"), p.SD_CENTRE_X, y, case.Z_FACE + 0.2)


def test_reset_pinhole_reaches_the_knob():
    for y in (0.1, 0.6, 1.1):
        assert not inside(tray("A"), p.RESET_X, y, case.switch_z())


def test_cover_display_shows_through_the_floor():
    display = model.cover_display().bounding_box()
    cx, cy = (display.min.X + display.max.X) / 2, (display.min.Y + display.max.Y) / 2
    assert not inside(tray("A"), cx, cy, case.Z_FACE + 0.1)


def test_cover_display_rests_on_a_ledge():
    # Face down, on its border: it cannot fall through the floor (dip-3jm.4).
    display = model.cover_display()
    d = display.bounding_box()
    ax0, ax1, ay0, ay1 = case.display_active_area()
    cx, cy = (d.min.X + d.max.X) / 2, (d.min.Y + d.max.Y) / 2
    z = d.min.Z - 0.05
    for x, y in [((d.min.X + ax0) / 2, cy), ((d.max.X + ax1) / 2, cy), (cx, (d.min.Y + ay0) / 2), (cx, (d.max.Y + ay1) / 2)]:
        assert inside(tray("A"), x, y, z), (x, y)
    assert overlap(display, tray("A")) < 1e-3


def test_cover_window_sits_flush_in_the_face():
    # dip-3jm.11: let into Half A's face, on a seat the sheet's thickness down.
    w = case.window_outline().bounding_box()
    t = case.Z_FACE + p.COVER_GLASS_THICKNESS
    cy = (w.min.Y + w.max.Y) / 2
    for x in (w.min.X + 0.1, w.max.X - 0.1):
        assert not inside(tray("A"), x, cy, t - 0.05), x
        assert inside(tray("A"), x, cy, t + 0.05), x
    for y in (w.min.Y + 0.1, w.max.Y - 0.1):
        assert not inside(tray("A"), 40.0, y, t - 0.05), y
    g = p.COVER_GAP
    assert not inside(tray("A"), w.min.X - g + 0.05, cy, case.Z_FACE + 0.05)
    assert inside(tray("A"), w.min.X - g - 0.1, cy, case.Z_FACE + 0.05)


def test_cover_display_active_area_shows_at_every_tolerance():
    ax0, ax1, ay0, ay1 = case.display_active_area()
    m = p.COVER_DISPLAY_ACTIVE_TOL + p.DISPLAY_GAP - 0.01
    front = model.cover_display().bounding_box().min.Z
    for x in (ax0 - m, ax1 + m):
        for y in (ay0 - m, ay1 + m):
            for z in (case.Z_FACE + 0.05, front - 0.05):
                assert not inside(tray("A"), x, y, z), (x, y, z)


# --------------------------------------------------------------------------
# Magnets (MEC-17, MEC-18, INP-03)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_closure_magnets_drop_in_from_the_rim(half):
    # In the bezel's corners, so nothing in the tray stands over the board
    # (dip-3jm.15). Open at the rim, so there is no bridge to print over the
    # pocket. The disc sits MEC-17's skin below the rim: the same gap, in air.
    rim = model.half_body_thickness()
    d, t = p.CLOSURE_MAGNET
    top = rim - p.MAGNET_SKIN
    for x, y in case.closure_magnet_centres():
        magnet = case.magnet_solid(x, y, top - t, d, t)
        assert overlap(magnet, tray(half)) < 1e-3
        assert overlap(magnet, bezel(half)) < 1e-3
        assert not inside(bezel(half), x, y, rim - 0.05)
        assert inside(bezel(half), x, y, top - t - 0.1)  # it has a floor to sit on
        assert 0.3 <= p.MAGNET_SKIN <= 0.5  # MEC-17


@pytest.mark.parametrize("half", HALVES)
def test_closure_magnet_pockets_keep_a_full_wall_all_round(half):
    # dip-3jm.13: a 0.4 mm skin to the outside broke. MEC-07's wall, three
    # lines of the nozzle, all round each pocket in the bezel and over its
    # whole depth: to the bezel's edges and to the panel and cover pockets.
    r = p.CLOSURE_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP
    rim = model.half_body_thickness()
    floor = rim - p.MAGNET_SKIN - p.CLOSURE_MAGNET[1]
    for x, y in case.closure_magnet_centres():
        for z in (floor + 0.05, (floor + rim) / 2, rim - 0.05):
            for k in range(36):
                a = 2 * math.pi * k / 36
                for s in (0.05, p.MIN_WALL - 0.02):
                    assert inside(bezel(half), x + (r + s) * math.cos(a), y + (r + s) * math.sin(a), z), (x, y, z, k, s)


def test_trigger_magnet_faces_the_hall_sensor():
    x, y = p.HALL_SENSOR_XY
    top = case.trigger_magnet_top_z()
    d, t = p.TRIGGER_MAGNET
    magnet = case.magnet_solid(x, y, top - t, d, t)
    assert overlap(magnet, tray("B")) < 1e-3
    assert inside(tray("B"), x, y, top - t - 0.1)  # it has a floor to sit on
    gap = case.hall_gap()
    assert p.HALL_GAP_RANGE[0] <= gap <= p.HALL_GAP_RANGE[1]


def test_no_closure_magnet_near_the_hall_sensor():
    # INP-03: none of Half A's own magnets within 20 mm of the sensor.
    sx, sy = p.HALL_SENSOR_XY
    assert all(math.dist((x, y), (sx, sy)) >= 20 for x, y in case.closure_magnet_centres())


# --------------------------------------------------------------------------
# Lips (MEC-20)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("height", p.LIP_VARIANTS)
def test_lip_strip_stands_its_height_above_the_face(height):
    # No covering on the print (dip-3jm.11): the strip is its height.
    bb = case.lip_strip(height).bounding_box()
    assert bb.size.Z == pytest.approx(height)
    assert bb.size.X == pytest.approx(p.LIP_WIDTH)
    assert bb.size.Y == pytest.approx(case.outer_outline().bounding_box().size.Y)


# --------------------------------------------------------------------------
# On the bed
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("name", ["tray", "bezel"])
def test_each_piece_prints_as_it_lies_in_the_open_book(half, name):
    # Half A's local frame is mirrored (model.panel_x_to_local): seen from
    # inside, its spine is on the right. Printing the local frame prints its
    # mirror image, which the main board fits only turned end for end.
    local = tray(half) if name == "tray" else bezel(half)
    flat = case.place_a(local, 180) if half == "A" else local
    printed = build_case.print_piece(half, name)
    shift = flat.bounding_box().min - printed.bounding_box().min
    assert overlap(printed.moved(Location(shift)), flat) == pytest.approx(flat.volume, rel=1e-6)


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("name", ["tray", "bezel"])
def test_each_piece_meshes_to_a_valid_3mf(half, name):
    # The slicer gets the mesh, not the solid. A face OCCT can't triangulate
    # leaves a hole and lib3mf refuses the piece (dip-3jm.15).
    Mesher().add_shape(build_case.print_piece(half, name), linear_deflection=0.01, angular_deflection=0.1)
