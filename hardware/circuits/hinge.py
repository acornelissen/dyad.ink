"""The hinge connector on both boards.

docs/schematic.md 3.7. The flex is a straight single-layer strip, and J6 on
main and J1 on half-b face each other across the spine, so the conductor on
J6 pin n lands on J1 pin 25 - n: half-b's J1 takes the pin map mirrored. The
golden netlist's own tests check the two ends agree.
"""

from skidl import subcircuit

from parts import fpc_24

# Spec 3.7. Three VBAT pins carry charge current and four GND pins return it;
# pin 5 is the NTC's own return (PWR-07); SCLK is guarded by GND either side.
PINOUT = {
    1: "GND", 2: "VBAT", 3: "VBAT", 4: "VBAT", 5: "BAT_NTC_RET", 6: "BAT_NTC",
    7: "3V3", 8: "3V3", 9: "GND", 10: "SPI_SCLK", 11: "GND", 12: "SPI_MOSI",
    13: "EPD_DC", 14: "EPD_B_RST", 15: "EPD_B_CS", 16: "EPD_B_BUSY",
    17: "BTN_SELECT", 18: "BTN_R_PREV", 19: "BTN_R_NEXT", 20: "GND",
    21: "FL_COOL_MID", 22: "FL_COOL_RET", 23: "FL_WARM_MID", 24: "FL_WARM_RET",
}


@subcircuit
def hinge(nets, *, conn_ref, mirrored=False):
    """nets maps each name in PINOUT to the board's net. mirrored puts each
    signal on pin 25 - n, for the connector that faces main's J6."""
    j = fpc_24(ref=conn_ref)
    for pin, name in PINOUT.items():
        nets[name] += j[25 - pin if mirrored else pin]
    nets["GND"] += j[25], j[26]  # mounting tabs
