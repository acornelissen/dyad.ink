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
from mcu import mcu
from power import power
from parts import NC, ferrite_220r, link_0402, power_flag, test_pad


def panel_supply(v3v3, side, *, tp_ref):
    """Per-panel supply on the parent sheet (schematic.md 3.8, DSP-18), with
    the test point on the filtered rail (3.9)."""
    v_bst = Net(f"3V3_BST_{side}")
    v_epd_src = Net(f"3V3_EPD_{side}_SRC")
    v_epd = Net(f"3V3_EPD_{side}")
    r26, r27, fb1 = link_0402(ref="R26"), link_0402(ref="R27"), ferrite_220r(ref="FB1")
    v3v3 += r26[1], r27[1]
    v_bst += r26[2]
    v_epd_src += r27[2], fb1[1]
    v_epd += fb1[2], test_pad(ref=tp_ref)[1]
    return v_bst, v_epd


# Spec 4.9: ESP32-S3 GPIO to main-board net.
MAIN_GPIO = {
    0: "BTN_MENU", 1: "BTN_SELECT", 2: "BTN_L_PREV", 3: "SD_EN", 4: "BTN_L_NEXT",
    5: "BTN_R_PREV", 6: "BTN_R_NEXT", 7: "LID", 8: "RTC_INT", 9: "SPI_SCLK",
    10: "SPI_MOSI", 11: "LCD_SCS", 12: "LCD_DISP", 13: "EPD_A_CS", 14: "EPD_B_CS",
    15: "EPD_DC", 16: "EPD_RST", 17: "EPD_A_BUSY", 18: "EPD_B_BUSY", 19: "USB_DN",
    20: "USB_DP", 21: "PWR_INT", 38: "I2C_SDA", 39: "I2C_SCL", 40: "SD_CLK",
    41: "SD_CMD", 42: "SD_D0", 45: "FL_COOL_PWM", 46: "FL_WARM_PWM", 47: "SD_D3",
    48: "SD_CD",
}


def main_board():
    gnd, v3v3 = Net("GND"), Net("3V3")
    io = {num: Net(name) for num, name in MAIN_GPIO.items()}
    gnd += power_flag(ref="#FLG01")[1]
    v3v3 += power_flag(ref="#FLG02")[1]
    mcu(v3v3, gnd, io, tag="mcu")
    power(gnd, v3v3, Net("SYS"), Net("VBAT"), Net("BAT_NTC"), Net("BAT_NTC_RET"),
          io[20], io[19], io[38], io[39], io[21], tag="power")
    v_bst, v_epd = panel_supply(v3v3, "A", tp_ref="TP11")
    epd_panel(v_bst, v_epd, gnd, io[9], io[10], io[15], io[16], io[13], io[17],
              conn_ref="J3", tag="epd_panel")


def half_b_board():
    gnd, v3v3 = Net("GND"), Net("3V3")
    v_bst, v_epd = panel_supply(v3v3, "B", tp_ref="TP3")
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
