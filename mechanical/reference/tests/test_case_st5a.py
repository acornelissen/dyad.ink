"""The Rev A print case on Southco ST-5A-10S hinges, a variant of the pin hinge.

Only the trays change. Each end is a short lug of Half A and a knuckle of
Half B, one split per end; the hinge goes in from the outer end and is
pressed in (Albert, 2026-11-13; bonded with epoxy before that).
"""

import functools
import math

import pytest
from build123d import Axis, Edge, Vector

import build_case
import case
import params as p
import test_case

HALVES = ["A", "B"]
C = p.CNC_HINGE_CARTRIDGE
Q = p.PRINT_ST5A
AX, AZ = case.hinge_axis()
AS_PRINTED = 0.3  # diametral: FDM holes come out undersize


@functools.cache
def tray(half):
    return case.tray(half, st5a=True)


def overlap(a, b):
    common = a & b
    return sum(s.volume for s in common.solids())


def inside(shape, x, y, z):
    return shape.is_inside(Vector(x, y, z))


def spans():
    return case.st5a_layout()


def lug_ends():
    return [k for k in spans() if k[3] == "lug"]


def pockets():
    return [k for k in spans() if k[3] == "pocket"]


def along(angle, r):
    a = math.radians(angle)
    return AX + r * math.cos(a), AZ + r * math.sin(a)


def bore_of(kind):
    return along(case.st5a_key_angle(kind), C["axis_offset"])


@pytest.mark.parametrize("half", HALVES)
def test_tray_prints_as_one_solid(half):
    assert len(tray(half).solids()) == 1


def test_each_end_has_one_split():
    assert len(lug_ends()) == 2 and len(pockets()) == 2
    assert all(k[0] == "A" for k in lug_ends()) and all(k[0] == "B" for k in pockets())


def test_lugs_are_the_adapters_pocket_and_the_end_plug():
    # Albert, 2026-11-17: the 4.15 mm lug broke too easily, so the hinge sits
    # PRINT_ST5A["plug"] deeper and a printed plug closes the lug's outer end.
    # mjf: unchanged, the lug is the adapter's pocket alone.
    for _, y0, y1, _ in lug_ends():
        assert y1 - y0 == pytest.approx(C["adapter_depth_max"] + Q["plug"])
    if not p.SERVICE:
        assert Q["plug"] == pytest.approx(3.0)


def cartridge_outer_ends():
    """y of each cartridge's outer end, its housing bottomed in Half B's
    blind pocket, with the lug's outer face and the plug's inner face."""
    out = []
    for (_, l0, l1, _), (_, k0, k1, _) in zip(lug_ends(), pockets()):  # bottom end, then top
        if l0 < k0:  # bottom end: the hinge goes in along +y
            out.append((k0 + C["housing_depth_max"] - C["length"], l0, l0 + Q["plug"], +1))
        else:
            out.append((k1 - C["housing_depth_max"] + C["length"], l1, l1 - Q["plug"], -1))
    return out


@pytest.mark.skipif(p.SERVICE, reason="mjf and sla: no end plug")
def test_adapter_stops_short_of_the_plug():
    # Pressing the plug home never pushes on the hinge, and the adapter
    # stays wholly in the lug, past the plug.
    for end, face, plug_face, inward in cartridge_outer_ends():
        short = (end - plug_face) * inward
        assert 0.05 <= short <= 0.3, short
        assert (end - face) * inward > Q["plug"]


@pytest.mark.skipif(p.SERVICE, reason="mjf and sla: no end plug")
def test_plug_closes_each_lug_flush():
    plug = case.st5a_plug()
    assert len(plug.solids()) == 1
    for end, face, plug_face, inward in cartridge_outer_ends():
        placed = case.st5a_plug_at(face, inward)
        # It fills the lug's bore and slot over its length, out to the
        # barrel, and stands neither proud nor into the tray.
        lo, hi = sorted((face, plug_face))
        hole = case.st5a_pocket("lug", lo, hi) & case.knuckle(*sorted((face, face + inward * (C["adapter_depth_max"] + Q["plug"]))))
        assert overlap(placed, tray("A")) < 1e-3
        assert placed.volume == pytest.approx(hole.volume, rel=0.02)
        bb = placed.bounding_box()
        assert (bb.min.Y, bb.max.Y) == pytest.approx((lo, hi), abs=1e-6)


@pytest.mark.skipif(p.SERVICE, reason="mjf and sla: no end plug")
def test_plug_presses_in_as_the_cartridge_does():
    # The bore is drilled to the cartridge body and the slot prints snug on
    # its key; the plug's body and key are the cartridge's, so it fits alike.
    assert Q["plug_body"] == pytest.approx(C["body"])
    assert Q["plug_key"] == pytest.approx(C["key"])


@pytest.mark.skipif(p.SERVICE, reason="mjf and sla: no end plug")
def test_plug_prints_on_its_outer_face():
    piece = build_case.plug_piece()
    assert len(piece.solids()) == 1
    bb = piece.bounding_box()
    assert bb.min.Z == pytest.approx(0.0, abs=1e-6)
    assert bb.max.Z == pytest.approx(Q["plug"], abs=1e-6)
    # Its largest flat face lies on the bed.
    lowest = max(piece.faces().group_by(Axis.Z)[0], key=lambda f: f.area)
    assert lowest.area > 0.9 * piece.volume / Q["plug"]


def test_knuckle_holds_the_housing_pocket_with_a_wall_behind_it():
    for _, y0, y1, _ in pockets():
        assert y1 - y0 >= C["housing_depth_max"] + 1.2


def test_joints_take_what_the_cartridge_stands_proud():
    proud = (C["adapter"] - C["adapter_depth_max"]) + (C["housing"] - C["housing_depth_max"])
    assert p.KNUCKLE_GAP >= proud


def test_knuckles_stay_clear_of_the_flex_span():
    f0, f1 = case.flex_span()
    for _, y0, y1, _ in spans():
        assert y1 <= f0 + 1e-6 or y0 >= f1 - 1e-6


def test_pocket_grips_the_cartridge():
    # Albert, 2026-11-13: pressed in, not bonded, so the pocket no longer
    # clears the cartridge. The bore is the body's own diameter: it prints
    # tight, and a drill of that size opens it, as with the pins. The key
    # slot is a little over the key, so as printed it is snug and the key
    # carries the torque with no play. The slot's end still clears the tip.
    assert Q["bore"] == pytest.approx(C["body"])
    assert 0.0 < Q["key_width"] - C["key"] <= 0.15
    assert Q["pocket_reach"] - AS_PRINTED / 2 > C["key_tip"]


def root_fillet_points(kind, beyond):
    """(x, z) each side of the key, on the bisector of the fillet where the
    key meets the body (Southco's STEP model: R1.0), beyond the cartridge's
    surface by `beyond`: negative is inside the cartridge."""
    rb, k, rf = C["body"] / 2, C["key"] / 2, C["key_root_radius"]
    # In the bore's frame, u along the key: the fillet's centre, and the
    # corner where the body's circle meets the key's flank.
    fu, fv = math.sqrt((rb + rf) ** 2 - (k + rf) ** 2), k + rf
    au, av = math.sqrt(rb**2 - k**2), k
    d = math.hypot(au - fu, av - fv)
    u, v = fu + (au - fu) / d * (rf - beyond), fv + (av - fv) / d * (rf - beyond)
    a = math.radians(case.st5a_key_angle(kind))
    x0, z0 = bore_of(kind)
    return [(x0 + u * math.cos(a) - s * v * math.sin(a), z0 + u * math.sin(a) + s * v * math.cos(a)) for s in (-1, 1)]


def test_pocket_clears_the_keys_root_fillets():
    # The key meets the body in two R1.0 fillets, which a plain bore and
    # slot meeting in a sharp corner would foul. Each pocket's corners are
    # rounded off past them.
    for half, ends, kind in (("A", lug_ends(), "lug"), ("B", pockets(), "pocket")):
        for _, y0, y1, _ in ends:
            y = (y0 + y1) / 2 if kind == "lug" else (y0 + 2.0 if y0 < 60 else y1 - 2.0)
            for beyond in (-0.02, 0.05):
                for x, z in root_fillet_points(kind, beyond):
                    assert not inside(tray(half), x, y, z), (half, kind, beyond)


def test_lug_is_bored_through():
    x, z = bore_of("lug")
    for _, y0, y1, _ in lug_ends():
        assert not inside(tray("A"), x, (y0 + y1) / 2, z)


def test_lug_key_slot_breaks_out_rather_than_leave_a_thin_wall():
    x, z = along(case.st5a_key_angle("lug"), p.HINGE_BARREL_DIAMETER / 2 - 0.1)
    for _, y0, y1, _ in lug_ends():
        assert not inside(tray("A"), x, (y0 + y1) / 2, z)


def test_pockets_are_blind_at_the_drawings_depth():
    x, z = bore_of("pocket")
    for _, y0, y1, _ in pockets():
        lower = y0 < 60
        open_y = y0 + 1.0 if lower else y1 - 1.0
        solid_y = y0 + C["housing_depth_max"] + 0.5 if lower else y1 - C["housing_depth_max"] - 0.5
        assert not inside(tray("B"), x, open_y, z)
        assert inside(tray("B"), x, solid_y, z)


def test_pocket_key_points_into_the_web():
    x, z = along(case.st5a_key_angle("pocket"), C["axis_offset"] + Q["pocket_reach"] + 0.8)
    _, y0, y1, _ = pockets()[0]
    assert inside(tray("B"), x, y0 + 3.0, z)


def neck_is_whole(y):
    """Whether the layer where Half B's barrel leaves its tray, 0.5 mm above
    the key slot's tip, is solid from the stop foot's face to the spine edge
    at y, with no key slot through it."""
    z = along(case.st5a_key_angle("pocket"), C["axis_offset"] + Q["pocket_reach"])[1] + 0.5
    cut = tray("B") & Edge.make_line((AX, y, z), (0.0, y, z))
    return sum(e.length for e in cut.edges()) == pytest.approx(-AX, abs=0.01)


def test_pocket_knuckle_stands_on_more_whole_neck_than_slotted():
    # dip-3jm.37: the key slot points down into the 3.3 mm neck between the
    # barrel and the tray, and splits it for the pocket's whole depth. At 9
    # mm long the knuckle had 1.55 mm of whole neck, and both snapped off
    # there the first time the book was opened and closed (Albert,
    # 2026-11-19). The knuckle runs on past the pocket's blind end, so more
    # of it stands on a whole neck than on a split one.
    step = 0.25
    for _, y0, y1, _ in pockets():
        ys = [y0 + step * (i + 0.5) for i in range(round((y1 - y0) / step))]
        whole = step * sum(neck_is_whole(y) for y in ys)
        assert whole >= C["housing_depth_max"], (y0, whole)
        # The slot does split the neck, so this test is looking at it.
        assert not neck_is_whole(y0 + 2.0 if y0 < 60 else y1 - 2.0)


def test_keys_line_up_with_the_book_closed():
    assert case.st5a_key_angle("lug") == -case.st5a_key_angle("pocket")


def test_pin_bores_are_gone():
    # On the axis in Half A's middle knuckles, where the pin variant bores
    # them (since the longer lugs, 2026-11-17, its pins' ends lie in Half B).
    for owner, y0, y1, kind in spans():
        if kind == "middle":
            for y in (y0 + 0.5, y1 - 0.5):
                assert inside(tray("A"), AX, y, AZ), y


@pytest.mark.parametrize("angle", [0, 45, 90, 135, 180])
def test_halves_clear_each_other_through_the_opening(angle):
    assert overlap(case.place_a(tray("A"), angle), tray("B")) < 1e-3


def test_feet_stop_the_book_flat():
    assert overlap(case.place_a(tray("A"), 182), tray("B")) > 0.01


@pytest.mark.parametrize("half", HALVES)
def test_only_the_hinge_changes(half):
    """Against the board it matches the pin version, and it stays clear of
    the panel."""
    board = case.slab(case.board_local(half), case.Z_PCB_F + p.BOARD_PRELOAD, case.Z_PCB_B)
    assert overlap(tray(half), board) == pytest.approx(overlap(case.tray(half), board), abs=1e-3)
    assert overlap(tray(half), case.panel_worst_case(half)) < 1e-3


@pytest.mark.parametrize("half", HALVES)
def test_tray_goes_on_the_bed_in_one_piece(half):
    piece = build_case.print_piece(half, "tray", st5a=True)
    assert piece.bounding_box().min.Z == pytest.approx(0.0, abs=1e-6)


# --------------------------------------------------------------------------
# Fitting: the sandwich swings in past the barrels, as with the pin trays
# --------------------------------------------------------------------------


@functools.cache
def open_flat(half):
    shape = tray(half)
    for name in p.SWITCHES[half]:
        shape += case.plunger(half, name)
    return case.place_a(shape, 180) if half == "A" else shape


@pytest.mark.parametrize("half", HALVES)
@pytest.mark.parametrize("angle", [1, 3, 8, 20, 60])
def test_sandwich_swings_in_past_both_st5a_trays(half, angle):
    moving = test_case.swung(test_case.sandwich(half), half, angle)
    for which in HALVES:
        assert overlap(moving, open_flat(which)) < 1e-3, which
