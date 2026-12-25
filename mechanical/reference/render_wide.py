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
            save("lcd", c.slab(m.window_outline(), m.outer_z(h), m.outer_z(h) + p.PRINT_WINDOW_SHEET))
            save("fast", *heads(p.FRONT_FRAME_SCREWS, m.FRONT_FACE_Z, True))
        else:
            save("pins", *m.pins())
        save(
            "hide",
            c.slab(
                face,
                m.recess_z(h) - p.LEATHERETTE_TAPE - p.LEATHERETTE_THICKNESS,
                m.recess_z(h) - p.LEATHERETTE_TAPE,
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


def overview(dest, *, fdm=False):
    """Pair the exterior views with a section through the moving span."""
    from matplotlib import pyplot as plt

    if fdm:
        from print_route import MID, R, closed_angle, route, trial_radius

        name = "Rev A   /   FDM hinge"
        length = p.PRINT_HINGE_FLEX_LENGTH
        axis = np.array(c.hinge_axis())
        lift = 0
        base, rim = c.Z_FACE, c.Z_RIM
        floor = c.model.hinge_flex_z() - p.HINGE_FLEX_THICKNESS / 2
    else:
        from cnc_route import MID, R, route
        from cnc_route import bend_radius as trial_radius

        name = "Rev A-06   /   CNC hinge"
        length = p.CNC_HINGE_FLEX_LENGTH
        axis = np.array([m.AX, m.AZ])
        lift = m.lift("A")
        base, rim = m.recess_z("B"), m.Z_RIM
        floor = c.model.hinge_flex_z() - p.CNC_FLEX_SLOT_BELOW
        closed_angle = m.closed_angle

    fig = plt.figure(figsize=(15, 11.6), facecolor="#f6f5f2")
    ink, flex, leather = "#122b35", "#00796b", "#955436"
    fig.text(0.03, 0.947, name, fontsize=23, color=ink, weight="bold")
    fig.text(
        0.97,
        0.95,
        f"{-2 * axis[0]:.2f} mm open gap     •     {length:g} mm cable     •     R{R:.2f} flex target",
        ha="right",
        fontsize=14,
        color=ink,
    )
    for k, (pose, title) in enumerate(
        [(0, "Closed"), (90, "Half open"), (180, "Fully open")]
    ):
        x = 0.03 + k * 0.318
        fig.text(x, 0.901, title, fontsize=16, weight="bold", color=ink)
        for i, stem in enumerate(["case", "hinge"]):
            ax = fig.add_axes([x, 0.572 - 0.204 * i, 0.302, 0.313 if not i else 0.19])
            image = plt.imread(dest / f"{stem}-{pose}.png")
            ax.imshow(image[230:930] if i else image)
            ax.axis("off")

        angle = pose or closed_angle()
        radius = trial_radius(angle)
        label = f"R{radius:.2f}" + (" below target" if radius < R else "")
        fig.text(
            x + 0.302,
            0.901,
            label,
            ha="right",
            fontsize=13,
            color="#a22c14" if radius < R else ink,
        )
        cable, wrap = route(angle)
        t = np.radians(angle)
        turn = np.array([[np.cos(t), np.sin(t)], [np.sin(t), -np.cos(t)]])
        ax = fig.add_axes([x, 0.054, 0.302, 0.30])
        ax.set_aspect("equal")
        ax.axis("off")
        for h in "AB":

            def rect(x1, x2, y1, y2, color, side=h, turn=turn, ax=ax):
                xy = np.array([[x1, y1], [x2, y1], [x2, y2], [x1, y2]], dtype=float)
                if side == "A":
                    xy[:, 1] -= lift
                    xy = (xy - axis) @ turn + axis
                ax.fill(*xy.T, color=color, lw=0)

            delta = 0 if fdm else m.recess_z(h) - base
            rect(0, 8, base + delta, floor, "#ccd2d4")
            rect(0, 8, c.Z_PCB_B, rim + (lift if h == "A" else 0), "#abb9bf")
            rect(1.7, 8, c.Z_PCB_F, c.Z_PCB_B, "#536569")
            rect(
                0,
                8,
                MID + delta - p.LEATHERETTE_THICKNESS / 2,
                MID + delta + p.LEATHERETTE_THICKNESS / 2,
                leather,
            )
        for path, width, col in [
            (wrap, p.LEATHERETTE_THICKNESS, leather),
            (cable, 2 * p.HINGE_FLEX_THICKNESS, flex),
        ]:
            xy = np.array(
                LineString(path).buffer(width / 2, cap_style="flat").exterior.coords
            )
            ax.fill(*xy.T, color=col, lw=0.5, zorder=3)
        mx, my = ax.dataLim.get_points().mean(axis=0)
        ax.set_xlim(mx - 16.5, mx + 16.5)
        ax.set_ylim(my - 12.5, my + 12.5)
    fig.text(0.03, 0.026, "Flex", color=flex, weight="bold", fontsize=14)
    fig.text(0.093, 0.026, "Leatherette", color=leather, weight="bold", fontsize=14)
    fig.text(
        0.97,
        0.026,
        "Predicted folds. Simplified sections show the cable at twice its thickness.",
        ha="right",
        fontsize=12,
        color=ink,
    )
    fig.savefig(dest / ("fdm-hinge.png" if fdm else "cnc-hinge.png"), dpi=160)
    plt.close(fig)


def main():
    dest = OUT / "A-06-views"
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        parts(out)
        for i in [0, 90, 180]:
            angle = m.closed_angle() if not i else i
            ribbons(out, i, angle)
            for detail in [False, True]:
                render(out, dest, i, angle, detail)
    overview(dest)


if __name__ == "__main__":
    main()
