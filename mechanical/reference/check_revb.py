"""Geometric gates for the rear-loaded prototype. Run with DYADINK_REV=B."""

import json
from itertools import combinations

import numpy as np
from build123d import Axis, Plane

import revb_case as c


def check_overlap(name, a, b):
    if not a.bounding_box().overlaps(b.bounding_box()):
        return
    common = a & b
    if common and common.volume > 1e-5:
        errors.append((name, round(common.volume, 4), str(common.bounding_box())))
        print(errors[-1], flush=True)


def fit(h):
    group = c.parts(h)
    # Press fit intentionally interferes in A. Check running fit in B.
    for (n, a), (m, b) in combinations(group.items(), 2):
        if {n, m} in (
            {"inserts", "carrier"},
            {"lcd_screws", "shell"},
            {"inserts", "keepers"},
            {"retainer_screws", "carrier"},
        ):
            continue  # Thread-forming screws and insert knurls displace pilot walls.
        check_overlap(h + " " + n + " " + m, a, b)
    components = json.loads((c.HERE / "revb_parts.json").read_text())[h]
    for row in components:
        x, X, y, Y, height = row
        x, X = sorted([c.local(h, x), c.local(h, X)])
        b = c.box(
            x - 0.3,
            X + 0.3,
            y + c.DY - 0.3,
            Y + c.DY + 0.3,
            c.BOARD - height - 0.15,
            c.BOARD,
        )
        for name in (
            "shell",
            "carrier",
            "cell",
            "buttons",
            "lcd",
            "mask",
            "tabs",
            "lcd_screws",
        ):
            if name in group:
                check_overlap(f"{h} {name} {row}", group[name], b)
    print(h, len(components), "component envelopes checked", flush=True)
    return group


def closed_field():
    """Off-axis axial field of two charged disc faces, uniform magnetization.
    Integrate over radius and angle. Bound U8's sensing plane by its package.
    """
    sx, sy = c.positions("A")["U8"]
    offset = np.hypot(c.TRIGGER[0] - sx, c.TRIGGER[1] - sy)
    r = (np.arange(250) + 0.5) * 0.01
    cos = np.cos(np.deg2rad(np.arange(360)))
    d2 = r[:, None] ** 2 + offset**2 - 2 * offset * np.outer(r, cos)

    def field(z):
        return (
            0.5
            * c.p.TRIGGER_MAGNET_BR
            * 0.01
            * (z * r[:, None] / (d2 + z * z) ** 1.5).mean(axis=1).sum()
        )

    g = 2 * c.AZ - 9.1 - c.BOARD
    return min(field(z) - field(z + 2) for z in np.linspace(g, g + 1.2, 25))


def motion(a, b):
    # Outside the barrels, each body lies within x>=AX, z<=AZ.
    # Their bisector separates the two quadrants through every pose.
    # The rotating barrel is invariant about Y. Verify complementary spans
    # and sample the actual solids too, including both limiting contacts.
    gaps = [max(i - l, k - j) for i, j in c.knuckles("A") for k, l in c.knuckles("B")]
    assert min(gaps) >= 0.3 - 1e-6
    axis = Axis((c.AX, 0, c.AZ), (0, 1, 0))
    base = Plane((0, 0, c.AZ), z_dir=(0, 0, 1))
    for angle in (0, 1, 45, 90, 135, 179, 180):
        for left in ("shell", "carrier"):
            for right in ("shell", "carrier"):
                moving = b[right].mirror(base).rotate(axis, -angle)
                check_overlap(f"{left} vs {right} {angle}", a[left], moving)
    # Projection of each solid quadrant on the normal to its bisector.
    t = np.deg2rad(np.arange(1801) / 20)
    for h, parts in zip("AB", (a, b)):
        for name, part in parts.items():
            if name == "pins":
                continue
            # Only circular knuckle sections may extend above the split.
            if name == "shell":
                for y, Y in c.knuckles(h):
                    part = part.cut(c.rod(2.5001, y - 0.001, Y + 0.001))
            bb = part.bounding_box()
            assert (
                np.min((bb.min.X - c.AX) * np.sin(t) + (c.AZ - bb.max.Z) * np.cos(t))
                > -1e-5
            ), (h, name, bb)
    assert abs(a["carrier"].distance_to(b["carrier"].mirror(base))) < 1e-6
    assert abs(a["page"].distance_to(b["page"].mirror(base)) - 1.0) < 1e-5
    print(
        "Hinge: 1801 positions, seven CAD poses, 0.30 axial play, glass gap 1.00 mm",
        flush=True,
    )


def check_joints(h, parts):
    """Verify contact on either side of each seat, including the narrow ears."""

    def bears(lower, upper, x, y, z):
        for name, shift in ((lower, -0.025), (upper, 0.025)):
            assert parts[name].is_inside((x, y, z + shift)), (h, name, x, y, z)

    carrier = parts["carrier"]
    pcb = parts["board"]
    assert parts["case_screws"].distance_to(pcb) >= 0.3
    assert abs(carrier.distance_to(pcb) - 0.2) < 1e-5
    assert carrier.distance_to(parts["nuts"]) >= 0.14
    assert len(c.holes(h)) == 3
    for x, y in c.holes(h):
        for offset in (-1.5, 1.5):
            bears("shell", "board", x + offset, y, 5.6)
            bears("board", "nuts", x + offset, y, 6.4)
            bears("pcb_screws", "shell", x + offset, y, 2.2)
        check_overlap("nut roof", c.nut(x, y, 4, 8, 8.59), carrier)
        check_overlap("screw tip", c.disk(x, y, 1, 8.2, 8.59), carrier)
        # The 4.30 AF pocket restricts rotation of a 4.00 AF nut.
        assert (
            c.nut(x, y, 4, 6.4, 8)
            .rotate(Axis((x, y, 0), (0, 0, 1)), 30)
            .intersect(carrier)
        )
    for x, y in c.SCREWS:
        for dy in (-2.4, 2.4):
            bears("shell", "keepers" if x == 8 else "carrier", x, y + dy, 3.45)
        bears("case_screws", "shell", x + 1.5, y, 1.8)
    for y in c.EARS:
        for dy in (-2, 2):
            bears("shell", "carrier", c.SPINE_X, y + dy, 5.6)
        # No new ear in either pin path or in the flexible bridge.
        assert 17 < y - 3.75 and y + 3.75 < c.L - 17
        assert y + 3.75 < c.TAB[0] or y - 3.75 > c.TAB[1]
    stops = sorted([2.7, *c.EARS, c.L - 2.7])
    assert max(np.diff(stops)) <= 38
    for x in (0.9, c.W - 0.6):
        bears("shell", "carrier", x, 76, c.SEAM + c.LIP)
    print(h, "separate clamp seats verified, 0.20 PCB gap, 38 mm max spine spacing")


def check_glass(h, parts):
    frame = parts["carrier"]
    clips = parts["keepers"]
    panel = parts["panel"]
    glass = parts["page"]
    backer = parts["backer"]
    assert len(clips.solids()) == 4
    assert len(backer.solids()) == 1
    assert abs(glass.distance_to(clips) - 0.10) < 1e-5
    assert abs(glass.distance_to(panel) - 0.60) < 1e-5
    assert abs(backer.distance_to(clips) - 0.10) < 1e-5
    assert abs(backer.distance_to(parts["board"]) - 0.20) < 1e-5
    # Unobstructed path from behind, before the clips, nuts and magnets go in.
    gauge = c.slab(c.rounded(c.CX, c.CY, 65.2, 117.2, 1), 0, c.GLASS_FRONT)
    check_overlap(h + " glass insertion", gauge, frame)
    assert "spacer" not in parts
    # Full translation of the largest panel from the cable end into the tray.
    wmax = c.p.PANEL_WIDTH + c.p.PANEL_WIDTH_TOL
    ymax = c.PY + c.p.PANEL_LENGTH + c.p.PANEL_LENGTH_TOL
    slide = c.box(
        c.CX - wmax / 2,
        c.CX + wmax / 2,
        -110,
        ymax,
        7.2,
        7.2 + c.p.PANEL_THICKNESS + c.p.PANEL_THICKNESS_TOL,
    )
    check_overlap(h + " panel insertion", slide, backer)
    assert abs(glass.distance_to(backer)) < 1e-5
    # After assembly the two cable-end stops block withdrawal. Test the
    # panel against them at both limits of its vertical play.
    for z in (0, 0.2):
        for x, y in c.CORNERS:
            if y < c.CY:
                assert (c.at(panel, y=-0.4, z=z) & c.keeper(x, y)).volume > 0.1
    assert (c.at(panel, z=0.21) & backer).volume > 1
    assert (c.at(panel, y=0.42) & backer).volume > 1
    assert abs(c.at(panel, z=0.20).distance_to(glass) - 0.4) < 1e-5
    print(h, "62.52 x 105.53 x 1.90 slide gauge and cable-end stops checked")
    for x in (5.8, 66.7):
        for y in (16, 76, 109):
            assert backer.is_inside((x, y, 9.21)) and backer.is_inside((x, y, 9.59))
            assert not backer.is_inside((x, y, 9.15))
    for name in ("backer", "panel"):
        assert (parts[name] - gauge).volume < 1e-5
    x, y = c.p.PANEL_ACTIVE_FROM
    w, l = c.p.PANEL_ACTIVE_AREA
    start = c.PX + (x if h == "B" else c.p.PANEL_WIDTH - x - w)
    view = c.box(
        start - 0.5, start + w + 0.5, c.PY + y - 0.5, c.PY + y + l + 0.5, 9.0, 11
    )
    for name in ("carrier", "keepers", "backer"):
        check_overlap(h + " active area " + name, view, parts[name])
    # Straight driver access and intentional thread-forming interference only.
    for x, y in c.CORNERS:
        tool = c.disk(x, y, 1.5, -1, 6.65)
        for name in ("carrier", "keepers", "backer", "panel", "page"):
            check_overlap(h + " driver " + name, tool, parts[name])
        screw = c.keeper_screw(x, y)
        thread = c.disk(x, y, 0.8, 7.8, 9.75)
        check_overlap(h + " outside pilot", screw - thread, frame)
        assert (
            abs((thread & frame).volume - np.pi * (0.8**2 - c.PILOT**2) * 1.95) < 1e-5
        )
        # Check plastic on each side of the shoulder, clear of the head and pilot.
        for dy in (-1.8, 1.8):
            assert clips.is_inside((x, y + dy, 7.78))
            assert frame.is_inside((x, y + dy, 7.82))
        assert frame.is_inside((x, y, 10.05))
        clip = c.keeper(x, y)
        assert abs(clip.distance_to(glass) - 0.10) < 1e-5
        assert (c.at(clip, z=0.15) & glass).volume > 0.2
        assert (c.at(backer, z=-0.15) & clip).volume > 0.1
        for dz in (-3, -1.5, -0.5, -0.1):
            for name in ("carrier", "backer", "panel", "page"):
                check_overlap(
                    h + " keeper insertion " + name, c.at(clip, z=dz), parts[name]
                )
    print(
        h,
        "rear glass gauge, four stops, backer tabs, pilots and driver access OK",
        flush=True,
    )


def services(a, b):
    # The mated battery plug is absent from the board STEP. Use the
    # specified 5 x 7 plug in the cutout, through the full component height.
    x, X, y = c.p.J4_NOTCH
    plug = c.box(
        x + 0.25, X - 0.25, y + c.DY + 0.5, y + c.DY + 7.5, 2.22, c.BOARD + 0.8
    )
    for n in ("board", "shell", "carrier", "cell"):
        check_overlap("B J4 " + n, plug, b[n])
    for h, parts in zip("AB", (a, b)):
        check_joints(h, parts)
        check_glass(h, parts)
        for ref, xy in c.positions(h).items():
            if ref.startswith("L"):
                assert min(np.linalg.norm(np.subtract(xy, m)) for m in c.CLOSURE) > 15
        for left, right in c.tails(h):
            zone = c.box(left + 0.5, right - 0.5, 3.95, c.PY, 5.0, 9.2)
            for n in (
                "board",
                "carrier",
                "shell",
                "keepers",
                "backer",
                "retainer_screws",
            ):
                check_overlap(h + " FPC " + n, zone, parts[n])
    # Component boxes stop at the lead plane. Check the full ring through
    # both prints and the board, including the inferred shoulder offset.
    x, y = c.positions("A")["J1"]
    face = y - 3.30 - c.p.USB_FACE_REACH
    ring = c.box(
        x - 5.02, x + 5.02, face + 0.5, face + 1.5, c.BOARD - 3.26, c.BOARD + 1.30
    )
    plug = c.box(x - 7, x + 7, -3, face - 0.6, c.BOARD - 4.63, c.BOARD + 2.67)
    for name in ("shell", "carrier", "board", "keepers", "backer", "retainer_screws"):
        gap = ring.distance_to(a[name])
        spare = plug.distance_to(a[name])
        print(f"J1 to {name}: ring {gap:.2f} mm, plug {spare:.2f} mm")
        assert gap >= 0.40 - 1e-6 and spare >= 0.15 - 1e-6
    # Fit gauges for the plug neck, card and two tweezer tips.
    for gauge in (
        c.box(60, 69.56, 2.6, 3.2, 2.62, 6.62),
        c.box(72.1, 81, 18.7, 29.7, 4.35, 5.45),
        c.box(72.8, 81, 16.5, 18.5, 4.2, 5.6),
        c.box(72.8, 81, 29.9, 31.9, 4.2, 5.6),
        c.box(1.61, 9.62, 23.85, 31.85, 1.6, 5.6),  # conservative U.FL
        c.box(4.7, 6.55, 32, 114, 1.4, 2.75),  # wire corridor
    ):
        for n in ("carrier", "shell", "board", "keepers", "backer", "retainer_screws"):
            check_overlap("A access " + n, gauge, a[n])
    for side, parts in zip("AB", (a, b)):
        for ref in ("SW1", "SW2", "SW3"):
            cap = c.control(side, ref)[0]
            pushed = c.at(cap, y=-0.5) if ref == "SW1" else c.at(cap, x=-0.5)
            for n in ("shell", "carrier", "board"):
                check_overlap(side + " pressed " + ref + " " + n, pushed, parts[n])
    # Verify the free section used in the sweep against the actual solids.
    margin = c.p.HINGE_FLEX_WIDTH / 2 + 0.80
    assert c.SPAN[0] <= min(c.p.HINGE_CONN_Y.values()) + c.DY - margin + 1e-6
    assert c.SPAN[1] >= max(c.p.HINGE_CONN_Y.values()) + c.DY + margin - 1e-6
    channel = c.box(
        0, c.route.BOARD_EDGE, *c.SPAN, c.route.CHANNEL_FLOOR, c.route.CHANNEL_ROOF
    )
    allowance = 0.165 + c.route.TAPE_THICKNESS
    tape = c.box(
        c.route.TAPE_START,
        c.route.TAPE_END,
        *c.SPAN,
        c.route.SLOT - allowance,
        c.route.SLOT + allowance,
    )
    for h, group in zip("AB", (a, b)):
        for name in (
            "shell",
            "carrier",
            "board",
            "keepers",
            "backer",
            "retainer_screws",
        ):
            check_overlap(f"{h} flex channel {name}", channel, group[name])
            check_overlap(f"{h} taped end {name}", tape, group[name])
    # Lower each part straight into the open shell before the PCB goes in.
    installed = ["shell"]
    for part in ("window", "mask", "lcd", "tabs"):
        for prior in installed:
            for dz in (0.2, 0.6, 1.2, 2.4, 3.6):
                check_overlap(
                    f"LCD insertion {part} vs {prior}", c.at(a[part], z=dz), a[prior]
                )
        installed.append(part)
    assert len(a["tabs"].solids()) == 4
    assert abs(a["mask"].distance_to(a["window"]) - 0.15) < 1e-5
    assert abs(a["tabs"].distance_to(a["lcd"]) - 0.245) < 1e-5
    assert abs(a["tabs"].distance_to(a["mask"]) - 0.1) < 1e-5
    width, height = c.p.COVER_DISPLAY_ACTIVE
    cy = c.LCD_Y + c.p.COVER_DISPLAY_ACTIVE_FROM_FPC_EDGE
    aperture = c.box(
        c.LCD_X - width / 2 - 0.55,
        c.LCD_X + width / 2 + 0.55,
        cy - height / 2 - 0.55,
        cy + height / 2 + 0.55,
        -1,
        3.2,
    )
    for name in ("mask", "shell", "hide"):
        check_overlap("LCD active " + name, aperture, a[name])
    assert (c.at(a["window"], z=0.2) & a["mask"]).volume > 1
    for x, y in c.LCD_POSTS:
        tab = c.lcd_tab(x, y)
        assert (c.at(a["mask"], z=0.15) & tab).volume > 0.05
        assert (c.at(a["lcd"], z=0.30) & tab).volume > 0.1
        thread = c.disk(x, y, 0.8, 1.85, 3.65)
        check_overlap("LCD screw outside pilot", c.lcd_screw(x, y) - thread, a["shell"])
        assert (
            abs((thread & a["shell"]).volume - np.pi * (0.8**2 - c.PILOT**2) * 1.8)
            < 1e-5
        )
        driver = c.disk(x, y, 1.8, 4.96, 12)
        for part in installed:
            check_overlap("LCD driver " + part, driver, a[part])
    tail = c.box(c.LCD_X - 5, c.LCD_X + 5, 29, 31.4, 2.5, 4.1)
    for part in installed:
        check_overlap("LCD tail exit " + part, tail, a[part])
    print("Cover glass, frame, LCD, four tabs and driver access checked")
    foil = c.box(17.8, 53, 121.2, 122.05, 0.75, 9.25)
    assert foil.distance_to(a["lcd"]) > 10
    for n in ("shell", "carrier", "hide", "buttons"):
        check_overlap("A foil " + n, foil, a[n])
    print(f"LCD to antenna window {c.antenna_recess().distance_to(a['lcd']):.2f} mm")
    field = closed_field()
    assert field > c.p.HALL_TRIP_FIELD * c.p.PRINT_HALL_MARGIN
    print(f"U8: closed axial field estimate >= {field * 1000:.2f} mT")
    for seat in (1.40, 1.50, 1.60):
        print(f"Cable/bridge (mm) seat {seat:.2f}", c.route.sweep(seat=seat))


errors = []
if __name__ == "__main__":
    a, b = fit("A"), fit("B")
    services(a, b)
    motion(a, b)
    assert not errors, len(errors)
    print("Rev B nominal fit OK")
