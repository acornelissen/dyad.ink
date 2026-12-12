"""Draw the Rev A print case figures in docs/figures from the model (dip-3jm.18).

Run with `mise run figures`. Every outline is a section of the model in
case.py; only the labels, the FPC paths and the screws are drawn by hand.
The figures went stale with each change to the case, so they are drawn
here instead of by hand. hinge-pins.svg and the other figures are not.

- case-stack.svg: one half cut across, the panel tails, the closed book
  through the hinge flex, a button and a screw in detail.
- case-plan.svg: both halves open flat from above, and the closure magnets'
  polarity.
- sandwich.svg: building a half's sandwich and folding it in.
- flex-clamp.svg: where the flex clamp variant's foam goes.
"""

import math
from html import escape
from pathlib import Path

import shapely
from build123d import Axis, Plane
from shapely.geometry import Polygon, box as sbox

import case
import model
import params as p

FIGURES = Path(__file__).resolve().parents[2] / "docs" / "figures"
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
STYLE = """
      .tray { fill: #cfd8dc; stroke: #546e7a; stroke-width: 1; }
      .trayb { fill: #ffcc80; stroke: #a0700a; stroke-width: 1; }
      .bezel { fill: #ffd98a; stroke: #a0700a; stroke-width: 1; }
      .board { fill: #7cb342; stroke: #33691e; stroke-width: 1; }
      .parts { fill: #2e5d18; stroke: #1b3d0f; stroke-width: 0.8; }
      .panel { fill: #455a64; stroke: #263238; stroke-width: 1; }
      .sheet { fill: #bfe6f3; stroke: #2f7287; stroke-width: 1; }
      .display { fill: #7e57c2; stroke: #4527a0; stroke-width: 1; }
      .cell { fill: #fff176; stroke: #9e9d24; stroke-width: 1; }
      .plunger { fill: #ef6c00; stroke: #8a3c00; stroke-width: 1; }
      .insert { fill: #d4a017; stroke: #7a5c00; stroke-width: 1; }
      .screw { fill: #78909c; stroke: #37474f; stroke-width: 1; }
      .magnet { fill: #c62828; stroke: #7f0000; stroke-width: 1; }
      .ghost { fill: none; stroke: #888; stroke-width: 1; stroke-dasharray: 4 3; }
      .cloth { fill: #ede7f6; stroke: #b39ddb; stroke-width: 1; }
      .foam { fill: #f8bbd0; stroke: #ad1457; stroke-width: 1; }
      .flex { fill: none; stroke: #e65100; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; }
      .lead { stroke: #222; stroke-width: 1; fill: none; }
      .arrow { stroke: #222; stroke-width: 1.5; fill: none; }
      .axis { stroke: #888; stroke-width: 1; stroke-dasharray: 6 3 1 3; fill: none; }
      .head { font-size: 16px; font-weight: 600; }
      .cap { font-size: 13.5px; font-weight: 600; }
      .note { font-size: 12.5px; fill: #444; }
      .small { font-size: 11.5px; fill: #555; }
      .num { font-size: 12px; font-weight: 700; fill: #fff; }
"""


# --------------------------------------------------------------------------
# Drawing
# --------------------------------------------------------------------------


class Svg:
    def __init__(self, width, height, title):
        self.width, self.height, self.title = width, height, title
        self.items = []

    def add(self, item):
        self.items.append(item)

    def text(self, x, y, s, cls="note", anchor="start"):
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}"{a}>{escape(s)}</text>')

    def block(self, x, y, title, lines, anchor="start"):
        """A label: a bold title run into its first line, then the rest."""
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        first = lines[0] if lines else ""
        joiner = "" if not first or first[0] in ",.:;" else " "
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" class="note"{a}><tspan class="cap">{escape(title)}</tspan>{escape(joiner + first)}</text>')
        for i, line in enumerate(lines[1:], 1):
            self.text(x, y + 16 * i, line, "note", anchor)

    def lead(self, x0, y0, x1, y1):
        """A leader line from a label to a dot on what it names."""
        self.add(f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" class="lead" marker-end="url(#dot)"/>')

    def arrow(self, d):
        self.add(f'<path d="{d}" class="arrow" marker-end="url(#arrow)"/>')

    def num(self, x, y, n):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="#222"/>')
        self.text(x, y + 4.2, str(n), "num", "middle")

    def path(self, d, cls):
        self.add(f'<path d="{d}" class="{cls}" fill-rule="evenodd"/>')

    def write(self, name):
        head = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}" font-family="{FONT}" font-size="13" fill="#222">
  <title>{escape(self.title)}</title>
  <defs>
    <marker id="dot" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5">
      <circle cx="5" cy="5" r="4" fill="#222"/>
    </marker>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#222"/>
    </marker>
    <style>{STYLE}    </style>
  </defs>
  <rect width="{self.width}" height="{self.height}" fill="#ffffff"/>
'''
        (FIGURES / name).write_text(head + "\n".join(self.items) + "\n</svg>\n")


class View:
    """Maps a window (u0..u1, v0..v1) of a section, v up, on to the page at
    (x0, y0) top left, sx pixels per mm across and sy up."""

    def __init__(self, svg, u0, u1, v0, v1, x0, y0, sx, sy=None):
        self.svg, self.u0, self.u1, self.v0, self.v1 = svg, u0, u1, v0, v1
        self.x0, self.y0, self.sx, self.sy = x0, y0, sx, sy or sx

    def pt(self, u, v):
        return self.x0 + (u - self.u0) * self.sx, self.y0 + (self.v1 - v) * self.sy

    def window(self):
        return sbox(self.u0, self.v0, self.u1, self.v1)

    def geom(self, geometry, cls):
        # Normalised, so the rings come out in the same order and from the same
        # start point on every run: the cut's faces don't.
        geometry = shapely.normalize(geometry.intersection(self.window()))
        polys = [geometry] if isinstance(geometry, Polygon) else [g for g in getattr(geometry, "geoms", []) if isinstance(g, Polygon)]
        d = []
        for poly in polys:
            if poly.is_empty or poly.area < 1e-4:
                continue
            for ring in [poly.exterior, *poly.interiors]:
                pts = [self.pt(u, v) for u, v in ring.coords]
                d.append("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z")
        if d:
            self.svg.path(" ".join(d), cls)

    def shape(self, shape, plane, proj, cls):
        self.geom(section(shape, plane, proj), cls)

    def rect(self, u0, u1, v0, v1, cls):
        self.geom(sbox(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1)), cls)

    def circle(self, u, v, r, cls):
        self.geom(shapely.Point(u, v).buffer(r, quad_segs=24), cls)

    def line(self, pts, cls):
        d = "M" + " L".join("{:.1f},{:.1f}".format(*self.pt(u, v)) for u, v in pts)
        self.svg.add(f'<path d="{d}" class="{cls}"/>')


def section(shape, plane, proj):
    """A solid cut by a plane, as a shapely geometry in the view's (u, v)."""
    cut = shape.intersect(plane)
    if cut is None:
        return Polygon()
    triangles = []
    for face in cut.faces():
        vertices, tris = face.tessellate(0.005, 0.05)
        for a, b, c in tris:
            tri = Polygon([proj(vertices[i]) for i in (a, b, c)])
            if tri.area > 1e-9:
                triangles.append(tri)
    return shapely.union_all(triangles).buffer(0) if triangles else Polygon()


def across(y):
    """Cut across a half at y: u is x, v is z."""
    return Plane.XZ.offset(-y), lambda v: (v.X, v.Z)


def along(x):
    """Cut along a half at x: u is y, v is z."""
    return Plane.YZ.offset(x), lambda v: (v.Y, v.Z)


def plan(z):
    """Cut a half level at z: u is x, v is y."""
    return Plane.XY.offset(z), lambda v: (v.X, v.Y)


def arc(cu, cv, r, a0, a1, n=24):
    return [(cu + r * math.cos(a0 + (a1 - a0) * i / n), cv + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def inner_cover(half):
    """The inner cover glass on its ledge, flush with the rim."""
    x0, x1, y0, y1 = case.cover_pocket()
    g = case.cover_gap()
    z = case.cover_ledge_z() + p.PRINT_COVER_TAPE
    return case.box(x0 + g, x1 - g, y0 + g, y1 - g, z, z + p.PRINT_COVER_SHEET)


def window_sheet():
    """The window glass on its seat, just inside the face."""
    bb = case.window_outline().bounding_box()
    z = case.window_seat_z() - p.PRINT_COVER_TAPE
    return case.box(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, z - p.PRINT_WINDOW_SHEET, z)


def screw(view, u, v_rim, sign=1):
    """An M2 screw and its insert, drawn: head in the counterbore, shank
    into the insert in the tray. sign is -1 for a half drawn upside down."""
    bore, depth = p.SCREW_HEAD_BORE
    seat = v_rim - sign * depth
    head = 2.0
    view.rect(u - p.INSERT_OD / 2, u + p.INSERT_OD / 2, case.Z_PCB_B, case.Z_PCB_B - p.INSERT_LENGTH, "insert")
    view.rect(u - 1.9, u + 1.9, seat, seat + sign * head, "screw")
    view.rect(u - 1.0, u + 1.0, seat, seat - sign * p.SCREW_LENGTH, "screw")


# --------------------------------------------------------------------------
# case-stack.svg
# --------------------------------------------------------------------------


def stack_section_a(svg, top):
    """A: Half A cut across at the middle fore-edge screw."""
    y = p.FORE_SCREWS_Y[1]
    svg.text(20, top, f"A  One half, cut across the middle (Half A at y = {y:g}, through a screw)", "head")
    svg.text(940, top, "To scale, heights 3 times widths. Seen from the top edge, outer face down", "small", "end")
    v = View(svg, -9.5, 80.5, -1.5, 15.0, 30, top + 180, 9.8, 29.4)
    plane, proj = across(y)
    v.shape(case.tray("A"), plane, proj, "tray")
    v.shape(case.bezel("A"), plane, proj, "bezel")
    v.shape(case.board_slab("A"), plane, proj, "board")
    v.shape(case.parts_solid("A"), plane, proj, "parts")
    v.shape(case.panel("A"), plane, proj, "panel")
    v.shape(inner_cover("A"), plane, proj, "sheet")
    v.shape(window_sheet(), plane, proj, "sheet")
    v.shape(model.cover_display(), plane, proj, "display")
    x, _ = case.screw_points("A")[1]
    screw(v, x, case.Z_RIM)
    ax, az = case.hinge_axis()
    v.line([(-9.5, az), (2.0, az)], "axis")

    def at(u, w):
        return v.pt(u, w)

    labels_top = [
        (40, "Middle knuckle", [", Half A's. The bezel's", "spine edge is an arc under it,", "so the barrels hold it down"], at(-4.0, az + 3.0)),
        (330, "Inner cover", [f", {p.PRINT_COVER_SHEET:g} mm glass, on", "the bezel's 1 mm step round the", "panel, flush with the rim"], at(30.0, case.cover_ledge_z() + 0.3)),
        (580, "Panel", [". Taped to the bezel's", "1.0 mm floor along its border,", "never under the active area"], at(45.0, case.Z_PANEL_BACK + 0.9)),
        (790, "Bezel", " sits on the tray's walls,|the whole outline wide. Its|floor clamps the board;|screws hold its fore-edge|(detail E)".split("|"), at(72.0, case.Z_RIM - 1.0)),
    ]
    for tx, title, lines, (px, py) in labels_top:
        svg.block(tx, top + 36, title, lines)
        svg.lead(tx + 40, top + 36 + 16 * len(lines) + 2, px, py)
    labels_bottom = [
        (40, "Board", [", component side down,", "in a lip 0.2 mm off its edge, on", "ledges, taped to the bezel's floor"], at(8.0, (case.Z_PCB_F + case.Z_PCB_B) / 2)),
        (290, "Window", [f", {p.PRINT_WINDOW_SHEET:g} mm glass,", "in a pocket in the face", "over the aperture"], at(20.0, case.Z_FACE + 0.3)),
        (510, "Cover display", [", face down on", f"a {model.cover_display().bounding_box().min.Z - case.window_seat_z():.1f} mm ledge, just clear of it.", "Foam pads on the board hold", "its back (not in this cut)"], at(45.0, 1.35)),
    ]
    base = top + 180 + 16.5 * 29.4 + 40
    for tx, title, lines, (px, py) in labels_bottom:
        svg.block(tx, base, title, lines)
        svg.lead(tx + 40, base - 14, px, py)
    return base + 90


def stack_section_b(svg, top):
    """B: the panel's tails fold under the board."""
    svg.text(20, top, "B  The panel's tails fold under the board", "head")
    svg.text(20, top + 18, "Half A cut from the bottom edge up, through the panel FPC (x = 39); heights 2.5 times widths", "small")
    v = View(svg, -0.5, 26.0, -0.5, 10.0, 30, top + 40, 17.0, 42.5)
    plane, proj = along(39.0)
    for shape, cls in ((case.tray("A"), "tray"), (case.bezel("A"), "bezel"), (case.board_slab("A"), "board"), (case.parts_solid("A"), "parts"), (case.panel("A"), "panel"), (inner_cover("A"), "sheet")):
        v.shape(shape, plane, proj, cls)
    fold = next(z for z in case.fold_zones("A") if "panel" in z.label).bounding_box()
    hi, lo = case.Z_PANEL_BACK + 0.25, case.Z_PCB_F - 0.3
    r = (hi - lo) / 2
    yc = fold.max.Y
    jy = j3_y(yc)
    path = [(case.panel("A").bounding_box().min.Y + 0.6, hi)] + arc(yc, lo + r, r, math.pi / 2, 3 * math.pi / 2) + [(jy, lo)]
    v.line(path, "flex")
    n1, n2, n3 = v.pt(path[0][0] + 0.5, hi), v.pt(yc - r, lo + r), v.pt(jy, lo - 0.6)
    svg.num(n1[0] + 40, n1[1] - 50, 1)
    svg.lead(n1[0] + 32, n1[1] - 44, *n1)
    svg.num(n2[0] - 30, n2[1] + 60, 2)
    svg.lead(n2[0] - 24, n2[1] + 52, *n2)
    svg.num(n3[0] + 30, n3[1] + 24, 3)
    svg.text(30, top + 40 + 10.5 * 42.5 + 18, "bottom edge", "small")
    svg.text(470, top + 40 + 10.5 * 42.5 + 18, "towards the top edge", "small", "end")
    lx, ly = 520, top + 60
    for i, (title, lines) in enumerate((
        ("The panel FPC", ["leaves the panel's bottom edge, down", "through the cut in the bezel's floor and", "the notch in the board's bottom edge."]),
        ("It folds back", ["under the board, no tighter than", "1 mm inside radius (MEC-06)."]),
        ("Into J3", [", its actuator locked. The frontlight", "tail does the same into J4, beside it."]),
    )):
        svg.num(lx, ly - 4 + i * 80, i + 1)
        svg.block(lx + 20, ly + i * 80, title, lines)
    svg.text(lx, ly + 240, "FPC path drawn by hand; the rest is the model.", "small")
    return top + 40 + 10.5 * 42.5 + 50


def j3_y(fold_y):
    """Where the panel FPC reaches J3 under Half A's board: the first part
    past the fold on the FPC's line (x = 39)."""
    y0 = min(b[2] for b in case.part_boxes("A") if b[0] <= 39.0 <= b[1] and b[2] > fold_y)
    return y0 + 1.0


def stack_section_c(svg, top):
    """C: closed, cut through the hinge flex."""
    y = (case.flex_span()[0] + case.flex_span()[1]) / 2
    svg.text(20, top, f"C  Closed, cut through the hinge flex (y = {y:.0f})", "head")
    svg.text(940, top, "To scale, heights 1.9 times widths", "small", "end")
    v = View(svg, -9.5, 80.0, -0.5, 19.5, 30, top + 30, 10.0, 19.0)
    plane, proj = across(y)
    for half, tray_cls in (("A", "tray"), ("B", "tray")):
        for shape, cls in ((case.tray(half), tray_cls), (case.bezel(half), "bezel"), (case.board_slab(half), "board"), (case.parts_solid(half), "parts"), (case.panel(half), "panel"), (inner_cover(half), "sheet")):
            placed = case.place_a(shape, 0) if half == "A" else shape
            v.shape(placed, plane, proj, cls)
    ax, az = case.hinge_axis()
    zf = model.hinge_flex_z()
    xc = p.HINGE_CONN_FROM_SPINE + p.BOARD_TO_WALL + p.MIN_WALL
    r = model.hinge_flex_wrap_radius()
    path = [(xc, zf), (ax, az - r)] + arc(ax, az, r, -math.pi / 2, -3 * math.pi / 2) + [(xc, 2 * az - zf)]
    v.line(path, "flex")
    v.line([(-9.5, az), (12.0, az)], "axis")
    svg.text(v.pt(-9.5, az)[0], v.pt(-9.5, az)[1] - 6, "hinge axis", "small")
    below = top + 30 + 20 * 19.0 + 30
    px, py = v.pt(ax - r, az - 1.5)
    svg.block(40, below, "Hinge flex", [": out of J6 under Half A's board, through Half A's spine notch, round the", "axis in the gap between the knuckles, in through Half B's spine notch and into J1", "under Half B's board. Opening the book unrolls it. Its connectors hold it."])
    svg.lead(60, below - 14, px, py)
    svg.block(40, below + 64, "Half A", [", the front cover, upside down over Half B. The rims meet; each panel faces", "the other behind its inner cover."])
    svg.text(40, below + 112, "Flex path drawn by hand; the rest is the model.", "small")
    return below + 130


def stack_detail_d(svg, top):
    """D: a button, cut along its plunger."""
    name = "L-NEXT"
    _, pos = p.SWITCHES["A"][name]
    svg.text(20, top, "D  A button, in detail", "head")
    svg.text(20, top + 18, f"Half A cut along {name}'s plunger (y = {pos:g}), on the fore-edge; to scale", "small")
    v = View(svg, 69.0, 81.0, 0.0, 9.6, 30, top + 40, 36.0)
    plane, proj = across(pos)
    for shape, cls in ((case.tray("A"), "tray"), (case.bezel("A"), "bezel"), (case.board_slab("A"), "board"), (case.parts_solid("A"), "parts"), (case.plunger("A", name), "plunger")):
        v.shape(shape, plane, proj, cls)
    _, _, outer, _ = case.wall_frame("fore")
    z = case.switch_z()
    taper, block, end = case.plunger_depths("A", name)
    cap_end = outer + p.CAP_PROUD
    pts = {
        1: (cap_end - 0.3, z),
        2: (cap_end - 2.5, z + p.PAGE_CAP[1] / 2 + 0.1),
        3: (cap_end - taper - 0.3, z - p.PAGE_CAP[1] / 2 - 0.3),
        4: (cap_end - end + 0.2, z),
    }
    offsets = {1: (40, -70), 2: (30, -110), 3: (0, 90), 4: (-40, -120)}
    for n, (u, w) in pts.items():
        px, py = v.pt(u, w)
        dx, dy = offsets[n]
        svg.num(px + dx, py + dy, n)
        svg.lead(px + dx * 0.8, py + dy * 0.8, px, py)
    lx, ly = 500, top + 60
    for i, (title, lines) in enumerate((
        ("Cap", [f", {p.CAP_PROUD:g} mm proud; still {p.CAP_PROUD - p.PLUNGER_GAP - p.SWITCH_TRAVEL:.2f} proud", "fully pressed."]),
        ("Plunger", [f", a separate print, in a bore {p.PLUNGER_BORE_GAP:g} mm", "clear through the solid wall."]),
        ("Flange", [": its 45 degree taper seats in the bore's", "mouth, so the plunger can't fall out. It prints", "standing on its cap."]),
        ("Nose", [f", {p.PLUNGER_GAP:g} mm off the switch's knob, under the", "board's edge, so the flange never reaches the", "board when pressed."]),
    )):
        svg.num(lx, ly - 4 + i * 72, i + 1)
        svg.block(lx + 20, ly + i * 72, title, lines)
    return top + 40 + 9.6 * 36.0 + 30


def stack_detail_e(svg, top):
    """E: a screw, cut across its insert."""
    x, y = case.screw_points("A")[1]
    svg.text(20, top, "E  A screw, in detail", "head")
    svg.text(20, top + 18, f"Half A at y = {y:g}, on the fore-edge; to scale", "small")
    v = View(svg, 69.0, 81.0, -0.5, 9.6, 30, top + 40, 36.0)
    plane, proj = across(y)
    for shape, cls in ((case.tray("A"), "tray"), (case.bezel("A"), "bezel"), (case.board_slab("A"), "board"), (case.panel("A"), "panel"), (inner_cover("A"), "sheet")):
        v.shape(shape, plane, proj, cls)
    screw(v, x, case.Z_RIM)
    edge = case.board_edge("A", "fore")
    pts = {
        1: (x, case.Z_RIM - 1.0),
        2: (x + p.INSERT_OD / 2 - 0.2, case.Z_PCB_B - 2.0),
        3: (case.fore_face() - 0.4, 2.5),
        4: (edge + 0.1, (case.Z_PCB_F + case.Z_PCB_B) / 2),
    }
    offsets = {1: (60, -40), 2: (70, 30), 3: (40, 60), 4: (-60, 70)}
    for n, (u, w) in pts.items():
        px, py = v.pt(u, w)
        dx, dy = offsets[n]
        svg.num(px + dx, py + dy, n)
        svg.lead(px + dx * 0.8, py + dy * 0.8, px, py)
    lx, ly = 500, top + 60
    for i, (title, lines) in enumerate((
        ("Head", [": M2 x 5, socket or pan, in a 4.4 mm", "counterbore below the rim. Snug, no more."]),
        ("Insert", [": M2 x 4, 3.5 mm OD, pressed in hot,", "flush with the wall's top."]),
        ("Wall", [": 1.2 mm round the insert and round", "the counterbore (MEC-07); the fore-edge", "stands out to 79.7 for them."]),
        ("Lip", [", 0.2 mm off the board's edge, the", "top of the solid round the board."]),
    )):
        svg.num(lx, ly - 4 + i * 64, i + 1)
        svg.block(lx + 20, ly + i * 64, title, lines)
    return top + 40 + 10.1 * 36.0 + 20


def case_stack():
    svg = Svg(960, 2560, "How each half of the print case goes together, and what holds each layer")
    y = stack_section_a(svg, 30)
    y = stack_section_b(svg, y + 20)
    y = stack_section_c(svg, y + 20)
    y = stack_detail_d(svg, y + 20)
    y = stack_detail_e(svg, y + 20)
    svg.height = int(y + 20)
    svg.write("case-stack.svg")


# --------------------------------------------------------------------------
# case-plan.svg
# --------------------------------------------------------------------------


def to_b(half, x, y):
    """A point of a half, the book open flat, in Half B's frame."""
    ax, _ = case.hinge_axis()
    return (2 * ax - x, y) if half == "A" else (x, y)


def plan_a(svg, top):
    svg.text(20, top, "A  Both halves open flat, inner faces up, bezels in", "head")
    svg.text(940, top, "To scale. Board, panels and covers left out", "small", "end")
    ax, az = case.hinge_axis()
    s = 3.3
    v = View(svg, 2 * ax - case.fore_face() - 1, case.fore_face() + 1, case.BOTTOM - 2.0, case.TOP + 2.0, 480 - (case.fore_face() - ax + 1) * s, top + 110, s)
    for half in ("A", "B"):
        flat = (lambda sh: case.place_a(sh, 180)) if half == "A" else (lambda sh: sh)
        plane, proj = plan(az - 0.05)
        v.shape(flat(case.tray(half)), plane, proj, "tray" if half == "A" else "trayb")
        plane, proj = plan(case.Z_RIM - 0.3)
        v.shape(flat(case.bezel(half)), plane, proj, "bezel")
        for name in p.SWITCHES[half]:
            plane, proj = plan(case.switch_z())
            v.shape(flat(case.plunger(half, name)), plane, proj, "plunger")
        for x, y in case.closure_magnet_centres():
            v.circle(*to_b(half, x, y), p.CLOSURE_MAGNET[0] / 2, "magnet")
        for x, y in case.screw_points(half):
            v.circle(*to_b(half, x, y), p.SCREW_HEAD_BORE[0] / 2, "screw")
    # The antenna's cable on Half A's floor, from U1's U.FL (dip-3jm.19).
    v.line([to_b("A", x, y) for x, y in case.antenna_cable_route()], "ghost")
    x0, x1, y0, y1 = case.antenna_pocket()
    v.rect(*sorted((to_b("A", x0, 0)[0], to_b("A", x1, 0)[0])), y0, y1, "ghost")
    sx, sy = p.HALL_SENSOR_XY
    ux, uy = to_b("A", sx, sy)
    v.rect(ux - 1.5, ux + 1.5, uy - 1.5, uy + 1.5, "ghost")
    v.circle(*to_b("B", sx, sy), p.TRIGGER_MAGNET[0] / 2 + 0.6, "ghost")
    cell = case.cell_solid().bounding_box()
    v.rect(cell.min.X, cell.max.X, cell.min.Y, cell.max.Y, "ghost")
    cx, cy = v.pt((cell.min.X + cell.max.X) / 2, cell.max.Y - 5)
    svg.text(cx, cy, "cell (section 6)", "small", "middle")
    tl = v.pt(2 * ax - case.fore_face(), case.TOP)
    svg.text(v.pt(2 * ax - 40, 0)[0], tl[1] - 12, "Half A (front cover)", "cap", "middle")
    svg.text(v.pt(40, 0)[0], tl[1] - 12, "Half B", "cap", "middle")
    svg.text(v.pt(ax, case.TOP)[0], tl[1] - 28, "top edge", "small", "middle")
    svg.text(v.pt(ax, case.BOTTOM)[0], v.pt(ax, case.BOTTOM)[1] + 30, "bottom edge", "small", "middle")
    left, right = 20, 775

    def label(x, y, title, lines, target):
        svg.block(x, y, title, lines)
        tx = x + 150 if x == left else x - 6
        svg.lead(tx, y + 16 * len(lines) - 10, *v.pt(*target))

    label(left, top + 60, "Closure magnets", [",", "two per bezel, in its", "fore-edge corners, open", "at the rim; each disc", "flush with it"], to_b("A", *case.closure_magnet_centres()[1]))
    label(left, top + 230, "U8", [" on Half A's board,", "facing the floor. It trips", "when the trigger magnet", "closes over it"], (ux, uy))
    label(left, top + 380, "Screws", [", five per half: three", "along the fore-edge, one", "at the spine end of the", "top and bottom edges;", "heads below the rim"], to_b("A", *case.screw_points("A")[0]))
    route = case.antenna_cable_route()
    label(left, top + 500, "Antenna cable", [" (dashed),", "Half A: from U1's U.FL", "down the spine side in a", "channel, to the antenna", "on the top edge; spare in", "the gutter behind it"], to_b("A", *route[3]))
    _, pos = p.SWITCHES["B"]["R-PREV"]
    label(right, top + 300, "Buttons", [": plungers,", "a page pair on each", "fore-edge, MENU and", "SELECT on the top", "edges (detail D)"], to_b("B", case.fore_face() + p.CAP_PROUD / 2, pos))
    label(right, top + 120, "Trigger magnet", [",", "Half B only, in the", "boss on the floor under", "the board, top flush"], to_b("B", sx, sy))
    base = v.pt(ax, case.BOTTOM - 2.0)[1] + 56
    svg.block(250, base, "Barrel", [": grey knuckles are Half A's, orange Half B's. The gap", "is where the hinge flex crosses. Each bezel's spine edge is", "an arc under the barrels, so they hold it down."])
    svg.lead(400, base - 14, *v.pt(ax, 30.0))
    svg.block(20, base + 80, "Taking a bezel out", [" (section 9): take out its five screws, then", "fold it up about the spine like opening a cover; its spine edge rolls", "out from under the barrels. The closure magnets come out with it."])
    return base + 150


def plan_b(svg, top):
    svg.text(20, top, "B  Closure magnet polarity, closed, cut through a bezel corner", "head")
    svg.text(940, top, "Not to scale", "small", "end")
    x0, y0 = 210, top + 40
    for i, half in enumerate(("A", "B")):
        yy = y0 + i * 62
        svg.add(f'<rect x="{x0}" y="{yy}" width="180" height="58" fill="#ffd98a" stroke="#a0700a"/>')
        my = yy + 10 if half == "A" else yy + 8
        svg.add(f'<rect x="{x0 + 45}" y="{my}" width="90" height="38" class="magnet"/>')
        face = my + 38 if half == "A" else my
        svg.add(f'<path d="M{x0 + 45},{face:.1f} L{x0 + 135},{face:.1f}" stroke="#fff" stroke-width="3"/>')
        svg.text(x0 - 20, yy + 34, f"Half {half}", "cap", "end")
    svg.lead(410, top + 92, x0 + 125, y0 + 60)
    svg.block(415, top + 80, "", ["White line: the face you marked, where the two", "discs touched when you snapped them together.", "It points to the rim in both halves, so the halves", "attract. Each disc sits flush with its rim.", "", "Glue goes under the disc, never on its top face."])
    return top + 200


def case_plan():
    svg = Svg(960, 1400, "Both halves of the print case open flat from above: magnets, screws, buttons and barrel")
    y = plan_a(svg, 30)
    y = plan_b(svg, y + 20)
    svg.height = int(y)
    svg.write("case-plan.svg")


# --------------------------------------------------------------------------
# sandwich.svg
# --------------------------------------------------------------------------


def sandwich():
    svg = Svg(960, 1300, "Building a half's sandwich and folding it into its tray")
    svg.text(20, 30, "Building the sandwich (section 6) and folding it in (section 7)", "head")
    svg.text(940, 30, "From the model; FPC paths drawn by hand", "small", "end")
    plane, proj = along(39.0)
    k = 3.0
    s = 14.0

    # 1: bezel floor down, panel in.
    svg.text(20, 80, "1", "head")
    svg.text(50, 80, "Bezel floor down. Tape strips along the panel's border; panel in face up, its FPC edge at the bottom edge", "note")
    v1 = View(svg, -1.0, 62.0, case.Z_PCB_B - 2.0, case.Z_RIM + 0.5, 30, 110, s, s * k)
    v1.shape(case.bezel("A"), plane, proj, "bezel")
    v1.shape(case.panel("A"), plane, proj, "panel")
    py0 = case.panel("A").bounding_box().min.Y
    v1.line([(py0 + 0.6, case.Z_PANEL_BACK + 0.25), (5.6, case.Z_PANEL_BACK + 0.25), (5.6, case.Z_PCB_B - 1.8)], "flex")
    lx, ly = v1.pt(7.0, case.Z_PCB_B - 1.4)
    svg.text(lx, ly, "the tails hang through the cut in the bezel's floor", "small")
    y1 = 110 + (case.Z_RIM + 0.5 - case.Z_PCB_B + 2.0) * s * k

    # 2: turned over on the cloth, board on, tails folded into J3.
    t2 = y1 + 40
    svg.text(20, t2, "2", "head")
    svg.text(50, t2, "Turned over on a soft cloth, rim down. Board on the bezel's floor, component side up; each tail folded over", "note")
    svg.text(50, t2 + 18, "the board's edge into its connector (main J3 panel, J4 frontlight), no tighter than 1 mm inside radius, locked", "note")
    flip_base = case.Z_RIM

    def flipped(shape):
        return shape.mirror(Plane.XY.offset(flip_base / 2)).moved(case.Location((0, 0, 0)))

    v2 = View(svg, -1.0, 62.0, -0.8, case.Z_RIM - case.Z_FLOOR + 0.3, 30, t2 + 40, s, s * k)
    for shape, cls in ((case.bezel("A"), "bezel"), (case.panel("A"), "panel"), (case.board_slab("A"), "board"), (case.parts_solid("A"), "parts")):
        v2.shape(flipped(shape), plane, proj, cls)
    v2.rect(-1.0, 62.0, -0.6, 0.0, "cloth")
    zb = case.Z_RIM - (case.Z_PANEL_BACK + 0.25)
    zc = case.Z_RIM - (case.Z_PCB_F - 0.3)
    r = (zc - zb) / 2
    fold = next(z for z in case.fold_zones("A") if "panel" in z.label).bounding_box()
    jy = j3_y(fold.max.Y)
    path = [(py0 + 0.6, zb)] + arc(fold.max.Y, zb + r, r, -math.pi / 2, -3 * math.pi / 2) + [(jy, zc)]
    v2.line(path, "flex")
    fx, fy = v2.pt(fold.max.Y - r, zb + r)
    svg.text(fx - 10, fy - 50, "fold", "small")
    svg.lead(fx, fy - 46, fx, fy)
    jx, jyy = v2.pt(jy, zc)
    svg.text(jx + 60, jyy - 40, "J3: the locked actuator is all that holds the tail", "small")
    svg.lead(jx + 58, jyy - 36, jx, jyy)
    y2 = t2 + 40 + (case.Z_RIM - case.Z_FLOOR + 1.1) * s * k

    # 3: folded in about the hinge, cut across.
    t3 = y2 + 40
    svg.text(20, t3, "3", "head")
    svg.text(50, t3, "Half A, cut across (section 7): hold the sandwich up along the spine, its curved spine edge against the barrels, and", "note")
    svg.text(50, t3 + 18, "fold it down like closing a cover. It rolls in under the barrels; the board drops into its lip, the display into its pocket", "note")
    ax, az = case.hinge_axis()
    y = 60.0
    plane3, proj3 = across(y)
    sw = case.bezel("A") + case.board_slab("A") + case.parts_solid("A") + case.panel("A") + model.cover_display()
    angle = 18
    lifted = sw.rotate(Axis((ax, 0, az), (0, 1, 0)), -angle)
    v3 = View(svg, -10.0, 80.0, -1.0, 34.0, 30, t3 + 40, 10.0, 10.0)
    v3.shape(case.tray("A"), plane3, proj3, "tray")
    for shape, cls in ((case.bezel("A"), "bezel"), (case.board_slab("A"), "board"), (case.parts_solid("A"), "parts"), (case.panel("A"), "panel"), (model.cover_display(), "display")):
        v3.shape(shape.rotate(Axis((ax, 0, az), (0, 1, 0)), -angle), plane3, proj3, cls)
    v3.geom(section(sw, plane3, proj3).boundary.buffer(0.08), "ghost")
    r_arc = 60.0
    a0, a1 = math.radians(angle) - 0.02, 0.02
    pts = [v3.pt(ax + r_arc * math.cos(-a), az + r_arc * math.sin(a)) for a in (a0 + (a1 - a0) * i / 20 for i in range(21))]
    svg.arrow("M" + " L".join(f"{x:.1f},{yy:.1f}" for x, yy in pts))
    hx, hy = v3.pt(ax + 4.0, az)
    lx, ly = v3.pt(-8.0, -1.0)
    svg.text(lx, ly + 22, "the barrels: the bezel's curved spine edge rolls in under them", "small")
    svg.lead(lx + 20, ly + 10, hx, hy)
    svg.text(lx, ly + 40, "dashed: where it lands; then three screws through the bezel's fore-edge", "small")
    svg.height = int(t3 + 40 + 35 * 10.0 + 50)
    svg.write("sandwich.svg")


# --------------------------------------------------------------------------
# flex-clamp.svg
# --------------------------------------------------------------------------


def flex_clamp():
    """The flex clamp variant (dip-3jm.46): Half A cut across the flex, and
    the foam's place on the bezel's underside. The other figures are drawn
    from the plain case, so the variant is switched on for this one only."""
    clamp = p.FLEX_CLAMP
    p.FLEX_CLAMP = True
    case.bezel.cache_clear()
    try:
        _flex_clamp()
    finally:
        p.FLEX_CLAMP = clamp
        case.bezel.cache_clear()


def _flex_clamp():
    svg = Svg(960, 1000, "Where the flex clamp's foam goes")
    svg.text(20, 30, "The flex clamp (mise run case:clamp): foam beside the board, never on it", "head")
    svg.text(940, 30, "From the model; flex and foam drawn by hand", "small", "end")
    f0, f1 = case.flex_span()
    y = p.HINGE_CONN_Y["A"]
    zf = model.hinge_flex_z()
    flex_top = zf + p.HINGE_FLEX_THICKNESS / 2
    edge = case.board_local("A").bounding_box().min.X
    foam_x = edge - p.BOARD_LIP_GAP
    j6 = p.HINGE_CONN_FROM_SPINE + edge

    # A: cut across the flex.
    svg.text(20, 75, f"A  Half A cut across the flex (y = {y:g}), sandwich in, to scale", "head")
    k = 40.0
    v = View(svg, -1.5, 11.0, 0.5, case.Z_RIM + 0.3, 40, 100, k)
    plane, proj = across(y)
    for shape, cls in ((case.tray("A"), "tray"), (case.bezel("A"), "bezel"), (case.board_slab("A"), "board"), (case.parts_solid("A"), "parts"), (case.panel("A"), "panel"), (inner_cover("A"), "sheet")):
        v.shape(shape, plane, proj, cls)
    v.rect(0.0, foam_x, flex_top, case.Z_PCB_B, "foam")
    jb = next(b for b in case.part_boxes("A") if b[2] < y < b[3] and b[0] < 8)
    v.line([(-1.5, zf), (jb[0] + 0.8, zf)], "flex")
    pts = {
        1: (foam_x / 2, (flex_top + case.Z_PCB_B) / 2),
        2: (foam_x / 2, zf - 1.0),
        3: (-0.8, zf),
        4: (edge, (case.Z_PCB_F + case.Z_PCB_B) / 2),
        5: (jb[0] + 0.8, zf),
    }
    offsets = {1: (-30, -150), 2: (-40, 90), 3: (-10, 120), 4: (40, -150), 5: (60, 110)}
    for n, (u, w) in pts.items():
        px, py = v.pt(u, w)
        dx, dy = offsets[n]
        svg.num(px + dx, py + dy, n)
        svg.lead(px + dx * 0.8, py + dy * 0.8, px, py)
    bottom = 100 + (case.Z_RIM + 0.3 - 0.5) * k
    lx, ly = 590, 120
    for i, (title, lines) in enumerate((
        ("Foam", [f", {p.FLEX_CLAMP_FOAM:g} mm tape, stuck to the bezel's", f"underside. It fills the {foam_x:.1f} mm between", f"the spine face and the board's edge, and", f"squeezes to {case.Z_PCB_B - flex_top:.2f} mm on the flex."]),
        ("Clamp floor", [", printed in the spine wall's slot,", "level with the flex's underside."]),
        ("Hinge flex", [", out through the slot to the barrels."]),
        ("Board edge", [": the foam stops here. Past it the", "board itself covers the flex."]),
        ("J6", [", where the flex plugs in, under the board."]),
    )):
        svg.num(lx, ly - 4 + i * 80, i + 1)
        svg.block(lx + 20, ly + i * 80, title, lines)

    # B: the bezel on the cloth, where to stick the foam.
    t = bottom + 50
    svg.text(20, t, "B  The sandwich on the cloth (section 6, step 3), board side up, at the spine edge", "head")
    svg.text(20, t + 20, "Stick the foam here before the sandwich goes in: centred on J6, from the bezel's spine edge to the board's edge.", "note")
    s = 24.0
    m = 5.0
    pv = View(svg, -2.0, 14.0, f0 - m, f1 + m, 60, t + 50, s)
    pv.rect(0.0, 14.0, f0 - m, f1 + m, "bezel")
    board = case.board_local("A").bounding_box()
    pv.rect(board.min.X, 14.0, f0 - m, f1 + m, "board")
    pv.rect(jb[0], jb[1], jb[2], jb[3], "parts")
    pv.rect(0.0, foam_x, f0, f1, "foam")
    w = p.HINGE_FLEX_WIDTH / 2
    pv.rect(-2.0, jb[0] + 0.8, y - w, y + w, "ghost")
    ox = 60 + 16.0 * s + 60
    for i, (title, lines) in enumerate((
        ("Foam", [f", {foam_x:.1f} x {f1 - f0:.1f} mm: {foam_x:.1f} mm from the bezel's spine", f"edge to the board's edge, {f1 - f0:.1f} mm along it, centred on", "J6. On the bezel only, never on the board."]),
        ("Dashed", [": where the flex lies once it is plugged into J6", "and the sandwich is in."]),
    )):
        svg.num(ox, t + 86 + i * 80, i + 1)
        svg.block(ox + 20, t + 90 + i * 80, title, lines)
    fx, fy = pv.pt(foam_x / 2, f1 - 1.0)
    svg.num(fx, fy, 1)
    gx, gy = pv.pt(-1.0, y + w - 1.0)
    svg.num(gx, gy, 2)
    jx, jy = pv.pt((jb[0] + jb[1]) / 2, jb[3])
    svg.text(jx, jy - 8, "J6", "small", "middle")
    sx, sy = pv.pt(0.0, f0 - m)
    svg.text(sx, sy + 20, "spine edge", "small", "middle")
    bx, by = pv.pt(board.min.X + 4.0, f0 - m)
    svg.text(bx, by + 20, "board", "small", "middle")
    t = t + 50 + (f1 - f0 + 2 * m) * s + 60
    t = trim_foam(svg, t, y, edge)
    svg.height = int(t + 20)
    svg.write("flex-clamp.svg")


def trim_foam(svg, top, y, edge):
    """C: the foam cut wide, laid against the board's edge and trimmed
    flush with the bezel's spine edge, cut across on the cloth."""
    svg.text(20, top, "C  Cutting it to width in place, cut across on the cloth, board side up, to scale", "head")
    plane, proj = across(y)

    def flipped(shape):
        return shape.mirror(Plane.XY.offset(case.Z_RIM / 2))

    under = case.Z_RIM - case.Z_PCB_B  # the bezel's underside, face up
    wide = 4.0
    k = 32.0
    steps = (
        ("1", "Lay a 4 mm strip against", "the board's edge"),
        ("2", "Trim down the bezel's", "spine edge, cutting outwards"),
        ("3", "Left: foam from the board's", "edge to the bezel's"),
    )
    for i, (n, l1, l2) in enumerate(steps):
        x0 = 30 + i * 310
        v = View(svg, -4.0, 4.5, 0.0, 8.5, x0, top + 70, k)
        for shape, cls in ((case.bezel("A"), "bezel"), (case.board_slab("A"), "board")):
            v.shape(flipped(shape), plane, proj, cls)
        if i < 2:
            v.rect(edge - wide, edge, under, under + p.FLEX_CLAMP_FOAM, "foam")
        else:
            v.rect(0.0, edge, under, under + p.FLEX_CLAMP_FOAM, "foam")
            v.geom(sbox(edge - wide, under, 0.0, under + p.FLEX_CLAMP_FOAM).boundary.buffer(0.03), "ghost")
        if i == 0:
            ax0, ay0 = v.pt(edge - wide - 0.3, under + p.FLEX_CLAMP_FOAM / 2)
            ax1, ay1 = v.pt(edge - 0.1, under + p.FLEX_CLAMP_FOAM / 2)
            svg.arrow(f"M{ax0:.1f},{ay0:.1f} L{ax1:.1f},{ay1:.1f}")
        if i == 1:
            v.geom(Polygon([(-0.05, under + 0.05), (0.0, under), (0.35, under + 0.9), (0.35, 8.4), (-0.05, 8.4)]), "screw")
            bx, by = v.pt(0.9, 8.0)
            bx1, by1 = v.pt(0.9, under + p.FLEX_CLAMP_FOAM + 0.6)
            svg.arrow(f"M{bx:.1f},{by:.1f} L{bx1:.1f},{by1:.1f}")
        sx, sy = v.pt(0.0, 0.0)
        svg.num(x0 + 12, top + 40, int(n))
        svg.text(x0 + 30, top + 36, l1, "note")
        svg.text(x0 + 30, top + 52, l2, "note")
        if i == 0:
            lx, ly = v.pt(edge - wide / 2, under + p.FLEX_CLAMP_FOAM)
            svg.text(lx, ly - 8, "foam", "small", "middle")
            bx, by = v.pt(edge + 1.4, under + 0.4)
            svg.text(bx, by - 30, "board", "small", "middle")
            ex, ey = v.pt(0.0, under)
            svg.text(ex - 10, ey + 22, "bezel's spine edge", "small", "end")
            svg.lead(ex - 12, ey + 14, ex, ey + 2)
    return top + 70 + 8.5 * k + 10


def main():
    case_stack()
    case_plan()
    sandwich()
    flex_clamp()
    print(f"wrote {[f.name for f in sorted(FIGURES.glob('*.svg')) if f.name in ('case-stack.svg', 'case-plan.svg', 'sandwich.svg', 'flex-clamp.svg')]}")


if __name__ == "__main__":
    main()
