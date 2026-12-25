"""Render the rear-loaded Rev B case after exporting the individual STEP files.

From the repository root (render_wide imports Rev A's material helpers) run
mise exec -- env -u DYADINK_REV uv run --isolated --only-group mechanical --with mitsuba==3.9.1 python mechanical/reference/render_revb.py

The glass and display share an opaque surface finish. The ribbon uses nominal
width about its mean centreline, omitting the lateral jog and end notches.
"""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import mitsuba as mi
import numpy as np
from build123d import Plane, Polygon, Pos, extrude, import_step
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from shapely.geometry import LineString

from render_wide import T, color, grain, mat, mesh

OUT = Path(__file__).resolve().parents[1] / "exports" / "revb-fdm"
VIEWS = ("closed", "half-open", "open", "exploded")


def materials(tmp):
    charcoal = mat([0.033, 0.039, 0.043], 0.41)
    chestnut = mat([0.191, 0.069, 0.032], 0.47)
    metal = mat([0.36, 0.37, 0.38], 0.18)
    lcd = mat([0.104, 0.132, 0.122], 0.17)
    return {
        "shell": charcoal,
        "carrier": charcoal,
        "backer": charcoal,
        "keepers": charcoal,
        "retainer_screws": metal,
        "spacer": mat([0.36, 0.38, 0.38]),
        "buttons": mat([0.089, 0.098, 0.11]),
        "panel": mat([0.14, 0.15, 0.15]),
        "page": mat([0.636, 0.629, 0.591], 0.19),
        "lcd": lcd,
        "window": lcd,
        "mask": charcoal,
        "tabs": charcoal,
        "lcd_screws": metal,
        "board": mat([0.051, 0.114, 0.081]),
        "cell": mat([0.35, 0.37, 0.38]),
        "pins": metal,
        "nuts": metal,
        "inserts": mat([0.61, 0.34, 0.075]),
        "pcb_screws": metal,
        "case_screws": metal,
        "magnets": metal,
        "hide": {
            "type": "bumpmap",
            "texture": {
                "type": "bitmap",
                "filename": str(tmp / "grain.png"),
                "raw": True,
            },
            "scale": 0.043,
            "bsdf": chestnut,
        },
        "wrap": {"type": "twosided", "material": chestnut},
        "flex": {"type": "twosided", "material": mat([0.022, 0.023, 0.024])},
    }


def prepare(src, tmp):
    grain(tmp)
    for side in "AB":
        names = [
            "panel",
            "shell",
            "carrier",
            "keepers",
            "retainer_screws",
            "spacer",
            "backer",
            "page",
            "hide",
            "board",
            "buttons",
            "magnets",
            "nuts",
            "inserts",
            "pcb_screws",
            "case_screws",
        ]
        names.extend(
            ["lcd", "window", "mask", "tabs", "lcd_screws"]
            if side == "A"
            else ["cell", "pins"]
        )
        for name in names:
            stem = f"{side}-{name}"
            step = src / f"{stem}.step"
            if name in ("magnets", "buttons") and not step.exists():
                continue
            obj = tmp / f"{stem}.obj"
            solid = import_step(step)
            mesh(obj, solid.mirror(Plane.YZ) if side == "A" else solid)
            if name == "hide":
                # Project obliquely so vertical edges have finite UV area.
                lines = obj.read_text().splitlines()
                for j, line in enumerate(lines):
                    if line.startswith("vt "):
                        x, y, z = map(float, lines[j - 1].split()[1:])
                        lines[j] = f"vt {(x + 0.37 * z) / 48} {(y + 0.59 * z) / 48}"
                obj.write_text("\n".join(lines) + "\n")


def ribbons(tmp, layout, index):
    centre = np.mean(layout["flex_span"])
    for name, thickness, (lo, hi) in [
        ("wrap", 0.5, layout["tab"]),
        ("flex", 0.07, (centre - 8.25, centre + 8.25)),
    ]:
        line = LineString(layout["paths"][index][name])
        poly = line.buffer(thickness / 2, cap_style="flat", join_style="mitre")
        if not poly.is_valid or poly.interiors:
            raise ValueError(f"{name} folds through itself in {VIEWS[index]}")
        sec = Plane.XZ * Polygon(*list(poly.exterior.coords)[:-1], align=None)
        mesh(tmp / f"{name}.obj", Pos(0, lo, 0) * extrude(sec, hi - lo, dir=(0, 1, 0)))


def assemble(tmp, layout, index):
    mats = materials(tmp)
    objects = {}

    def add(path, tr, name):
        objects[path.stem] = {
            "type": "obj",
            "filename": str(path),
            "to_world": tr,
            "face_normals": True,
            "bsdf": mats[name],
        }

    # Source halves use positive local X towards the buttons. The mesh writer
    # reverses A's winding for the mirror. Rotate the pair for the front view.
    exploded = index == 3
    if not exploded:
        angle = layout["angles"][index]
        axis = T.translate([-layout["ax"], 0, -layout["az"]])
        pose = T.rotate([0, 1, 0], 90 if index == 0 else 0)
        b = T.rotate([0, 1, 0], angle / 2 - 90) @ axis
        turns = {"A": pose @ T.scale([-1, 1, 1]) @ b, "B": pose @ b}
        ribbons(tmp, layout, index)
        for name in ("wrap", "flex"):
            # Paths are already expressed in the fixed half's coordinates.
            add(tmp / f"{name}.obj", turns["A"], name)
    for path in sorted(tmp.glob("[AB]-*.obj")):
        side, name = path.stem.split("-")
        if exploded:
            if side != "A":
                continue
            lift = {
                "hide": -12,
                "board": 16,
                "window": 2,
                "mask": 4,
                "lcd": 7,
                "tabs": 10,
                "lcd_screws": 12,
                "inserts": 30,
                "nuts": 21,
                "pcb_screws": -6,
                "case_screws": -6,
                "carrier": 67,
                "page": 58,
                "spacer": 52,
                "panel": 46,
                "backer": 37,
                "keepers": 30,
                "retainer_screws": 24,
                "magnets": 39,
            }
            tr = T.translate([0, 0, lift.get(name, 0)]) @ T.scale([-1, 1, 1])
        else:
            tr = turns[side]
        add(path, tr, name)
    return objects


def camera(objects, direction):
    # Frame each pose from the actual transformed vertices, including buttons.
    points = []
    for obj in objects.values():
        with open(obj["filename"]) as f:
            v = np.array(
                [row.split()[1:] for row in f if row.startswith("v ")], dtype=float
            )
        m = np.array(obj["to_world"].matrix)
        points.append(v @ m[:3, :3].T + m[:3, 3])
    xyz = np.vstack(points)
    rotation = T.look_at(origin=direction, target=[0, 0, 0], up=[0, 1, 0])
    basis = np.array(rotation.matrix)[:3, :3]
    projected = xyz @ basis
    centre = (projected.min(0) + projected.max(0)) / 2 @ basis.T
    w, h, _ = np.ptp(projected, axis=0)
    span = max(w, h * 1.25) * 0.59
    cam = T.look_at(
        origin=centre + np.array(direction) * 230, target=centre, up=[0, 1, 0]
    )
    return cam @ T.scale([span, span, 1]), xyz[:, 2].min() - 0.02


def render(objects, path, index, preview):
    direction = [
        [1.0, -0.83, 1.52],
        [0.20, -1.04, 1.68],
        [0.31, -0.86, 1.82],
        [-1.16, -0.75, 0.80],
    ][index]
    cam, floor = camera(objects, direction)
    width = 520 if preview else 1500
    scene = {
        "type": "scene",
        "integrator": {"type": "path", "max_depth": 4},
        "sensor": {
            "type": "orthographic",
            "to_world": cam,
            "film": {
                "type": "hdrfilm",
                "width": width,
                "height": width * 4 // 5,
                "rfilter": {"type": "gaussian"},
            },
        },
        "env": {"type": "constant", "radiance": color([0.24, 0.26, 0.29])},
        "floor": {
            "type": "rectangle",
            "to_world": T.translate([0, 0, floor]) @ T.scale(1200),
            "bsdf": {"type": "diffuse", "reflectance": color([0.93, 0.92, 0.89])},
        },
        **objects,
    }
    for j, (position, power, size) in enumerate(
        [
            ([-560, -90, 710], 3.8, 325),
            ([610, -110, 365], 2.0, 260),
            ([40, 860, 245], 2.8, 250),
        ]
    ):
        scene[f"lamp{j}"] = {
            "type": "rectangle",
            "to_world": T.look_at(origin=position, target=[0, 60, 0], up=[0, 1, 0])
            @ T.scale([size, size, 1]),
            "emitter": {"type": "area", "radiance": color([power] * 3)},
        }
    image = mi.render(mi.load_dict(scene), spp=5 if preview else 48)
    rgb = np.asarray(
        mi.Bitmap(image).convert(mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.UInt8, True),
        dtype=float,
    )
    smooth = gaussian_filter(rgb, (1.45, 1.45, 0))
    weight = np.clip((abs(rgb - smooth).mean(axis=2) - 16) / 14, 0, 1)[:, :, None]
    Image.fromarray(np.uint8(rgb * weight + smooth * (1 - weight))).save(path)


def overview(dest):
    from matplotlib.font_manager import findfont

    sheet = Image.new("RGB", (1648, 1520), "#f6f5f2")
    draw = ImageDraw.Draw(sheet)
    font = findfont("DejaVu Sans")
    draw.text(
        (32, 20),
        "dyad.ink   /   Rev B    ·    PETG-CF",
        "#172e35",
        ImageFont.truetype(font, 40),
    )
    for i, title in enumerate(
        ["Closed", "Half open", "Fully open", "Main half, exploded"]
    ):
        x, y = 32 + i % 2 * 800, 96 + i // 2 * 710
        draw.text((x, y), title, "#172e35", ImageFont.truetype(font, 26))
        with Image.open(dest / f"{VIEWS[i]}.png") as view:
            sheet.paste(view.resize((780, 624), Image.Resampling.LANCZOS), (x, y + 44))
    sheet.save(dest / "overview.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--source", type=Path, default=OUT)
    args = parser.parse_args()
    dest = args.source / ("preview" if args.preview else "views")
    dest.mkdir(parents=True, exist_ok=True)
    layout = json.loads((args.source / "layout.json").read_text())
    with TemporaryDirectory() as tmp:
        prepare(args.source, Path(tmp))
        for index, name in enumerate(VIEWS):
            print(f"Rendering {name}", flush=True)
            render(
                assemble(Path(tmp), layout, index),
                dest / f"{name}.png",
                index,
                args.preview,
            )
    overview(dest)


if __name__ == "__main__":
    main()
