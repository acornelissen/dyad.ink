"""One SSD1677 e-paper panel: 24-pin FPC, booster and decoupling.

docs/schematic.md 3.3, checked against the GDEQ0426T82-FL01C specification
rev 1.0, sections 5 and 8.2. Both boards call this once, so every reference
and net name here is the same on both. Only the connector differs (J3 on
main, J2 on half-b), because each board's other connectors already hold the
lower numbers. Net names stay instance-neutral: nothing here says A or B.
"""

from skidl import Net, subcircuit

from parts import NC, booster_diode, booster_fet, booster_inductor, cap, fpc_24, resistor, test_pad


@subcircuit
def epd_panel(v_bst, v_epd, gnd, sclk, mosi, dc, rst, cs, busy, *, conn_ref):
    """v_bst feeds the booster, v_epd the filtered VCI/VDDIO branch (DSP-18)."""
    j = fpc_24(ref=conn_ref)
    gdr, rese = Net("GDR"), Net("RESE")
    sw, cp = Net("EPD_SW"), Net("EPD_CP")
    vgh, vgl = Net("PREVGH"), Net("PREVGL")
    vsh1, vsh2, vsl = Net("EPD_VSH1"), Net("EPD_VSH2"), Net("EPD_VSL")
    vdd, vcom = Net("EPD_VDD"), Net("EPD_VCOM")

    # Pin map, spec section 5. 6 and 7 are TSCL/TSDA in the reference circuit;
    # the internal temperature sensor is used, so they stay open (DSP-17).
    for pin in (1, 4, 6, 7, 19):
        j[pin] += NC
    j[2] += gdr
    j[3] += rese
    j[5] += vsh2
    j[8] += gnd  # BS1 low: 4-wire SPI
    j[9] += busy
    j[10] += rst
    # RES# held high while the MCU's pin floats (reset, flashing, deep sleep):
    # panel B's is on IO48, which has no RTC hold (review 2026-12-14).
    r37 = resistor("100k", ref="R37", lcsc="C25741", mpn="0402WGF1003TCE", size="0402")
    rst += r37[1]
    v_epd += r37[2]
    j[11] += dc
    j[12] += cs
    j[13] += sclk
    j[14] += mosi
    j[15] += v_epd  # VDDIO
    j[16] += v_epd  # VCI
    j[17] += gnd
    j[18] += vdd
    j[20] += vsh1
    j[21] += vgh
    j[22] += vsl
    j[23] += vgl
    j[24] += vcom
    j[25] += gnd  # mounting tabs
    j[26] += gnd

    # Booster, spec section 8.2: L1 to the switch node, Q1 driven by GDR with
    # R10 sensing on RESE, D3 to PREVGH, and the C16/D1/D2 charge pump to PREVGL.
    l1 = booster_inductor(ref="L1")
    q1 = booster_fet(ref="Q1")
    d1, d2, d3 = (booster_diode(ref=f"D{n}") for n in (1, 2, 3))
    r9 = resistor("1M", ref="R9", lcsc="C22935", mpn="0603WAF1004T5E")
    r10 = resistor("2.2", ref="R10", lcsc="C22939", mpn="0603WAF220KT5E")

    v_bst += l1[1]
    sw += l1[2], q1["D"], d3["A"]
    gdr += q1["G"], r9[1]
    rese += q1["S"], r10[1]
    gnd += r9[2], r10[2]
    vgh += d3["K"]
    cp += d2["A"], d1["K"]
    gnd += d2["K"]
    vgl += d1["A"]

    # Capacitors, C10 to C21 (VERIFY 14). 50 V parts on every rail above
    # 16 V and on the flying cap (DSP-17).
    decoupling = [
        ("C10", "4.7uF 50V", v_bst),
        ("C11", "4.7uF 50V", vsh2),
        ("C12", "4.7uF 50V", vsh1),
        ("C13", "4.7uF 50V", vgh),
        ("C14", "4.7uF 50V", vsl),
        ("C15", "4.7uF 50V", vgl),
        ("C17", "1uF 25V", v_epd),  # VCI/VDDIO
        ("C18", "1uF 25V", vdd),
        ("C19", "1uF 25V", vcom),
        ("C20", "10uF 25V", v_epd),  # DSP-14 local decoupling
        ("C21", "100nF 50V", v_epd),
    ]
    for ref, value, net in decoupling:
        c = cap(value, ref=ref)
        net += c[1]
        gnd += c[2]
    flying = cap("4.7uF 50V", ref="C16")
    sw += flying[1]
    cp += flying[2]

    # Booster rail pads, kept until dip-7t5 closes; Rev B drops TP4 (schematic.md 3.8).
    for ref, net in (("TP5", vgh), ("TP6", vgl)):
        net += test_pad(ref=ref)[1]
