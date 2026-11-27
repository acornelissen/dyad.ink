"""Thread drawings for the M2 CNC case's JLCCNC quote (MEC-02, dip-s5l.8).

JLCCNC wants a 2D drawing for any part with threads. Each threaded part
gets one A4 page at 1:1: its plan from the rim side, every tapped hole
numbered, and a table of the holes. The holes are read from the very piece
written as STEP (build_cnc.pieces), where each is its 1.25 mm tap drill, so
the drawing can't disagree with the model JLCCNC quotes from.

Positions are from two datums: A, the fore-edge face, and B, the bottom
end face. Both are long flat faces on every threaded part.
"""

import datetime
from dataclasses import dataclass

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from build123d import GeomType, Plane, Vector
from matplotlib.patches import Circle as CirclePatch
from matplotlib.patches import Polygon
from OCP.BRepAdaptor import BRepAdaptor_Surface

import params as p

THREAD = "M1.6 x 0.35-6H"
TAP_DRILL = p.CNC_SCREW_TAP[0]
A4 = (297.0, 210.0)  # landscape, mm


@dataclass(frozen=True)
class Hole:
    x: float  # in the piece's frame, as written to STEP
    y: float
    depth: float  # of the tap drill, from where it enters
    top: bool  # enters from the rim side (+z), else from the outer face


def thread_holes(shape):
    """Every tap drill in a piece: its cylindrical faces, joined by axis."""
    found = {}
    for f in shape.faces():
        if f.geom_type != GeomType.CYLINDER:
            continue
        cyl = BRepAdaptor_Surface(f.wrapped).Cylinder()
        if abs(cyl.Radius() - TAP_DRILL / 2) > 1e-3:
            continue
        d = cyl.Axis().Direction()
        if abs(abs(d.Z()) - 1.0) > 1e-6:
            raise ValueError(f"tap drill not along z at {f.center()}")
        loc = cyl.Axis().Location()
        key = (round(loc.X(), 3), round(loc.Y(), 3))
        bb = f.bounding_box()
        lo, hi = found.get(key, (bb.min.Z, bb.max.Z))
        found[key] = (min(lo, bb.min.Z), max(hi, bb.max.Z))
    holes = []
    for (x, y), (z0, z1) in found.items():
        above = shape.is_inside(Vector(x, y, z1 + 0.05))
        below = shape.is_inside(Vector(x, y, z0 - 0.05))
        if above == below:
            raise ValueError(f"hole at {(x, y)} is not blind from one side")
        holes.append(Hole(x, y, z1 - z0, top=not above))
    return holes


def datums(stem, shape):
    """(x of datum A, its direction into the part, y of datum B). Half A's
    pieces are turned about the hinge, so their fore edge is at their
    smallest x; Half B's at their largest."""
    bb = shape.bounding_box()
    if stem.endswith("-a"):
        return bb.min.X, 1.0, bb.min.Y
    return bb.max.X, -1.0, bb.min.Y


def thread_min(stem, hole):
    """The full thread each hole needs: the length of screw in it, the
    screw less the part it clamps (screws are measured head included)."""
    if stem.startswith("frame"):
        return p.CNC_RING_SCREW_LENGTH - p.CNC_RING
    if hole.top:
        return p.CNC_SCREW_LENGTH - p.CNC_RING
    return p.CNC_FRONT_SCREW_LENGTH - p.FRONT_FRAME_THICKNESS


def screw(stem, hole):
    if stem.startswith("frame"):
        return p.CNC_RING_SCREW_LENGTH
    return p.CNC_SCREW_LENGTH if hole.top else p.CNC_FRONT_SCREW_LENGTH


def rows(stem, shape):
    """The hole table, ordered by Y then X from the datums."""
    ax, sign, by = datums(stem, shape)
    out = []
    for h in thread_holes(shape):
        out.append(
            {
                "x": round(sign * (h.x - ax), 2),
                "y": round(h.y - by, 2),
                "hole": h,
                "thread": thread_min(stem, h),
                "screw": screw(stem, h),
                # Under 0.25 mm of drill past the thread wants a bottoming tap.
                "bottoming": h.depth - thread_min(stem, h) < 0.25,
            }
        )
    out.sort(key=lambda r: (r["y"], r["x"]))
    return out


def _outlines(shape, z):
    """Each face of the section at z as (outer, [inner]) point lists."""
    out = []
    for f in shape.intersect(Plane.XY.offset(z)).faces():
        def pts(w):
            return [(v.X, v.Y) for v in w.positions([i / 300 for i in range(301)])]
        out.append((pts(f.outer_wire()), [pts(w) for w in f.inner_wires()]))
    return out


def _draw_section(ax, shape, z, colour):
    for outer, inners in _outlines(shape, z):
        ax.add_patch(Polygon(outer, closed=True, fc=colour, ec="#333333", lw=0.3))
        for inner in inners:
            ax.add_patch(Polygon(inner, closed=True, fc="white", ec="#333333", lw=0.3))


def draw(stem, shape, path, date=None):
    """One A4 page at 1:1 for a threaded piece."""
    date = date or datetime.date.today().isoformat()
    table = rows(stem, shape)
    bb = shape.bounding_box()
    fig = plt.figure(figsize=(A4[0] / 25.4, A4[1] / 25.4))
    # The view, 1:1: axes sized in mm on the page.
    margin = 6.0
    vx0, vy0 = 14.0, 32.0
    vw, vh = bb.size.X + 2 * margin, bb.size.Y + 2 * margin
    ax = fig.add_axes((vx0 / A4[0], vy0 / A4[1], vw / A4[0], vh / A4[1]))
    ax.set_xlim(bb.min.X - margin, bb.max.X + margin)
    ax.set_ylim(bb.min.Y - margin, bb.max.Y + margin)
    ax.set_aspect("equal")
    ax.axis("off")
    # The floor (under the tray's leather recess) for the outline, and the
    # walls above it.
    _draw_section(ax, shape, min(1.0, 0.3 * bb.max.Z), "#e4e7ea")
    _draw_section(ax, shape, bb.max.Z * 0.55, "#b8c0c8")
    major = p.CNC_SCREW_THREAD / 2
    for i, r in enumerate(table, 1):
        h = r["hole"]
        style = "-" if h.top else "--"
        ax.add_patch(CirclePatch((h.x, h.y), major, fill=False, ec="#c0392b", lw=0.8, ls=style))
        ax.plot([h.x - 1.4, h.x + 1.4], [h.y, h.y], color="#c0392b", lw=0.3)
        ax.plot([h.x, h.x], [h.y - 1.4, h.y + 1.4], color="#c0392b", lw=0.3)
        ax.annotate(f"{i}", (h.x, h.y), xytext=(h.x + 3.0, h.y + 2.0), fontsize=6.5, color="#c0392b", fontweight="bold")
    da, sign, db = datums(stem, shape)
    ax.plot([da, da], [bb.min.Y, bb.max.Y], color="#1f4e79", lw=1.6)
    ax.text(da - sign * 1.5, bb.max.Y + 1.5, "A", fontsize=9, color="#1f4e79", fontweight="bold", ha="center")
    ax.plot([bb.min.X, bb.max.X], [db, db], color="#1f4e79", lw=1.6)
    ax.text(bb.max.X + 1.5, db - 1.0, "B", fontsize=9, color="#1f4e79", fontweight="bold", va="top")

    def text(x, y, s, **kw):
        fig.text(x / A4[0], y / A4[1], s, **kw)

    text(14, 200, f"dyad.ink M2 case: {stem}, threaded holes", fontsize=13, fontweight="bold", va="top")
    text(14, 192, f"6061-T6, brushed and clear anodised (matte).  Units mm.  Scale 1:1 on A4.  {date}", fontsize=8, va="top")
    text(14, 27, "Viewed from the rim side, the outer face down, as in the STEP. Solid circle: tapped from this side.\n"
         "Dashed: tapped from the outer face. Blue: datum A, the fore-edge face; datum B, the bottom end face.",
         fontsize=6.5, va="top", color="#444444")
    # The hole table and notes.
    tx = vx0 + vw + 10.0
    head = ["#", "X from A", "Y from B", "Thread", f"Tap drill Ø{TAP_DRILL:g}, deep", "Full thread, min", "From", "Screw"]
    cols = [0, 7, 25, 43, 70, 100, 127, 150]
    y = 180.0
    for c, hdr in zip(cols, head):
        text(tx + c, y, hdr, fontsize=6.8, fontweight="bold", va="top")
    y -= 5.0
    for i, r in enumerate(table, 1):
        h = r["hole"]
        cells = [
            str(i),
            f"{r['x']:.2f}",
            f"{r['y']:.2f}",
            THREAD,
            f"{h.depth:.1f}",
            f"{r['thread']:.1f}" + (" *" if r["bottoming"] else ""),
            "rim side" if h.top else "outer face",
            f"M1.6 x {r['screw']:g} csk",
        ]
        for c, cell in zip(cols, cells):
            text(tx + c, y, cell, fontsize=6.8, va="top")
        y -= 4.6
    notes = [
        f"1. {len(table)} tapped holes, all {THREAD}, blind. The STEP carries each as its Ø{TAP_DRILL:g} tap drill.",
        "2. Full thread at least to the depth given, so the screw seats before it bottoms.",
        "   * Under 0.25 of drill past the thread: use a bottoming tap.",
        "3. Mask the threads from anodising, or tap after anodising.",
        "4. Positions are for checking. The STEP governs every other dimension.",
        "5. General tolerance ISO 2768-m unless the quote states tighter.",
    ]
    y -= 6.0
    for n in notes:
        text(tx, y, n, fontsize=6.8, va="top")
        y -= 4.2
    fig.savefig(path)
    plt.close(fig)
    return table


def threaded(pieces):
    """The (stem, piece) pairs that carry tapped holes."""
    return [(stem, shape) for stem, shape in pieces if thread_holes(shape)]

