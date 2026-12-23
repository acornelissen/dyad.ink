"""Draw the Rev A print case as hidden-line wireframes for the website.

Run with `mise run wireframes`. Each view is an orthographic projection of
the model in case.py: visible edges in ink, hidden edges dashed and faint.
Writes site/img/wire-*.svg, and docs/images/hero.png, the README header: the
three views under the title. The header's font is macOS's Helvetica Neue.
"""

import math
from functools import cache
from pathlib import Path

from build123d import Compound, Edge, Face, GeomType, Location, Vector
from PIL import Image, ImageDraw, ImageFont

import case
import params as p
import print_route

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "site" / "img"
HERO = ROOT / "docs" / "images" / "hero.png"
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
INK = "#000"
HIDDEN = "#8a8b86"
WIDTH = 900


def glass():
    z = case.cover_ledge_z() + p.PRINT_COVER_TAPE
    return case.slab(case.cover_outline(), z, z + p.PRINT_COVER_SHEET)


@cache
def pieces(half):
    out = [case.tray(half), case.bezel(half), case.frame(half), case.board_slab(half), case.panel(half), glass()]
    out += [case.plunger(half, name) for name in p.SWITCHES[half]]
    if half == "A":
        z = case.window_seat_z() - p.PRINT_COVER_TAPE
        out += [case.front_frame(), case.slab(case.window_outline(), z - p.PRINT_WINDOW_SHEET, z)]
    panel = case.leatherette_face(half) + case.rect(
        0, p.LEATHERETTE_EDGE_INSET + p.LEATHERETTE_RIM_WIDTH, *case.leatherette_wrap_tab()
    )
    top = case.Z_FACE - p.LEATHERETTE_TAPE
    out += [case.leatherette_rim_wrap(half), case.slab(panel, top - p.LEATHERETTE_THICKNESS, top)]
    return out


def book(angle):
    a = [case.place_a(s, angle) for s in pieces("A")]
    lo, hi = case.leatherette_wrap_tab()
    points = print_route.wrap_path(angle)[0]
    # The bridge is a continuous surface. Avoid drawing a line at each sample.
    edge = Edge.make_spline_approx([Vector(x, lo, z) for x, z in points], tol=0.01)
    bridge = Face.extrude(edge, (0, hi - lo, 0))
    pins = [case.along_y(0.75, y, y + case.pin_reach(), *case.hinge_axis())
            for y in (case.BOTTOM, case.TOP - case.pin_reach())]
    return Compound(children=a + pieces("B") + pins + [bridge, print_route.flex_envelope(angle)])


def exploded():
    """Half B, from the tray to the tempered glass and its retaining frame."""
    order = [case.tray("B"), case.board_slab("B"), case.bezel("B"), case.panel("B"), glass(), case.frame("B")]
    gap = 21
    return Compound(children=[s.moved(Location((0, 0, i * gap))) for i, s in enumerate(order)])


def polylines(edges):
    lines = []
    for edge in edges:
        n = 1 if edge.geom_type == GeomType.LINE else min(160, max(12, math.ceil(edge.length * 3)))
        lines.append([(v.X, -v.Y) for v in edge.positions([j / n for j in range(n + 1)])])
    return lines


def svg(shape, direction, up, name, label):
    visible, hidden = shape.project_to_viewport(direction, up, (0, 0, 0))
    vis, hid = polylines(visible), polylines(hidden)
    pts = [pt for line in vis for pt in line]
    x0, x1 = min(x for x, _ in pts), max(x for x, _ in pts)
    y0, y1 = min(y for _, y in pts), max(y for _, y in pts)
    pad = 0.04 * max(x1 - x0, y1 - y0)
    scale = WIDTH / (x1 - x0 + 2 * pad)
    height = (y1 - y0 + 2 * pad) * scale

    def fit(lines):
        return [[((x - x0 + pad) * scale, (y - y0 + pad) * scale) for x, y in line] for line in lines]

    vis, hid = fit(vis), fit(hid)

    def d(lines):
        return " ".join("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in line) for line in lines)

    body = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height:.0f}" role="img" aria-label="{label}">\n'
        f'<path d="{d(hid)}" fill="none" stroke="{HIDDEN}" stroke-width="0.45" stroke-opacity="0.45" stroke-dasharray="3 2.5"/>\n'
        f'<path d="{d(vis)}" fill="none" stroke="{INK}" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round"/>\n'
        "</svg>\n"
    )
    (OUT / f"wire-{name}.svg").write_text(body)
    print(f"wire-{name}.svg: {len(vis)} visible, {len(hid)} hidden edges")
    return WIDTH, height, hid, vis


def hero(views):
    """The README header, 2560 x 1280: title, subtitle, rule, then the views
    side by side. Drawn at 3x and downsampled for smooth lines."""
    w, h, k = 2560, 1280, 3
    paper, ink, soft, faint = (230, 231, 227), (0, 0, 0), (77, 78, 74), (204, 205, 200)
    img = Image.new("RGB", (w * k, h * k), paper)
    draw = ImageDraw.Draw(img)
    draw.text((132 * k, 150 * k), "dyad.ink", font=ImageFont.truetype(FONT, 132 * k, index=1), fill=ink)
    subtitle = "An open hardware e-reader with two e-ink screens."
    draw.text((140 * k, 318 * k), subtitle, font=ImageFont.truetype(FONT, 46 * k, index=0), fill=soft)
    draw.line([(140 * k, 420 * k), ((w - 140) * k, 420 * k)], fill=ink, width=4 * k)

    top, bottom, gap = 480, h - 90, 60
    cell = (w - 280 - (len(views) - 1) * gap) / len(views)
    for i, (vw, vh, hid, vis) in enumerate(views):
        bx, by, bw, bh = (140 + i * (cell + gap)) * k, top * k, cell * k, (bottom - top) * k
        s = min(bw / vw, bh / vh)
        ox, oy = bx + (bw - vw * s) / 2, by + (bh - vh * s) / 2
        for lines, colour, width in ((hid, faint, 1.2), (vis, ink, 2.6)):
            for line in lines:
                draw.line([(ox + x * s, oy + y * s) for x, y in line], fill=colour, width=round(width * k), joint="curve")

    img.resize((w, h), Image.LANCZOS).save(HERO, optimize=True)
    print(f"{HERO.relative_to(ROOT)}: {w} x {h}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    views = [
        svg(book(140), (0.55, -0.45, 1), (0, 1, 0), "open", "dyad.ink open at a reading angle, wireframe"),
        svg(book(print_route.closed_angle()), (1, -1.2, 1.1), (0, 0, 1), "closed", "dyad.ink closed, wireframe"),
        svg(exploded(), (1, -1.3, 0.9), (0, 0, 1), "exploded", "One half of dyad.ink exploded: tray, board, bezel, panel, glass, frame"),
    ]
    hero(views)


if __name__ == "__main__":
    main()
