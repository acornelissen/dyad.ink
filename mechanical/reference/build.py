"""Write the reference exports into mechanical/exports.

Run with `mise run model`. The outputs are checked in, and
tests/test_exports.py fails if they fall behind params.py.
"""

from pathlib import Path

import ezdxf
from build123d import Compound, ExportDXF, Line, Location, export_step, export_stl, extrude

import model
import params as p

# ezdxf stamps each DXF with the time and a fresh GUID. Fixed metadata means
# an unchanged model writes an unchanged file, so a diff shows real changes.
ezdxf.options.write_fixed_meta_data_for_testing = True

EXPORTS = Path(__file__).resolve().parents[1] / "exports"

# Half length of each arm of a button marker cross. A drawing aid only: it
# marks a point and is not a dimension of anything.
MARKER = 1.0

# Fixed, so an unchanged model writes an unchanged STEP file.
STEP_TIMESTAMP = "2026-01-01T00:00:00"

# Thickness of the body that marks the black print in a cover glass STEP.
# A drawing aid only: it shows where the ink goes, not how thick it is.
PRINT_MARK = 0.01


def write_board(half, path):
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(model.board_outline(half), layer="OUTLINE")
    for layer, shapes in model.board_layers(half).items():
        dxf.add_layer(layer)
        dxf.add_shape(shapes, layer=layer)
    dxf.add_layer("BUTTONS")
    for x, y in model.button_positions(half).values():
        dxf.add_shape(Line((x - MARKER, y), (x + MARKER, y)), layer="BUTTONS")
        dxf.add_shape(Line((x, y - MARKER), (x, y + MARKER)), layer="BUTTONS")
    dxf.write(path)


def write_glass(glass, opening, stem):
    """A cover glass for the glass maker (MEC-23), origin at its corner.

    stem.dxf: the outline, and the clear opening in the black print.
    stem.step: the glass, its AG face at z = 0, and a PRINT_MARK body on its
    inner face where the black print goes.
    """
    bb = glass.bounding_box()
    to_corner = Location((-bb.min.X, -bb.min.Y))
    glass, opening = glass.moved(to_corner), opening.moved(to_corner)
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(glass, layer="OUTLINE")
    dxf.add_layer("PRINT_OPENING")
    dxf.add_shape(opening, layer="PRINT_OPENING")
    dxf.write(EXPORTS / f"{stem}.dxf")
    t = p.COVER_GLASS_THICKNESS
    body = extrude(glass, t)
    body.label = "glass, AG face at z = 0"
    ink = extrude(glass - opening, PRINT_MARK).moved(Location((0, 0, t)))
    ink.label = "black print on the inner face (marker, not to thickness)"
    export_step(Compound(children=[body, ink], label=stem), EXPORTS / f"{stem}.step", timestamp=STEP_TIMESTAMP)


def board_files():
    """Each half's board DXF. Rev B's carry a suffix: both revisions'
    outlines are checked in, and only Rev B's boards change."""
    suffix = "-revb" if p.REV_B else ""
    return {"A": f"board-main{suffix}.dxf", "B": f"board-half-b{suffix}.dxf"}


def write_flex(length, path):
    """One hinge flex's outline, laid flat."""
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(model.hinge_flex_outline(length), layer="OUTLINE")
    dxf.write(path)


def main():
    EXPORTS.mkdir(exist_ok=True)
    for half, name in board_files().items():
        write_board(half, EXPORTS / name)
    if p.REV_B:
        written = sorted(board_files().values())
        for length in p.REV_B_HINGE_FLEX_LENGTHS:
            name = f"hinge-flex-revb-{length:g}.dxf"
            write_flex(length, EXPORTS / name)
            written.append(name)
        print(f"wrote {written}")
        return
    export_step(model.envelope(), EXPORTS / "envelope.step", timestamp=STEP_TIMESTAMP)
    export_stl(model.envelope_outer_body(), EXPORTS / "envelope.stl")
    # The print's flex as well as the model's three.
    for length in [*model.hinge_flex_lengths(), p.PRINT_HINGE_FLEX_LENGTH]:
        write_flex(length, EXPORTS / f"hinge-flex-{length:g}.dxf")
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(model.relay_board_outline(), layer="OUTLINE")
    dxf.write(EXPORTS / "board-antenna-relay.dxf")
    write_glass(model.cover_glass(), model.cover_glass_opening(), "cover-glass-panel")
    write_glass(model.window_glass(), model.window_glass_opening(), "cover-glass-window")
    print(f"wrote {sorted(p.name for p in EXPORTS.iterdir())}")


if __name__ == "__main__":
    main()
