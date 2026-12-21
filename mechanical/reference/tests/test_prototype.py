"""Rev A prototype only. Keep the approved print independent."""

import itertools

import case as c
import params as p
import prototype as proto
import pytest


@pytest.mark.parametrize("half", "AB")
def test_assembly(half):
    parts = proto.parts(half)
    for name, part in parts.items():
        assert part.is_valid and len(part.solids()) == 1, name
    assert parts["back"].bounding_box().size.Y == pytest.approx(129.5)
    assert parts["shell"].bounding_box().max.X == pytest.approx(79.7)
    refs = {"board": c.board_slab(half), "panel": c.panel(half), "glass": proto.glass()}
    if half == "B":
        refs["cell"] = c.cell_solid()
    for (name, a), (other, b) in itertools.combinations((parts | refs).items(), 2):
        assert (a & b).volume < 1e-5, (name, other, (a & b).volume)
    for x, y in proto.bolts():
        assert not parts["shell"].is_inside((x, y, 9.2))
        assert parts["shell"].is_inside((x, y, 9.8))
    for name in p.SWITCHES[half]:
        assert (parts["back"] & c.plunger(half, name)).volume < 1e-5


def test_motion():
    a, b = [proto.parts(h) for h in "AB"]
    for angle in (0, 0.5, 1, 45, 90, 135, 179, 180):
        for name in ("lower", "upper", "shell", "back"):
            moving = c.place_a(a[name], angle)
            for fixed in ("lower", "upper", "shell", "back"):
                assert (moving & b[fixed]).volume < 1e-5, (angle, name, fixed)
    assert max(c.print_flex_path(i / 10) for i in range(1801)) < 27 - p.PRINT_HINGE_FLEX_SLACK


@pytest.mark.parametrize("half", "AB")
def test_rail_slide_and_locks(half):
    from build123d import Location

    parts = proto.parts(half)
    for name, sign in [("lower", -1), ("upper", 1)]:
        rail = parts[name]
        for offset in (0.25, 4, 22, 55):
            moving = rail.moved(Location((0, sign * offset, 0)))
            for fixed in ("shell", "back"):
                assert (parts[fixed] & moving).volume < 1e-5
        y = proto.lock_y(name)
        for obj, x in [(rail, -2), (parts["back"], -0.8)]:
            assert not obj.is_inside((x, y, 3.4))
            assert obj.is_inside((x, y, 4.6))


@pytest.mark.parametrize("half", "AB")
def test_electronics(half):
    from test_case import obstacles

    for name, obj in obstacles(half).items():
        for piece, shape in proto.parts(half).items():
            assert (shape & obj).volume < 1e-3, (name, piece)


def test_print_tolerance():
    error = 2 * 0.15
    assert proto.PLAY > error
    assert proto.MAGNET_SKIN > 0.15


def test_relief_eases_in_and_spares_screw_lands():
    back = proto.parts("B")["back"]
    for start, end in [(18, 34), (59, 67), (78, 104)]:
        assert back.is_inside((75, start + 0.25, 0.4))
        assert not back.is_inside((75, (start + end) / 2, 0.4))
        assert back.is_inside((75, end - 0.25, 0.4))
        assert back.is_inside((75, (start + end) / 2, 0.8))
    for _, y in proto.bolts():
        assert back.is_inside((73, y, 0.2))


def test_shell_rear_entry():
    from build123d import Location

    for half in "AB":
        parts = proto.parts(half)
        for travel in (0.2, 1, 3):
            lift = Location((0, 0, -travel))
            for moving in ("back", "carrier"):
                assert (parts["shell"] & parts[moving].moved(lift)).volume < 1e-5


def test_top_button_keeps_a_radius_after_chamfer(tmp_path):
    import struct

    import build_prototype
    from build123d import export_stl

    path = tmp_path / "top.stl"
    export_stl(build_prototype.plunger_piece("button-top"), path, tolerance=0.01, angular_tolerance=0.1)
    for triangle in struct.iter_unpack("<12fH", path.read_bytes()[84:]):
        assert len({triangle[3:6], triangle[6:9], triangle[9:12]}) == 3


def test_trial_sections_retain_the_whole_pin_and_magnet():
    import build_prototype as build

    for half in "AB":
        cuts = build.trials(half)
        assert all(obj.is_valid and len(obj.solids()) == 1 for obj in cuts.values())
        assert cuts["lower"].bounding_box().size.Y > c.pin_reach()
        sample = cuts["edge"]
        assert sample.is_inside((75, 5.1, c.Z_RIM - 0.2))
        assert not sample.is_inside((75, 5.1, c.Z_RIM - 0.6))
        assert not sample.is_inside((75, 5.1, c.Z_PCB_B + 0.1))


@pytest.mark.parametrize("half", "AB")
def test_reading_face_is_flat(half):
    shell = proto.parts(half)["shell"]
    assert shell.bounding_box().max.Z == pytest.approx(c.Z_RIM)
    for y in (23, 99):
        assert shell.is_inside((74.5, y, c.Z_RIM - 0.15))


def test_wrap_covers_both_faces_and_clears_hardware():
    from shapely.geometry import Point
    from test_leatherette_wrap import plan

    (face,) = proto.wrap().faces()
    assert len(face.inner_wires()) == 2
    for half in "AB":
        cover = proto.skin(half)
        area = plan(cover)
        assert area.contains(Point(7, 70)) and area.contains(Point(69, 70))
        assert all(
            area.contains(Point(x, y))
            and area.boundary.distance(Point(x, y)) >= p.SCREW_HEAD_BORE[0] / 2 + p.LEATHERETTE_REGISTRATION
            for x, y in proto.bolts()
        )
        window = c.window_pocket() if half == "A" else c.mark_face()
        assert area.distance(plan(window)) >= p.LEATHERETTE_REGISTRATION - 0.01
        assert area.within(plan(c.outer_outline(proto.BOTTOM)))
        assert (proto.fitted_skin(half) & proto.parts(half)["back"]).volume < 1e-5
    assert face.area == pytest.approx(sum(proto.skin(h).area for h in "AB") + c.leatherette_wrap_run() * 13.5, abs=0.01)


def test_covered_magnets_match_at_closure():
    from build_prototype import assembly

    a, b = [assembly(h) for h in "AB"]
    for i in range(2):
        m = a[f"magnet{i}"]
        assert (m & a["shell"]).volume < 1e-6
        assert c.place_a(m, 0).distance_to(b[f"magnet{i}"]) == pytest.approx(2.2)


def test_closed_wrap_is_continuous():
    skin = proto.closed_wrap()
    assert skin.is_valid and len(skin.solids()) == 1
    assert skin.bounding_box().size.Z == pytest.approx(23.2)
    for half in "AB":
        for name in ("lower", "upper", "back"):
            obj = proto.parts(half)[name]
            assert (skin & (obj if half == "B" else c.place_a(obj, 0))).volume < 1e-6


def test_close_fit_bridge_preserves_faces_and_clears_rails():
    run = proto.tight_run()
    assert run == pytest.approx(23.5)
    flat = proto.wrap(tight=True)
    assert len(flat.faces()) == 1 and len(flat.faces()[0].inner_wires()) == 2
    assert proto.wrap().area - flat.area == pytest.approx((c.leatherette_wrap_run() - run) * 13.5)
    skin = proto.closed_wrap(tight=True)
    assert skin.is_valid and len(skin.solids()) == 1
    assert skin.bounding_box().min.X > -2.6
    for half in "AB":
        for name in ("lower", "upper", "back"):
            obj = proto.parts(half)[name]
            assert (skin & (obj if half == "B" else c.place_a(obj, 0))).volume < 1e-6
