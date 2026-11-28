"""The Rev A print case (dip-3jm).

Each half is a tray and a bezel on top of it. These tests hold them to the
boards, the panels and the parts on them (board_parts.json), to each other,
and to the other half as the hinge turns.
"""

import functools
import math

import pytest
import shapely
from build123d import Axis, Edge, Location, Mesher, Plane, Vector, fillet, offset
from shapely.geometry import Polygon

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


@functools.cache
def rim_piece(half):
    """What the closed halves meet on: the bezel, or with FRAMED the bezel
    and the inner frame on it (dip-3jm.36)."""
    return case.bezel(half) + case.frame(half) if p.FRAMED else case.bezel(half)


def overlap(a, b):
    """Volume two solids share, in mm^3."""
    common = a & b
    return sum(s.volume for s in common.solids())


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


def plan(faces):
    """Faces in the xy plane, as one shapely geometry."""
    triangles = []
    for face in faces:
        vertices, tris = face.tessellate(0.005, 0.05)
        for a, b, c in tris:
            triangles.append(Polygon([(vertices[i].X, vertices[i].Y) for i in (a, b, c)]))
    return shapely.union_all(triangles).buffer(0)


def section(shape, z):
    """A solid cut at height z, in plan, as one shapely geometry."""
    return plan(shape.intersect(Plane.XY.offset(z)).faces())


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
    # The board as clamped: the ledges press BOARD_PRELOAD into its nominal
    # place and the bezel's floor holds its other face (dip-3jm.17).
    board = case.slab(case.board_local(half), case.Z_PCB_F + p.BOARD_PRELOAD, case.Z_PCB_B)
    out = {"board": board, "panel": case.panel_worst_case(half)}
    for zone in case.fold_zones(half):
        out[zone.label] = zone
    out["parts"] = case.parts_solid(half)
    if half == "A":
        out["cover display"] = model.cover_display()
        out["U.FL plug"] = case.ufl_plug()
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


def test_cell_leaves_room_for_the_plug():
    # dip-3jm.17: the plug seated in J4 reaches past the board's cut-out
    # edge. The cell starts PLUG_ROOM past that edge, and nothing of the tray
    # stands in between over J4's width.
    inset = p.MIN_WALL + p.BOARD_TO_WALL
    cut_edge = p.HALF_LENGTH - inset - p.REV_A_CELL_CUT[1]
    cell = case.cell_solid().bounding_box()
    assert cell.min.Y - cut_edge >= p.PLUG_ROOM
    (x0, x1, _, _), _, _ = p.TALL_PARTS["B"][0]
    x0, x1, _, _ = case.to_local("B", x0, x1, 0, 1)
    plug = case.box(x0, x1, cut_edge, cell.min.Y, case.Z_FLOOR + 0.01, case.Z_PCB_F)
    assert overlap(tray("B"), plug) < 1e-3


def test_cell_leads_have_a_recess():
    # dip-3jm.22: the plug and its leads needed 5 mm and somewhere to lie.
    # Between the cut edge and the cell, over J4 and the leads' side of the
    # PCM end, the floor is let down to its minimum.
    assert p.PLUG_ROOM == pytest.approx(5.0)
    x0, x1, y0, y1 = case.cell_lead_recess()
    cell = case.cell_solid().bounding_box()
    (jx0, jx1, _, _), _, _ = p.TALL_PARTS["B"][0]
    jx0, jx1, _, _ = case.to_local("B", jx0, jx1, 0, 1)
    assert x0 <= min(jx0, p.CELL_LEADS_FROM) and x1 >= cell.max.X
    assert y1 >= cell.min.Y - 0.01
    bottom = case.Z_FACE + p.FLOOR_MIN
    for x in (x0 + 0.5, (x0 + x1) / 2, x1 - 0.5):
        for y in (y0 + 0.5, (y0 + y1) / 2):
            assert not inside(tray("B"), x, y, bottom + 0.05), (x, y)
            assert inside(tray("B"), x, y, bottom - 0.05), (x, y)


def test_cell_lead_pockets_share_a_floor():
    # Albert, 2026-11-14: J4's pocket, where the plug lies, stood 1.0 mm above
    # the recess its leads run in. Both go down to the floor's minimum.
    bottom = case.Z_FACE + p.FLOOR_MIN
    pockets = plan(case.cell_lead_pockets()).buffer(-0.3)
    assert pockets.area > 150.0
    (jx0, jx1, jy0, jy1), _, _ = p.TALL_PARTS["B"][0]
    jx0, jx1, jy0, jy1 = case.to_local("B", jx0, jx1, jy0, jy1)
    assert pockets.contains(shapely.Point((jx0 + jx1) / 2, jy0 + 1.0))
    assert pockets.intersection(section(tray("B"), bottom + 0.05)).area < 0.01
    assert pockets.intersection(section(tray("B"), bottom - 0.05)).area > pockets.area - 0.01


def test_nothing_overhangs_the_cell_lead_pockets():
    # Albert, 2026-11-14: the ledge under the board's cut edge hung 0.25 mm
    # over the recess, 1.4 mm above its floor.
    pockets = plan(case.cell_lead_pockets()).buffer(-0.01)
    for z in (1.0, case.Z_FLOOR + 0.15, (case.Z_FLOOR + case.Z_PCB_F) / 2, case.Z_PCB_B - 0.1):
        assert pockets.intersection(section(tray("B"), z)).area < 1e-3, z


def test_cell_leads_run_clear_of_the_ledges_to_j4():
    # Albert's sketch, 2026-11-04: the leads leave the PCM end on the cell's
    # fore side and run along the board's cut edge to J4. No ledge under the
    # cut edge from J4 to the inner corner, nor under the inner edge just past
    # the PCM end; the ledge under the inner edge carries on beyond.
    cell = case.cell_solid().bounding_box()
    inner = case.cell_cutout().bounding_box().max.X
    _, _, cut_edge, _ = case.cell_lead_recess()
    z = (case.Z_FLOOR + case.Z_PCB_F) / 2
    for x in (40.0, 47.0, inner - 0.5):
        assert not inside(tray("B"), x, cut_edge - 0.5, z), x
    for y in (cut_edge + 1.0, cell.min.Y + p.PCM_LEADS_CLEAR - 0.2):
        assert not inside(tray("B"), inner + 0.5, y, z), y
    for y in (cell.min.Y + p.PCM_LEADS_CLEAR + 1.0, 90.0):
        assert inside(tray("B"), inner + 0.5, y, z), y


def test_cell_leads_lie_flat_past_the_ledge():
    # dip-3jm.10: the leads and the NTC's leave the PCM end on its far side
    # from the spine. No ledge there, so they lie flat on the floor; the
    # spine side keeps its ledge under the board's cut edge.
    cell = case.cell_solid().bounding_box()
    y = cell.min.Y - p.PART_CLEARANCE - 0.5
    z = (case.Z_FLOOR + case.Z_PCB_F) / 2
    for x in (p.CELL_LEADS_FROM + 0.1, 40.0, cell.max.X - 0.1):
        assert not inside(tray("B"), x, y, z), x
    # The ledge under the board's cut edge, which the cell now stands
    # PLUG_ROOM clear of (dip-3jm.17).
    cut_edge = p.HALF_LENGTH - p.MIN_WALL - p.BOARD_TO_WALL - p.REV_A_CELL_CUT[1]
    assert inside(tray("B"), 10.0, cut_edge - 0.5, z)


# --------------------------------------------------------------------------
# Stack (3.3, MEC-19)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_tray_stops_at_the_board_and_the_bezel_reaches_the_rim(half):
    # dip-3jm.17: the bezel sits on the tray's walls, so it is the whole
    # outline wide instead of a thin frame inside them.
    x = case.fore_face() - 0.6
    assert inside(tray(half), x, 80.0, case.Z_PCB_B - 0.05)
    assert not inside(tray(half), x, 80.0, case.Z_PCB_B + 0.05)
    assert inside(rim_piece(half), x, 80.0, case.Z_PCB_B + 0.05)
    assert inside(rim_piece(half), x, 80.0, case.Z_RIM - 0.05)
    assert not inside(rim_piece(half), x, 80.0, case.Z_RIM + 0.05)


@pytest.mark.parametrize("half", HALVES)
def test_bezel_has_a_full_floor_under_the_panel(half):
    # dip-3jm.17: the first print's 0.3 mm floor barely printed.
    assert case.Z_PANEL_BACK - case.Z_PCB_B == pytest.approx(p.PRINT_BEZEL_FLOOR)
    assert p.PRINT_BEZEL_FLOOR >= 2.5 * p.PRINT_NOZZLE
    for x, y in ((20.0, 60.0), (50.0, 30.0), (40.0, 100.0)):
        assert inside(bezel(half), x, y, case.Z_PCB_B + 0.05), (x, y)
        assert inside(bezel(half), x, y, case.Z_PANEL_BACK - 0.05), (x, y)


def test_rim_and_hinge_rise_with_the_floor():
    lift = p.PRINT_BEZEL_FLOOR - p.STACK_HALF_A_MODULE["clearance"]
    assert case.Z_BEZEL_TOP == pytest.approx(model.half_body_thickness() + lift)
    # frame: the halves meet on the inner frames, on the bezels' tops.
    frame = p.FRAME_THICKNESS if p.FRAMED else 0.0
    assert case.Z_RIM == pytest.approx(case.Z_BEZEL_TOP + frame)
    # dip-3jm.23: the axis stands PRINT_HINGE_RAISE above the rim, so the
    # closed rims part by twice that. The small hinge moves it nearer the
    # spine (test_case_small_hinge).
    assert case.hinge_axis()[1] == pytest.approx(case.Z_RIM + p.PRINT_HINGE_RAISE)
    if not p.SMALL_HINGE:
        assert case.hinge_axis()[0] == pytest.approx(model.hinge_axis()[0])
    # The board and everything under it keep the stack's heights.
    assert case.Z_PCB_B == pytest.approx(model.panel_back_z("A") - p.STACK_HALF_A_MODULE["clearance"])


@pytest.mark.skipif(p.FRAMED, reason="frame: the covers lie under the inner frames, FRAME_THICKNESS deeper (dip-3jm.36)")
def test_spec_cover_sits_below_the_rim():
    # MEC-19: about 0.2 mm below the rim, with the panel at nominal.
    top = case.Z_PANEL_FRONT + p.STACK_HALF_A_MODULE["inner cover"]
    assert case.Z_RIM - top == pytest.approx(p.COVER_BELOW_RIM)


def test_closed_covers_never_meet():
    # MEC-19, even with the 0.7 mm glass on the thickest panel: each cover
    # sits on its ledge or the panel, whichever stands higher, and the two
    # stay apart inside the rims' closed gap.
    panel = case.Z_PANEL_BACK + p.PANEL_THICKNESS + p.PANEL_THICKNESS_TOL
    for sheet in (p.PRINT_COVER_SHEET, p.COVER_GLASS_THICKNESS):
        top = max(panel, case.cover_ledge_z()) + p.PRINT_COVER_TAPE + sheet
        assert top - case.Z_RIM < p.PRINT_HINGE_RAISE - 0.2, sheet


@pytest.mark.parametrize("half", HALVES)
def test_cover_rests_on_its_ledge_clear_of_the_panel(half):
    # The ledge stands above the thickest panel, so the cover always rests
    # on it, and the panel's pocket is open up to it.
    ledge = case.cover_ledge_z()
    assert ledge > case.Z_PANEL_FRONT + p.PANEL_THICKNESS_TOL
    x0, x1, y0, y1 = case.panel_pocket()
    c0, c1, d0, d1 = case.cover_pocket()
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    assert not inside(bezel(half), xm, ym, ledge - 0.05)  # over the panel
    ring_x = (c1 + x1) / 2  # on the ledge, between the two pockets
    assert inside(bezel(half), ring_x, ym, ledge - 0.05)
    assert not inside(bezel(half), ring_x, ym, ledge + 0.05)


# --------------------------------------------------------------------------
# Vinyl mask (dip-3jm.26)
# --------------------------------------------------------------------------


def test_vinyl_window_hides_everything_outside_the_active_area():
    # Albert, 2026-11-24, from a photo of a bare panel: a grey band runs
    # inside the DWG's viewing area up to the active area. The vinyl opens
    # inside the active area at every tolerance (panel in its pocket, the
    # area on the panel, the vinyl placed by hand to the bezel's edges), and
    # no further in than that. Until then it opened over the viewing area.
    x0, x1, y0, y1 = case.vinyl_window()
    aw, ah = p.PANEL_ACTIVE_AREA
    ax, ay = p.PANEL_ACTIVE_FROM
    common = p.PANEL_POCKET_GAP + p.PANEL_DRAWING_TOLERANCE + p.VINYL_REGISTRATION
    sx, sy = p.PANEL_WIDTH_TOL + common, p.PANEL_LENGTH_TOL + common
    px, py = p.PANEL_HINGE_MARGIN, p.PANEL_BOTTOM_MARGIN
    for left in (ax, p.PANEL_WIDTH - ax - aw):  # either half's frame
        assert x0 >= px + left + sx - 1e-9 and x1 <= px + left + aw - sx + 1e-9, left
    assert y0 >= py + ay + sy - 1e-9 and y1 <= py + ay + ah - sy + 1e-9
    assert x1 - x0 >= aw - 2 * sx - 0.02
    assert y1 - y0 == pytest.approx(ah - 2 * sy)


@pytest.mark.parametrize("half", HALVES)
def test_vinyl_hides_the_panel_border_and_holds_the_sheet(half):
    face = case.vinyl_face(half)
    bb = model.panel(half).bounding_box()
    # The FPC and frontlight strip along the panel's bottom edge is covered.
    strip = case.rect(bb.min.X, bb.max.X, bb.min.Y, bb.min.Y + p.PANEL_VIEWING_FROM[1] - 1.0)
    assert (strip & face).area == pytest.approx(strip.area, rel=1e-3)
    # It overlaps the sheet at least 1 mm all round.
    sheet = case.cover_outline().bounding_box()
    x0, x1, y0, y1 = case.vinyl_window()
    assert min(x0 - sheet.min.X, sheet.max.X - x1, y0 - sheet.min.Y, sheet.max.Y - y1) >= 1.0
    # It covers every screw head.
    for x, y in case.screw_points(half):
        head = case.magnet_solid(x, y, 0, p.SCREW_HEAD_BORE[0], 1).faces().sort_by(Axis.Z)[0]
        assert (head & face).area == pytest.approx(head.area, rel=1e-3), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_vinyl_stays_on_the_rim(half):
    # Inset from every edge of the bezel's face, so no edge overhangs or lifts.
    face = case.vinyl_face(half)
    rim = case.rim_face(half)
    grown = offset(face, p.VINYL_EDGE_INSET - 0.05)
    assert (grown - rim).area == pytest.approx(0.0, abs=1e-3)


@pytest.mark.skipif(p.FRAMED, reason="frame: the front frame holds the window; the vinyl goes round it (test_case_frame)")
def test_front_vinyl_shows_the_cover_display_and_holds_its_window():
    x0, x1, y0, y1 = case.outer_vinyl_window()
    a = case.display_aperture().bounding_box()
    r = p.VINYL_REGISTRATION
    assert (x0, x1, y0, y1) == pytest.approx((a.min.X - r, a.max.X + r, a.min.Y - r, a.max.Y + r))
    # Laps over the window sheet at least 1 mm all round.
    w = case.window_outline().bounding_box()
    assert min(x0 - w.min.X, w.max.X - x1, y0 - w.min.Y, w.max.Y - y1) >= 1.0
    (face,) = case.outer_vinyl_face("A").faces()
    assert len(face.inner_wires()) == 1


def test_face_outline_holds_the_mark():
    # The mark's letter counters lie in Half B's outer face too, at the same
    # height: the outline is the face itself, whatever the font (CI's Linux
    # substitutes Liberation Sans for Arial).
    assert (case.mark_window() - case.face_outline("B")).area == pytest.approx(0.0, abs=1e-3)


@pytest.mark.parametrize("half", HALVES)
def test_outer_vinyl_stays_on_the_face(half):
    face = case.outer_vinyl_face(half)
    grown = offset(face, p.VINYL_EDGE_INSET - 0.05)
    assert (grown - case.face_outline(half)).area == pytest.approx(0.0, abs=1e-3)
    if half == "B":
        # The back is one sheet, open only round the mark (dip-3jm.31).
        (sheet,) = face.faces()
        assert len(sheet.inner_wires()) == 1


# frame: the front's leatherette is one piece, not four strips.
FRAMES = [("vinyl", "A"), ("vinyl", "B")] + ([] if p.FRAMED else [("outer", "A")])


def frame(kind, half):
    if kind == "vinyl":
        return case.vinyl_face(half), case.vinyl_pieces(half), case.vinyl_cut(half, strips=True)
    return case.outer_vinyl_face(half), case.outer_vinyl_pieces(half), case.outer_vinyl_cut(half, strips=True)


@pytest.mark.parametrize("kind, half", FRAMES)
def test_each_vinyl_frame_cuts_as_one_piece_first(kind, half):
    # Albert, 2026-11-17: try each frame in one piece first, open round its
    # window; the strips stay as the fallback.
    face = case.vinyl_face(half) if kind == "vinyl" else case.outer_vinyl_face(half)
    cut = case.vinyl_cut(half) if kind == "vinyl" else case.outer_vinyl_cut(half)
    (sheet,) = cut.faces()
    assert len(sheet.inner_wires()) == 1
    assert sheet.area == pytest.approx(face.area, rel=1e-6)


@pytest.mark.parametrize("kind, half", FRAMES)
def test_each_vinyl_frame_lays_as_four_plain_strips(kind, half):
    # Albert, 2026-11-07: a frame round a window is hard to lay in one piece,
    # so it can be cut as four strips, butted along the window's edges: the
    # fallback since one piece comes first (2026-11-17).
    face, pieces, cut = frame(kind, half)
    assert len(pieces) == 4
    for piece in pieces:
        (sheet,) = piece.faces()
        assert not sheet.inner_wires()
    assert sum(piece.area for piece in pieces) == pytest.approx(face.area, abs=1e-3)
    for i, a in enumerate(pieces):
        for b in pieces[i + 1 :]:
            assert (a & b).area == pytest.approx(0.0, abs=1e-6)
    # The cut file holds the four, set apart so each weeds on its own.
    strips = cut.faces()
    assert len(strips) == 4
    assert sum(s.area for s in strips) == pytest.approx(face.area, abs=1e-3)
    for i, a in enumerate(strips):
        for b in strips[i + 1 :]:
            assert a.distance_to(b) >= p.VINYL_CUT_GAP - 1e-6


@pytest.mark.parametrize("kind, half", FRAMES)
def test_vinyl_seams_run_from_the_window_corners(kind, half):
    # Bottom and top strips run the full width; the two sides sit between
    # them, so the thin spine-side strip is no longer than the window.
    _, pieces, _ = frame(kind, half)
    window = case.vinyl_window() if kind == "vinyl" else case.outer_vinyl_window()
    x0, x1, y0, y1 = window
    bottom, top, left, right = (piece.bounding_box() for piece in pieces)
    assert bottom.max.Y == pytest.approx(y0, abs=1e-6)
    assert top.min.Y == pytest.approx(y1, abs=1e-6)
    for side in (left, right):
        assert (side.min.Y, side.max.Y) == pytest.approx((y0, y1), abs=1e-6)
    assert left.max.X == pytest.approx(x0, abs=1e-6)
    assert right.min.X == pytest.approx(x1, abs=1e-6)


def test_book_closes_with_vinyl_on_both_rims():
    # Each bezel's rim carries the vinyl; the raised hinge's closed gap
    # takes both layers.
    t = p.VINYL_THICKNESS
    assert 2 * t < 2 * p.PRINT_HINGE_RAISE
    vinyl = {h: case.slab(case.vinyl_face(h), case.Z_RIM, case.Z_RIM + t) for h in HALVES}
    a = case.place_a(vinyl["A"], 0)
    for b in (vinyl["B"], bezel("B")):
        assert overlap(a, b) < 1e-3
    assert overlap(case.place_a(bezel("A"), 0), vinyl["B"]) < 1e-3


@pytest.mark.skipif(p.FRAMED, reason="frame: leatherette in a recess round each face (test_case_frame)")
@pytest.mark.parametrize("half", HALVES)
def test_outer_face_takes_the_coverings_place(half):
    # dip-3jm.11: no leatherette on the print. Both faces reach the covering's
    # plane and 0.1 past it for the glass window's ledge (dip-s5l.10), so the
    # halves lie level open flat, and the floor's inside stays where the
    # stack puts it.
    # abs: the bevels' tapered faces pad OCCT's box by 1e-7.
    assert tray(half).bounding_box().min.Z == pytest.approx(p.PRINT_FACE_Z, abs=1e-6)
    assert p.PRINT_FACE_Z <= 0.0
    x = case.fore_face() - p.FACE_CHAMFER - 1.0  # on the face's flat
    assert inside(tray(half), x, 60.0, p.PRINT_FACE_Z + 0.05)
    stack = p.STACK_HALF_A_MODULE
    assert case.Z_FLOOR == pytest.approx(stack["leather recess"] + stack["floor"])


@pytest.mark.parametrize("half", HALVES)
def test_board_sits_in_a_lip(half):
    # dip-3jm.17: the boards were loose. A lip at board height, BOARD_LIP_GAP
    # off the outline, on every side, positions each board.
    z = (case.Z_PCB_F + case.Z_PCB_B) / 2
    bb = case.board_local(half).bounding_box()
    g = p.BOARD_LIP_GAP
    # Points clear of the keep-outs and Half B's cell cut-out.
    # Half A's spine lip gives way to the antenna cable's channel along U1
    # (dip-3jm.19), so the spine point is below it.
    for x, y, sx, sy in ((bb.max.X, 85.0, 1, 0), (bb.min.X, 5.0, -1, 0), (68.0, bb.max.Y, 0, 1), (3.0, bb.min.Y, 0, -1)):
        assert not inside(tray(half), x + sx * (g - 0.05), y + sy * (g - 0.05), z), (x, y)
        assert inside(tray(half), x + sx * (g + 0.05), y + sy * (g + 0.05), z), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_board_is_clamped_between_ledge_and_bezel_floor(half):
    # On a free stretch of the fore-edge: the ledge meets the board's
    # component face and the bezel's floor its other face. The board is
    # taped to the bezel, so the ledges need no preload, and the bezel lands
    # on its walls rather than on the board (dip-3jm.23).
    x = case.board_edge(half, "fore") - 0.5
    ledge_top = case.Z_PCB_F + p.BOARD_PRELOAD
    assert inside(tray(half), x, 85.0, ledge_top - 0.02)
    assert not inside(tray(half), x, 85.0, ledge_top + 0.02)
    assert inside(bezel(half), x, 85.0, case.Z_PCB_B + 0.05)
    assert not inside(bezel(half), x, 85.0, case.Z_PCB_B - 0.05)
    # The board's back face, on the ledges, is level with the wall tops.
    assert ledge_top + p.STACK_HALF_A_MODULE["pcb"] == pytest.approx(case.Z_PCB_B)
    wall = case.fore_face() - p.MIN_WALL / 2
    assert inside(tray(half), wall, 85.0, case.Z_PCB_B - 0.02)
    assert not inside(tray(half), wall, 85.0, case.Z_PCB_B + 0.02)


@pytest.mark.parametrize("half", HALVES)
def test_nothing_grips_the_board_edge(half):
    # dip-3jm.20: crush ribs bit 0.15 mm into the board's edges. On the bench
    # they were too tight and pushed the boards off position (Albert,
    # 2026-11-13). The board is taped to its bezel and the bezel is screwed
    # down, so nothing grips it: at board height the tray keeps BOARD_LIP_GAP
    # off the board's bounding outline all round, as the lip does.
    bb = case.board_local(half).bounding_box()
    outline = fillet(case.rect(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y).vertices(), p.BOARD_CORNER_RADIUS)
    band = case.slab(offset(outline, p.BOARD_LIP_GAP - 0.02), case.Z_PCB_F + 0.02, case.Z_PCB_B)
    assert overlap(tray(half), band) < 1e-3


@pytest.mark.parametrize("half", HALVES)
def test_nothing_under_the_board_prints_as_a_sliver(half):
    # Audit, 2026-11-13: what the keep-outs left of Half A's ledge beside the
    # reset switch was a fin 0.6 mm wide, and between the panel's two tails a
    # peg 0.4 mm thick in the middle, both 3.2 mm tall. From the floor to the
    # board, nothing the tray prints is under two lines wide, bar the odd
    # corner and tooth a slicer drops.
    r = p.PRINT_MIN_FEATURE / 2 - 0.01
    for z in (case.Z_FLOOR + 0.3, (case.Z_FLOOR + case.Z_PCB_F) / 2, case.Z_PCB_F - 0.3):
        solid = section(tray(half), z)
        opened = solid.buffer(-r, join_style="mitre").buffer(r * 1.02)
        thin = [(round(q.area, 2), [round(v, 1) for v in q.bounds]) for q in shapely.get_parts(solid.difference(opened)) if q.area > 0.3]
        assert thin == [], (z, thin)


@pytest.mark.parametrize("half", HALVES)
def test_walls_between_floor_pockets_are_two_lines_wide(half):
    # Audit, 2026-11-13: the ridge left between the cover display's pocket
    # and the antenna cable's corner bay was 0.6 mm wide. Just below the
    # floor's level, what stands between its pockets is two lines or more.
    r = p.PRINT_MIN_FEATURE / 2 - 0.01
    solid = section(tray(half), case.Z_FLOOR - 0.2)
    opened = solid.buffer(-r, join_style="mitre").buffer(r * 1.02)
    thin = [(round(q.area, 2), [round(v, 1) for v in q.bounds]) for q in shapely.get_parts(solid.difference(opened)) if q.area > 0.3]
    assert thin == [], thin


@pytest.mark.parametrize("half", HALVES)
def test_board_groove_keeps_off_the_screw_holes(half):
    # Audit, 2026-11-13: the groove that shows where the board is taped ran
    # 0.6 mm from each fore screw's hole, in the bezel's first layers. Two
    # lines of floor stand round every hole.
    z = case.Z_PCB_B + p.BOARD_MARK[1] / 2
    r = p.SCREW_CLEARANCE / 2
    for x, y in case.screw_points(half):
        for k in range(24):
            a = 2 * math.pi * k / 24
            for s_ in (0.05, p.PRINT_MIN_FEATURE - 0.05):
                assert inside(bezel(half), x + (r + s_) * math.cos(a), y + (r + s_) * math.sin(a), z), (x, y, k, s_)


@pytest.mark.parametrize("half", HALVES)
def test_spine_wall_ends_two_lines_wide(half):
    # Audit, 2026-11-13: where the other half's knuckles sweep past and no
    # lip backs it, the spine wall's top tapered to 0.3 mm, a ragged crest
    # beside a 0.3 mm sweep gap. Midway up each of its top two layers the
    # wall along the spine is nowhere under two lines wide.
    r = p.PRINT_MIN_FEATURE / 2 - 0.01
    ax, _ = case.hinge_axis()
    strip = shapely.box(ax, case.BOTTOM, 3.0, case.TOP)
    for z in (case.Z_PCB_B - 0.45, case.Z_PCB_B - 0.2):
        solid = section(tray(half), z)
        opened = solid.buffer(-r, join_style="mitre").buffer(r * 1.02)
        thin = [(round(q.area, 2), [round(v, 1) for v in q.bounds]) for q in shapely.get_parts(solid.difference(opened).intersection(strip)) if q.area > 0.3]
        assert thin == [], (z, thin)


@pytest.mark.parametrize("half", HALVES)
def test_bezel_shows_where_the_board_is_taped(half):
    # dip-3jm.20: the board is taped to the bezel floor's underside before
    # the sandwich goes in. A shallow groove there traces its outline, just
    # outside it. The tape is thin transfer tape on the flat floor, so the
    # floor is flat everywhere under the board (dip-3jm.23). The bezel prints
    # floor down, so the groove is in the first layers on the bed: two 0.2 mm
    # layers deep, so first-layer squish can't close it, and over two lines
    # wide, with most of the floor left above it.
    w, depth = p.BOARD_MARK
    assert depth >= 2 * 0.2
    assert w >= 2 * p.PRINT_NOZZLE
    assert p.PRINT_BEZEL_FLOOR - depth >= 3 * 0.2 - 1e-9
    z = case.Z_PCB_B + depth / 2
    edge = case.board_edge(half, "fore")
    g = p.BOARD_LIP_GAP
    for y in (30.0, 45.0, 60.0, 90.0):
        assert not inside(bezel(half), edge + g + w / 2, y, z), y
        assert inside(bezel(half), edge + g + w / 2, y, case.Z_PCB_B + depth + 0.05), y
        for inset in (0.5, 1.5, 3.0):  # flat in the board's fore margin
            assert inside(bezel(half), edge - inset, y, case.Z_PCB_B + 0.02), (y, inset)


# --------------------------------------------------------------------------
# Fitting: the sandwich swings in about the hinge axis (dip-3jm.17)
# --------------------------------------------------------------------------


@functools.cache
def sandwich(half):
    """What goes in together: bezel, board and parts, and on Half A the
    cover display on its pads, at the height the ledges' preload leaves it
    until the screws pull it down."""
    out = bezel(half) + case.board_slab(half) + case.parts_solid(half)
    if half == "A":
        out += model.cover_display() + case.ufl_plug()
    return out.moved(Location((0, 0, p.BOARD_PRELOAD)))


def swung(shape, half, angle):
    """A piece of a half lifted angle degrees about the hinge axis, fore
    edge up, in the closed book's frame (Half B's local frame), the book
    open flat."""
    ax, az = case.hinge_axis()
    if half == "A":
        return case.place_a(shape, 180 - angle)
    return shape.rotate(Axis((ax, 0, az), (0, 1, 0)), -angle)


@functools.cache
def open_flat(half):
    """A half's tray, with its plungers in, at rest, the book open flat, in
    Half B's frame."""
    shape = tray(half)
    for name in p.SWITCHES[half]:
        shape += case.plunger(half, name)
    return case.place_a(shape, 180) if half == "A" else shape


def test_swing_lifts_the_fore_edge():
    for half in HALVES:
        rest, lifted = swung(bezel(half), half, 0).bounding_box(), swung(bezel(half), half, 10).bounding_box()
        assert lifted.max.Z > rest.max.Z + 5.0, half


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("angle", [1, 3, 8, 20, 60])
def test_sandwich_swings_in_past_both_trays(half, angle):
    # Under the knuckles at the spine and into the lip at the fore-edge, with
    # the halves already joined and open flat.
    moving = swung(sandwich(half), half, angle)
    hits = {h: overlap(moving, open_flat(h)) for h in HALVES}
    assert max(hits.values()) < 1e-3, hits


@pytest.mark.skipif(p.SMALL_HINGE, reason="small hinge: the barrels turn outside the spine face; frame screws along the spine hold it")
@pytest.mark.parametrize("half", HALVES)
def test_knuckles_hold_the_bezels_spine_edge_down(half):
    # dip-3jm.17: the bezels lifted out. Raised 1 mm, each bezel's spine
    # edge runs into the barrels over it: its own and the other half's. The
    # arc's lowest point is 42 degrees under the axis, so the 0.4 mm gap
    # (dip-3jm.23) closes at about 0.6 mm of lift; the screws at the spine
    # ends hold it before that (dip-3jm.21).
    lifted = swung(bezel(half), half, 0).moved(Location((0, 0, 1.0)))
    for h in HALVES:
        assert overlap(lifted, open_flat(h)) > 1.0, h


# --------------------------------------------------------------------------
# Screws (dip-3jm.17)
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_each_screw_hole_has_a_full_wall(half):
    # The insert's hole, or with sla the self-tapper's pilot, SCREW_WALL round it.
    r = p.SCREW_HOLE / 2
    bottom = case.Z_PCB_B - p.INSERT_LENGTH - p.INSERT_HOLE_EXTRA
    assert bottom - case.Z_FACE >= p.MIN_WALL - 1e-9
    # Every 0.4 mm down the hole, not only at its ends: Half A's bottom insert
    # stood 0.64 mm from the reset pinhole, which crosses the wall at the
    # switch's height, between them (audit, 2026-11-13).
    levels = [bottom + 0.1 + 0.4 * k for k in range(int((case.Z_PCB_B - bottom - 0.2) / 0.4) + 1)] + [case.Z_PCB_B - 0.1]
    for x, y in case.screw_points(half):
        for z in levels:
            assert not inside(tray(half), x, y, z)
            for k in range(12):
                a = 2 * math.pi * k / 12
                for s_ in (0.05, p.SCREW_WALL - 0.05):
                    assert inside(tray(half), x + (r + s_) * math.cos(a), y + (r + s_) * math.sin(a), z), (x, y, z, k, s_)
        assert inside(tray(half), x, y, bottom - 0.1)


@pytest.mark.parametrize("half", HALVES)
def test_each_screw_head_sits_below_the_rim(half):
    d, depth = p.SCREW_HEAD_BORE
    # Below the bezel's top: with FRAMED, under the inner frame.
    top = case.Z_BEZEL_TOP
    for x, y in case.screw_points(half):
        assert not inside(bezel(half), x + d / 2 - 0.1, y, top - 0.05)
        assert not inside(bezel(half), x, y, case.Z_PCB_B + 0.1)  # clearance hole
        seat = top - depth
        assert inside(bezel(half), x + p.SCREW_CLEARANCE / 2 + 0.1, y, seat - 0.05)
        assert inside(bezel(half), x - d / 2 - 0.3, y, top - 0.05)
    assert depth >= 2.0  # ISO 4762 M2 head height


@pytest.mark.parametrize("half", HALVES)
def test_bezel_keeps_a_full_wall_round_each_counterbore(half):
    # dip-3jm.17: the bezels were too thin; MEC-07's 1.2 mm round each head.
    r = p.SCREW_HEAD_BORE[0] / 2
    z = case.Z_BEZEL_TOP - p.SCREW_HEAD_BORE[1] / 2
    for x, y in case.screw_points(half):
        for k in range(24):
            a = 2 * math.pi * k / 24
            for s_ in (0.05, p.MIN_WALL - 0.05):
                assert inside(bezel(half), x + (r + s_) * math.cos(a), y + (r + s_) * math.sin(a), z), (x, y, k, s_)


def test_screw_length_engages_the_insert():
    seat = case.Z_BEZEL_TOP - p.SCREW_HEAD_BORE[1]
    tip = seat - p.SCREW_LENGTH
    hole_bottom = case.Z_PCB_B - p.INSERT_LENGTH - p.INSERT_HOLE_EXTRA
    engaged = case.Z_PCB_B - max(tip, case.Z_PCB_B - p.INSERT_LENGTH)
    assert tip > hole_bottom
    assert engaged >= 2.5


@pytest.mark.parametrize("half", HALVES)
def test_screws_clear_the_magnets_and_buttons(half):
    pts = case.screw_points(half)
    for x, y in case.closure_magnet_centres():
        assert all(math.dist((x, y), q) >= 8.0 for q in pts)
    for wall, pos in p.SWITCHES[half].values():
        reach = p.PAGE_CAP[0] / 2 + p.PLUNGER_FLANGE[0] + 3.0
        if wall == "fore":
            assert all(abs(q[1] - pos) >= reach for q in pts if q[0] > p.HALF_WIDTH / 2)
        if wall == "top":
            assert all(abs(q[0] - pos) >= reach for q in pts if q[1] > p.HALF_LENGTH)


@pytest.mark.parametrize("half", HALVES)
def test_a_screw_holds_down_each_closure_magnet_corner(half):
    # dip-3jm.23: the bezels' fore corners stood off their trays. The
    # closure magnets there pull each corner up when the book closes, and a
    # PETG bezel flexes, so a screw stands as close to each magnet as the
    # 8 mm clearance above allows.
    pts = case.screw_points(half)
    for x, y in case.closure_magnet_centres():
        assert min(math.dist((x, y), q) for q in pts) <= 8.5, (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_screws_hold_the_spine_end_of_the_top_and_bottom(half):
    # dip-3jm.21: the fore-edge screws alone let the bezel lift. One more at
    # the spine end of the top and bottom walls, outside the board.
    board = case.board_local(half).bounding_box()
    pts = case.screw_points(half)
    assert any(y < board.min.Y and x < 25.0 for x, y in pts)
    assert any(y > board.max.Y and x < 10.0 for x, y in pts)
    assert len(pts) == len(p.FORE_SCREWS_Y) + 2


def test_screws_keep_clear_of_the_antenna():
    # MCU-03: no metal within 10 mm of the antenna; the inserts are brass.
    x0, x1, y0, y1 = case.antenna_pocket()
    for x, y in case.screw_points("A"):
        dx = max(x0 - x, 0.0, x - x1)
        dy = max(y0 - y, 0.0, y - y1)
        assert math.hypot(dx, dy) - p.INSERT_OD / 2 >= p.ANTENNA_CLEARANCE, (x, y)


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


@pytest.mark.parametrize("angle", [0, 45, 90, 135, 180])
def test_hinge_turns_with_each_bezel_riding_high(angle):
    # dip-3jm.23: on the bench a bezel rides a little above its walls (print
    # error, tape), and the closed rims met by the hinge first, holding the
    # fore-edge open. The raised axis takes a whole bezel lifted as far as
    # its arc lets it.
    lift = p.BEZEL_ARC_GAP - 0.05
    assert lift < p.PRINT_HINGE_RAISE
    a_tray = case.place_a(tray("A"), angle)
    a_bezel = case.place_a(bezel("A").moved(Location((0, 0, lift))), angle)
    b_bezel = bezel("B").moved(Location((0, 0, lift)))
    hits = [overlap(a, b) for a in (a_tray, a_bezel) for b in (tray("B"), b_bezel)]
    assert max(hits) < 1e-3


def test_closed_rims_part_by_twice_the_raise():
    a_bezel = case.place_a(rim_piece("A"), 0)
    gap = a_bezel.bounding_box().min.Z - rim_piece("B").bounding_box().max.Z
    assert gap == pytest.approx(2 * p.PRINT_HINGE_RAISE, abs=0.01)
    assert p.PRINT_HINGE_RAISE <= 0.6  # the closure magnets still pull


@pytest.mark.skipif(p.SMALL_HINGE, reason="small hinge: no spine arc, the rims meet flat to the spine face")
def test_bench_rise_at_the_spine_barely_props_the_fore_edge():
    # dip-3jm.23: closed, the bezels' spine corners meet first, on the arc
    # round the barrels. Albert's bench (2026-11-07): they stood up to 1.3
    # mm proud together, which held the fore-edge 11.5 mm open with the
    # axis 0.3 above the rim. The rims' gap now takes all but a little.
    ax, az = case.hinge_axis()
    corner = case.BARREL_R + p.BEZEL_ARC_GAP
    x = ax + math.sqrt(corner**2 - (az - case.Z_RIM) ** 2)
    assert inside(rim_piece("B"), x + 0.05, 20.0, case.Z_RIM - 0.05)
    assert not inside(rim_piece("B"), x - 0.05, 20.0, case.Z_RIM - 0.05)
    angle = max(0.0, (p.PRINT_BENCH_SPINE_RISE - 2 * p.PRINT_HINGE_RAISE) / corner)
    assert (case.fore_face() - ax) * angle <= p.PRINT_FORE_PROP_MAX


def test_stop_feet_meet_past_flat():
    # dip-ctw: the case sets the 180 degree stop.
    a_tray, _ = half_a_at(190)
    assert overlap(a_tray, tray("B")) > 1.0


@pytest.mark.parametrize("half", HALVES)
def test_stop_feet_stay_off_the_flex_span(half):
    # dip-3jm.39: open flat the flex's spare length loops down between the
    # spine walls, and feet meeting under it pinched the loop (Albert,
    # 2026-11-20). Across the flex span nothing stands outside the spine wall.
    ax, _ = case.hinge_axis()
    f0, f1 = case.flex_span()
    gap = case.box(ax - 1.0, 0.0, f0, f1, case.Z_OUTER - 1.0, case.Z_RIM + 1.0)
    assert overlap(tray(half), gap) < 1e-3
    # Either side of it the feet still stand on the axis plane.
    for y in (f0 - 0.5, f1 + 0.5):
        assert inside(tray(half), ax + 0.05, y, p.STOP_FOOT_TOP / 2), y


@pytest.mark.parametrize("half", HALVES)
def test_stop_feet_reach_the_barrel(half):
    # dip-3jm.9: no crevice between the stop foot and the barrel to dig
    # support out of. Between the axis and the spine the foot runs up to its
    # own knuckle or to the other half's sweep, at every y but the flex span.
    ax, az = case.hinge_axis()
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
    x, z = case.hinge_axis()
    r = case.BARREL_R
    for y0, y1 in case.pinned_spans(half):
        y = (y0 + y1) / 2
        assert not inside(tray(half), x, y, z), f"no bore at y {y}"
        assert inside(tray(half), x, y, z + r - 0.5), f"no knuckle at y {y}"


def test_pin_reaches_the_middle_knuckle():
    x, z = case.hinge_axis()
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


def test_print_flex_path_matches_open_and_closed():
    # Open flat the slots face each other across the axis offset, twice;
    # closed they stand one above the other at the spine edge.
    run = 2 * (p.HINGE_CONN_FROM_SPINE + p.FH34_FPC_END)
    ax, az = case.hinge_axis()
    assert case.print_flex_path(180) == pytest.approx(run - 2 * ax, abs=0.01)
    closed = run + 2 * (az - model.hinge_flex_z())
    assert closed < case.print_flex_path(0) < closed + 1.0  # two bends


def test_print_flex_covers_every_angle_with_slack():
    # dip-3jm.23: the 36 mm flex creased and stood out of the spine.
    worst = max(case.print_flex_path(a) for a in range(0, 181, 2))
    assert p.PRINT_HINGE_FLEX_LENGTH >= worst + p.PRINT_HINGE_FLEX_SLACK
    assert p.PRINT_HINGE_FLEX_LENGTH < worst + p.PRINT_HINGE_FLEX_SLACK + 1.0  # no more spare than that


def test_print_flex_loop_stays_inside_the_book_open_flat():
    # Its spare length open flat stands between the spine walls, below the
    # rim, and bends no tighter than NextPCB's 3 mm dynamic rule.
    radius, height = case.print_flex_loop()
    z = model.hinge_flex_z()
    assert z + height < case.Z_RIM
    assert radius >= 30 * p.HINGE_FLEX_THICKNESS
    # Above the slots, the loop touches neither tray.
    ax, _ = case.hinge_axis()
    y0, y1 = case.flex_span()
    y0, y1 = y0 + p.FLEX_GAP, y1 - p.FLEX_GAP
    cz = z + height - radius
    t = p.HINGE_FLEX_THICKNESS
    ring = case.along_y(radius + t / 2, y0, y1, ax, cz) - case.along_y(radius - t / 2, y0 - 1, y1 + 1, ax, cz)
    ring = ring & case.box(ax - 10, ax + 10, y0, y1, z + p.FLEX_SLOT_HEIGHT / 2, case.Z_RIM + 5)
    for h in HALVES:
        assert overlap(ring, open_flat(h)) < 1e-3, h


# --------------------------------------------------------------------------
# Buttons (ERG-01 to 05)
# --------------------------------------------------------------------------


# Each button is a printed plunger in a bore through the solid wall
# (dip-3jm.16): the nubs on wall tongues spanned 4 to 5 mm of air.


def pressed(shape, half, name, depth):
    """A plunger pushed depth in towards its switch."""
    wall, _ = p.SWITCHES[half][name]
    _, _, _, sign = case.wall_frame(wall)
    shift = (-sign * depth, 0, 0) if case.wall_frame(wall)[0] == "y" else (0, -sign * depth, 0)
    return shape.moved(Location(shift))


def plunger_ends(half, name):
    """(inner end, outer end) of a plunger at rest, across its wall."""
    wall, _ = p.SWITCHES[half][name]
    bb = case.plunger(half, name).bounding_box()
    lo, hi = (bb.min.X, bb.max.X) if case.wall_frame(wall)[0] == "y" else (bb.min.Y, bb.max.Y)
    return (lo, hi) if case.wall_frame(wall)[3] > 0 else (hi, lo)


@pytest.mark.parametrize("half", HALVES)
def test_each_plunger_rests_just_off_its_knob(half):
    for name, (wall, pos) in p.SWITCHES[half].items():
        inner, _ = plunger_ends(half, name)
        sign = case.wall_frame(wall)[3]
        assert (inner - case.knob_tip(half, wall, pos)) * sign == pytest.approx(p.PLUNGER_GAP), name


@pytest.mark.parametrize("half", HALVES)
def test_each_cap_stands_proud_all_the_way_down(half):
    for name, (wall, _) in p.SWITCHES[half].items():
        _, outer_end = plunger_ends(half, name)
        _, _, outer, sign = case.wall_frame(wall)
        proud = (outer_end - outer) * sign
        assert proud == pytest.approx(p.CAP_PROUD), name
        assert proud - p.PLUNGER_GAP - p.SWITCH_TRAVEL >= 0.2, name


@pytest.mark.parametrize("half", HALVES)
def test_each_plunger_slides_free_in_its_bore(half):
    for name in p.SWITCHES[half]:
        plunger = case.plunger(half, name)
        for depth in (0.0, p.PLUNGER_GAP, p.PLUNGER_GAP + p.SWITCH_TRAVEL):
            moved = pressed(plunger, half, name, depth)
            assert overlap(moved, tray(half)) < 1e-3, (name, depth)
            assert overlap(moved, bezel(half)) < 1e-3, (name, depth)


@pytest.mark.parametrize("half", HALVES)
def test_each_flange_keeps_its_plunger_in(half):
    # Pulled out, the flange's taper meets the solid wall round the bore at
    # once, and is buried in it a little further on.
    for name in p.SWITCHES[half]:
        plunger = case.plunger(half, name)
        assert overlap(pressed(plunger, half, name, -0.1), tray(half)) > 0.01, name
        assert overlap(pressed(plunger, half, name, -0.4), tray(half)) > 0.5, name


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("angle", [0.5, 1, 2, 3, 8])
def test_knobs_fold_past_plungers_that_have_slid_in_a_little(half, angle):
    # Nothing holds a plunger out until the board is in, and a knob swings up
    # to 0.1 mm fore of its place as it comes level with the nose.
    moving = swung(sandwich(half), half, angle)
    for name in p.SWITCHES[half]:
        slid = pressed(case.plunger(half, name), half, name, 0.15)
        slid = case.place_a(slid, 180) if half == "A" else slid
        assert overlap(moving, slid) < 1e-3, name


@pytest.mark.parametrize("half", HALVES)
def test_a_pressed_plunger_clears_the_board(half):
    # Fully in, only the nose, under the board's edge, reaches past it.
    for name in p.SWITCHES[half]:
        moved = pressed(case.plunger(half, name), half, name, p.PLUNGER_GAP + p.SWITCH_TRAVEL)
        assert overlap(moved, case.board_slab(half)) < 1e-3, name


def cap_band(wall):
    """(z0, z1) the bores and their mouths stay between on the outside: over
    the face's bevel and under the seam's shadow line (dip-3jm.31)."""
    return case.Z_OUTER + p.FACE_CHAMFER, case.Z_PCB_B - p.SEAM_CHAMFER


def test_caps_are_as_big_as_the_walls_allow():
    # Albert, 2026-11-07: the caps were too small to find. The page pair's
    # bores keep MEC-07's 1.2 between them; every bore and its mouth sits
    # inside the band.
    length, height = p.PAGE_CAP
    assert (length, height) == (6.0, 2.6)
    assert p.TOP_CAP == (4.0, 3.2)
    pitch = abs(p.SWITCHES["A"]["L-PREV"][1] - p.SWITCHES["A"]["L-NEXT"][1])
    assert pitch - length - 2 * p.PLUNGER_BORE_GAP >= p.MIN_WALL - 1e-9
    for wall, size in (("fore", height), ("top", p.TOP_CAP[1])):
        z0, z1 = cap_band(wall)
        zc = case.cap_centre_z()
        reach = size / 2 + p.PLUNGER_BORE_GAP + p.BORE_MOUTH_CHAMFER
        assert z0 + 0.04 <= zc - reach and zc + reach <= z1 - 0.04, size


@pytest.mark.parametrize("half", HALVES)
def test_top_plungers_are_square_and_cannot_turn(half):
    # Albert, 2026-11-25: square caps for MENU and SELECT. The round plunger
    # could turn in its bore and swing its nose, off its axis, off the knob.
    width, height = p.TOP_CAP
    for name, (wall, _) in p.SWITCHES[half].items():
        if wall != "top":
            continue
        section = case.plunger_section(name)
        bb = section.bounding_box()
        assert (bb.size.X, bb.size.Y) == pytest.approx((width, height), abs=1e-6)
        assert section.area == pytest.approx(width * height - (4 - math.pi) * p.TOP_CAP_CORNER**2, abs=1e-4)
        # Turned 10 degrees about its axis, the body no longer fits its bore.
        bore = case.plunger_section(name, p.PLUNGER_BORE_GAP)
        centre = section.center()
        turned = section.rotate(Axis((centre.X, centre.Y, 0), (0, 0, 1)), 10)
        assert (turned - bore).area > 0.01, name


@pytest.mark.parametrize("half", HALVES)
def test_bore_mouths_are_chamfered(half):
    c = p.BORE_MOUTH_CHAMFER
    for name, (wall, pos) in p.SWITCHES[half].items():
        zc = case.cap_centre_z()
        size = p.PAGE_CAP[1] if wall == "fore" else p.TOP_CAP[1]
        _, _, outer, sign = case.wall_frame(wall)
        depth = p.SCALLOP[2] if wall == "fore" else 0.0
        n = outer - sign * (depth + 0.05)
        z = zc + size / 2 + p.PLUNGER_BORE_GAP + 0.5 * c
        pt = (n, pos, z) if wall == "fore" else (pos, n, z)
        assert not inside(tray(half), *pt), name
        n = outer - sign * (depth + c + 0.3)
        pt = (n, pos, z) if wall == "fore" else (pos, n, z)
        assert inside(tray(half), *pt), name


def test_cap_faces_are_chamfered():
    for name in ("button-page", "button-top"):
        piece = build_case.plunger_piece(name)
        bb = piece.bounding_box()
        c = p.CAP_CHAMFER
        # On the bed, the cap's outline is c smaller than just above it.
        low = piece & case.box(bb.min.X - 1, bb.max.X + 1, bb.min.Y - 1, bb.max.Y + 1, 0.0, 0.02)
        high = piece & case.box(bb.min.X - 1, bb.max.X + 1, bb.min.Y - 1, bb.max.Y + 1, c + 0.02, c + 0.04)
        assert low.bounding_box().size.Y < high.bounding_box().size.Y - 1.5 * c, name


@pytest.mark.parametrize("half", HALVES)
def test_scallop_round_the_page_pair(half):
    # A shallow dish in the fore-edge round both page caps, so a thumb finds
    # them without looking.
    f, zc = case.fore_face(), case.cap_centre_z()
    length, height, depth = p.SCALLOP
    mid = sum(pos for wall, pos in p.SWITCHES[half].values() if wall == "fore") / 2
    assert not inside(tray(half), f - depth + 0.1, mid, zc)  # between the caps
    assert inside(tray(half), f - depth - 0.1, mid, zc)
    assert inside(tray(half), f - 0.05, mid - length / 2 - 0.5, zc)  # past its ends
    assert inside(tray(half), f - 0.05, mid + length / 2 + 0.5, zc)
    z0, z1 = cap_band("fore")
    assert z0 < zc - height / 2 and zc + height / 2 < z1
    for wall, pos in p.SWITCHES[half].values():
        if wall == "fore":
            assert mid - length / 2 + 1.0 <= pos - p.PAGE_CAP[0] / 2 - p.PLUNGER_BORE_GAP - p.BORE_MOUTH_CHAMFER
            assert pos + p.PAGE_CAP[0] / 2 + p.PLUNGER_BORE_GAP + p.BORE_MOUTH_CHAMFER <= mid + length / 2 - 1.0


@pytest.mark.parametrize("half", HALVES)
def test_flange_pockets_keep_a_floor(half):
    for name in p.SWITCHES[half]:
        _, pocket = case.plunger_cuts(half, name)
        assert pocket.bounding_box().min.Z >= case.Z_FACE + p.FLOOR_MIN - 1e-6, name


def test_plungers_print_standing_on_their_caps():
    # On the bed cap down: nothing overhangs past 45 degrees, so each layer's
    # outline stays inside the one below by no more than the step up.
    for name in ("button-page", "button-top"):
        piece = build_case.plunger_piece(name)
        bb = piece.bounding_box()
        assert bb.min.Z == pytest.approx(0.0, abs=1e-6)
        Mesher().add_shape(piece, linear_deflection=0.01, angular_deflection=0.1)
        assert len(piece.solids()) == 1


# --------------------------------------------------------------------------
# Openings, Half A
# --------------------------------------------------------------------------


def test_usb_opening_lines_up_with_the_receptacle():
    z = case.usb_centre_z()
    for y in (0.1, 0.6, 1.1, 1.6):
        assert not inside(tray("A"), p.USB_NOTCH_CENTRE_X, y, z)


def test_usb_opening_takes_any_compliant_round_ended_overmould():
    # Albert, 2026-11-09: cables didn't fit the 11 x 5 opening. USB-IF's
    # largest overmould passes the whole wall, tray and bezel, 0.1 mm off
    # each flat. Since 2026-11-25 the opening's ends are full round, so the
    # board shows less: intent changed from clearing a square corner to
    # clearing an overmould whose ends are round too.
    ow, oh = p.USB_OVERMOULD_MAX
    assert (ow, oh) == (12.35, 6.5)
    assert p.USB_OPENING_RADIUS == pytest.approx(p.USB_OPENING[1] / 2)
    x, z = p.USB_NOTCH_CENTRE_X, case.usb_centre_z()
    r = oh / 2
    for y in (case.BOTTOM + 0.1, case.BOTTOM / 2, 0.0, p.MIN_WALL + 0.2):
        for sx in (-1, 1):
            for a in range(0, 181, 30):
                t = math.radians(a)
                pt = (x + sx * (ow / 2 - r + r * math.sin(t)), y, z + r * math.cos(t))
                assert not inside(tray("A"), *pt), pt
                assert not inside(bezel("A"), *pt), pt


def test_reset_pinhole_reaches_the_knob():
    for y in (case.BOTTOM + 0.1, -2.0, 0.1, 0.6, 1.1):
        assert not inside(tray("A"), p.RESET_X, y, case.switch_z())


# dip-3jm.27: the bottom edge runs straight, with a pocket for the USB-C
# plug and a T-slot for the card.


def test_bottom_wall_runs_straight():
    # Round both openings the wall stands full thickness: the bezel above
    # them, the tray below the plug and above and below the card.
    y = case.BOTTOM + 0.5
    for x in (p.USB_NOTCH_CENTRE_X, p.SD_CENTRE_X):
        assert inside(rim_piece("A"), x, y, case.Z_RIM - 0.2), x
    # Under the plug the opening reaches into the face's bevel (Albert,
    # 2026-11-09), so look past the bevel there.
    assert inside(tray("A"), p.USB_NOTCH_CENTRE_X, case.BOTTOM + p.FACE_CHAMFER + 0.2, case.usb_centre_z() - p.USB_OPENING[1] / 2 - 0.3)
    # mjf: the 0.65 mm of wall over the card is under 3DPeople's 1.0 mm, so
    # the slot is open to the seam there and the bezel closes it.
    z0, z1 = case.sd_slot_z()
    assert inside(tray("A"), p.SD_CENTRE_X, y, (z1 + case.Z_PCB_B) / 2) == (not p.SERVICE)


def test_bezel_clears_the_usb_receptacles_solder_joints():
    # dip-3jm.30: J1's four shell legs are the only through-hole joints on
    # either board, and they stand proud of the board's back face under the
    # bezel's flat floor, 4.4 mm from the spine at the corner that stood 1.6
    # mm proud on the bench. The floor is let in over each pad, with room
    # round it, and keeps FLOOR_MIN above. Where FLOOR_MIN is the whole floor
    # (mjf) the slots go through it instead.
    depth = p.PRINT_BEZEL_FLOOR - p.FLOOR_MIN
    through = depth < p.USB_LEG_RELIEF
    if through:
        depth = p.PRINT_BEZEL_FLOOR
    w, length = p.USB_LEG_PAD
    edge = case.board_edge("A", "bottom")
    for sx in (-1, 1):
        for from_edge in p.USB_LEG_FROM_EDGE:
            x, y = p.USB_NOTCH_CENTRE_X + sx * p.USB_LEG_OFFSET_X, edge + from_edge
            joint = case.box(x - w / 2 - 0.3, x + w / 2 + 0.3, y - length / 2 - 0.3, y + length / 2 + 0.3, case.Z_PCB_B, case.Z_PCB_B + depth - 0.05)
            assert overlap(bezel("A"), joint) < 1e-3, (x, y)
            if not through:
                assert inside(bezel("A"), x, y, case.Z_PCB_B + depth + 0.05), (x, y)
    # Nowhere else: Half B's floor is flat there.
    assert inside(bezel("B"), p.USB_NOTCH_CENTRE_X + p.USB_LEG_OFFSET_X, edge + p.USB_LEG_FROM_EDGE[0], case.Z_PCB_B + 0.05)


def test_usb_pocket_takes_the_plug_through_the_wall():
    # The pocket keeps the opening's section all the way in, with a flared
    # mouth.
    x, z = p.USB_NOTCH_CENTRE_X, case.usb_centre_z()
    w, h = p.USB_OPENING
    for y in (case.BOTTOM + 0.1, case.BOTTOM / 2, 0.0, p.MIN_WALL + 0.2):
        for dx, dz in ((0, 0), (w / 2 - h / 2, 0), (0, h / 2 - 0.1), (0, -h / 2 + 0.1)):
            assert not inside(tray("A"), x + dx, y, z + dz), (y, dx, dz)
    assert inside(bezel("A"), x, case.BOTTOM / 2, z + h / 2 + 0.3)
    assert inside(tray("A"), x, case.BOTTOM / 2, z - h / 2 - 0.3)
    # The mouth flares: wider at the face than the opening.
    assert not inside(tray("A"), x + w / 2 + p.USB_MOUTH_FLARE / 2, case.BOTTOM + 0.05, z)


def test_sd_t_slot_takes_tweezers_under_the_card():
    # Albert, 2026-11-07 (dip-3jm.31): tweezers are fine for the card. A
    # notch under the middle of the slot lets one tip under the card's tail,
    # which stops 6.7 mm in; the other goes over it through the slot.
    # Nothing opens on the outer face.
    z0, z1 = case.sd_slot_z()
    x = p.SD_CENTRE_X
    nw, depth = p.SD_TWEEZER_NOTCH
    assert depth >= 1.0  # a tweezer tip, under the card
    for y in (case.BOTTOM + 0.1, case.BOTTOM / 2, p.MIN_WALL - 0.1):
        assert not inside(tray("A"), x, y, (z0 + z1) / 2), y  # the slot
        assert not inside(tray("A"), x + nw / 2 - 0.2, y, z0 - depth + 0.1), y  # the notch
        assert inside(tray("A"), x + nw / 2 + 0.3, y, z0 - 0.3), y  # wall beside it
        assert inside(tray("A"), x, y, z0 - depth - 0.3), y  # wall below it
    assert inside(tray("A"), x, case.BOTTOM + p.FACE_CHAMFER + 0.3, case.Z_FACE + 0.1)  # past the bevel


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("piece", ["tray", "bezel"])
def test_outer_fore_corners_are_rounded(half, piece):
    # dip-3jm.21: Albert asked for rounded outer corners. A point 1.5 mm in
    # from both faces lies outside any fillet over 5.2 mm radius.
    shape = tray(half) if piece == "tray" else rim_piece(half)
    z = case.Z_FLOOR if piece == "tray" else case.Z_RIM - 0.5
    f = case.fore_face()
    for y in (case.BOTTOM + 1.5, case.TOP - 1.5):
        assert not inside(shape, f - 1.5, y, z), y
    assert inside(shape, f - 0.5, p.HALF_LENGTH / 2, z)


@pytest.mark.parametrize("half", HALVES)
def test_rounded_corners_keep_a_full_wall_round_the_cavity(half):
    # MEC-07 round the cavity's fore corners, at board height.
    z = (case.Z_PCB_F + case.Z_PCB_B) / 2
    r = p.CASE_CORNER_RADIUS - p.MIN_WALL
    f = case.fore_face() - p.MIN_WALL
    for cy, a0 in ((p.MIN_WALL + r, -90), (case.CAVITY_TOP - r, 0)):
        cx = f - r
        for k in range(10):
            a = math.radians(a0 + 9 * k)
            for s_ in (0.05, p.MIN_WALL - 0.05):
                assert inside(tray(half), cx + (r + s_) * math.cos(a), cy + (r + s_) * math.sin(a), case.Z_FLOOR + 0.1), (cy, k, s_)


# --------------------------------------------------------------------------
# Antenna cable, Half A (dip-3jm.19)
# --------------------------------------------------------------------------


def test_ufl_plug_has_room():
    # The mated plug turns any way on U1's receptacle; the floor is pocketed
    # under its whole reach.
    plug = case.ufl_plug()
    assert overlap(plug, tray("A")) < 1e-3
    bb = plug.bounding_box()
    assert bb.min.Z < case.Z_FLOOR  # it would have hit the floor


def cable_tube(a, b):
    """The cable, square in section, lying in its groove from a to b."""
    d = p.ANTENNA_CABLE_OD / 2
    z0 = case.cable_groove_floor() + 0.02
    (x0, y0), (x1, y1) = a, b
    length = math.dist(a, b)
    piece = case.box(-d, d, 0, length, z0, z0 + p.ANTENNA_CABLE_OD)
    angle = math.degrees(math.atan2(x1 - x0, y1 - y0))
    return piece.rotate(Axis.Z, -angle).moved(Location((x0, y0, 0)))


def test_antenna_cable_has_a_clear_path_to_the_antenna():
    route = case.antenna_cable_route()
    assert route[0] == pytest.approx(p.UFL_CENTRE)
    x0, x1, y0, y1 = case.antenna_pocket()
    assert route[-1][0] == pytest.approx(x0 + p.ANTENNA_POCKET_GAP)
    assert route[-1][1] >= y1 - 0.01
    things = case.board_slab("A") + case.parts_solid("A") + model.cover_display()
    for a, b in zip(route[1:-1], route[2:]):  # the first leg is the plug's own
        tube = cable_tube(a, b)
        assert overlap(tube, tray("A")) < 1e-3, (a, b)
        assert overlap(tube, things) < 1e-3, (a, b)


def floor_under(x, y):
    """Half A's floor at (x, y): how much plastic stands under the cavity."""
    cut = tray("A") & Edge.make_line((x, y, case.Z_OUTER - 1.0), (x, y, case.Z_FLOOR + 0.05))
    return sum(e.length for e in cut.edges())


def test_cable_groove_leaves_a_floor_along_the_spine():
    # dip-3jm.38: the channel was let in to FLOOR_MIN, 0.4 mm, for 95 mm
    # along the spine and across the corner bay, and Half A's floor snapped
    # there with the hinges in (Albert, 2026-11-19). Nothing hangs low over
    # those runs, so the cable lies in a shallow groove; only the plug's
    # pocket and the stub under U1 go down to FLOOR_MIN.
    hw = case.cable_half_width()
    route = case.antenna_cable_route()
    (_, stub_y), bay = route[1], case.corner_bay()
    points = [(bay[0] + 1.0, bay[2] + 1.0), (bay[1] - 1.0, bay[3] - 1.0)]
    for a, b in zip(route[1:-1], route[2:]):
        n = max(2, round(math.dist(a, b) / 3.0))
        points += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
    for x, y in points:
        if abs(y - stub_y) <= hw + 0.1:  # the stub, where the cable comes out from under U1
            continue
        assert floor_under(x, y) >= max(p.FLOOR_MIN, p.CABLE_GROOVE_FLOOR) - 1e-6, (x, y)
    # Deep enough to keep the cable where it is laid: over half its diameter.
    assert case.Z_FLOOR - case.cable_groove_floor() >= p.ANTENNA_CABLE_OD / 2


def test_cable_groove_lies_under_everything_on_the_board():
    top = case.cable_groove_floor() + p.ANTENNA_CABLE_OD
    *channel, _ = case.antenna_cable_faces()
    for face in channel[2:]:  # the runs and the bay; the plug's pocket and the stub are deeper
        bb = face.bounding_box()
        for x0, x1, y0, y1, h in case.part_boxes("A"):
            if x0 < bb.max.X and x1 > bb.min.X and y0 < bb.max.Y and y1 > bb.min.Y:
                assert case.Z_PCB_F - h - top >= p.PART_CLEARANCE, (x0, y0, h)


def test_antenna_cable_is_long_enough():
    # The cable leaves the antenna's long edge at a point the drawing doesn't
    # give. Laid with that point in the half nearer the spine, the shortest
    # cable (150 - 4 mm) still reaches it along the route.
    route = case.antenna_cable_route()
    length = sum(math.dist(a, b) for a, b in zip(route, route[1:]))
    nominal, tol = p.ANTENNA_CABLE_LENGTH
    assert length + p.ANTENNA_SIZE[0] / 2 <= nominal - tol


def test_spare_cable_has_a_gutter_behind_the_antenna():
    # The cable leaves the antenna's top edge straight into a gutter in the
    # top wall, wide enough to turn and to lay the spare in. Outside the
    # board nothing hangs over it, so it keeps the full floor.
    x0, x1, y0, y1 = case.antenna_pocket()
    g0, g1 = case.antenna_gutter_y()
    assert g1 - g0 >= 6.0
    assert case.TOP - g1 >= p.ANTENNA_GUTTER_WALL - 1e-9
    z = case.Z_FLOOR + 0.3
    for x in (x0 + 1.0, (x0 + x1) / 2, x1 - 1.0):
        for y in (y1 + 0.1, (g0 + g1) / 2, g1 - 0.1):
            assert not inside(tray("A"), x, y, z), (x, y)
            assert not inside(tray("A"), x, y, case.Z_PCB_B - 0.1), (x, y)
        assert inside(tray("A"), x, g1 + 0.1, z)
        assert inside(tray("A"), x, (g0 + g1) / 2 + 2.0, case.Z_FLOOR - 0.1)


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
    # dip-3jm.11: let into Half A's face, on a seat the sheet's thickness down:
    # in whole layers, flush or up to a layer in (dip-3jm.31).
    w = case.window_outline().bounding_box()
    t = case.Z_FACE + p.PRINT_WINDOW_POCKET
    assert case.window_seat_z() == pytest.approx(t)
    cy = (w.min.Y + w.max.Y) / 2
    for x in (w.min.X + 0.1, w.max.X - 0.1):
        assert not inside(tray("A"), x, cy, t - 0.05), x
        assert inside(tray("A"), x, cy, t + 0.05), x
    for y in (w.min.Y + 0.1, w.max.Y - 0.1):
        assert not inside(tray("A"), 40.0, y, t - 0.05), y
    g = case.window_gap()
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
    # pocket. The disc sits flush with the rim (Albert, 2026-11-09), pressed
    # there on its glue, so the pocket is a little deeper than the disc.
    rim = case.Z_RIM
    d, t = p.CLOSURE_MAGNET
    top = rim
    for x, y in case.closure_magnet_centres():
        magnet = case.magnet_solid(x, y, top - t, d, t)
        assert overlap(magnet, tray(half)) < 1e-3
        assert overlap(magnet, bezel(half)) < 1e-3
        assert not inside(bezel(half), x, y, rim - 0.05)
        assert not inside(bezel(half), x, y, top - t - 0.05)  # room for the glue
        assert inside(bezel(half), x, y, top - t - 0.15)  # and a floor close under it


@pytest.mark.parametrize("half", HALVES)
def test_closure_magnet_pockets_keep_a_full_wall_all_round(half):
    # dip-3jm.13: a 0.4 mm skin to the outside broke. MEC-07's wall, three
    # lines of the nozzle, all round each pocket in the bezel and over its
    # whole depth: to the bezel's edges and to the panel and cover pockets.
    r = p.CLOSURE_MAGNET[0] / 2 + p.MAGNET_POCKET_GAP
    rim = case.Z_RIM
    floor = rim - p.MAGNET_GLUE - p.CLOSURE_MAGNET[1]
    for x, y in case.closure_magnet_centres():
        for z in (floor + 0.05, (floor + rim) / 2, rim - 0.05):
            for k in range(36):
                a = 2 * math.pi * k / 36
                for s in (0.05, p.MIN_WALL - 0.02):
                    assert inside(rim_piece(half), x + (r + s) * math.cos(a), y + (r + s) * math.sin(a), z), (x, y, z, k, s)


def test_trigger_magnet_faces_the_hall_sensor():
    x, y = p.HALL_SENSOR_XY
    top = case.trigger_magnet_top_z()
    d, t = p.PRINT_TRIGGER_MAGNET
    magnet = case.magnet_solid(x, y, top - t, d, t)
    assert inside(tray("B"), x, y, top - t - p.FLOOR_MIN)  # a floor under the pocket
    assert overlap(magnet, tray("B")) < 1e-3
    assert inside(tray("B"), x, y, top - t - 0.1)  # it has a floor to sit on
    # The thicker bezels open the gap past the spec's 7.5 to 8.3 mm, so hold
    # the print to the field instead (dip-3jm.17), from two stacked 5 x 2
    # discs since the hinge was raised (dip-3jm.23).
    assert case.hall_gap() > p.HALL_GAP_RANGE[1]
    assert case.hall_field(case.hall_gap(), p.PRINT_TRIGGER_MAGNET) >= p.PRINT_HALL_MARGIN * p.HALL_TRIP_FIELD


def test_hall_field_matches_the_schematic():
    # docs/schematic.md U8: 10 to 13 mT on axis at the 8.3 to 7.5 mm gap.
    assert case.hall_field(8.3) == pytest.approx(10e-3, abs=0.5e-3)
    assert case.hall_field(7.5) == pytest.approx(13e-3, abs=0.5e-3)


def test_no_closure_magnet_near_the_hall_sensor():
    # INP-03: none of Half A's own magnets within 20 mm of the sensor.
    sx, sy = p.HALL_SENSOR_XY
    assert all(math.dist((x, y), (sx, sy)) >= 20 for x, y in case.closure_magnet_centres())


# --------------------------------------------------------------------------
# Fore-edge grip (MEC-20): a chamfer, not a lip
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
def test_outer_face_is_plain_where_the_lip_was(half):
    x = case.fore_face() - p.FACE_CHAMFER - 1.0
    for y in (28.0, 60.0, 91.0):
        assert inside(tray(half), x, y, case.Z_FACE + 0.05), y
    assert x > case.fore_face() - 6.0


@pytest.mark.skipif(p.FRAMED, reason="frame: the leatherette stops inside the raised border (test_case_frame)")
@pytest.mark.parametrize("half", HALVES)
def test_outer_vinyl_reaches_the_fore_chamfer(half):
    # No lip to stop short of: the vinyl runs to the face's flat.
    edge = case.fore_face() - p.FACE_CHAMFER - p.VINYL_EDGE_INSET
    assert case.outer_vinyl_face(half).bounding_box().max.X == pytest.approx(edge, abs=0.01)


# --------------------------------------------------------------------------
# On the bed
# --------------------------------------------------------------------------


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("name", ["tray", "bezel"])
def test_each_piece_prints_as_it_lies_in_the_open_book(half, name):
    # Half A's local frame is mirrored (model.panel_x_to_local): seen from
    # inside, its spine is on the right. Printing the local frame prints its
    # mirror image, which the main board fits only turned end for end.
    # tray-a and tray-b are the pin trays again: the ST-5A hinges have too
    # much torque for the plastic (Albert, 2026-11-19).
    local = tray(half) if name == "tray" else bezel(half)
    flat = case.place_a(local, 180) if half == "A" else local
    printed = build_case.print_piece(half, name)
    shift = flat.bounding_box().min - printed.bounding_box().min
    assert overlap(printed.moved(Location(shift)), flat) == pytest.approx(flat.volume, rel=1e-6)


def test_closed_book_stands_on_the_pin_trays():
    # Albert, 2026-11-19: the print turns on piano wire, so the closed book
    # shows those trays, and no ST-5A end plug.
    book = {solid.label: solid for solid in build_case.closed_book().children}
    assert not [label for label in book if "plug" in label]
    for half in HALVES:
        assert book[f"tray {half}"].volume == pytest.approx(tray(half).volume, rel=1e-6)


@pytest.mark.skipif(p.SMALL_HINGE, reason="small hinge: an ST-5A is wider than the barrel (test_case_small_hinge)")
@pytest.mark.parametrize("half", HALVES)
def test_st5a_trays_are_still_written_beside_the_pin_trays(half):
    names = dict(build_case.tray_pieces(half))
    assert set(names) == {f"tray-{half.lower()}", f"tray-{half.lower()}-st5a"}
    pins, st5a = names[f"tray-{half.lower()}"], names[f"tray-{half.lower()}-st5a"]
    assert pins.volume == pytest.approx(tray(half).volume, rel=1e-6)
    assert st5a.volume == pytest.approx(case.tray(half, st5a=True).volume, rel=1e-6)


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("name", ["tray", "bezel"])
def test_each_piece_meshes_to_a_valid_3mf(half, name):
    # The slicer gets the mesh, not the solid. A face OCCT can't triangulate
    # leaves a hole and lib3mf refuses the piece (dip-3jm.15).
    Mesher().add_shape(build_case.print_piece(half, name), linear_deflection=0.01, angular_deflection=0.1)


# --------------------------------------------------------------------------
# Finish (dip-3jm.31): chamfers, the seam's shadow line, the mark
# --------------------------------------------------------------------------


def edge_points(half):
    """(x, y, inward x, inward y) at the middle of the fore, top and bottom
    edges, clear of every opening, and half way round each fore corner. The
    spine edge is the hinge's."""
    f = case.fore_face()
    d = math.sqrt(0.5)
    rb, rt = case.outer_corner_radii()
    return [
        (f, p.HALF_LENGTH / 2, -1, 0),
        (40.0, case.TOP, 0, -1),
        (40.0, case.BOTTOM, 0, 1),
        (f - rb * (1 - d), case.BOTTOM + rb * (1 - d), -d, d),
        (f - rt * (1 - d), case.TOP - rt * (1 - d), -d, -d),
    ]


@pytest.mark.parametrize("half", HALVES)
def test_outer_face_edges_are_chamfered(half):
    # 45 degrees: a point inside the bevel is cut away, one just past it is
    # solid. The same all round (MEC-20, Albert, 2026-11-14): a wider chamfer
    # along the fore-edge met the rest awkwardly on the end edges.
    c = p.FACE_CHAMFER
    for x, y, dx, dy in edge_points(half):
        a, b = 0.4 * c, 0.6 * c
        assert not inside(tray(half), x + dx * a, y + dy * a, case.Z_OUTER + a), (x, y)
        assert inside(tray(half), x + dx * b, y + dy * b, case.Z_OUTER + b), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_outer_faces_spine_edge_is_rounded(half):
    # Albert, 2026-11-14: a slight round softens where the face meets the
    # hinge. A round, not a chamfer: the point 0.4 in and up stays solid.
    r = p.SPINE_FILLET
    ax, _ = case.hinge_axis()
    # Off the flex span, where the feet stand (dip-3jm.39).
    f0, f1 = case.flex_span()
    for y in (case.BOTTOM + 3.0, 20.0, f0 - 1.0, f1 + 1.0, 60.0, case.TOP - 3.0):
        assert not inside(tray(half), ax + 0.1 * r, y, case.Z_OUTER + 0.1 * r), y
        assert inside(tray(half), ax + 0.4 * r, y, case.Z_OUTER + 0.4 * r), y
        # Above it the stop foot still stands on the axis plane.
        assert inside(tray(half), ax + 0.02, y, case.Z_OUTER + r + 0.1), y


@pytest.mark.parametrize("half", HALVES)
def test_rim_edges_are_chamfered(half):
    c = p.RIM_CHAMFER
    for x, y, dx, dy in edge_points(half):
        a, b = 0.4 * c, 0.6 * c
        assert not inside(rim_piece(half), x + dx * a, y + dy * a, case.Z_RIM - a), (x, y)
        assert inside(rim_piece(half), x + dx * b, y + dy * b, case.Z_RIM - b), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_seam_is_a_shadow_line(half):
    # A V where tray meets bezel, so the joint reads as a line, not a step.
    c = p.SEAM_CHAMFER
    z = case.Z_PCB_B
    for x, y, dx, dy in edge_points(half):
        a, b = 0.4 * c, 0.6 * c
        assert not inside(tray(half), x + dx * a, y + dy * a, z - a), (x, y)
        assert not inside(bezel(half), x + dx * a, y + dy * a, z + a), (x, y)
        assert inside(tray(half), x + dx * b, y + dy * b, z - b), (x, y)
        assert inside(bezel(half), x + dx * b, y + dy * b, z + b), (x, y)


@pytest.mark.parametrize("half", HALVES)
def test_knuckle_ends_are_chamfered(half):
    # Round the top of each knuckle's ends, away from the stop foot.
    ax, az = case.hinge_axis()
    r, c = case.BARREL_R, p.KNUCKLE_END_CHAMFER
    for y0, y1 in case.knuckle_spans(half):
        for y, sign in ((y0, 1), (y1, -1)):
            assert not inside(tray(half), ax, y + sign * 0.4 * c, az + r - 0.4 * c), (y0, y1)
            assert inside(tray(half), ax, y + sign * 0.6 * c, az + r - 0.6 * c), (y0, y1)


def test_reset_pinhole_is_countersunk():
    z, d = case.switch_z(), p.RESET_COUNTERSINK
    hole = p.RESET_HOLE / 2
    off = (hole + d / 2) / 2  # between the hole and the countersink's rim
    assert not inside(tray("A"), p.RESET_X + off, case.BOTTOM + 0.1, z)
    assert inside(tray("A"), p.RESET_X + off, case.BOTTOM + d / 2, z)


def test_mark_is_debossed_in_half_bs_back():
    # dyad.ink, MARK_DEPTH into Half B's outer face, with floor left behind.
    face = case.mark_face()
    depth = p.MARK_DEPTH
    assert face.area > 5.0
    assert overlap(tray("B"), case.slab(face, case.Z_FACE, case.Z_FACE + depth - 0.05)) < 1e-3
    skin = case.slab(face, case.Z_FACE + depth + 0.05, case.Z_FACE + depth + 0.4)
    assert overlap(tray("B"), skin) == pytest.approx(skin.volume, rel=1e-3)
    # Half A's face carries none.
    assert overlap(tray("A"), case.slab(face, case.Z_FACE, case.Z_FACE + depth - 0.05)) > 1.0


def narrowest(region):
    """The width, to 0.02 mm, below which no stretch of region goes: found by
    opening it with wider and wider discs until a stretch drops out."""
    w = 0.2
    while w < 2.0:
        r = w / 2
        left = region.difference(region.buffer(-r, join_style="mitre").buffer(r * 1.03))
        if max((q.area for q in shapely.get_parts(left)), default=0.0) > 1.5 * w * w:
            return w - 0.02
        w += 0.02
    return w


def test_mark_prints_legibly():
    # Audit, 2026-11-13: at 5 mm the letters' strokes thinned to 0.32 mm,
    # under one line, so the slicer would close them. Every stroke is a line
    # wide or more, and the face left between and inside the letters two.
    letters = plan(case.mark_face().faces())
    x0, y0, x1, y1 = letters.bounds
    face = shapely.box(x0 - 2.0, y0 - 2.0, x1 + 2.0, y1 + 2.0).difference(letters)
    assert narrowest(letters) >= p.PRINT_NOZZLE
    assert narrowest(face) >= 2 * p.PRINT_NOZZLE


def test_mark_reads_from_outside():
    # Seen from outside the back, local x runs right to left, so the text is
    # laid mirrored in plan: its first letter, d, is at the high-x end.
    face = case.mark_face()
    bb = face.bounding_box()
    x0, y0 = p.MARK_CENTRE
    assert bb.center().X == pytest.approx(x0, abs=0.5)
    assert bb.center().Y == pytest.approx(y0, abs=1.0)
    d = [f for f in face.faces() if f.bounding_box().max.X > bb.max.X - 0.01]
    assert d and d[0].bounding_box().size.Y > 0.6 * bb.size.Y  # the d's tall stem


def test_back_vinyl_leaves_the_mark_bare():
    window = case.mark_window()
    sheet = case.outer_vinyl_face("B")
    assert (sheet & case.mark_face()).area == pytest.approx(0.0, abs=1e-6)
    assert min(sheet.distance_to(f) for f in case.mark_face().faces()) >= p.MARK_VINYL_GAP - 0.05
    assert window.area < 0.05 * sheet.area


# --------------------------------------------------------------------------
# Cover display guides (Albert, 2026-11-09)
# --------------------------------------------------------------------------


def guide_points():
    """(x, y) on the middle of each guide's run, one per side."""
    d = model.cover_display().bounding_box()
    g, (w, _, _) = p.DISPLAY_GAP, p.DISPLAY_GUIDE
    return [
        ((p.DISPLAY_GUIDE_TOP_FROM + d.max.X) / 2, d.max.Y + g + w / 2),  # top
        (d.max.X + g + w / 2, 80.0),  # fore
        (d.min.X - g - w / 2, 70.0),  # spine
        (27.0, d.min.Y - g - w / 2),  # bottom, spine of the FPC
        (50.0, d.min.Y - g - w / 2),  # bottom, fore of the FPC
    ]


def test_guides_fence_the_cover_display():
    # Low walls on the floor, DISPLAY_GAP off the glass on all four sides,
    # so it drops into place as the sandwich folds in and can't creep.
    w, h, c = p.DISPLAY_GUIDE
    d = model.cover_display().bounding_box()
    top = case.Z_FLOOR + h
    for x, y in guide_points():
        assert inside(tray("A"), x, y, top - c - 0.1), (x, y)
        assert not inside(tray("A"), x, y, top + 0.05), (x, y)
    assert not inside(tray("A"), d.max.X + p.DISPLAY_GAP / 2, 80.0, case.Z_FLOOR + 0.3)


def test_guides_lead_the_display_in():
    # A 45 degree lead-in on each guide's inner top edge catches a display
    # placed up to 1 mm out on its pads and slides it home.
    w, h, c = p.DISPLAY_GUIDE
    d = model.cover_display().bounding_box()
    top = case.Z_FLOOR + h
    inner = d.max.X + p.DISPLAY_GAP
    assert not inside(tray("A"), inner + 0.1, 80.0, top - 0.1)
    assert inside(tray("A"), inner + c + 0.1, 80.0, top - 0.1)
    assert p.DISPLAY_GAP + c >= 1.0
    # The flat top left above the lead-in prints two lines wide: one line
    # alone is a ridge a fingernail breaks (audit, 2026-11-13).
    assert w - c >= p.PRINT_MIN_FEATURE - 1e-9


def test_guides_stay_under_the_board_parts():
    # 0.4 mm, one line, under every part's box over a guide, PART_CLEARANCE round it.
    _, h, _ = p.DISPLAY_GUIDE
    room = case.Z_PCB_F - (case.Z_FLOOR + h)
    k = p.PART_CLEARANCE
    for face in case.display_guide_faces():
        bb = face.bounding_box()
        for x0, x1, y0, y1, height in case.part_boxes("A"):
            if x0 - k < bb.max.X and x1 + k > bb.min.X and y0 - k < bb.max.Y and y1 + k > bb.min.Y:
                assert room - height >= 0.4, (bb.min.X, bb.min.Y, height)


def test_guides_keep_off_the_cable_and_the_fpc():
    guides = case.display_guides()
    for cut in case.antenna_cable_cuts():
        assert overlap(guides, cut) < 1e-3
    assert overlap(guides, case.slab(case.display_fpc_pocket(), case.Z_FLOOR - 1.0, case.Z_PCB_F)) < 1e-3
    assert overlap(guides, model.cover_display()) < 1e-3
