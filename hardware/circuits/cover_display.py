"""The Sharp LS032B7DD02 cover display: its 5 V boost and FPC connector.

docs/schematic.md 3.5, spec DSP-09 to DSP-11. FPC pin order from Sharp
LD-29205C Table 4-1; capacitors from its Figure 10-1. TPS610997 balls from
TI SLVSD88M Table 5-1.
"""

from skidl import Net, subcircuit

from parts import NC, cap, extcomin_buffer, fpc_10, lcd_boost, lcd_boost_inductor, r_0r, r_100k, r_470k, test_pad


@subcircuit
def cover_display(sys_, v3v3, gnd, sclk, mosi, scs, disp, extcomin):
    # Fixed 5.0 V boost, always on: EN to SYS, FB to GND as the fixed version
    # requires. Rev B has no R28 link: U11 feeds 5V_LCD directly (schematic.md 3.8).
    u11, l5 = lcd_boost(ref="U11"), lcd_boost_inductor(ref="L5")
    sw, v_lcd = Net("LCD_SW"), Net("5V_LCD")
    # VOUT: TI SLVSD88M 6.3 wants 10 uF effective minimum, 20 uF nominal with
    # a 2.2 uH inductor (8.2.2.5). Rev B: under the cover display, so 1.0 mm
    # tall at most (spec 3.3): TI's own two GRM188R60J106ME84, 0.8 mm, in
    # place of the 1.25 mm 0805 22 uF parts (VERIFY 19).
    c28, c29, c30 = cap("10uF 25V", ref="C28"), cap("10uF 6.3V", ref="C29"), cap("10uF 6.3V", ref="C30")
    sys_ += u11["VIN"], u11["EN"], l5[1], c28[1]
    gnd += u11["GND"], u11["FB"], c28[2], c29[2], c30[2]
    sw += u11["SW"], l5[2]
    v_lcd += u11["VOUT"], c29[1], c30[1], test_pad(ref="TP12")[1]

    # J5, LD-29205C Table 4-1, FPC pin n on J5 pin n (VERIFY 6).
    j5 = fpc_10(ref="J5")
    c31, c32, c33 = cap("1uF 25V", ref="C31"), cap("1uF 25V", ref="C32"), cap("560pF 50V", ref="C33")
    sclk += j5[1]
    mosi += j5[2]
    scs += j5[3]
    # EXTCOMIN through a Schmitt buffer from 3V3, the RTC CLKOUT's levels: its
    # 60 to 100 ns edges miss the LS032's 50 ns limit (VERIFY 5). R38, unfitted,
    # bypasses it if the buffer is left off.
    u13, c39, r38 = extcomin_buffer(ref="U13"), cap("100nF 50V", ref="C39"), r_0r(ref="R38")
    r38.exclude_from_bom = True
    lcd_ext = Net("LCD_EXTCOMIN")
    extcomin += u13["A"], r38[1]
    lcd_ext += u13["Y"], r38[2], j5[4]
    v3v3 += u13["VCC"], c39[1]
    gnd += u13["GND"], c39[2]
    u13[1] += NC
    u13[5] += NC
    disp += j5[5], c33[1]
    v_lcd += j5[6], j5[7], j5[8], c31[1], c32[1]  # VDDA, VDD, EXTMODE high (DSP-10)
    gnd += j5[9], j5[10], j5[11], j5[12], c31[2], c32[2], c33[2]  # VSS, VSSA, tabs

    # DSP-09: 100 kOhm pull-downs hold the display's inputs low while the
    # MCU's pins float.
    # Rev B: R16 on DISP is 470k, 7 uA in standby where 100k drew 33 uA while
    # firmware holds DISP high (dip-lly.10, VERIFY 23).
    for ref, net, part in (("R13", sclk, r_100k), ("R14", mosi, r_100k), ("R15", scs, r_100k),
                           ("R16", disp, r_470k)):
        r = part(ref=ref)
        net += r[1]
        gnd += r[2]
