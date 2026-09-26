"""USB-C input, charger, 3V3 buck-boost and fuel gauge.

docs/schematic.md 3.1 and spec 4.4. Pins are checked against TI SLUSE99C
(BQ25180), TI SLVSEU9D (TPS63802), Maxim 19-6171 Rev 7 (MAX17048), ST
USBLC6-2SC6 and the SHOU HAN TYPE-C 16P CB0.8 drawing.

Firmware must never set the BQ25180's SYS_REG_CTRL to pass-through (0b111):
SYS then follows VIN up to the 5.9 V OVP limit, past the TPS63802's 5.5 V
recommended VIN maximum. The fixed settings stop at 4.9 V.
"""

from skidl import Net, subcircuit

from parts import (NC, buck_boost, buck_boost_inductor, cap, charger, fuel_gauge, link_0805,
                   net_tie, power_flag, r_5k1, r_10k, resistor, test_pad, usb_c, usb_esd, vbus_tvs)


@subcircuit
def power(gnd, v3v3, sys_, vbat, bat_ntc, bat_ntc_ret, usb_dp, usb_dn, sda, scl, pwr_int):
    vbus = Net("VBUS")
    # Both rails come in through passive pins (J1 and the hinge), so ERC needs
    # telling they are driven.
    vbus += power_flag(ref="#FLG03")[1]
    vbat += power_flag(ref="#FLG04")[1]

    # USB-C sink (PWR-05): 5.1 kOhm on each CC, the shell to GND, SBU unused.
    j1 = usb_c(ref="J1")
    vbus += j1["A4B9"], j1["B4A9"]
    gnd += j1["A1B12"], j1["B1A12"], j1["SHIELD"]
    usb_dp += j1["DP1"], j1["DP2"]
    usb_dn += j1["DN1"], j1["DN2"]
    j1["SBU1"] += NC
    j1["SBU2"] += NC
    for cc, ref in (("CC1", "R1"), ("CC2", "R2")):
        r, net = r_5k1(ref=ref), Net(f"USB_{cc}")
        net += j1[cc], r[1]
        gnd += r[2]

    # VBUS and data ESD. U12's I/O pins pass through in pairs (1-6, 3-4).
    d6, u12 = vbus_tvs(ref="D6"), usb_esd(ref="U12")
    vbus += d6["K"], u12["VBUS"]
    gnd += d6["A"], u12["GND"]
    pin = {p.num: p for p in u12.pins}
    usb_dp += pin["1"], pin["6"]
    usb_dn += pin["3"], pin["4"]

    # Charger. TS/MR takes the pack NTC directly: an internal 38 uA source
    # biases it. The NTC's return is tied to GND here only, through NT1 (PWR-07).
    u2 = charger(ref="U2")
    c4, c5, c6 = cap("4.7uF 16V", ref="C4"), cap("10uF 25V", ref="C5"), cap("4.7uF 16V", ref="C6")
    vbus += u2["IN"], c4[1]
    sys_ += u2["SYS"], c5[1]
    vbat += u2["BAT"], c6[1]
    gnd += u2["GND"], c4[2], c5[2], c6[2]
    bat_ntc += u2["TS/MR"]
    sda += u2["SDA"]
    scl += u2["SCL"]
    pwr_int += u2["/INT"]
    nt1 = net_tie(ref="NT1")
    bat_ntc_ret += nt1[1]
    gnd += nt1[2]

    # 3V3 buck-boost, always on: EN to SYS, MODE low for power save, PG unused.
    # The divider senses 3V3_SRC, ahead of the R30 PPK2 link (spec 4.10).
    u3, l2 = buck_boost(ref="U3"), buck_boost_inductor(ref="L2")
    v_src, fb, sw1, sw2 = Net("3V3_SRC"), Net("TPS_FB"), Net("TPS_SW1"), Net("TPS_SW2")
    c7, c8 = cap("10uF 25V", ref="C7"), cap("22uF 25V", ref="C8")
    sys_ += u3["VIN"], u3["EN"], c7[1]
    gnd += u3["GND"], u3["AGND"], u3["MODE"], c7[2], c8[2]
    u3["PG"] += NC
    sw1 += u3["L1"], l2[1]
    sw2 += u3["L2"], l2[2]
    v_src += u3["VOUT"], c8[1]
    # 511k over 91k: 3.308 V nominal from the 500 mV reference (TI Table 10-5).
    r3 = resistor("511k", ref="R3", lcsc="C64042", mpn="0402WGF5113TCE", size="0402")
    r4 = resistor("91k", ref="R4", lcsc="C4147", mpn="0402WGF9102TCE", size="0402")
    v_src += r3[1]
    fb += u3["FB"], r3[2], r4[1]
    gnd += r4[2]
    r30 = link_0805(ref="R30")
    v_src += r30[1]
    v3v3 += r30[2]

    # Fuel gauge on the cell. CTG and QSTRT to GND; EP to GND (datasheet).
    u4, c9 = fuel_gauge(ref="U4"), cap("100nF 50V", ref="C9")
    vbat += u4["CELL"], u4["VDD"], c9[1]
    gnd += u4["GND"], u4["CTG"], u4["QSTRT"], u4["EP"], c9[2]
    sda += u4["SDA"]
    scl += u4["SCL"]
    pwr_int += u4["ALRT"]
    # Both /INT and ALRT are open-drain; one pull-up for the wired-OR.
    r33 = r_10k(ref="R33")
    pwr_int += r33[1]
    v3v3 += r33[2]

    # Test points, schematic.md 3.9.
    for ref, net in (("TP7", vbus), ("TP8", vbat), ("TP9", sys_), ("TP10", v3v3),
                     ("TP14", gnd), ("TP15", sda), ("TP16", scl)):
        net += test_pad(ref=ref)[1]
