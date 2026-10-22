"""Write the book-spine coupon into mechanical/exports/spine (dip-2w6).

Run with `mise run spine`. Build output for the printer, not committed. Each
STL is turned the way it prints on the H2D, outer face down, with support
under the knuckles only:

- stub-a.stl, stub-b.stl: the two halves, 25 mm wide.
- plate.stl: the spine plate, with the flex's tunnel through it.

leather-plain.dxf and leather-pleated.dxf are the two covering pieces, blade
cut from the 0.5 mm leatherette. Layer BOND marks where the glue stops either
side of each plain joint; layer FOLD marks the bottom of each pleat.
spine-open.step and spine-closed.step are the coupon assembled, for a look.
"""

from pathlib import Path

from build123d import Compound, ExportDXF, Line, Location, export_step, export_stl

import model
import params as p
import spine

OUT = Path(__file__).resolve().parents[1] / "exports" / "spine"
STEP_TIMESTAMP = "2026-01-01T00:00:00"


def on_bed(shape):
    return shape.moved(Location((0, 0, -shape.bounding_box().min.Z)))


def write_leather(kind, path):
    """The piece laid flat: x across the spine from Half A's fore-edge, y along it."""
    length = spine.leather_length(kind)
    y0, y1 = spine.leather_rows(kind)
    h = y1 - y0
    dxf = ExportDXF()
    for layer in ("OUTLINE", "BOND", "FOLD"):
        dxf.add_layer(layer)
    corners = [(0, 0), (length, 0), (length, h), (0, h), (0, 0)]
    for a, b in zip(corners, corners[1:]):
        dxf.add_shape(Line(a, b), layer="OUTLINE")
    bonds, folds = spine.joint_marks(kind)
    for layer, xs in (("BOND", bonds), ("FOLD", folds)):
        for x in xs:
            dxf.add_shape(Line((x, 0), (x, h)), layer=layer)
    dxf.write(path)


def assembly(alpha, beta, label):
    solids = list(spine.place(alpha, beta))
    for s, name in zip(solids, ("A", "plate", "B")):
        s.label = f"spine coupon {name}"
    return Compound(children=solids, label=label)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, file in (("A", "stub-a"), ("plate", "plate"), ("B", "stub-b")):
        export_stl(on_bed(spine.piece(name)), OUT / f"{file}.stl", tolerance=0.01, angular_tolerance=0.1)
    for kind in ("plain", "pleated"):
        write_leather(kind, OUT / f"leather-{kind}.dxf")
    export_step(assembly(0, 0, "spine coupon, open flat"), OUT / "spine-open.step", timestamp=STEP_TIMESTAMP)
    export_step(assembly(90, 90, "spine coupon, closed"), OUT / "spine-closed.step", timestamp=STEP_TIMESTAMP)
    print(f"wrote {sorted(f.name for f in OUT.iterdir())}")
    print(
        f"pivots {spine.pivot_spacing():.1f} mm apart, {spine.pivot_z():.1f} mm above the covering; "
        f"flex needs {spine.flex_growth():.1f} mm more closed than flat; "
        f"rim {model.half_body_thickness():.1f}; pins {p.SPINE_PIN_LENGTH:g} mm x 4"
    )


if __name__ == "__main__":
    main()
