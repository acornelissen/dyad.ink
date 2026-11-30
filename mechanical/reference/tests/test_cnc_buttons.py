"""The M2 CNC case's buttons (INP-01, ERG-01 to 05, MEC-22): the print's
plungers in JLC3DP resin, riding in bores through the aluminium walls, on
a sprue for the order (Albert, 2026-11-29). Centred on the body, each bore
crosses the joint, its lower half in the tray and its upper in the bezel."""

import functools

import pytest
from build123d import Location

import case
import cnc_case
import params as p
from test_cnc_case import inside, overlap

SWITCHES = [(half, name) for half in ("A", "B") for name in p.SWITCHES[half]]


@functools.cache
def tray(half):
    return cnc_case.tray(half)


@functools.cache
def bezel(half):
    return cnc_case.bezel(half)


@functools.cache
def plunger(half, name):
    return cnc_case.plunger(half, name)


def pressed(half, name, depth):
    """The plunger pushed in by depth along its axis."""
    plane, _ = cnc_case.plunger_frame(half, name)
    return cnc_case.plunger_local(half, name).moved(Location(plane) * Location((0, 0, depth)))


@pytest.mark.parametrize("half, name", SWITCHES)
def test_each_plunger_rests_just_off_its_knob(half, name):
    _, depth = cnc_case.plunger_frame(half, name)
    _, _, end = cnc_case.plunger_depths(half, name)
    assert depth - end == pytest.approx(p.CNC_PLUNGER_GAP)
    assert p.CNC_PLUNGER_GAP > 0


@pytest.mark.parametrize("half, name", SWITCHES)
def test_each_plunger_slides_free_in_its_bore(half, name):
    """At rest and pressed past the switch's travel, it meets neither the
    tray nor the bezel."""
    travel = p.CNC_PLUNGER_GAP + p.SWITCH_TRAVEL
    for depth in (0.0, travel):
        moved = pressed(half, name, depth)
        assert overlap(moved, tray(half)) < 1e-4, depth
        assert overlap(moved, bezel(half)) < 1e-4, depth
        assert overlap(moved, case.board_slab(half)) < 1e-4, depth


@pytest.mark.parametrize("half, name", SWITCHES)
def test_each_flange_keeps_its_plunger_in(half, name):
    """Pulled out by 0.1, the flange's taper meets the bore's end."""
    assert overlap(pressed(half, name, -0.1), tray(half)) > 1e-4


@pytest.mark.parametrize("half, name", SWITCHES)
def test_each_cap_stands_proud_even_when_pressed(half, name):
    """ERG-03: proud by CNC_CAP_PROUD at rest, and still proud pressed."""
    travel = p.CNC_PLUNGER_GAP + p.SWITCH_TRAVEL
    assert p.CNC_CAP_PROUD - travel > 0.2


@pytest.mark.parametrize("half, name", SWITCHES)
def test_a_plunger_at_rest_clears_the_parts(half, name):
    assert overlap(plunger(half, name), case.parts_solid(half)) < 1e-4


def test_caps_are_centred_on_the_body():
    """MEC-22: the bores stay centred on the body thickness. The print's sit
    between the face's bevel and the seam (case.cap_centre_z); here that
    would leave 0.3 of floor over the leather recess under the flanges."""
    assert cnc_case.CAP_Z == pytest.approx(cnc_case.Z_RIM / 2)
    for half, name in SWITCHES:
        bb = cnc_case.plunger_section(half, name).bounding_box()
        assert (bb.min.Y + bb.max.Y) / 2 + case.switch_z() == pytest.approx(cnc_case.CAP_Z)


def test_bores_clear_the_face_chamfer_and_keep_mec07_round_them():
    """MEC-22: the fore-edge chamfer does not reach the page bores. Each
    bore crosses the joint, so the tray carries its lower half and the
    bezel its upper, MEC-07 of bezel over it; under each flange's pocket
    MEC-11's floor stands over the recess."""
    g = p.PLUNGER_BORE_GAP
    for half, name in SWITCHES:
        bb = cnc_case.plunger_section(half, name, g).bounding_box()
        lo, hi = bb.min.Y + case.switch_z(), bb.max.Y + case.switch_z()
        assert lo - p.BORE_MOUTH_CHAMFER >= p.FACE_CHAMFER
        assert lo < case.Z_PCB_B < hi, name
        assert cnc_case.Z_BEZEL_TOP - hi >= p.MIN_WALL, name
        flange = cnc_case.plunger_flange_face(half, name, 0.3).bounding_box().min.Y + case.switch_z()
        assert flange >= case.Z_FLOOR, name
        assert case.Z_FLOOR - cnc_case.Z_RECESS >= p.STACK_HALF_A_MODULE["floor"]


@pytest.mark.parametrize("half, name", SWITCHES)
def test_each_bore_is_split_at_the_joint(half, name):
    """Each bore runs in the tray below the board's back face and in the
    bezel above it: the page caps' bodies reach the joint and their gap lies
    above it, MENU's and SELECT's bodies cross it."""
    inside_outline = case.slab(cnc_case.outer_outline(), case.Z_PCB_B, cnc_case.Z_RIM)
    assert overlap(cnc_case.bore_cut(half, name), inside_outline) > 0.5
    assert overlap(cnc_case.bore_cut(half, name), tray(half)) < 1e-4
    assert overlap(cnc_case.bore_cut(half, name), bezel(half)) < 1e-4


def test_page_bores_leave_a_full_wall_between_them():
    for half in ("A", "B"):
        ys = sorted(pos for wall, pos in p.SWITCHES[half].values() if wall == "fore")
        gap = ys[1] - ys[0] - p.PAGE_CAP[0] - 2 * p.PLUNGER_BORE_GAP
        assert gap >= p.MIN_WALL - 1e-9


@pytest.mark.parametrize("half", ["A", "B"])
def test_top_bore_runs_through_the_lip_with_mec07_round_it(half):
    """MENU's or SELECT's switch stands 6 mm in from the top wall; its bore
    runs on through the lip, which keeps MEC-07 beside it, as the print's
    does."""
    name = cnc_case.top_name(half)
    _, pos = p.SWITCHES[half][name]
    g = p.PLUNGER_BORE_GAP
    w, h = p.TOP_CAP
    _, block, _ = cnc_case.plunger_depths(half, name)
    y = cnc_case.TOP_Y + p.CNC_CAP_PROUD - block + 1.0
    z = (cnc_case.CAP_Z - h / 2 - g + case.Z_PCB_B) / 2
    for dx in (-1, 1):
        assert inside(tray(half), pos + dx * (w / 2 + g + p.MIN_WALL - 0.05), y, z)
        assert not inside(tray(half), pos + dx * (w / 2 + g - 0.3), y, z)


def test_top_bores_corners_take_jlccncs_cutter():
    """MENU and SELECT's square bores run through the top wall and the boss,
    so their corners take JLCCNC's radius for that depth, and the caps'
    corners that less the bore's gap; still square, so they cannot turn
    (ERG-03)."""
    r = cnc_case.top_bore_corner()
    assert r >= cnc_case.corner_radius(cnc_case.top_bore_depth()) - 1e-9
    assert cnc_case.top_cap_corner() == pytest.approx(r - p.PLUNGER_BORE_GAP)
    assert cnc_case.top_cap_corner() < min(p.TOP_CAP) / 2 - 0.2


def test_page_bores_take_jlccncs_cutter():
    """The page caps' ends are full round, past the rule for the fore wall."""
    _, block, _ = cnc_case.plunger_depths("A", "L-NEXT")
    depth = block - p.CNC_CAP_PROUD
    assert (p.PAGE_CAP[1] + 2 * p.PLUNGER_BORE_GAP) / 2 >= cnc_case.corner_radius(depth)


@pytest.mark.parametrize("names", [("L-NEXT", "L-PREV", "R-NEXT", "R-PREV"), ("MENU", "SELECT")])
def test_each_button_kind_is_one_part(names):
    halves = {n: h for h in ("A", "B") for n in p.SWITCHES[h]}
    depths = {round(cnc_case.plunger_depths(halves[n], n)[2], 6) for n in names}
    assert len(depths) == 1


@pytest.mark.parametrize("half", ["A", "B"])
def test_fore_edge_has_a_dish_round_the_page_pair(half):
    ys = [pos for wall, pos in p.SWITCHES[half].values() if wall == "fore"]
    mid = sum(ys) / len(ys)
    depth = p.SCALLOP[2]
    z = cnc_case.CAP_Z
    assert not inside(tray(half), cnc_case.FORE - depth + 0.05, mid + p.PAGE_CAP[0] / 2 + 1.5, z)
    assert inside(tray(half), cnc_case.FORE - 0.05, mid + p.SCALLOP[0] / 2 + 1.0, z)


def test_sprue_is_one_part_over_jlc3dps_smallest_with_six_plungers():
    sprue = cnc_case.plunger_sprue()
    assert len(sprue.solids()) == 1
    bb = sprue.bounding_box()
    assert min(bb.size.X, bb.size.Y, bb.size.Z) >= 5.0
    page = cnc_case.plunger_local("A", "L-NEXT").volume
    top = cnc_case.plunger_local("A", "MENU").volume
    d, run = p.SPRUE_GATE
    rail = 6 * p.SPRUE_PITCH * p.SPRUE_RAIL**2 + 6 * 3.1416 * (d / 2) ** 2 * run
    assert sprue.volume == pytest.approx(4 * page + 2 * top + rail, rel=0.02)
