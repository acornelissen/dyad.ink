"""Draw the Rev A print case figures in docs/figures from the model (dip-3jm.18).

Run with `mise run figures`. Every outline is a section of the model in
case.py; only the labels, the FPC paths and the screws are drawn by hand.
The figures went stale with each change to the case, so they are drawn
here instead of by hand. hinge-pins.svg and the other figures are not.

- case-stack.svg: one half cut across, the panel tails, the closed book
  through the hinge flex, a button and a screw in detail.
- case-plan.svg: both halves open flat from above, and the closure magnets'
  polarity.
- sandwich.svg: lowering the assembled sandwich into its tray.
- flex-clamp.svg: tape placement and the rolling flex.
"""

import math
from functools import cache
from html import escape
from pathlib import Path

import shapely
from build123d import Plane
from shapely.geometry import Polygon
from shapely.geometry import box as sbox

import case
import model
import params as p
import print_route

tray = cache(case.tray)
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
      .tape { fill: #215ba8; stroke: #16406e; stroke-width: 1; }
      .wrap { fill: none; stroke: #784626; stroke-width: 5; }
      .frame { fill: #486274; stroke: #243944; stroke-width: 1; }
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
    """The inner cover glass retained under the frame."""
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
    _, depth = p.SCREW_HEAD_BORE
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
    v.shape(tray("A"), plane, proj, "tray")
    v.shape(case.bezel("A"), plane, proj, "bezel")
    v.shape(case.frame("A"), plane, proj, "frame")
    v.shape(case.front_frame(), plane, proj, "frame")
    v.shape(case.board_slab("A"), plane, proj, "board")
    v.shape(case.parts_solid("A"), plane, proj, "parts")
    v.shape(case.panel("A"), plane, proj, "panel")
    v.shape(inner_cover("A"), plane, proj, "sheet")
    v.shape(window_sheet(), plane, proj, "sheet")
    v.shape(model.cover_display(), plane, proj, "display")
    x, _ = case.screw_points("A")[1]
    screw(v, x, case.Z_BEZEL_TOP)
    ax, az = case.hinge_axis()
    v.line([(-9.5, az), (2.0, az)], "axis")

    def at(u, w):
        return v.pt(u, w)

    labels_top = [
        (40, "Knuckle", ["on Half A. The pin axis", f"is {-ax:.2f} mm from the spine face.", f"The flat gap is {p.PRINT_OPEN_SPINE_GAP:.2f} mm."], at(ax, az + 1.9)),
        (322, "Inner glass", [f"is {p.PRINT_COVER_SHEET:g} mm thick.", "The screwed frame holds it", "against the bezel ledge."], at(30,case.cover_ledge_z()+0.15)),
        (560, "Panel", ["on the bezel floor.", "Tape around the border.", "Keep the active area clear."], at(45,case.Z_PANEL_BACK+0.9)),
        (770, "Bezel", ["clamps the board.", "Five screws hold it", "to the tray (detail E)."], at(73,case.Z_BEZEL_TOP-1)),
    ]
    for tx, title, lines, (px, py) in labels_top:
        svg.block(tx, top + 36, title, lines)
        svg.lead(tx + 40, top + 36 + 16 * len(lines) + 2, px, py)
    labels_bottom = [
        (40, "Board", [", component side down,", "in a lip 0.2 mm off its edge, on", "ledges, taped to the bezel's floor"], at(8.0, (case.Z_PCB_F + case.Z_PCB_B) / 2)),
        (290, "Window", [f", {p.PRINT_WINDOW_SHEET:g} mm glass,", "in a pocket in the face", "over the aperture"], at(20.0, case.window_seat_z() - 0.15)),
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
    v = View(svg, -0.5, 26.0, -0.5, 10.5, 30, top + 40, 17.0, 42.5)
    plane, proj = along(39.0)
    for shape, cls in ((tray("A"), "tray"), (case.bezel("A"), "bezel"), (case.board_slab("A"), "board"), (case.parts_solid("A"), "parts"), (case.panel("A"), "panel"), (inner_cover("A"), "sheet"), (case.frame("A"), "frame")):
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
    svg.text(30, top + 40 + 11.0 * 42.5 + 18, "bottom edge", "small")
    svg.text(470, top + 40 + 11.0 * 42.5 + 18, "towards the top edge", "small", "end")
    lx, ly = 520, top + 60
    for i, (title, lines) in enumerate((
        ("The panel FPC", ["leaves the panel's bottom edge, down", "through the cut in the bezel's floor and", "the notch in the board's bottom edge."]),
        ("It folds back", ["under the board, no tighter than", "1 mm inside radius (MEC-06)."]),
        ("Into J3", [", its actuator locked. The frontlight", "tail does the same into J4, beside it."]),
    )):
        svg.num(lx, ly - 4 + i * 80, i + 1)
        svg.block(lx + 20, ly + i * 80, title, lines)
    svg.text(lx, ly + 240, "FPC path drawn by hand; the rest is the model.", "small")
    return top + 40 + 11.0 * 42.5 + 50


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
    v = View(svg, -9.5, 80.0, -1.5, 23.5, 30, top + 30, 10.0, 19.0)
    plane, proj = across(y)
    angle = print_route.closed_angle()
    for half in ("A", "B"):
        parts = [(tray(half), "tray"), (case.bezel(half), "bezel"),
                 (case.board_slab(half), "board"), (case.parts_solid(half), "parts"),
                 (case.panel(half), "panel"), (inner_cover(half), "sheet"), (case.frame(half), "frame")]
        if half == "A":
            parts.extend([(case.front_frame(), "frame"), (window_sheet(), "sheet"), (model.cover_display(), "display")])
        for shape, cls in parts:
            v.shape(case.place_a(shape, angle) if half == "A" else shape, plane, proj, cls)
    _, az = case.hinge_axis()
    flex, wrap = print_route.route(angle)
    v.line(wrap, "wrap")
    v.line(flex, "flex")
    v.line([(-9.5, az), (12.0, az)], "axis")
    svg.text(v.pt(-9.5, az)[0], v.pt(-9.5, az)[1] - 6, "pin axis", "small")
    below = top + 30 + 25 * 19 + 30
    svg.block(40, below, "Hinge flex", ["(orange) runs from J6 on Half A to J1 on Half B.", "Strong tape secures the stationary ends. Leave the moving bend free."])
    svg.block(540, below, "Leatherette", ["(brown) spans the gap.", "Bond the faces only. The bridge turns inward."])
    svg.text(40, below + 56, "Half A closes over Half B. The two inner frames meet at the fore-edge. Cable and wrap thickness exaggerated.", "small")
    return below + 84


def stack_detail_d(svg, top):
    """D: a button, cut along its plunger."""
    name = "L-NEXT"
    _, pos = p.SWITCHES["A"][name]
    svg.text(20, top, "D  A button, in detail", "head")
    svg.text(20, top + 18, f"Half A cut along {name}'s plunger (y = {pos:g}), on the fore-edge; to scale", "small")
    v = View(svg, 69.0, 81.0, 0.0, 9.6, 30, top + 40, 36.0)
    plane, proj = across(pos)
    for shape, cls in ((tray("A"), "tray"), (case.bezel("A"), "bezel"), (case.board_slab("A"), "board"), (case.parts_solid("A"), "parts"), (case.plunger("A", name), "plunger")):
        v.shape(shape, plane, proj, cls)
    _, _, outer, _ = case.wall_frame("fore")
    z = case.switch_z()
    taper, _, end = case.plunger_depths("A", name)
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
    v = View(svg, 69.0, 81.0, -0.5, 10.8, 30, top + 40, 36.0)
    plane, proj = across(y)
    for shape, cls in ((tray("A"), "tray"), (case.bezel("A"), "bezel"), (case.board_slab("A"), "board"), (case.panel("A"), "panel"), (inner_cover("A"), "sheet"), (case.frame("A"), "frame")):
        v.shape(shape, plane, proj, cls)
    screw(v, x, case.Z_BEZEL_TOP)
    edge = case.board_edge("A", "fore")
    pts = {
        1: (x, case.Z_BEZEL_TOP - 1.0),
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
    return top + 40 + 11.3 * 36.0 + 20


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
        v.shape(flat(tray(half)), plane, proj, "tray" if half == "A" else "trayb")
        plane, proj = plan(case.Z_BEZEL_TOP - 0.3)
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
    v.circle(*to_b("B", sx, sy), p.PRINT_TRIGGER_MAGNET[0] / 2 + 0.6, "ghost")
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
    svg.block(250, base, "Hinge", ["with grey knuckles on A and orange on B.", f"The 25 mm flex crosses the {p.PRINT_OPEN_SPINE_GAP:.2f} mm gap between the spine faces.", "Two steel pins let the halves turn. Screws secure each bezel."])
    svg.lead(400, base - 14, *v.pt(ax, 30.0))
    svg.block(20, base + 80, "Removing a bezel", ["(section 9). Remove the inner frame and five bezel screws.", "Lift the sandwich straight up. Keep slack in the display and hinge cables."])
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
    svg = Svg(960, 1300, "Building a half's sandwich and lowering it into its tray")
    svg.text(20, 30, "Building the sandwich (section 6) and lowering it into the tray (section 7)", "head")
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
    svg.text(50, t2, "Turned over on a soft cloth, bezel down. Board on the bezel's floor, component side up; each tail folded over", "note")
    svg.text(50, t2 + 18, "the board's edge into its connector (main J3 panel, J4 frontlight), no tighter than 1 mm inside radius, locked", "note")
    flip_base = case.Z_BEZEL_TOP

    def flipped(shape):
        return shape.mirror(Plane.XY.offset(flip_base / 2)).moved(case.Location((0, 0, 0)))

    v2 = View(svg, -1.0, 62.0, -0.8, case.Z_RIM - case.Z_FLOOR + 0.3, 30, t2 + 40, s, s * k)
    for shape, cls in ((case.bezel("A"), "bezel"), (case.panel("A"), "panel"), (case.board_slab("A"), "board"), (case.parts_solid("A"), "parts")):
        v2.shape(flipped(shape), plane, proj, cls)
    v2.rect(-1.0, 62.0, -0.6, 0.0, "cloth")
    zb = flip_base - (case.Z_PANEL_BACK + 0.25)
    zc = flip_base - (case.Z_PCB_F - 0.3)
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

    # 3: straight insertion.
    t3 = y2 + 40
    svg.text(20, t3, "3", "head")
    svg.text(50, t3, "With the book flat, align the board with the tray lip. Lower the assembly straight down and keep it level.", "note")
    svg.text(50, t3+18, "Seat the display between its guides. Secure the bezel with three fore-edge screws and two spine-end screws.", "note")
    plane3, proj3 = across(60.0)
    v3 = View(svg, -10, 80, -1, 29, 30, t3+40, 10)
    v3.shape(tray("A"), plane3, proj3, "tray")
    for shape, cls in ((case.bezel("A"), "bezel"), (case.board_slab("A"), "board"),
                       (case.parts_solid("A"), "parts"), (case.panel("A"), "panel"),
                       (model.cover_display(), "display")):
        v3.shape(shape.translate((0,0,17)), plane3, proj3, cls)
    for x in (10, 40, 70):
        sx, sy = v3.pt(x, 15)
        svg.arrow(f"M{sx},{sy} v65")
    svg.height = int(t3 + 400)
    svg.write("sandwich.svg")


def flex_clamp():
    """Show the tape boundary and the three nominal cable paths."""
    svg = Svg(960, 724, "Tape placement and hinge travel")
    svg.text(32, 38, "Hinge flex   /   Tape placement", "head")
    svg.text(32, 68, "Apply strong tape after seating and locking each end. Keep the moving bend clear.", "note")
    y = p.HINGE_CONN_Y["A"]
    plane, proj = across(y)
    v = View(svg, -1.4, 6, 2.6, 6.8, 32, 96, 64)
    for part, cls in ((tray("A"),"tray"), (case.bezel("A"),"bezel"),
                      (case.board_slab("A"),"board"), (case.parts_solid("A"),"parts")):
        v.shape(part, plane, proj, cls)
    z = case.hinge_cable_z()
    release = p.PRINT_FLEX_RELEASE
    v.line([(-1.4,z),(p.REV_A_HINGE_TIP,z)],"flex")
    v.rect(release, case.board_local("A").bounding_box().min.X-p.BOARD_LIP_GAP,z+0.04,z+0.16,"tape")
    for x in (0,release):
        v.line([(x, z+0.25),(x,6.4)],"axis")
    x0, yy = v.pt(0,6.15)
    x1, _ = v.pt(release,6.15)
    svg.arrow(f"M{x0},{yy} H{x1}")
    svg.text((x0+x1)/2, yy-10, f"{release:.2f} mm", "cap", "middle")
    svg.text(32,395,"Half A through J6. Blue marks the tape location. Tape thickness exaggerated.","small")
    svg.block(535,130,"1   Seat the cable",["in J6 on A and J1 on B.", "Lock both actuators. Mark the seated ends so", "you can spot any movement."])
    svg.block(535,217,"2   Leave the first 0.85 mm free",["from each spine", "face. Tape the stationary end. Keep adhesive", "off the moving span and the actuator."])
    svg.block(535,305,"3   Open and close slowly.",["Check for pulling", "at the tape edge and both sockets. Repeat with", "the one-piece wrap temporarily attached."])
    svg.text(32,455,"25 mm flex   /   26.3 mm leatherette bridge", "head")
    svg.text(928,455,"Orange flex   •   Brown wrap", "cap","end")
    for i,(title,angle) in enumerate((("Closed",print_route.closed_angle()),("Half open",90),("Flat",180))):
        flex,wrap = print_route.route(angle)
        centre = (wrap[0]+wrap[-1])/2
        u,v = centre
        view = View(svg,u-15,u+15,v-12,v+12,50+i*310,480,8)
        view.line(wrap,"wrap")
        view.line(flex,"flex")
        svg.text(170+i*310,698,title,"cap","middle")
    svg.write("flex-clamp.svg")


def main():
    case_stack()
    case_plan()
    sandwich()
    flex_clamp()
    print(f"wrote {[f.name for f in sorted(FIGURES.glob('*.svg')) if f.name in ('case-stack.svg', 'case-plan.svg', 'sandwich.svg', 'flex-clamp.svg')]}")


if __name__ == "__main__":
    main()
