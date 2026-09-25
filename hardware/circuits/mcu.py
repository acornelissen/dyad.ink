"""ESP32-S3 module, reset, UART pads and strapping.

docs/schematic.md 3.2 and spec 4.3, with GPIO assignment from spec 4.9. The
module's pins are checked against Espressif's WROOM-1/1U datasheet Table 3-1.
"""

from skidl import Net, subcircuit

from parts import NC, cap, esp32_module, r_10k, r_100k, r_33r, reset_switch, test_pad


@subcircuit
def mcu(v3v3, gnd, io):
    """io maps a GPIO number to its board net (spec 4.9)."""
    u = esp32_module(ref="U1")
    u["3V3"] += v3v3
    u["GND"] += gnd
    c2, c3 = cap("10uF 25V", ref="C2"), cap("100nF 50V", ref="C3")
    v3v3 += c2[1], c3[1]
    gnd += c2[2], c3[2]

    # EN RC delay, Espressif's recommended 10 kOhm and 1 uF (datasheet section 9).
    en = Net("EN")
    r5, c1, tp3 = r_10k(ref="R5"), cap("1uF 25V", ref="C1"), test_pad(ref="TP3")
    u["EN"] += en
    en += r5[2], c1[1], tp3[1]
    v3v3 += r5[1]
    gnd += c1[2]
    # SW4, the pinhole reset, pulls EN low. Both pads of each side are wired.
    # SKiDL reads sw4["1'"] as pin 1, so pins are picked by exact number.
    sw4 = reset_switch(ref="SW4")
    pin = {p.num: p for p in sw4.pins}
    en += pin["1"], pin["1'"]
    gnd += pin["2"], pin["2'"]

    # IO9 and IO10 drive the SPI bus shared by three displays through 33 ohm
    # series resistors at the module (schematic.md 3.6).
    for num, ref in ((9, "R24"), (10, "R25")):
        r = r_33r(ref=ref)
        mcu_side = Net(f"{io[num].name}_MCU")
        u[f"IO{num}"] += mcu_side
        mcu_side += r[1]
        io[num] += r[2]

    for num, net in io.items():
        if num not in (9, 10):
            u[f"IO{num}"] += net

    # IO0 is MENU and the boot strap: pulled up so it boots from flash (MCU-05).
    r6 = r_10k(ref="R6")
    io[0] += r6[2]
    v3v3 += r6[1]

    # IO45 and IO46 are frontlight enables and straps: 100 kOhm pull-downs hold
    # the drivers off and keep VDD_SPI at 3.3 V and the boot mode at default.
    for num, ref in ((45, "R7"), (46, "R8")):
        r = r_100k(ref=ref)
        io[num] += r[1]
        gnd += r[2]

    # MCU-04: UART0 on test pads.
    tx, rx = Net("UART0_TX"), Net("UART0_RX")
    tp1, tp2 = test_pad(ref="TP1"), test_pad(ref="TP2")
    u["TXD0"] += tx
    u["RXD0"] += rx
    tx += tp1[1]
    rx += tp2[1]

    # IO35 to IO37 belong to the N16R8's octal PSRAM (datasheet Table 3-1 note b).
    for name in ("IO35", "IO36", "IO37"):
        u[name] += NC
