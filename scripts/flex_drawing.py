"""JLCPCB review sheet for the Rev B 20.5 mm FH34D cable.

Read only the KiCad plot dialect produced by the fabrication task. Both
views use the plotted primitives. Check the fixed dimension annotations
before rendering, so a new design cannot silently reuse this sheet.
"""

import math
import re
from pathlib import Path
from zipfile import ZipFile

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

BOARD = "hinge-flex-revb-20.5"
PDF = f"{BOARD}-notch-clearance.pdf"


def layer(archive, name):
    matches = [
        p for p in archive.infolist() if Path(p.filename).stem == f"{BOARD}-{name}"
    ]
    if len(matches) != 1 or matches[0].file_size > 100_000:
        raise ValueError(f"Expected one small {BOARD} {name} plot")
    return archive.read(matches[0]).decode().splitlines()


def read_plot(rows, apertures):
    """Read absolute 4.6 mm coordinates, reflecting Y into page coordinates."""
    if not {"%FSLAX46Y46*%", "%MOMM*%", "M02*"} <= set(rows):
        raise ValueError("Unsupported Gerber format for notch drawing")
    defined = [row for row in rows if row.startswith("%ADD")]
    if defined != apertures:
        raise ValueError(f"Unexpected apertures for notch drawing: {defined}")
    flashes, strokes = [], []
    tool = start = None
    mode = "G01*"
    for row in rows:
        if row.startswith(("G04 ", "%TF.", "%TA.", "%ADD")) or row in (
            "%TD*%",
            "%LPD*%",
            "%MOMM*%",
            "%FSLAX46Y46*%",
            "G75*",
            "M02*",
            "",
        ):
            continue
        if row in ("G01*", "G02*"):
            mode = row
            continue
        if row in ("D10*", "D11*"):
            tool = row
            continue
        match = re.fullmatch(r"X(-?\d+)Y(-?\d+)(?:I(-?\d+)J(-?\d+))?D0([123])\*", row)
        if not match:
            raise ValueError(f"Unsupported Gerber command: {row}")
        x, y, i, j, op = match.groups()
        end = (round(int(x) / 1e6 - 20, 5), round(-int(y) / 1e6 - 20, 5))
        if op == "3":
            if tool != "D10*" or not apertures[0].startswith("%ADD10R"):
                raise ValueError("Unexpected flash")
            flashes.append(end)
        if op == "1":
            if (
                start is None
                or tool != f"D{9 + len(apertures)}*"
                or (mode == "G02*") != bool(i)
            ):
                raise ValueError("Unexpected stroke")
            center = None
            if i:
                center = (
                    round(start[0] + int(i) / 1e6, 5),
                    round(start[1] - int(j) / 1e6, 5),
                )
                a, b = center
                if (round(a + b - start[1], 5), round(b + start[0] - a, 5)) != end:
                    raise ValueError("Expected a clockwise quarter circle")
            strokes.append((start, end, center))
        start = end
    return sorted(flashes), sorted(strokes)


def check_geometry(pads, tracks, edges):
    # Reflect each corner into local distances from its tip and side edge.
    roots = []
    lines = {frozenset((p, q)) for p, q, c in edges if c is None}
    arcs = {c: frozenset((p, q)) for p, q, c in edges if c is not None}
    for tip, side, dx, dy in [
        (0, 2.5, 1, 1),
        (0, 19, 1, -1),
        (20.5, 0, -1, 1),
        (20.5, 16.5, -1, -1),
    ]:

        def local(x, y, tip=tip, side=side, dx=dx, dy=dy):
            return round(tip + dx * x, 5), round(side + dy * y, 5)

        for x, y, u, v in [
            (0.65, 0.1, 0.65, 0.63),
            (0.75, 0.73, 1.07, 0.73),
            (1.17, 0.1, 1.17, 0.63),
            (0, 0.2, 0, 16.3),
            (0.2, 0, 0.55, 0),
            (1.27, 0, 4, 0),
        ]:
            if frozenset((local(x, y), local(u, v))) not in lines:
                raise ValueError("Notch or outline differs from dimensioned profile")
        # The notch floor is 0.73 mm inboard. The first finger edge is
        # 1.00 - 0.30/2 = 0.85 mm inboard, leaving 0.12 mm at each lock.
        for x, y, u, v in [
            (0.2, 0.2, 0, 0),
            (0.55, 0.1, 0.65, 0),
            (0.75, 0.63, 0.65, 0.73),
            (1.07, 0.63, 1.17, 0.73),
            (1.27, 0.1, 1.17, 0),
        ]:
            if arcs.get(local(x, y)) != frozenset((local(x, v), local(u, y))):
                raise ValueError("Unexpected corner radius or notch fillet")
        if any(local(0.95, 1 + n * 0.5) not in pads for n in range(30)):
            raise ValueError("Finger pitch or position differs from drawing")
        if not any({p, q} == {local(1.6, 1), local(4, 1)} for p, q, _ in tracks):
            raise ValueError("Unexpected outer lead")
        roots.append(local(0.91, 0.73))
    for y in (0, 16.5):
        if frozenset(((4, y + 2.5), (16.5, y))) not in lines:
            raise ValueError("Unexpected flex offset")
    if (
        len(edges) != 44
        or len(pads) != 60
        or len(tracks) != 87
        or any(c for _, _, c in tracks)
    ):
        raise ValueError("Unexpected Rev B plot geometry")
    return roots


def generate(archive: ZipFile, pdf: Path):
    finger = "%ADD10R,1.300000X0.300000*%"
    pads, tracks = read_plot(layer(archive, "F_Cu"), [finger, "%ADD11C,0.250000*%"])
    # One coverlay window over each end's fingers, to 1.60 mm from the tip and
    # 0.25 mm past the tip and sides (Hirose FH34 p10). P2 is at x = 0.
    window = "%ADD10R,1.850000X17.000000*%"
    mask, strokes = read_plot(layer(archive, "F_Mask"), [window])
    if mask != [(0.675, 10.75), (19.825, 8.25)] or strokes:
        raise ValueError("Mask must be one window over each end's fingers")
    _, edges = read_plot(layer(archive, "Edge_Cuts"), ["%ADD10C,0.050000*%"])
    roots = check_geometry(pads, tracks, edges)
    render(pdf, pads, tracks, edges, roots)


def render(pdf, pads, tracks, edges, roots):
    fonts = Path(reportlab.__file__).parent / "fonts"
    for name, file in [("A", "Vera.ttf"), ("B", "VeraBd.ttf")]:
        fm.registerFont(TTFont(name, str(fonts / file)))
    c = canvas.Canvas(str(pdf), invariant=1, pagesize=(297 * mm, 210 * mm))
    c.setTitle("dyad.ink Rev B | 20.5 mm hinge FPC | Locking notch clearance")
    c.setAuthor("dyad.ink")
    c.translate(0, 210 * mm)
    c.scale(mm, -mm)
    ink = "#142C3B"
    grey = "#476171"
    red = "#B42124"
    pale = "#EFF3F5"
    gold = "#E9B85A"
    brown = "#694500"

    def txt(x, y, t, size=9, b=False, col=ink, align="left"):
        c.saveState()
        c.translate(x, y)
        c.scale(1, -1)
        c.setFillColor(HexColor(col))
        c.setFont("B" if b else "A", size * 0.93 / mm)
        getattr(
            c,
            {
                "left": "drawString",
                "mid": "drawCentredString",
                "right": "drawRightString",
            }[align],
        )(0, 0, t)
        c.restoreState()

    def style(col, w):
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(w)

    def line(x, y, X, Y, col=ink, w=0.22):
        style(col, w)
        c.line(x, y, X, Y)

    def rect(x, y, w, h, fill, stroke=None, lw=0.2):
        c.setFillColor(HexColor(fill))
        style(stroke or fill, lw)
        c.rect(x, y, w, h, fill=1, stroke=int(bool(stroke)))

    def arrow(x, y, dx, dy, col=ink):
        p = c.beginPath()
        p.moveTo(x, y)
        for s in [-1, 1]:
            p.lineTo(x + dx * 2.4 + s * dy * 0.46, y + dy * 2.4 - s * dx * 0.46)
        p.close()
        c.setFillColor(HexColor(col))
        c.drawPath(p, fill=1, stroke=0)

    def hd(x, X, y, t):
        line(x, y, X, y)
        arrow(x, y, 1, 0)
        arrow(X, y, -1, 0)
        txt((x + X) / 2, y - 1.3, t, 9, True, align="mid")

    def vd(x, y, Y, t):
        line(x, y, x, Y)
        arrow(x, y, 0, 1)
        arrow(x, Y, 0, -1)
        txt(x - 2, (y + Y) / 2 + 1, t, 9, True, align="right")

    txt(
        12,
        11,
        "dyad.ink    /    REV B     •     HINGE FPC     /     20.5 mm",
        10,
        True,
        grey,
    )
    txt(285, 11, "JLCPCB    /    ENGINEERING REVIEW", 10, True, red, "right")
    txt(12, 22, "Locking notch to gold finger clearance", 21, True)
    txt(
        285,
        21,
        "Hirose FH34D-30S-0.5SH(50)    /    30 contacts",
        10,
        False,
        ink,
        "right",
    )
    line(12, 27, 285, 27, ink, 0.5)
    txt(12, 35, "01    F.Cu overview    /    4:1", 11, True)
    txt(
        122, 35, "02    Locking notch    /    50:1    /    4 places, mirrored", 11, True
    )
    line(114, 31, 114, 151, "#BDC9CE")

    def plot(x, y, scale):
        def pt(p):
            return x + scale * p[0], y + scale * p[1]

        c.setLineCap(1)
        for start, end, _ in tracks:
            line(*pt(start), *pt(end), gold if scale > 4 else "#996914", scale * 0.25)
        for pad in pads:
            a, b = pt(pad)
            rect(
                a - 0.65 * scale,
                b - 0.15 * scale,
                1.3 * scale,
                0.30 * scale,
                gold,
                brown,
                0.3 if scale > 4 else 0.09,
            )
        for start, end, center in edges:
            path = c.beginPath()
            path.moveTo(*pt(start))
            if center:
                a, b = pt(center)
                u, v = pt(start)
                X, Y = pt(end)
                # Cubic approximation of a quarter circle in page coordinates.
                k = 4 * (math.sqrt(2) - 1) / 3
                path.curveTo(
                    u - k * (v - b),
                    v + k * (u - a),
                    X + k * (Y - b),
                    Y - k * (X - a),
                    X,
                    Y,
                )
            else:
                path.lineTo(*pt(end))
            style(ink, 0.52 if scale > 4 else 0.26)
            c.drawPath(path)
        c.setLineCap(0)

    plot(21, 55, 4)
    for x, y in roots:
        style(red, 0.55)
        c.circle(21 + 4 * x, 55 + 4 * y, 3.6)
    for x in [21, 103]:
        line(x, 43, x, 53, grey, 0.16)
    hd(21, 103, 45, "20.50")
    txt(23, 51, "P2", 8, True)
    txt(101, 51, "P1", 8, True, align="right")
    line(21, 64, 21, 53, grey, 0.16)
    line(103, 54, 103, 51.8, grey, 0.16)
    line(17, 65, 19.5, 65)
    line(17, 131, 19.5, 131)
    vd(17, 65, 131, "16.50")
    txt(62, 140, "Red circles mark the four locking notches.", 9, True, red, "mid")
    txt(
        62,
        146,
        "Copper side up   /   0.50 pitch   /   2.50 offset",
        8.6,
        False,
        grey,
        "mid",
    )
    # Clip the same plot around the first P2 notch.
    c.saveState()
    clip = c.beginPath()
    clip.rect(148, 57, 117, 67)
    c.clipPath(clip, stroke=0)
    plot(151, 59 - 2.5 * 50, 50)
    c.restoreState()
    txt(198.5, 111, "OUTER FINGER", 9, True, brown, "mid")
    txt(248, 110, "0.25 TRACE", 8, True, brown, "mid")
    for x, y in [(151, 68), (183.5, 63), (209.5, 63)]:
        line(x, y - 1, x, 42 if x != 183.5 else 50, grey, 0.16)
    hd(151, 209.5, 44, "1.17")
    hd(151, 183.5, 52, "0.65")
    line(136, 59, 160, 59, grey, 0.16)
    line(136, 95.5, 187, 95.5, grey, 0.16)
    vd(138, 59, 95.5, "0.73")
    line(208, 95.5, 253, 95.5, red, 0.28)
    line(232, 101.5, 253, 101.5, red, 0.28)
    line(250, 95.5, 250, 101.5, red, 0.35)
    arrow(250, 95.5, 0, 1, red)
    arrow(250, 101.5, 0, -1, red)
    rect(188.5, 95.75, 16, 5.5, "#FCE0DB")
    line(196.5, 95.5, 196.5, 101.5, red, 0.36)
    arrow(196.5, 95.5, 0, 1, red)
    arrow(196.5, 101.5, 0, -1, red)
    txt(254, 100, "0.12", 16, True, red)
    txt(254, 95, "4X", 8, True, red)
    txt(248, 75, "R0.10", 9, True, align="mid")
    line(242, 76, 224, 76)
    line(224, 76, 208.04, 94.04)
    arrow(208.04, 94.04, 0.663, -0.749)
    line(164, 101.5, 136, 101.5, grey, 0.16)
    line(164, 116.5, 136, 116.5, grey, 0.16)
    vd(138, 101.5, 116.5, "0.30")
    for x in [166, 231]:
        line(x, 118, x, 132, grey, 0.16)
    hd(166, 231, 130, "1.30")
    txt(201, 140, "0.12 mm nominal copper-to-cut clearance", 11, True, red, "mid")
    txt(
        201,
        146,
        "Measured from the notch floor to the nearest finger edge.",
        9,
        False,
        grey,
        "mid",
    )
    rect(12, 154, 273, 29, pale)
    rect(12, 154, 1.2, 29, red)
    txt(17, 162, "Approval requested before fabrication", 11, True)
    txt(
        17,
        170,
        "Please confirm the 0.12 mm nominal clearance at all four notches with ±0.05 mm outline tolerance. Do not trim, narrow or move fingers 1 and 30.",
        9.6,
    )
    txt(
        17,
        177,
        "Keep the locking notches as supplied. If any change is required, hold production and contact us for written approval.",
        9.6,
    )
    line(12, 188, 285, 188)
    txt(12, 194, "DYAD   /   FPC-B-20.5   /   DETAIL 01", 9, True)
    txt(
        285,
        194,
        "A4     /     ALL DIMENSIONS IN mm     /     1 OF 1",
        9,
        True,
        ink,
        "right",
    )
    txt(
        12,
        201,
        "Gerber source: hinge-flex-revb-20.5   /   F.Cu + Edge.Cuts",
        8.7,
        False,
        grey,
    )
    txt(
        285,
        201,
        "Reference only. Use the Gerbers for fabrication. Do not scale.",
        8.7,
        False,
        grey,
        "right",
    )
    c.showPage()
    c.save()
