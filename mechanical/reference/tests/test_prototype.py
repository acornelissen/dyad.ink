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
    gap = 2 * p.PRINT_HINGE_RAISE
    error = 2 * 0.15
    assert proto.PLAY > error
    assert error < proto.KEY_HEIGHT - gap < proto.KEY_DEPTH - error
    assert proto.KEY_PLAY - error > 0.1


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


def test_trial_sections_retain_the_whole_pin_and_keys():
    import build_prototype as build

    for half in "AB":
        cuts = build.trials(half)
        assert all(obj.is_valid and len(obj.solids()) == 1 for obj in cuts.values())
        assert cuts["lower"].bounding_box().size.Y > c.pin_reach()
        y = proto.KEY_Y[0]
        assert cuts["key"].is_inside((proto.KEY_X, y, c.Z_RIM + 0.5)) == (half == "A")
        if half == "B":
            assert not cuts["key"].is_inside((proto.KEY_X, y, c.Z_RIM - 0.5))
