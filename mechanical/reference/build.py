"""Write the reference exports into mechanical/exports.

Run with `mise run model`. The outputs are checked in, and
tests/test_exports.py fails if they fall behind params.py.
"""

from pathlib import Path

import ezdxf
from build123d import ExportDXF, Line, Location, export_step, export_stl

import model

# ezdxf stamps each DXF with the time and a fresh GUID. Fixed metadata means
# an unchanged model writes an unchanged file, so a diff shows real changes.
ezdxf.options.write_fixed_meta_data_for_testing = True

EXPORTS = Path(__file__).resolve().parents[1] / "exports"

# Half length of each arm of a button marker cross. A drawing aid only: it
# marks a point and is not a dimension of anything.
MARKER = 1.0

# Fixed, so an unchanged model writes an unchanged STEP file.
STEP_TIMESTAMP = "2026-01-01T00:00:00"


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


def write_glass(glass, opening, path):
    """A cover glass for the glass maker (MEC-23): the outline, and the clear
    opening in the black print on its inner face, origin at its corner."""
    bb = glass.bounding_box()
    to_corner = Location((-bb.min.X, -bb.min.Y))
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(glass.moved(to_corner), layer="OUTLINE")
    dxf.add_layer("PRINT_OPENING")
    dxf.add_shape(opening.moved(to_corner), layer="PRINT_OPENING")
    dxf.write(path)


def main():
    EXPORTS.mkdir(exist_ok=True)
    write_board("A", EXPORTS / "board-main.dxf")
    write_board("B", EXPORTS / "board-half-b.dxf")
    export_step(model.envelope(), EXPORTS / "envelope.step", timestamp=STEP_TIMESTAMP)
    export_stl(model.envelope_outer_body(), EXPORTS / "envelope.stl")
    for length in model.hinge_flex_lengths():
        dxf = ExportDXF()
        dxf.add_layer("OUTLINE")
        dxf.add_shape(model.hinge_flex_outline(length), layer="OUTLINE")
        dxf.write(EXPORTS / f"hinge-flex-{length:g}.dxf")
    dxf = ExportDXF()
    dxf.add_layer("OUTLINE")
    dxf.add_shape(model.relay_board_outline(), layer="OUTLINE")
    dxf.write(EXPORTS / "board-antenna-relay.dxf")
    write_glass(model.cover_glass(), model.cover_glass_opening(), EXPORTS / "cover-glass-panel.dxf")
    write_glass(model.window_glass(), model.window_glass_opening(), EXPORTS / "cover-glass-window.dxf")
    print(f"wrote {sorted(p.name for p in EXPORTS.iterdir())}")


if __name__ == "__main__":
    main()
