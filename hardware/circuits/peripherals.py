"""RTC, microSD, lid sensor, I2C pull-ups and Half A's buttons.

docs/schematic.md 3.6, spec STO-01 to STO-05 and INP-01 to INP-03. Pins
checked against Micro Crystal's RV-3032-C7 manual, TI SLVSDW8B (TPS22917),
the TPD4E05U06 and DRV5032 datasheets, and Molex SD-104031-001.
"""

from skidl import Net, subcircuit

from parts import (NC, button, cap, hall, microsd, r_4k7, r_10k, r_100k, rtc,
                   rtc_supercap, sd_esd, sd_switch, test_pad, wire_switch)


@subcircuit
def peripherals(v3v3, gnd, sda, scl, rtc_int, rtc_clkout, sd_en, sd_clk, sd_cmd, sd_d0, sd_d3,
                lid, btn_menu, btn_l_prev, btn_l_next):
    # RTC with no backup source (dip-60s, schematic.md 3.6): neither EVI nor
    # VBACKUP may float, so each goes to VSS through 10 kOhm (app manual 4.2.1,
    # 8.1). CLKOUT drives the cover display's EXTCOMIN (DSP-10).
    u5, c37 = rtc(ref="U5"), cap("100nF 50V", ref="C37")
    evi, vbackup = Net("RTC_EVI"), Net("RTC_VBACKUP")
    v3v3 += u5["VDD"], c37[1]
    gnd += u5["VSS"], c37[2]
    sda += u5["SDA"]
    scl += u5["SCL"]
    rtc_int += u5["INT"]
    rtc_clkout += u5["CLKOUT"], test_pad(ref="TP17")[1]  # VERIFY 5: scope the edges
    evi += u5["EVI"]
    vbackup += u5["VBACKUP"]
    r31 = r_10k(ref="R31")
    evi += r31[1]
    gnd += r31[2]
    r32 = r_10k(ref="R32")
    vbackup += r32[1]
    gnd += r32[2]
    # C38 is not fitted: JLCPCB cannot assemble it. Its land stays for a
    # supercap, which needs R32 off, or it drains in minutes.
    c38 = rtc_supercap(ref="C38")
    c38.dnp = True
    vbackup += c38[1]
    gnd += c38[2]
    r17 = r_100k(ref="R17")
    rtc_int += r17[1]
    v3v3 += r17[2]

    # I2C pull-ups for the charger, gauge and RTC.
    for ref, net in (("R22", sda), ("R23", scl)):
        r = r_4k7(ref=ref)
        net += r[1]
        v3v3 += r[2]

    # microSD supply (STO-03): QOD on VOUT for the internal discharge, CT open
    # for the fastest turn-on. R20 holds it off until the MCU drives SD_EN.
    u6, c34 = sd_switch(ref="U6"), cap("1uF 25V", ref="C34")
    v_sd = Net("SD_VDD")
    v3v3 += u6["VIN"], c34[1]
    gnd += u6["GND"], c34[2]
    sd_en += u6["ON"]
    u6["CT"] += NC
    v_sd += u6["VOUT"], u6["QOD"]
    r20 = r_100k(ref="R20")
    sd_en += r20[1]
    gnd += r20[2]
    # Rev B has no R29 link (schematic.md 3.8).
    v_sd += test_pad(ref="TP13")[1]

    # Socket. CLK, CMD, D0 and D3 wired for SPI or 1-bit SDMMC (STO-02);
    # DAT1, DAT2 and the card-detect switch unused.
    j2, c35 = microsd(ref="J2"), cap("1uF 25V", ref="C35")
    v_sd += j2["VDD"], c35[1]
    gnd += j2["VSS"], c35[2]
    for pin in j2.pins:
        if pin.name == "SHIELD":
            gnd += pin
    sd_clk += j2["CLK"]
    sd_cmd += j2["CMD"]
    sd_d0 += j2["DAT0"]
    sd_d3 += j2["CD/DAT3"]
    # Rev B: no card detect; R21 drew 33 uA in standby with a card in (dip-lly.13).
    j2["CD"] += NC
    j2["CD_COM"] += NC
    j2["DAT1"] += NC
    j2["DAT2"] += NC
    # STO-04: CMD and D0 pulled up to SD_VDD, never 3V3 (STO-05).
    for ref, net in (("R18", sd_cmd), ("R19", sd_d0)):
        r = r_10k(ref=ref)
        net += r[2]
        v_sd += r[1]

    # Card-line ESD, one channel per line; the NC pads are for routing through.
    u7 = sd_esd(ref="U7")
    pin = {p.num: p for p in u7.pins}
    sd_clk += pin["1"]
    sd_cmd += pin["2"]
    sd_d0 += pin["4"]
    sd_d3 += pin["5"]
    gnd += pin["3"], pin["8"]
    for n in ("6", "7", "9", "10"):
        pin[n] += NC

    # Lid sensor (INP-03). R34 is not fitted: it serves an open-drain variant.
    u8, c36 = hall(ref="U8"), cap("100nF 50V", ref="C36")
    v3v3 += u8["VCC"], c36[1]
    gnd += u8["GND"], c36[2]
    lid += u8["OUT"]
    r34 = r_10k(ref="R34")
    r34.dnp = True
    lid += r34[1]
    v3v3 += r34[2]

    # Half A's buttons, active low. MENU's pull-up is R6 on the mcu sheet.
    wire_switch(button(ref="SW1"), btn_menu, gnd)
    for sw_ref, r_ref, net in (("SW2", "R35", btn_l_prev), ("SW3", "R36", btn_l_next)):
        wire_switch(button(ref=sw_ref), net, gnd)
        r = r_100k(ref=r_ref)
        net += r[1]
        v3v3 += r[2]
