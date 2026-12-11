"""Half B's own parts: battery connector, panel B's LEDs, buttons, test points.

docs/schematic.md 4. The panel and hinge are the shared epd_panel and hinge
circuits; this is everything else on the daughterboard.
"""

from skidl import subcircuit

from parts import (NC, battery_connector, button, cap, fpc_6, r_100k, test_pad,
                   wire_switch)


@subcircuit
def half_b(n):
    """n is the board's name-to-net map."""
    gnd, v3v3, vbat = n["GND"], n["3V3"], n["VBAT"]

    # Battery, Rev B: 1 VBAT, 2 NTC, 3 the NTC's own return, 4 GND. The
    # return joins GND only at U2 on main (NT1 there), so it carries no
    # charge current and half-b needs no tie of its own (PWR-07, dip-lly.6).
    j4 = battery_connector(ref="J4")
    vbat += j4[1]
    n["BAT_NTC"] += j4[2]
    n["BAT_NTC_RET"] += j4[3]
    gnd += j4[4], j4[5], j4[6]

    # J3, panel B's LEDs: each chain's midpoint in and its return out.
    j3 = fpc_6(ref="J3")
    n["FL_COOL_MID"] += j3[1]
    n["FL_COOL_RET"] += j3[2]
    n["FL_WARM_MID"] += j3[5]
    n["FL_WARM_RET"] += j3[6]
    j3[3] += NC
    j3[4] += NC
    gnd += j3[7], j3[8]  # mounting tabs

    # 3V3 arrives over the hinge: decouple it at the connector.
    c1, c2 = cap("10uF 25V", ref="C1"), cap("100nF 50V", ref="C2")
    v3v3 += c1[1], c2[1]
    gnd += c1[2], c2[2]

    # SELECT, R-PREV, R-NEXT: active low with 100 kOhm pull-ups.
    for sw_ref, r_ref, name in (("SW1", "R1", "BTN_SELECT"), ("SW2", "R2", "BTN_R_PREV"),
                                ("SW3", "R3", "BTN_R_NEXT")):
        wire_switch(button(ref=sw_ref), n[name], gnd)
        r = r_100k(ref=r_ref)
        n[name] += r[1]
        v3v3 += r[2]

    for ref, net in (("TP1", vbat), ("TP2", v3v3), ("TP7", gnd)):
        net += test_pad(ref=ref)[1]
