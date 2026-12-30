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
from render_wide import grain, heads, mesh, overview, render, ribbon_meshes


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
                    case.front_screw_points(),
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
    overview(dest, fdm=True)


if __name__ == "__main__":
    main()
