"""Generate the separate prototype. Run with mise run case:prototype."""

import build_case as build
import case as c
import params as p
import prototype as proto
from build123d import Axis, Compound, Location, export_step

OUT = build.OUT.parent / "case-prototype"


def plunger_piece(kind):
    # Leave 0.1 mm radius so the top cap corners do not collapse in STL.
    if kind == "button-top":
        return c.plunger_local("A", "MENU", cap_chamfer=0.2)
    return build.plunger_piece(kind)


def assembly(half):
    items = proto.parts(half).copy()
    items["leatherette"] = proto.fitted_skin(half)
    items.update(board=c.board_slab(half), panel=c.panel(half), glass=proto.glass())
    if half == "B":
        items["cell"] = c.cell_solid()
    else:
        items["LCD"] = c.model.cover_display()
        items["window"] = c.slab(c.window_outline(), c.window_seat_z() - 0.3, c.window_seat_z())
        ax, az = c.hinge_axis()
        for i, y in enumerate((proto.BOTTOM, c.TOP - c.pin_reach())):
            items[f"pin{i}"] = c.along_y(0.75, y, y + c.pin_reach(), ax, az)
    for name in ("lower", "upper"):
        items[name + " lock"] = proto.lock_pin(name)
    for i, (x, y) in enumerate(proto.bolts()):
        # Nominal pan-head envelope. Insert press fit is intentional.
        items[f"screw{i}"] = c.magnet_solid(x, y, proto.HEAD_Z - 1.6, 4, 1.6) + c.magnet_solid(
            x, y, proto.HEAD_Z, 2, p.SCREW_LENGTH
        )
        items[f"insert{i}"] = c.magnet_solid(x, y, proto.INSERT_Z, p.INSERT_OD, p.INSERT_LENGTH) - c.magnet_solid(
            x, y, 4, 2, 6
        )
    for name in p.SWITCHES[half]:
        plane, _ = c.plunger_frame(half, name)
        kind = "button-top" if p.SWITCHES[half][name][0] == "top" else "button-page"
        items[name] = plunger_piece(kind).moved(Location(plane))
    for i, (x, y) in enumerate(proto.magnets()):
        items[f"magnet{i}"] = c.magnet_solid(x, y, proto.MAGNET_TOP - p.CLOSURE_MAGNET[1], *p.CLOSURE_MAGNET)
    return items


def trials(half):
    """Short real sections for fitting the cross locks, main pin and closure."""
    parts = proto.parts(half)
    spine = c.box(-6, 10, proto.BOTTOM - 1, proto.BOTTOM + 21, -1, 15)
    cuts = {name: parts[name] & spine for name in ("lower", "back", "shell")}
    cuts["edge"] = parts["shell"] & c.box(71.5, 81, -2, 20, 4, 13)
    return cuts


def write_set(half, pieces, directory):
    directory.mkdir(parents=True, exist_ok=True)
    for name, obj in pieces.items():
        if not obj.is_valid or len(obj.solids()) != 1:
            raise ValueError(f"{half} {name} is not a single valid solid")
        piece = c.place_a(obj, 180) if half == "A" else obj
        if name in ("shell", "edge"):
            piece = piece.rotate(Axis.Y, 180)
        build.write_print(build.on_bed(piece), f"{name}-{half.lower()}", directory)


def main():
    views = {0: [], 180: []}
    for half in "AB":
        write_set(half, proto.parts(half), OUT)
        write_set(half, trials(half), OUT / "fit-trials")
        for name, obj in assembly(half).items():
            for angle, parts in views.items():
                if name == "leatherette" and angle == 0:
                    continue
                part = c.place_a(obj, angle) if half == "A" else obj
                part.label = f"{half} {name}"
                parts.append(part)
    trial = OUT / "fit-trials"
    tight = proto.closed_wrap(tight=True)
    tight.label = "Close-fitting wrap trial"
    export_step(Compound(children=[*views[0], tight]), trial / "close-fit.step", timestamp=build.STEP_TIMESTAMP)
    build.write_dxf(proto.wrap(tight=True), trial / "leatherette-close-fit.dxf")
    wrap = proto.closed_wrap()
    wrap.label = "One-piece leatherette"
    views[0].append(wrap)
    for kind in build.PLUNGER_KINDS:
        build.write_print(plunger_piece(kind), kind, OUT)
    for angle, parts in views.items():
        export_step(Compound(children=parts), OUT / f"prototype-{angle}.step", timestamp=build.STEP_TIMESTAMP)
    build.write_dxf(proto.wrap(), OUT / "leatherette-wrap.dxf")
    print(f"Wrote {len(list(OUT.glob('*.3mf')))} printable meshes, open and closed STEP and wrap to {OUT}")


if __name__ == "__main__":
    main()
