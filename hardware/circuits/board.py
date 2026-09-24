"""Build one board's circuit and write its netlist.

Usage: python hardware/circuits/board.py main|half-b OUT.net

A board is assembled from the sheet modules captured so far. Before writing
the netlist it fails on any pin that is neither connected nor marked NC: the
rendered schematic flags every open pin no-connect, so this is where a
forgotten pin is caught (decided 2026-09-24).
"""

import builtins
import sys

from skidl import Net, generate_netlist

from epd_panel import epd_panel
from parts import NC, ferrite_220r, link_0402


def panel_supply(v3v3, side):
    """Per-panel supply on the parent sheet (schematic.md 3.8, DSP-18)."""
    v_bst = Net(f"3V3_BST_{side}")
    v_epd_src = Net(f"3V3_EPD_{side}_SRC")
    v_epd = Net(f"3V3_EPD_{side}")
    r26, r27, fb1 = link_0402(ref="R26"), link_0402(ref="R27"), ferrite_220r(ref="FB1")
    v3v3 += r26[1], r27[1]
    v_bst += r26[2]
    v_epd_src += r27[2], fb1[1]
    v_epd += fb1[2]
    return v_bst, v_epd


def main_board():
    gnd, v3v3 = Net("GND"), Net("3V3")
    v_bst, v_epd = panel_supply(v3v3, "A")
    epd_panel(v_bst, v_epd, gnd, Net("SPI_SCLK"), Net("SPI_MOSI"), Net("EPD_DC"),
              Net("EPD_RST"), Net("EPD_A_CS"), Net("EPD_A_BUSY"), conn_ref="J3", tag="epd_panel")


def half_b_board():
    gnd, v3v3 = Net("GND"), Net("3V3")
    v_bst, v_epd = panel_supply(v3v3, "B")
    epd_panel(v_bst, v_epd, gnd, Net("SPI_SCLK"), Net("SPI_MOSI"), Net("EPD_DC"),
              Net("EPD_RST"), Net("EPD_B_CS"), Net("EPD_B_BUSY"), conn_ref="J2", tag="epd_panel")


BOARDS = {"main": main_board, "half-b": half_b_board}


def open_pins(circuit):
    """Pins on no net. SKiDL reports an explicit NC as unconnected too, so a
    pin whose net is NC is intentional and skipped."""
    return sorted(
        f"{part.ref}:{pin.num}"
        for part in circuit.parts
        for pin in part.pins
        if not pin.is_connected() and NC not in pin.nets
    )


if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    BOARDS[name]()
    # SKiDL keeps its default circuit in builtins rather than exporting it.
    missing = open_pins(builtins.default_circuit)
    if missing:
        sys.exit(f"{name}: pins neither connected nor marked NC: {', '.join(missing)}")
    generate_netlist(file_=out)
