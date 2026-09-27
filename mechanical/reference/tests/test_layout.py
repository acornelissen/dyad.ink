"""Where things sit inside each half.

Local frame of a half: x from the spine, y up from the bottom edge, z from
the outer face towards the inner cover. Half A's panel is seen mirrored in
this frame, because Half A's inside faces the other way when the book is
closed.
"""

import pytest

import model
import params as p

HALVES = ["A", "B"]

# Floating point noise in the kernel; far below any machining tolerance.
EPS = 1e-9


def size(shape):
    bb = shape.bounding_box()
    return (bb.size.X, bb.size.Y, bb.size.Z)


def test_half_body_is_the_phy01_outline_at_stack_thickness():
    assert size(model.half_body()) == pytest.approx(
        (p.HALF_WIDTH, p.HALF_LENGTH, model.half_body_thickness())
    )


@pytest.mark.parametrize("half", HALVES)
def test_panel_at_max_tolerance_leaves_mec07_walls(half):
    bb = model.panel(half).bounding_box()
    assert bb.min.X - p.PANEL_WIDTH_TOL >= p.MIN_WALL  # MEC-07, spine side
    assert bb.max.X + p.PANEL_WIDTH_TOL <= p.HALF_WIDTH - p.MIN_WALL  # fore-edge
    assert bb.max.Y + p.PANEL_LENGTH_TOL <= p.HALF_LENGTH - p.MIN_WALL  # top


@pytest.mark.parametrize("half", HALVES)
def test_panel_is_the_confirmed_outline(half):
    # README panel table: EPD outline 62.37 x 105.33, thickness 1.8.
    assert size(model.panel(half)) == pytest.approx((62.37, 105.33, 1.8))


@pytest.mark.parametrize("half", HALVES)
def test_panel_sits_at_its_stack_height(half):
    # Spec 3.3, outer face upwards: 1.6 outer + 4.0 electronics or cell
    # + 0.3 clearance puts the panel's back at 5.9 mm in both halves.
    bb = model.panel(half).bounding_box()
    assert bb.min.Z == pytest.approx(5.9)
    assert bb.max.Z == pytest.approx(7.7)


@pytest.mark.parametrize("half", HALVES)
def test_fpc_fold_zones_hold_the_bend_radius(half):
    # MEC-06: the fold below the FPC edge is at least radius plus FPC deep,
    # and a 180 degree fold is twice that tall.
    reach = p.FPC_BEND_RADIUS + p.FPC_THICKNESS
    for zone in model.fpc_fold_zones(half):
        _, depth, height = size(zone)
        assert depth >= reach - EPS
        assert height >= 2 * reach - EPS


@pytest.mark.parametrize("half", HALVES)
def test_fpc_fold_zones_are_inside_the_walls(half):
    outer = p.STACK_HALF_A_MODULE["floor"] + p.STACK_HALF_A_MODULE["leather recess"]
    for zone in model.fpc_fold_zones(half):
        bb = zone.bounding_box()
        assert bb.min.Y >= p.MIN_WALL  # MEC-07
        assert bb.min.Z >= outer  # above the floor, 3.3


def test_fpc_fold_zones_are_under_the_fpcs_seen_from_inside():
    # README panel table, x from the glass's left edge in the front view.
    # Half B opens on the right, so its spine is on the left of that view;
    # Half A opens on the left, so its spine is on the right.
    m = p.PANEL_HINGE_MARGIN
    w = p.PANEL_WIDTH
    spans = {
        "B": [(m + 17.83, m + 41.34), (m + 10.00, m + 13.50)],
        "A": [(m + w - 41.34, m + w - 17.83), (m + w - 13.50, m + w - 10.00)],
    }
    for half, expected in spans.items():
        got = []
        for zone in model.fpc_fold_zones(half):
            got += [zone.bounding_box().min.X, zone.bounding_box().max.X]
        # approx compares flat sequences only.
        assert got == pytest.approx([v for span in expected for v in span])


def test_fpc_fold_zones_start_at_the_glass_edge():
    # README panel table: the bending area is immediately below the glass.
    for half in HALVES:
        glass_bottom = model.panel(half).bounding_box().min.Y
        for zone in model.fpc_fold_zones(half):
            assert zone.bounding_box().max.Y == pytest.approx(glass_bottom)


def test_cover_display_is_centred_across_half_a_outer_face():
    # 3.1 (v0.29): centred across the outer face. DSP-05: 47.02 x 76.00 x 0.705.
    display = model.cover_display()
    assert size(display) == pytest.approx((47.02, 76.00, 0.705))
    assert display.bounding_box().center().X == pytest.approx(p.HALF_WIDTH / 2)


def test_cover_display_leaves_the_bottom_strip():
    # 3.1 (v0.29) and the 3.3 layout rule: about 30 mm below the display for
    # the module, USB-C, microSD and inductors.
    assert model.cover_display().bounding_box().min.Y == pytest.approx(30.0)


def test_cover_display_clears_the_antenna_window():
    # 3.1 (v0.29) and MCU-03: the display's top edge at least 10 mm from the
    # antenna window in Half A's top edge.
    top = model.cover_display().bounding_box().max.Y
    assert p.HALF_LENGTH - top >= 10.0


def test_cover_display_sits_behind_a_flush_window():
    # MEC-13: window flush with the case. 3.3: 0.7 window, then 0.3 tape.
    assert model.cover_display().bounding_box().min.Z == pytest.approx(1.0)


def test_margin_beside_the_window_takes_lip_and_leather():
    # MEC-21: the lip sits in the margin beside the window, with at least
    # 6 mm of leather between them. MEC-14: leather aperture up to 0.5 mm
    # clear of the window.
    margin = (p.HALF_WIDTH - p.COVER_DISPLAY_WIDTH) / 2
    assert margin >= p.LIP_WIDTH + 6.0 + 0.5


def test_lip_runs_the_full_fore_edge_on_the_outer_face():
    # MEC-20: 1.2 mm high, 6 mm wide, full edge length, on the outer face.
    bb = model.lip().bounding_box()
    assert (bb.min.X, bb.max.X) == pytest.approx((p.HALF_WIDTH - 6.0, p.HALF_WIDTH))
    assert (bb.min.Y, bb.max.Y) == pytest.approx((0.0, p.HALF_LENGTH))
    assert (bb.min.Z, bb.max.Z) == pytest.approx((-1.2, 0.0))


def test_antenna_window_is_in_half_a_top_edge():
    # MCU-03: at least 25 x 8 mm. MEC-03: part of Half A's top edge.
    bb = model.antenna_window().bounding_box()
    assert bb.size.X >= 25.0
    assert bb.size.Z >= 8.0
    assert bb.max.Y == pytest.approx(p.HALF_LENGTH)
    assert bb.min.Z >= 0.0
    assert bb.max.Z <= model.half_body_thickness()


def test_closed_envelope_is_both_halves_both_lips_and_the_barrel():
    # PHY-01 outline plus the spine barrel standing proud of it (MEC-04,
    # 2026-09-27); PHY-02 thickness over the lips (MEC-20).
    expected_z = model.closed_body_thickness() + 2 * p.LIP_HEIGHT
    assert size(model.envelope()) == pytest.approx(
        (model.closed_width(), p.HALF_LENGTH, expected_z)
    )
