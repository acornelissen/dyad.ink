"""Exterior and hinge views from the CNC solids and moving sections.

Run from mechanical/reference with
mise x -- uv run --only-group mechanical --with mitsuba==3.9.1 --with pillow python render_wide.py

Fastener heads and surface materials illustrate the finish. The flex is
drawn at its nominal width about the slot centre, ignoring its lateral jog.
"""

from pathlib import Path
from tempfile import TemporaryDirectory

import mitsuba as mi
import numpy as np
from build123d import Align, Box, Cone, Plane, Polygon, Pos, Rot, extrude
from PIL import Image
from scipy.ndimage import gaussian_filter
from shapely.geometry import LineString

import case as c
import cnc_case as m
import cnc_route
import params as p
from build_cnc import OUT


def mesh(path, *shapes):
    with path.open("w") as f:
        k = 1
        for solid in shapes:
            vertices, faces = solid.tessellate(0.015, 0.1)
            for v in vertices:
                f.write(f"v {v.X:f} {v.Y:f} {v.Z:f}\n")
                if "hide" in path.stem:
                    f.write(f"vt {v.X / 48:f} {v.Y / 48:f}\n")
            for face in faces:
                # A is mirrored across the hinge. Reverse its winding for shading.
                ids = [str(i + k) for i in face]
                if path.stem.startswith("A"):
                    ids.reverse()
                if "hide" in path.stem:
                    ids = [i + "/" + i for i in ids]
                f.write("f " + " ".join(ids) + "\n")
            k += len(vertices)


def heads(points, z, front=False, diameter=3.0):
    s = Cone(0.8, 1.5, 0.7, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for a in [0, 90]:
        s -= Pos(0, 0, 0.56) * Rot(0, 0, a) * Box(1.78, 0.31, 0.6)
    if diameter != 3.0:
        s = s.scale(diameter / 3.0)
    if front:
        s = s.mirror(Plane.XY)
    depth = 0.7 * diameter / 3.0 + 0.01
    return [Pos(x, y, z + (depth if front else -depth)) * s for x, y in points]


def parts(out):
    for h in "BA":

        def save(name, *shapes, half=h):
            mesh(out / (half + name + ".obj"), *shapes)

        for n in ["tray", "bezel", "frame"]:
            save(n, getattr(m, n)(h))
        save("button", *(m.plunger(h, k) for k in p.SWITCHES[h]))
        face = m.wrap_panel(h)
        if h == "A":
            save("front", m.front_frame())
            save("lcd", c.slab(m.window_outline(), 0, 0.3))
            save("fast", *heads(p.FRONT_FRAME_SCREWS, -p.FRONT_FRAME_THICKNESS, True))
        else:
            save("pins", *m.pins())
        save(
            "hide",
            c.slab(
                face,
                m.Z_RECESS - p.LEATHERETTE_TAPE - p.LEATHERETTE_THICKNESS,
                m.Z_RECESS - p.LEATHERETTE_TAPE,
            ),
        )
        save("page", m.cover(h))
        save("board", c.board_slab(h))
        save("screws", *heads(m.frame_screw_points(h), m.Z_RIM + m.lift(h)))
        save("bolts", *heads(m.bezel_screw_points(h), m.Z_BEZEL_TOP + m.lift(h)))

    grain(out)


def grain(out):
    rng = np.random.default_rng(4)
    x = np.zeros((1024, 1024))
    for n, v in [(64, 0.15), (170, 0.24), (330, 0.23), (800, 0.12)]:
        x += (
            np.array(
                Image.fromarray(rng.random((n, n)).astype("f")).resize((1024, 1024))
            )
            * v
        )
    Image.fromarray(np.uint8(255 * x)).save(out / "grain.png")


def ribbons(out, i, angle):
    ribbon_meshes(out, i, cnc_route.route(angle), m.wrap_tab(), m.flex_span())


def ribbon_meshes(out, i, paths, tab, flex_span):
    f, w = paths
    for label, arr, width, (lo, hi) in [
        ("leather", w, p.LEATHERETTE_THICKNESS, tab),
        (
            "flex",
            f,
            p.HINGE_FLEX_THICKNESS,
            (
                np.mean(flex_span) - p.HINGE_FLEX_WIDTH / 2,
                np.mean(flex_span) + p.HINGE_FLEX_WIDTH / 2,
            ),
        ),
    ]:
        line = LineString(arr)
        print(i, label, line.length, lo, hi)
        poly = line.buffer(width / 2, cap_style="flat", join_style="mitre")
        assert poly.is_valid and not poly.interiors
        sec = Plane.XZ * Polygon(*list(poly.exterior.coords)[:-1], align=None)

        body = Pos(0, lo, 0) * extrude(sec, hi - lo, dir=(0, 1, 0))
        mesh(out / f"{label}{i}.obj", body)


mi.set_variant("scalar_rgb")
T = mi.ScalarTransform4f


def color(v):
    return {"type": "rgb", "value": v}


def mat(v, a=0.35):
    return {
        "type": "roughplastic",
        "alpha": a,
        "diffuse_reflectance": color(v),
        "int_ior": 1.45,
    }


def render(out, dest, i, angle, detail, width=1440, samples=52, *, fdm=False):
    black = mat([0.042, 0.049, 0.058], 0.38)
    mats = {
        "button": mat([0.075, 0.084, 0.093]),
        "lcd": mat([0.104, 0.13, 0.126], 0.15),
        "page": mat([0.63, 0.619, 0.56], 0.19),
        "pins": mat([0.45, 0.45, 0.45], 0.17),
        "board": mat([0.105, 0.125, 0.061]),
    }
    al = {
        "type": "roughconductor",
        "material": "Al",
        "distribution": "ggx",
        "alpha": 0.33,
        "specular_reflectance": color([0.69, 0.69, 0.69]),
    }
    mats.update(
        tray=al,
        bezel=al,
        frame=al,
        front=al,
        fast=mat([0.32, 0.32, 0.32], 0.23),
        screws=mat([0.36, 0.36, 0.36], 0.23),
        bolts=mat([0.36, 0.36, 0.36], 0.23),
    )
    if fdm:
        charcoal = mat([0.034, 0.040, 0.046], 0.41)
        mats.update(
            tray=charcoal, bezel=charcoal, frame=charcoal, front=charcoal, rim=charcoal
        )
    hide = mat([0.176, 0.065, 0.031], 0.44)
    mats["hide"] = {
        "type": "bumpmap",
        "texture": {"type": "bitmap", "filename": str(out / "grain.png"), "raw": True},
        "scale": 0.037,
        "bsdf": hide,
    }
    if detail:
        span_y = c.flex_span() if fdm else m.flex_span()
        target = [0, np.mean(span_y), {0: 3, 90: 5, 180: 7}[i] + (1.5 if fdm else 0)]
        vec = {0: [0.38, -0.65, 1.7], 90: [0.25, -0.65, 1.7], 180: [0.28, -0.89, 1.62]}[
            i
        ]
        span = {0: 18, 90: 18, 180: 18}[i]
    else:
        target = [0, 61, {0: -40, 90: -28, 180: 6}[i]]
        vec = {
            0: [1.44, -0.68, 0.83],
            90: [0.25, -0.75, 1.4],
            180: [0.28, -0.89, 1.62],
        }[i]
        span = {0: 100, 90: 106, 180: 110}[i]
    if fdm:
        span *= 1.06
    cam = T.look_at(
        origin=np.array(target) + np.array(vec) * 175, target=target, up=[0, 1, 0]
    ) @ T.scale([span, span, 1])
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
        "env": {"type": "constant", "radiance": color([0.19, 0.22, 0.26])},
    }
    for j, (pos, power, size) in enumerate(
        [
            ([-170, 0, 240], 3.6, 119),
            ([180, -10, 110], 2.6, 105),
            ([10, 260, 68], 2.5, 95),
        ]
    ):
        scene["lamp" + str(j)] = {
            "type": "rectangle",
            "to_world": T.look_at(
                origin=np.array(pos) * 3, target=[0, 41, 0], up=[0, 1, 0]
            )
            @ T.scale([size * 3, size * 3, 1]),
            "emitter": {"type": "area", "radiance": color([power] * 3)},
        }
    ax, az = c.hinge_axis() if fdm else (m.AX, m.AZ)
    lift = 0.0 if fdm else m.lift("A")
    loc = T.rotate([0, 1, 0], 90 + angle / 2) @ T.translate([-ax, 0, -az])

    for path in sorted(out.glob("[AB]*.obj")):
        half = path.stem[0]
        tr = (
            loc
            if half == "B"
            else T.scale([-1, 1, 1]) @ loc @ T.translate([0, 0, -lift])
        )
        scene[path.stem] = {
            "type": "obj",
            "filename": str(path),
            "to_world": tr,
            "face_normals": True,
            "bsdf": mats[path.stem[1:]],
        }
    for label, material in [("leather", hide), ("flex", black)]:
        scene[label] = {
            "to_world": loc,
            "type": "obj",
            "filename": str(out / f"{label}{i}.obj"),
            "face_normals": True,
            "bsdf": {"type": "twosided", "material": material},
        }
    im = mi.render(mi.load_dict(scene), spp=samples)
    name = "hinge" if detail else "case"
    # Reduce sampling noise in flat areas and preserve sharp edges.
    rgb = np.asarray(
        mi.Bitmap(im).convert(mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.UInt8, True),
        dtype=float,
    )
    smooth = gaussian_filter(rgb, (1.55, 1.55, 0))
    k = np.clip((abs(rgb - smooth).mean(axis=2) - 8) / 14, 0, 1)[:, :, None]
    Image.fromarray(np.uint8(rgb * k + smooth * (1 - k))).save(dest / f"{name}-{i}.png")


def main():
    dest = OUT / "A-04-views"
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        parts(out)
        for i in [0, 90, 180]:
            angle = m.closed_angle() if not i else i
            ribbons(out, i, angle)
            for detail in [False, True]:
                render(out, dest, i, angle, detail)


if __name__ == "__main__":
    main()
