"""Two structural prints per half. Local x measured from spine, z from back.
Run in its own process with DYADINK_REV=B. All dimensions in mm.
"""

import json
import math
import tomllib
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Compound,
    Cone,
    Cylinder,
    ExportDXF,
    Location,
    Plane,
    Polygon,
    RectangleRounded,
    RegularPolygon,
    export_step,
    export_stl,
    import_step,
    extrude,
)

import model
import params as p
import revb_route as route

if not p.REV_B:
    raise RuntimeError("Use DYADINK_REV=B")

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "exports" / "revb-fdm"
W, L, DY = 78.6, 122.0, 4.0
AX, AZ, RIM = route.AX, route.AZ, route.RIM
TAB = (27.5, 52.0)
SPAN = (29.35, 49.95)  # 19 mm jog envelope plus 0.80 each side
SEAM, BOARD, FLOOR = 6.6, 5.6, 1.2
PX, PY = p.PANEL_HINGE_MARGIN, p.PANEL_BOTTOM_MARGIN + DY
CX, CY = PX + p.PANEL_WIDTH / 2, L / 2
LCD_X, LCD_Y = (
    p.HALF_WIDTH / 2,
    p.COVER_DISPLAY_BOTTOM_STRIP + DY + 0.5,
)  # clear the module below J5
WINDOW_Y = LCD_Y + 39
SCREWS = [(8, 2.7), (8, L - 2.7)] + [(75.15, y) for y in (36.3, 64.5, 85, 116)]
# Rear access to independent PCB clamps and case posts. Each spine ear
# occupies an unpinned interval between knuckles, outside the flex bridge.
SPINE_X = -0.65
EARS = (21.5, 59.5, 89.5)
LIP = 0.8
CLOSURE = [(73.6, 12), (73.6, 108)]
TRIGGER = (71.1, p.HALL_SENSOR_XY[1] + DY)
M = (Align.CENTER, Align.CENTER, Align.MIN)
box = model.box_between
rect = model.rect_between


def at(s, x=0, y=0, z=0):
    return s.moved(Location((x, y, z)))


def slab(face, a, b):
    return at(extrude(face, amount=b - a, dir=(0, 0, 1)), z=a)


def disk(x, y, r, a, b):
    return at(Cylinder(r, b - a, align=M), x, y, a)


def rod(r, a, b, x=AX, z=AZ):
    return at(Cylinder(r, b - a, align=M).rotate(Axis.X, -90), x, a, z)


def rounded(x, y, w, h, r):
    return at(RectangleRounded(w, h, r), x, y)


def outline():
    return rounded(W / 2, L / 2, W, L, 3.4)


def local(h, x):
    return x if h == "A" else p.HALF_WIDTH - x


def positions(h):
    pcb = "main" if h == "A" else "half-b"
    data = tomllib.loads(
        (HERE.parents[1] / "hardware" / pcb / "place.toml").read_text()
    )["place"]
    return {ref: (local(h, d["x"]), d["y"] + DY) for ref, d in data.items()}


def holes(h):
    return [xy for ref, xy in positions(h).items() if ref.startswith("H")]


def pcb(h):
    face = model.board_outline(h)
    if h == "B":
        face = at(face.mirror(Plane.YZ), p.HALF_WIDTH)
    s = slab(at(face, y=DY), BOARD, BOARD + 0.8)
    return s.cut(*(disk(x, y, 1.1, 5, 7) for x, y in holes(h)))


def knuckles(h):
    # Two 16.5 mm pins, free running in B, press fit in A.
    if h == "A":
        return [(0, 3.5), (10.5, 17.5), (63.5, 85.5), (93.5, L - 10.5), (L - 3.5, L)]
    return [(3.8, 10.2), (L - 10.2, L - 3.8)]


def hinge(h):
    adds, cuts = [], []
    for a, b in [(0, 27), (52.5, L)]:
        # Feet touch at full extension. Stop short of the wrap bridge.
        adds.append(box(AX, 1, a, b, 0.6, SEAM))
    for a, b in knuckles(h):
        adds += [rod(2.5, a, b), box(AX, 0.35, a, b, 6, AZ - 0.4)]
    for a, b in knuckles("B" if h == "A" else "A"):
        cuts.append(rod(2.8, a - 0.3, b + 0.3))
    radius = (p.PIN_BORE_PRESS if h == "A" else p.PIN_BORE_RUN) / 2
    cuts += [rod(radius, -1, 17), rod(radius, L - 17, L + 1)]
    return adds, cuts


def control(h, ref):
    """Cap, captured shoulder, nose and stepped bore. Local outward is +X."""
    top = ref == "SW1"
    x, y = positions(h)[ref]
    tip = 115.43 if top else 72.17
    outer = L if top else W
    w = 3.6 if top else 5.6

    def segment(a, b, width, height):
        # Rounded cap in the face of the wall
        s = slab(rounded(0, 0, width, height, 0.55), a, b)
        s = s.rotate(Axis.X, 90).rotate(Axis.Z, 90)
        return at(s.rotate(Axis.Z, 90), x, 0, 4.925) if top else at(s, 0, y, 4.925)

    cap = segment(tip + 0.3, outer - 2.9, 1.9, 1.3)
    cap += segment(outer - 3, outer - 2, w + 1.2, 3)
    cap += segment(outer - 2.1, outer + 0.75, w, 2.4)
    return cap, [
        segment(tip - 0.1, outer - 2, w + 1.65, 3.5),
        segment(outer - 2.2, outer + 1, w + 0.45, 2.85),
    ]


def rebate(width):
    outer = outline()
    inside = rounded(W / 2, L / 2, W - 2 * width, L - 2 * width, 3.4 - width)
    return outer - inside


def nut(x, y, across, start, end):
    # Flats parallel to the panel edge.
    return at(
        slab(
            RegularPolygon(across / 2, 6, major_radius=False, rotation=30), start, end
        ),
        x,
        y,
    )


def fasteners(h):
    """Nominal screw and nut envelopes. Insert knurls displace the pilot wall."""
    pcb_screws, nuts, case_screws, inserts = [], [], [], []
    for x, y in holes(h):
        # M2 x 6 pan head, 2.2 mm seating depth. Nut bears only on PCB.
        pcb_screws.extend([disk(x, y, 2, 0.6, 2.2), disk(x, y, 1, 2.2, 8.2)])
        nuts.append(nut(x, y, 4, 6.4, 8) - disk(x, y, 1, 6, 9))
    for x, y in SCREWS:
        case_screws.extend([disk(x, y, 2, 0.2, 1.8), disk(x, y, 1, 1.8, 6.8)])
        inserts.append(disk(x, y, 1.75, 3.45, 7.45) - disk(x, y, 1, 3, 8))
    for y in EARS:
        x = SPINE_X
        case_screws.extend(
            [at(Cone(1.5, 0.8, 0.7, align=M), x, y, 0.5), disk(x, y, 0.8, 1.2, 8.5)]
        )
        inserts.append(disk(x, y, 1.25, 5.6, 8.6) - disk(x, y, 0.8, 5, 9))
    return {
        "pcb_screws": Compound(pcb_screws),
        "nuts": Compound(nuts),
        "case_screws": Compound(case_screws),
        "inserts": Compound(inserts),
    }


def usb_opening():
    # C3020051. Keep 0.40 mm around the 10.04 x 4.26 ring at either
    # end of the assumed 0.30 mm vertical range. Both prints share the cut.
    x = positions("A")["J1"][0]
    margin = 0.40
    half_width = 10.04 / 2 + margin
    return box(x - half_width, x + half_width, 2.5, 7,
               BOARD - 3.26 - margin, BOARD + 1.00 + 0.30 + margin)


def usb_connector():
    # J1 faces the rear shell. The component STEP has its origin at the leads.
    library = HERE.parents[1] / "hardware/lib/dyadink.3dshapes"
    path, = library.glob("*SHOUHAN*.step")
    first, *others = import_step(path).solids()
    body = first.fuse(*others).mirror(Plane.XY)
    return at(body, *positions("A")["J1"], BOARD)


def shell(h):
    base = slab(outline(), 0, SEAM)
    # The floor stays continuous beneath the radio and cable.
    base -= box(1.25, 72.55, 5.25, 116.7, FLOOR, 8)
    adds, cuts = hinge(h)
    # The inner shoulder seats the carrier. The perimeter step keys both axes.
    adds.append(slab(rebate(1.2), 6.4, SEAM + LIP))
    for y in EARS:
        adds.append(box(AX, 1, y - 3.9, y + 3.9, 0, SEAM))
        cuts.extend(
            [
                box(AX - 1, 1.5, y - 3.75, y + 3.75, 5.6, 8),
                disk(SPINE_X, y, 0.95, -1, 6),
                disk(SPINE_X, y, 1.6, -1, 0.4),
                at(Cone(1.6, 0.95, 0.65, align=M), SPINE_X, y, 0.4),
            ]
        )
    # Spine ledges leave the connector and antenna plug unobstructed.
    for a, b in [(9, 17), (55, 67), (93, 107)] if h == "A" else [(8, 17), (20, 28)]:
        adds.append(box(0.8, 2.55, a, b, 1, BOARD))
    cuts += [box(-1, route.BOARD_EDGE, *SPAN, route.CHANNEL_FLOOR, 8)]
    for x, y in holes(h):
        adds.append(disk(x, y, 2.85, 1, BOARD))
        cuts += [
            disk(x, y, 1.2, -1, 7),
            disk(x, y, 2.2, -1, 2.2),
        ]
    for x, y in SCREWS:
        # Flatten the outer side of the socket to leave a printable .8 skin.
        socket = disk(x, y, 3.05, 3.45, 8) & box(0, W - 0.8, 0, L, 3, 9)
        if x == 8:
            socket = box(5.05, 10.95, y - 3, y + 3, 3.45, 8)
        cuts += [socket, disk(x, y, 1.2, -1, 4), disk(x, y, 2.15, -1, 1.8)]
    # Cable exits through both end wall and carrier.
    for a, b in tails(h):
        cuts.append(box(a, b, 3.4, 9, 2.6, 7))
    for ref in ["SW1", "SW2", "SW3"]:
        cuts.extend(control(h, ref)[1])
    if h == "A":
        # Plug overmould recess followed by a close-fitting shell aperture.
        cuts += [
            box(57.5, 72.06, -1, 2.8, 0.8, 8),
            usb_opening(),
            rod(0.85, -1, 6, 22.5, 4.925),
            box(71, 80, 18.3, 30.1, 3.9, 5.95),
            box(72.6, 80, 15.5, 32.9, 3.25, 6.25),
        ]
        # LCD hangs from rear perimeter spacers. The land masks its border.
        adds.append(slab(rounded(LCD_X, WINDOW_Y, 51.5, 77.8, 2), 1, 2.95))
        cuts += [
            slab(rounded(LCD_X, WINDOW_Y, 50.5, 75.5, 1), -1, 0.5),
            slab(rounded(LCD_X, LCD_Y + 39.784, 43.8, 69.3, 1), -1, 3.1),
            antenna_recess(),
            box(14.4, 56.4, 121.55, 123, -1, 0.5),
            box(28, 43, 116.5, 122, 1.2, 3.4),
        ]
    else:
        # Locating fences outside cell and PCM.
        adds.extend([box(53.55, 54.75, 60, 103, 1, 4), box(1, 1.35, 57, 105, 1, 4)])
    return base.fuse(*adds).cut(*cuts).clean()


def tails(h):
    for span in (p.PANEL_FPC_X, p.FL_FPC_X):
        a, b = sorted(model.panel_x_to_local(h, x) for x in span)
        yield a - 0.5, b + 0.5


def carrier(h):
    base = slab(outline(), SEAM, RIM)
    adds, cuts = [], []
    # The nut clears the roof even when seated against the PCB. The
    # relieved inner flat opens into the panel pocket instead of a thin fin.
    base = base.cut(box(-1, 0.55, 0, L, 6, 11), slab(rebate(1.45), 6, SEAM + LIP))
    for x, y in holes(h):
        cuts.append(nut(x, y, 4.3, 6, 8.6))
    for y in EARS:
        # End of each ear bears on the shell stop at 5.6, clear of PCB.
        adds.extend(
            [
                box(-2.5, 1.25, y - 3.5, y + 3.5, 5.6, 8.5),
                box(-2.5, 3, y - 3.5, y + 3.5, SEAM, 9.8),
            ]
        )
        cuts.append(disk(SPINE_X, y, 1.15, 5, 8.95))
    for x, y in SCREWS:
        post = disk(x, y, 2.8, 3.45, 7.8) & box(0, W - 1.05, 0, L, 3, 9)
        if x == 8:
            post = box(5.35, 10.65, y - 2.7, y + 2.7, 3.45, 7.8)
        adds.append(post)
        cuts.append(disk(x, y, 1.6, 3, 8))
    cuts += [
        box(
            PX - 0.25,
            PX + p.PANEL_WIDTH + 0.25,
            PY - 0.3,
            PY + p.PANEL_LENGTH + 0.3,
            7.6,
            11,
        ),
        slab(rounded(CX, CY, 65.4, 117.4, 1), 9.6, 11),
    ]
    for a, b in tails(h):
        cuts.append(box(a, b, 3.4, PY + 0.45, 6, 9.6))
    for x, y in CLOSURE:
        cuts.append(disk(x, y, 2.6, 6, 9.8))
    # One uninterrupted fore-edge land keeps the glass faces apart.
    adds.append(slab(outline(), 10, AZ) & box(69.8, W + 1, -1, L + 1, 9, 11))
    if h == "B":
        cuts.append(disk(*TRIGGER, 2.6, 6, 9.2))
    else:
        cuts += [
            antenna_recess(),
            box(57.5, 72.06, -1, 2.8, 6, 8.55),
            usb_opening(),
        ]
    return base.fuse(*adds).cut(*cuts).clean()


def antenna_recess():
    # 35.2 x 8.5 foil behind the folded end of the same wrap.
    return box(17.5, 53.3, 120.95, 123, -1, 9.55)


def end_fold():
    # 0.75 neutral radius, 0.5 material. Straight tail sits 0.1 off
    # the edge for adhesive. The side lands retain it around the foil.
    def circle(r):
        return at(Cylinder(r, 41, align=M).rotate(Axis.Y, 90), 14.9, 121.6, 0.4)

    bend = (circle(1) - circle(0.5)) & box(14, 57, 121.6, 123, -1, 0.4)
    return bend + box(14.9, 55.9, 122.1, 122.6, 0.4, 9.5)


def hide(h, flat=False):
    face = rounded(W / 2, L / 2, W - 0.8, L - 0.8, 3) + rect(0, 3, *TAB)
    for y in EARS:
        face += rect(-2.48, 1, y - 3.5, y + 3.5)
    if h == "A":
        face -= rounded(LCD_X, WINDOW_Y, 51.4, 76.4, 1.5)
        if flat:
            face += rect(14.9, 55.9, 121.5, 121.6 + math.pi * 0.75 / 2 + 9.1)
    return face


def parts(h):
    magnets = [disk(x, y, 2.5, 7.7, 9.7) for x, y in CLOSURE]
    if h == "B":
        magnets.append(disk(*TRIGGER, 2.5, 7.1, 9.1))
    result = {
        "shell": shell(h),
        "carrier": carrier(h),
        "board": pcb(h),
        "magnets": Compound(magnets),
        "hide": slab(hide(h), -0.6, -0.1),
        "buttons": Compound([control(h, r)[0] for r in ("SW1", "SW2", "SW3")]),
        "panel": box(PX, PX + p.PANEL_WIDTH, PY, PY + p.PANEL_LENGTH, 7.7, 9.5),
        "page": slab(rounded(CX, CY, 65, 117, 1), 9.7, 10),
    }
    if h == "A":
        result["hide"] += end_fold()
        result.update(
            usb=usb_connector(),
            lcd=box(LCD_X - 23.51, LCD_X + 23.51, LCD_Y, LCD_Y + 76, 3.2, 3.905),
            window=slab(rounded(LCD_X, WINDOW_Y, 50, 75, 1), 0.1, 0.4),
        )
    else:
        result.update(
            cell=box(1.7, 53.2, 48.89, 116.23, 1.4, 4.7),
            pins=Compound([rod(0.75, 0, 16.5), rod(0.75, L - 16.5, L)]),
        )
    result.update(fasteners(h))
    return result


def moving_material(angle):
    """Constant-width review geometry. Use the full jog for clearance checks."""
    from shapely import LineString

    paths = route.route(angle)
    mid = sum(SPAN) / 2
    for label, thickness, y, width in (
        ("wrap", 0.5, TAB[0], TAB[1] - TAB[0]),
        ("flex", 0.07, mid - 8.25, 16.5),
    ):
        section = (
            LineString(paths[label])
            .simplify(0.003)
            .buffer(thickness / 2, cap_style="flat", join_style="mitre")
        )
        assert section.is_valid and not section.interiors
        face = Plane.XZ * Polygon(*list(section.exterior.coords)[:-1], align=None)
        body = at(extrude(face, width, dir=(0, 1, 0)), y=y)
        assert body.is_valid
        body.label = label
        yield body


def build():
    OUT.mkdir(exist_ok=True)
    angles = [0, 90, 180]
    data = {
        "width": W,
        "length": L,
        "rim": RIM,
        "ax": AX,
        "az": AZ,
        "tab": TAB,
        "flex_span": SPAN,
        "angles": angles,
        "paths": [
            {key: v.tolist() for key, v in route.route(a).items()} for a in angles
        ],
    }
    (OUT / "layout.json").write_text(json.dumps(data))
    wrap = (
        hide("A", flat=True).mirror(Plane.YZ)
        + rect(0, route.BRIDGE, *TAB)
        + at(hide("B"), route.BRIDGE)
    )
    assert len(wrap.faces()) == 1
    dxf = ExportDXF()
    dxf.add_shape(wrap)
    dxf.write(OUT / "one-piece.dxf")
    halves = []
    for h in "AB":
        assembly = []
        for name, body in parts(h).items():
            assert body.is_valid, (h, name)
            body.label = h + "-" + name
            assembly.append(body)
            # Export true handed parts, as seen looking into the open reader.
            physical = body.mirror(Plane.YZ) if h == "A" else body
            assert export_step(physical, OUT / (body.label + ".step"))
            if name in ("shell", "carrier", "buttons"):
                if name != "buttons":
                    assert len(body.solids()) == 1
                assert export_stl(
                    physical,
                    OUT / (body.label + ".stl"),
                    tolerance=0.01,
                    angular_tolerance=0.10,
                )
        true_half = Compound(assembly)
        if h == "A":
            true_half = true_half.mirror(Plane.YZ)
        assert export_step(true_half, OUT / (h + "-assembly.step"))
        halves.append(Compound(assembly))
        print(h, "exported", flush=True)
    # Place both halves in their true reading orientation.
    axis = Axis((AX, 0, AZ), (0, 1, 0))
    back = halves[1].mirror(Plane((0, 0, AZ), z_dir=(0, 0, 1)))
    for angle in angles:
        book = Compound(
            [halves[0], back.rotate(axis, -angle), *moving_material(angle)]
        ).mirror(Plane.YZ)
        assert export_step(book, OUT / f"book-{angle}.step")


if __name__ == "__main__":
    build()
