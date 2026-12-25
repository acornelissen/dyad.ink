"""Rev A JLCCNC pack. Read the actual STEP solids and pair them with vector drawings."""

import hashlib
import math
import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from build123d import GeomType, import_step
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, Rectangle
from OCP.BRepAdaptor import BRepAdaptor_Surface

import build_cnc

PARTS = ("tray-a", "tray-b", "bezel-a", "bezel-b", "frame-a", "frame-b", "frame-front")
ISSUE = "A-06"
INK, BLUE, RED, LIGHT = "#172938", "#006b79", "#a6361c", "#eaf1f3"


@dataclass(frozen=True)
class Hole:
    kind: str
    x: float
    y: float
    depth: float


def inspect_part(name, solid):
    """T and F are taps from opposite faces. C denotes a verified countersink."""
    if len(solid.solids()) != 1 or not solid.is_valid:
        raise ValueError(f"{name}: bad solid")
    bb = solid.bounding_box()
    cones, axes, pins = set(), [], []
    for f in solid.faces():
        b = f.bounding_box()
        if f.geom_type == GeomType.CONE and abs(b.size.X - 3.2) < 1e-4:
            if abs(b.size.Z - 0.7) > 1e-4:
                raise ValueError("Check countersink angle")
            cones.add((round(b.center().X, 4), round(b.center().Y, 4), round(b.min.Z, 3)))
        if f.geom_type != GeomType.CYLINDER:
            continue
        cyl = BRepAdaptor_Surface(f.wrapped).Cylinder()
        axis, loc = cyl.Axis().Direction(), cyl.Axis().Location()
        dia = round(2 * cyl.Radius(), 4)
        if abs(axis.Y()) > 0.99999 and dia in (1.5, 1.55):
            pins.append((dia, round(loc.Z(), 3), round(b.size.Y, 3), round(loc.X(), 4)))
        if abs(axis.Z()) > 0.99999 and dia in (1.25, 1.8) and f.area > 1:
            kind = "C" if dia == 1.8 else ("F" if name == "tray-a" and b.min.Z < 0.01 else "T")
            axes.append(Hole(kind, round(loc.X(), 4), round(loc.Y(), 4), round(b.size.Z, 3)))
    expected = {
        "tray-a": (5, 4, 0),
        "tray-b": (5, 0, 0),
        "bezel": (10, 0, 5),
        "frame": (0, 0, 10),
        "frame-front": (0, 0, 4),
    }
    family = name if name.startswith("tray") or name == "frame-front" else name.split("-")[0]
    if tuple(sum(h.kind == k for h in axes) for k in "TFC") != expected[family]:
        raise ValueError(f"{name}: unexpected hole count")
    tap_depth = {"tray-a": 4.5, "tray-b": 4.3, "bezel-a": 2.8}.get(name, 2)
    for h in axes:
        if h.kind == "C":
            cones.remove((h.x, h.y, 0.0 if name == "frame-front" else h.depth))
        elif h.depth != (4.4 if h.kind == "F" else tap_depth):
            raise ValueError(f"{name}: tap depth changed")
    if cones:
        raise ValueError(f"{name}: unmatched countersink")
    if name.startswith("tray"):
        want = [(1.5, 10.9, d) for d in (3.5, 3.5, 6, 6)] if name == "tray-a" else [(1.55, 9.7, 6.6)] * 2
        fore = bb.min.X if name == "tray-a" else bb.max.X
        if sorted(v[:3] for v in pins) != want or any(abs(abs(v[3] - fore) - 81.073) > 0.001 for v in pins):
            raise ValueError(f"{name}: hinge changed")
    return sorted(axes, key=lambda h: (h.kind, h.y, h.x))


def match(holes):
    """Hole coordinates in the exported open-book assembly, before drawing transforms."""

    def pattern(name, kind):
        return {(h.x, h.y) for h in holes[name] if h.kind == kind}

    pairs = [(f"tray-{s}", "T", f"bezel-{s}") for s in "ab"]
    pairs += [(f"bezel-{s}", "T", f"frame-{s}") for s in "ab"]
    for source, kind, dest in pairs + [("tray-a", "F", "frame-front")]:
        if pattern(source, kind) != pattern(dest, "C"):
            raise ValueError(f"Fastener mismatch between {source} and {dest}")


def projection(ax, shape, direction, up, cx, cy):
    """Orthographic hidden-line removal. All plotted coordinates are paper mm."""
    visible, _ = shape.project_to_viewport(direction, up, (0, 0, 0))
    paths = []
    for edge in visible:
        n = 1 if edge.geom_type == GeomType.LINE else min(160, max(12, math.ceil(edge.length * 3)))
        paths.append([(v.X, v.Y) for v in edge.positions([j / n for j in range(n + 1)])])
    xmin, ymin = (min(pt[i] for path in paths for pt in path) for i in (0, 1))
    xmax, ymax = (max(pt[i] for path in paths for pt in path) for i in (0, 1))
    dx, dy = cx - (xmax + xmin) / 2, cy - (ymax + ymin) / 2
    ax.add_collection(
        LineCollection([[(x + dx, y + dy) for x, y in line] for line in paths], colors=INK, linewidths=0.42)
    )
    return dx, dy


def notes(name):
    tray, bezel = name.startswith("tray"), name.startswith("bezel")
    if tray:
        usable, total = (3.70, 4.50) if name == "tray-a" else (3.50, 4.30)
        yield (
            "T   /   INSIDE   +Z",
            f"5 × M1.6 × 0.35–6H blind. Full usable thread {usable:.2f} min.",
            f"{total:.2f} total depth MAX incl. tool point. Flat bottom / thread mill as needed.",
        )
        if name == "tray-a":
            yield (
                "F   /   OUTSIDE   −Z",
                "4 × M1.6 × 0.35–6H blind. Full usable thread 3.00 min.",
                "4.40 total depth MAX incl. point. Keep 0.80 boss roof intact.",
            )
        if name == "tray-a":
            yield (
                "HINGE   /   RETAINING",
                "Ø1.498–1.503 finished. Enter both ends, 16.50 total depth each.",
                "Interrupted bore. 3.50 outer land + 6.00 blind land per end.",
            )
        else:
            yield (
                "HINGE   /   RUNNING",
                "2 × Ø1.550–1.570 THRU, one 6.60 long knuckle per end.",
                "Maintain both open ends. No anodic build-up in finished bores.",
            )
        yield (
            "COMMON HINGE AXIS",
            f"81.073 from fore edge, {10.9 if name == 'tray-a' else 9.7:.3f} above outside face, both ±0.02.",
            "All lands within one Ø0.010 axis zone parallel to Y. Report sizes.",
        )
        yield (
            "OUTSIDE   /   −Z",
            "0.60 deep wrap recess. Keep 14.10 spine opening clear.",
            "Brush exposed border and knuckles along Y. Do not brush recess.",
        )
        if name == "tray-a":
            yield (
                "WINDOW   /   −Z",
                "50.50 × 75.50 seat, depth 0.40. Preserve antenna and U.FL holes.",
                "Card roof 0.565 NOM, 0.50 MIN. Square edge. Reset Ø1.20, lead-in Ø1.35.",
            )
    elif bezel:
        stock = 2.80 if name == "bezel-a" else 2.00
        yield (
            "T   /   THROUGH",
            f"10 × M1.6 × 0.35–6H THRU. Full thread through {stock:.2f} stock.",
            "Ø1.25 model pilots. Do not countersink or add inserts at T.",
        )
        yield (
            "PANEL SEAT",
            "62.87 × 105.93 clear between straight faces, +0.05 / 0.",
            "Keep corner reliefs and tail cutouts. Stock 2.00 ±0.03."
            if stock == 2
            else "Pocket 2.00 ±0.03 from +Z. Leave ledge 0.80 ±0.03 above −Z.",
        )
        if name == "bezel-a":
            yield (
                "USB SHELL CLEARANCE   /   −Z",
                "2 J1 slots, depth 0.90 +0.05 / 0. Through ledge per STEP.",
                "Keep 2 mm support band clear of burrs. Port roof 1.00 before bevel.",
            )
        yield (
            "MAGNET FLOORS",
            f"2 × Ø5.20 pockets from +Z. Leave {stock - 1.20:.2f} nominal floor.",
            "Do not break through. Protect thin webs and panel edges.",
        )
    elif name != "frame-front":
        yield (
            "GLASS SEAT   /   −Z",
            "65.40 × 117.40, +0.05 / 0. Depth 0.40 ±0.03.",
            "Keep 1.30 nominal lip. Remove burrs without rounding the seat.",
        )
        yield (
            "THIN WALL   /   REVIEW",
            "2 × Ø5.20 blind pockets from −Z. Leave 0.80 nominal skin.",
            "Confirm finished thickness. No breakthrough or thickening.",
        )
    else:
        yield (
            "FRONT WINDOW   /   OUTSIDE",
            "Exposed face is −Z. Preserve glass overlap and the STEP chamfers.",
            "Brush along Y. Verify four holes against tray-a outside pattern F.",
        )
    if not tray:
        yield (
            "C   /   CLEARANCE",
            "Ø1.80 THRU, countersink Ø3.20 × 90° on " + ("−Z." if name == "frame-front" else "+Z."),
            "Check Ø3.00 flat head seats flush or below. Do not tap C.",
        )
    if name == "frame-front":
        yield (
            "ASSEMBLY REFERENCE",
            "U and V are local to this frame. Match to tray-a from the STEP.",
            "Four Ø3.00 screw heads. Keep window and outer surfaces mark-free.",
        )
    if tray or bezel:
        yield (
            "BUTTONS   /   SPLIT AT JOINT",
            "Assembled page slots 6.40 × 3.00, top 4.40 × 3.60, R1.40 top.",
            "Each half-profile ±0.05 from STEP. Keep joint step ≤0.05 assembled.",
        )
    if not tray:
        yield (
            "DISTORTION",
            "Flatness 0.10 max across mating lands, free after finishing.",
            "Support during machining. Protect all thin sections from distortion.",
        )


def draw(name, shape, holes, pdf, digest):
    fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 420), ylim=(0, 297))
    ax.axis("off")

    def text(x, y, s, size=8, color=INK, bold=False, align="left"):
        ax.text(
            x,
            y,
            s,
            fontsize=size,
            color=color,
            weight="bold" if bold else "normal",
            ha=align,
            va="center",
            fontfamily="DejaVu Sans",
            zorder=5,
        )

    def line(x, y, u, v, c=INK, w=0.5):
        ax.plot([x, u], [y, v], color=c, lw=w)

    def dim(x, y, u, v, value):
        line(x, y, u, v)
        for a, b in ((x, y), (u, v)):
            line(a - 1, b - 1, a + 1, b + 1)
        text((x + u) / 2, (y + v) / 2 + 3, value, 8, BLUE, True, "center")

    bb = shape.bounding_box()
    width, length, high = bb.size.X, bb.size.Y, bb.size.Z
    front = name == "frame-front"
    left = name.endswith("-a") or front
    xref = bb.min.X if left else bb.max.X
    ax.add_patch(Rectangle((7, 7), 406, 283, fill=False, ec=INK, lw=0.85))
    text(13, 281, "dyad.ink    /    REV A     •     CNC", 13, BLUE, True)
    text(134, 281, name.upper(), 16, INK, True)
    text(407, 281, f"{ISSUE}     /     {name}.step     /     1 OF 1", 11, INK, True, "right")
    line(7, 273, 413, 273)
    line(237, 7, 237, 273)
    text(13, 265, "01    +Z   /   LOOKING DOWN", 9, BLUE, True)
    text(129, 265, "02    −Z   /   REVERSE SIDE", 9, BLUE, True)
    for side, cx in ((1, 64), (-1, 180)):
        dx, dy = projection(ax, shape, (0, 0, side * 500), (0, 1, 0), cx, 181)
        labels = []
        for idx, h in enumerate(holes, 1):
            if (h.kind == "F" or front) != (side < 0):
                continue
            x, y = side * h.x + dx, h.y + dy
            col = RED if h.kind == "C" else BLUE
            reach = 4 if abs(x - cx) < 16 else 8
            ex = x + (reach if x < cx else -reach)
            ey = y + (7 if y < 181 else -7)
            if name.startswith("bezel") and h.kind == "T" and abs(y - 181) > 54:
                ey += 6 if y < 181 else -6
            if any(math.hypot(ex - u, ey - v) < 6.2 for u, v in labels):
                raise ValueError(f"Overlapping labels on {name}")
            labels.append((ex, ey))
            line(x, y, ex, ey, col, 0.7)
            ax.add_patch(Circle((ex, ey), 2.85, color=col, zorder=4))
            text(ex, ey, f"{h.kind}{idx}", 6.2, "white", True, "center")
        dim(cx - width / 2, 254, cx + width / 2, 254, f"{width:.3f}  REF")
        for edge in (cx - width / 2, cx + width / 2):
            line(edge, 181 + length / 2 + 2, edge, 256, BLUE, 0.35)
    x = 64 - width / 2 - 9
    dim(x, 181 - length / 2, x, 181 + length / 2, "")
    ax.text(x - 2, 181, f"{length:.2f}", ha="center", va="center", rotation=90, fontsize=8, color=BLUE)
    for y in (181 - length / 2, 181 + length / 2):
        line(x - 2, y, 64 - width / 2 - 1, y, BLUE, 0.35)
    projection(ax, shape, (0, -500, 0), (0, 0, 1), 64, 94)
    projection(ax, shape, (0, 500, 0), (0, 0, 1), 180, 94)
    text(13, 107, "03    BOTTOM END   /   −Y", 8, BLUE, True)
    text(129, 107, "04    TOP END   /   +Y", 8, BLUE, True)
    projection(ax, shape, (-500 if left else 500, 0, 0), (0, 0, 1), 121, 66)
    text(13, 79, "05    FORE EDGE" if not front else "05    SIDE", 8, BLUE, True)
    text(228, 79, f"Z ENVELOPE   {high:.3f} REF", 8, BLUE, True, "right")
    line(7, 52, 237, 52)
    text(
        13,
        45,
        "6061-T6    /    QTY 1    /    CLEAR ANODISE    /    FINE LINEAR BRUSH ON EXPOSED FACES ALONG Y",
        9,
        INK,
        True,
    )
    text(
        13,
        36,
        "Mill to matching STEP. Dimensions in mm after finish. General ±0.10 unless specified. No scaling or mirroring.",
        8.5,
    )
    text(
        13,
        29,
        "Deburr lightly. Keep sharp functional edges, threads and precision bores clear. No tumble or logo. Protect bonding lands.",
        8.5,
    )
    text(
        13,
        22,
        "Check mating parts as one set. Obtain approval for deviations, thin walls or any conflict before cutting.",
        8.5,
    )
    text(13, 13, f"A3    /    1:1    /    DO NOT SCALE     •     STEP SHA-256   {digest[:20]}", 8, BLUE, True)
    text(244, 265, "HOLE CENTRES    /    BOTH FACES USE VIEW 01 COORDINATES", 10, BLUE, True)
    ref = "left edge" if front else ("left fore edge" if left else "right fore edge")
    text(
        244,
        257,
        f"U from {ref} {'rightwards' if left else 'leftwards'}. V upwards from bottom end. Ignore chamfers.",
        8.5,
    )
    legend = "T / F = tap the modelled Ø1.25 pilots. C = countersunk clearance. See entry views."
    if name.startswith("frame"):
        legend = "C = countersunk clearance only. No threads on this part."
    text(244, 250, legend, 8.5)
    for i, h in enumerate(holes):
        col, row = divmod(i, 8)
        x, y = 244 + 83 * col, 233 - row * 6.3
        if not row:
            ax.add_patch(Rectangle((x, 237), 80, 6, color=LIGHT))
            for off, label in ((2, "ID"), (26, "U"), (55, "V")):
                text(x + off, 240, label, 8, INK, True)
        text(x + 2, y, f"{h.kind}{i + 1}", 8, RED if h.kind == "C" else BLUE, True)
        text(x + 26, y, f"{abs(h.x - xref):.3f}")
        text(x + 55, y, f"{h.y - bb.min.Y:.3f}")
    y = 178
    for title, a, b in notes(name):
        line(244, y + 4, 406, y + 4, BLUE)
        text(244, y, title, 8.5, BLUE, True)
        text(244, y - 6, a, 9)
        text(244, y - 12, b, 8.5)
        y -= 22
    if name.startswith(("tray", "bezel")):
        text(244, y, "BUTTON CENTRES    /    ASSEMBLED", 8.5, BLUE, True)
        z = 5.00 if name.endswith("-a") else 4.60
        text(244, y - 6, f"From bottom V 46.60 and 54.20. Top U 16.10. All Z {z:.2f} from tray outside.", 8.4)
    fig.savefig(pdf, metadata={"CreationDate": None, "Title": f"dyad.ink {name} {ISSUE}"})
    plt.close(fig)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def package():
    root = build_cnc.OUT / f"JLCCNC-{ISSUE}"
    parts = root / "01-metal"
    parts.mkdir(parents=True, exist_ok=True)
    holes = {}
    files = []
    for name in PARTS:
        step = parts / f"{name}.step"
        pdf = step.with_suffix(".pdf")
        shutil.copyfile(build_cnc.OUT / step.name, step)
        shape = import_step(step)
        holes[name] = inspect_part(name, shape)
        draw(name, shape, holes[name], pdf, sha(step))
        files.extend([step, pdf])
    match(holes)
    print("PASS 7 STEP solids, 34 taps matched to 34 countersinks, 6 hinge lands")
    for doc in ("ORDER.md", "INSPECTION.md"):
        path = root / doc
        shutil.copyfile(Path(__file__).parent / "jlccnc" / doc, path)
        files.append(path)
    manifest = root / "SHA256SUMS"
    manifest.write_text("".join(f"{sha(f)}  {f.relative_to(root)}\n" for f in files))
    with zipfile.ZipFile(root.with_suffix(".zip"), "w", zipfile.ZIP_DEFLATED) as pack:
        for path in files + [manifest]:
            pack.write(path, path.relative_to(root))


if __name__ == "__main__":
    package()
