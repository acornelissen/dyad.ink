"""The boards' circuits, which each board's entry file builds.

Each <board>.py beside this file calls build() for its board, and is what
`kforge sch render --circuit` runs (mise run capture). A board is assembled
from the sheet modules captured so far. Before writing the netlist it fails
on any pin that is neither connected nor marked NC: the rendered schematic
flags every open pin no-connect, so this is where a forgotten pin is caught
(decided 2026-09-24).
"""

import builtins
import sys

from skidl import Net, generate_netlist

from antenna_relay import antenna_relay
from cover_display import cover_display
from epd_panel import epd_panel
from frontlight import frontlight
from half_b import half_b
from hinge import MIRROR, PINOUT, SPARE, hinge
from mcu import mcu
from peripherals import peripherals
from power import power
from parts import NC, ferrite_220r, fiducial, fpc_fingers_30, mounting_hole, power_flag, test_pad


def panel_supply(v3v3, side, *, tp_ref):
    """Per-panel supply on the parent sheet (DSP-18), with the test point on
    the filtered rail (3.9). The booster takes 3V3 directly and VCI comes
    through FB1 (DSP-14); Rev B has no R26/R27 links (schematic.md 3.8)."""
    v_epd = Net(f"3V3_EPD_{side}")
    fb1 = ferrite_220r(ref="FB1")
    v3v3 += fb1[1]
    v_epd += fb1[2], test_pad(ref=tp_ref)[1]
    return v3v3, v_epd


# Spec 4.9: ESP32-S3 GPIO to main-board net.
MAIN_GPIO = {
    0: "BTN_MENU", 1: "BTN_SELECT", 2: "BTN_L_PREV", 3: "SD_EN", 4: "BTN_L_NEXT",
    5: "BTN_R_PREV", 6: "BTN_R_NEXT", 7: "LID", 8: "RTC_INT", 9: "SPI_SCLK",
    10: "SPI_MOSI", 11: "LCD_SCS", 12: "LCD_DISP", 13: "EPD_A_CS", 14: "EPD_B_CS",
    15: "EPD_DC", 16: "EPD_A_RST", 17: "EPD_A_BUSY", 18: "EPD_B_BUSY", 19: "USB_DN",
    20: "USB_DP", 21: "PWR_INT", 38: "I2C_SDA", 39: "I2C_SCL", 40: "SD_CLK",
    41: "SD_CMD", 42: "SD_D0", 45: "FL_COOL_PWM", 46: "FL_WARM_PWM", 47: "SD_D3",
    # Rev B: IO48 resets panel B on its own (dip-7cg.38); it was SD_CD.
    48: "EPD_B_RST",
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
    # Rev B: U3's VOUT drives 3V3 directly (no R30), so 3V3 needs no flag.
    mcu(v3v3, gnd, io, tag="mcu")
    power(gnd, v3v3, n["SYS"], n["VBAT"], n["BAT_NTC"], n["BAT_NTC_RET"],
          n["USB_DP"], n["USB_DN"], n["I2C_SDA"], n["I2C_SCL"], n["PWR_INT"], tag="power")
    v_bst, v_epd = panel_supply(v3v3, "A", tp_ref="TP11")
    epd_panel(v_bst, v_epd, gnd, n["SPI_SCLK"], n["SPI_MOSI"], n["EPD_DC"], n["EPD_A_RST"],
              n["EPD_A_CS"], n["EPD_A_BUSY"], conn_ref="J3", tag="epd_panel")
    hinge(n, conn_ref="J6", tag="hinge")
    peripherals(v3v3, gnd, n["I2C_SDA"], n["I2C_SCL"], n["RTC_INT"], n["RTC_CLKOUT"], n["SD_EN"],
                n["SD_CLK"], n["SD_CMD"], n["SD_D0"], n["SD_D3"], n["LID"],
                n["BTN_MENU"], n["BTN_L_PREV"], n["BTN_L_NEXT"], tag="peripherals")
    frontlight(n["SYS"], gnd, n["FL_COOL_PWM"], n["FL_WARM_PWM"], n["FL_COOL_MID"],
               n["FL_COOL_RET"], n["FL_WARM_MID"], n["FL_WARM_RET"], tag="frontlight")
    cover_display(n["SYS"], v3v3, gnd, n["SPI_SCLK"], n["SPI_MOSI"], n["LCD_SCS"], n["LCD_DISP"],
                  n["RTC_CLKOUT"], tag="cover_display")
    for i in (1, 2, 3):  # dip-lly.16: the placement machine's references
        fiducial(ref=f"FID{i}")
    for i in (1, 2, 3):  # dip-lly.1: M2 screws along the fore edge
        gnd += mounting_hole(ref=f"H{i}")[1]


def half_b_board():
    n = Nets()
    gnd, v3v3 = n["GND"], n["3V3"]
    v_bst, v_epd = panel_supply(v3v3, "B", tp_ref="TP3")
    epd_panel(v_bst, v_epd, gnd, n["SPI_SCLK"], n["SPI_MOSI"], n["EPD_DC"], n["EPD_B_RST"],
              n["EPD_B_CS"], n["EPD_B_BUSY"], conn_ref="J2", tag="epd_panel")
    hinge(n, conn_ref="J1", mirrored=True, tag="hinge")
    half_b(n, tag="half_b")
    for i in (1, 2, 3):  # dip-lly.16, as main
        fiducial(ref=f"FID{i}")
    for i in (1, 2, 3):  # dip-lly.1, as main
        gnd += mounting_hole(ref=f"H{i}")[1]


def hinge_flex_board():
    """The hinge flex: P1 in main's J6, P2 in half-b's J1, each finger
    numbered for the pin it touches. A single-layer strip cannot reorder its
    conductors, so finger n of P1 runs to finger 31 - n of P2 (schematic.md
    3.7). The spare finger carries no conductor."""
    n = Nets()
    p1, p2 = fpc_fingers_30(ref="P1"), fpc_fingers_30(ref="P2")
    shared = {name for name in PINOUT.values() if list(PINOUT.values()).count(name) > 1}
    for pin, name in PINOUT.items():
        # On the flex each conductor is its own net: GND's four fingers are
        # separated by signals and a single layer cannot bridge them. They
        # become one net only inside the connectors. Suffixed by P1's finger.
        n[f"{name}_{pin}" if name in shared else name] += p1[pin], p2[MIRROR - pin]
    p1[SPARE] += NC
    p2[MIRROR - SPARE] += NC


def antenna_relay_board():
    antenna_relay(Nets(), tag="antenna_relay")


BOARDS = {"main": main_board, "half-b": half_b_board, "hinge-flex": hinge_flex_board,
          "antenna-relay": antenna_relay_board}


def open_pins(circuit):
    """Pins on no net. SKiDL reports an explicit NC as unconnected too, so a
    pin whose net is NC is intentional and skipped."""
    return sorted(
        f"{part.ref}:{pin.num}"
        for part in circuit.parts
        for pin in part.pins
        if not pin.is_connected() and NC not in pin.nets
    )


def build(name):
    """Build one board and write its netlist where kforge looks for it."""
    BOARDS[name]()
    # SKiDL keeps its default circuit in builtins rather than exporting it.
    missing = open_pins(builtins.default_circuit)
    if missing:
        sys.exit(f"{name}: pins neither connected nor marked NC: {', '.join(missing)}")
    generate_netlist()
