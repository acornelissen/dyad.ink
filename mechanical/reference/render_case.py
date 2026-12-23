"""Three exterior and three hinge views of the current printed case.

Run from mechanical/reference with
mise x -- uv run --only-group mechanical --with mitsuba==3.9.1 --with pillow python render_case.py

Materials and M2 heads illustrate the finish. The cable is shown at its
nominal width on the slot centreline, without the lateral jog.
"""

from pathlib import Path
from tempfile import TemporaryDirectory

import case
import params as p
from build_case import OUT
from render_wide import grain, heads, mesh, render, ribbon_meshes


def parts(out):
    ax, az = case.hinge_axis()
    reach = case.pin_reach()
    tape = case.Z_FACE - p.LEATHERETTE_TAPE
    seat = case.cover_ledge_z() + p.PRINT_COVER_TAPE
    for half in "BA":

        def save(name, *shapes, side=half):
            mesh(out / (side + name + ".obj"), *shapes)

        for name in ("tray", "bezel", "frame"):
            save(name, getattr(case, name)(half))
        save("rim", case.leatherette_rim_wrap(half))
        save("button", *(case.plunger(half, k) for k in p.SWITCHES[half]))
        save("page", case.slab(case.cover_outline(), seat, seat + p.PRINT_COVER_SHEET))
        save("board", case.board_slab(half))
        save(
            "screws",
            *heads(
                case.frame_screw_points(half), case.Z_RIM, diameter=p.FRAME_SCREW_HEAD
            ),
        )
        if half == "A":
            save("front", case.front_frame())
            z = case.window_seat_z() - p.PRINT_COVER_TAPE
            save("lcd", case.slab(case.window_outline(), z - p.PRINT_WINDOW_SHEET, z))
            save(
                "fast",
                *heads(
                    p.FRONT_FRAME_SCREWS,
                    case.front_frame_face_z(),
                    True,
                    p.FRAME_SCREW_HEAD,
                ),
            )
        else:
            save(
                "pins",
                *(
                    case.along_y(0.75, y, y + reach, ax, az)
                    for y in (case.BOTTOM, case.TOP - reach)
                ),
            )
        reach_x = p.LEATHERETTE_EDGE_INSET + p.LEATHERETTE_RIM_WIDTH
        panel = case.leatherette_face(half) + case.rect(
            0, reach_x, *case.leatherette_wrap_tab()
        )
        save("hide", case.slab(panel, tape - p.LEATHERETTE_THICKNESS, tape))
    grain(out)


def overview(dest):
    """Pair the exterior views with a section through the moving span."""
    import numpy as np
    from matplotlib import pyplot as plt
    from shapely import LineString

    from print_route import MID, R, closed_angle, route

    fig = plt.figure(figsize=(15, 11.6), facecolor="#f6f5f2")
    ink, flex, leather = "#122b35", "#00796b", "#955436"
    fig.text(
        0.03, 0.947, "Rev A   /   FDM hinge", fontsize=23, color=ink, weight="bold"
    )
    fig.text(
        0.97,
        0.95,
        f"{p.PRINT_OPEN_SPINE_GAP:.2f} mm open gap     •     {p.PRINT_HINGE_FLEX_LENGTH:g} mm cable     •     R{R:.2f} bends",
        ha="right",
        fontsize=14,
        color=ink,
    )
    axis = np.array(case.hinge_axis())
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
        cable, wrap = route(angle)
        t = np.radians(angle)
        turn = np.array([[np.cos(t), np.sin(t)], [np.sin(t), -np.cos(t)]])
        ax = fig.add_axes([x, 0.054, 0.302, 0.30])
        ax.set_aspect("equal")
        ax.axis("off")
        for h in "AB":

            def rect(x1, x2, y1, y2, color, side=h, turn=turn, ax=ax):
                xy = np.array([[x1, y1], [x2, y1], [x2, y2], [x1, y2]])
                if side == "A":
                    xy = (xy - axis) @ turn + axis
                ax.fill(*xy.T, color=color, lw=0)

            rect(
                0,
                8,
                case.Z_FACE,
                case.hinge_cable_z() - p.HINGE_FLEX_THICKNESS / 2,
                "#ccd2d4",
            )
            rect(0, 8, case.Z_PCB_B, case.Z_RIM, "#abb9bf")
            rect(1.7, 8, case.Z_PCB_F, case.Z_PCB_B, "#536569")
            rect(
                0,
                8,
                MID - p.LEATHERETTE_THICKNESS / 2,
                MID + p.LEATHERETTE_THICKNESS / 2,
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
        mx, my = (wrap[0] + wrap[-1]) / 2
        ax.set_xlim(mx - 16.5, mx + 16.5)
        ax.set_ylim(my - 12.5, my + 12.5)
    fig.text(0.03, 0.026, "Flex", color=flex, weight="bold", fontsize=14)
    fig.text(0.093, 0.026, "Leatherette", color=leather, weight="bold", fontsize=14)
    fig.text(
        0.97,
        0.026,
        "Single inward fold. Simplified sections show the cable at twice its thickness.",
        ha="right",
        fontsize=12,
        color=ink,
    )
    fig.savefig(dest / "fdm-hinge.png", dpi=160)
    plt.close(fig)


def main():
    from print_route import closed_angle, route

    dest = OUT / "views"
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        parts(out)
        for i in (0, 90, 180):
            angle = i or closed_angle()
            ribbon_meshes(
                out, i, route(angle), case.leatherette_wrap_tab(), case.flex_span()
            )
            for detail in (False, True):
                render(out, dest, i, angle, detail, fdm=True)
    overview(dest)


if __name__ == "__main__":
    main()
