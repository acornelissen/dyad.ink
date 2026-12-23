"""The hinge connector on both boards.

docs/schematic.md 3.7. The flex is a straight single-layer strip, and J6 on
main and J1 on half-b face each other across the spine, so the conductor on
J6 pin n lands on J1 pin 31 - n: half-b's J1 takes the pin map mirrored. The
golden netlist's own tests check the two ends agree.
"""

from skidl import subcircuit

from parts import NC, fpc_30

WAYS = 30
MIRROR = WAYS + 1  # J6 pin n meets J1 pin 31 - n
SPARE = 26  # no conductor on the flex, unconnected on both boards

# Rev B, schematic.md 3.7 (Albert, 2026-12-11, dip-lly.7). Five VBAT contacts
# carry charge current and six GND return it, with GND, not the NTC return,
# beside VBAT; the third 3V3 is panel B's booster. SCLK is guarded by GND
# either side. The frontlight lines run RET, MID, MID, RET at the far end,
# with the spare between them and GND.
PINOUT = {
    1: "GND", 2: "VBAT", 3: "VBAT", 4: "VBAT", 5: "VBAT", 6: "VBAT", 7: "GND",
    8: "BAT_NTC_RET", 9: "BAT_NTC", 10: "3V3", 11: "3V3", 12: "3V3", 13: "GND",
    14: "SPI_SCLK", 15: "GND", 16: "SPI_MOSI", 17: "EPD_DC", 18: "EPD_B_RST",
    19: "EPD_B_CS", 20: "EPD_B_BUSY", 21: "BTN_SELECT", 22: "BTN_R_PREV",
    23: "BTN_R_NEXT", 24: "GND", 25: "GND",
    27: "FL_COOL_RET", 28: "FL_COOL_MID", 29: "FL_WARM_MID", 30: "FL_WARM_RET",
}


@subcircuit
def hinge(nets, *, conn_ref, mirrored=False):
    """nets maps each name in PINOUT to the board's net. mirrored puts each
    signal on pin 31 - n, for the connector that faces main's J6."""
    j = fpc_30(ref=conn_ref)
    for pin, name in PINOUT.items():
        nets[name] += j[MIRROR - pin if mirrored else pin]
    j[MIRROR - SPARE if mirrored else SPARE] += NC
    nets["GND"] += j[31], j[32], j[33], j[34]  # lock contacts, mounting tabs
