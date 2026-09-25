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

from cover_display import cover_display
from epd_panel import epd_panel
from frontlight import frontlight
from hinge import hinge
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


class Nets(dict):
    """A board's nets by name, each created once on first use. SKiDL makes a
    second net, not the same one, when Net("X") is called twice."""

    def __missing__(self, name):
        self[name] = Net(name)
        return self[name]


def main_board():
    n = Nets()
    gnd, v3v3 = n["GND"], n["3V3"]
    io = {num: n[name] for num, name in MAIN_GPIO.items()}
    gnd += power_flag(ref="#FLG01")[1]
    v3v3 += power_flag(ref="#FLG02")[1]
    mcu(v3v3, gnd, io, tag="mcu")
    power(gnd, v3v3, n["SYS"], n["VBAT"], n["BAT_NTC"], n["BAT_NTC_RET"],
          n["USB_DP"], n["USB_DN"], n["I2C_SDA"], n["I2C_SCL"], n["PWR_INT"], tag="power")
    v_bst, v_epd = panel_supply(v3v3, "A", tp_ref="TP11")
    epd_panel(v_bst, v_epd, gnd, n["SPI_SCLK"], n["SPI_MOSI"], n["EPD_DC"], n["EPD_RST"],
              n["EPD_A_CS"], n["EPD_A_BUSY"], conn_ref="J3", tag="epd_panel")
    hinge(n, conn_ref="J6", tag="hinge")
    frontlight(n["SYS"], gnd, n["FL_COOL_PWM"], n["FL_WARM_PWM"], n["FL_COOL_MID"],
               n["FL_COOL_RET"], n["FL_WARM_MID"], n["FL_WARM_RET"], tag="frontlight")
    cover_display(n["SYS"], gnd, n["SPI_SCLK"], n["SPI_MOSI"], n["LCD_SCS"], n["LCD_DISP"],
                  n["RTC_CLKOUT"], tag="cover_display")


def half_b_board():
    n = Nets()
    gnd, v3v3 = n["GND"], n["3V3"]
    v_bst, v_epd = panel_supply(v3v3, "B", tp_ref="TP3")
    epd_panel(v_bst, v_epd, gnd, n["SPI_SCLK"], n["SPI_MOSI"], n["EPD_DC"], n["EPD_RST"],
              n["EPD_B_CS"], n["EPD_B_BUSY"], conn_ref="J2", tag="epd_panel")
    hinge(n, conn_ref="J1", tag="hinge")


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
