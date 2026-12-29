"""Every part dyad.ink uses, chosen once.

Each function returns a SKiDL part with its value, footprint, and the LCSC and
MPN fields JLCPCB assembly needs. A choice made here was checked against
docs/schematic.md and live JLCPCB stock on the date in its comment; change it
here and nowhere else.
"""

import builtins
from pathlib import Path

import skidl
from skidl import KICAD10, Part, lib_search_paths, set_default_tool
from skidl.part import default_empty_footprint_handler

# SKiDL publishes these through builtins rather than its module; re-exported
# here so circuit modules can import them like anything else.
NC = builtins.NC

REPO = Path(__file__).resolve().parents[2]

set_default_tool(KICAD10)
lib_search_paths[KICAD10].append(str(REPO / "hardware" / "lib"))


def _footprint_check(part):
    # Power flags are drawn, never placed, so theirs is the one empty footprint.
    if not part.ref.startswith("#FLG"):
        default_empty_footprint_handler(part)


skidl.empty_footprint_handler = _footprint_check


def _part(lib, name, *, value, footprint, lcsc=None, mpn=None, ref=None):
    # A fixed tag keeps SKiDL's output identical run to run; untagged parts get
    # a random one, and the committed schematics are generated from it.
    p = Part(lib, name, value=value, footprint=footprint, ref=ref, tag=ref)
    if lcsc:
        p.fields["LCSC"] = lcsc
    if mpn:
        p.fields["MPN"] = mpn
    return p


# --- passives (JLCPCB stock checked 2026-09-24) ------------------------------

def resistor(value, *, ref, lcsc, mpn, size="0603"):
    fp = {"0402": "Resistor_SMD:R_0402_1005Metric", "0603": "Resistor_SMD:R_0603_1608Metric",
          "0805": "Resistor_SMD:R_0805_2012Metric"}[size]
    return _part("Device", "R", value=value, footprint=fp, lcsc=lcsc, mpn=mpn, ref=ref)


def r_10k(*, ref):
    return resistor("10k", ref=ref, lcsc="C25744", mpn="0402WGF1002TCE", size="0402")


def r_100k(*, ref):
    return resistor("100k", ref=ref, lcsc="C25741", mpn="0402WGF1003TCE", size="0402")


def r_470k(*, ref):
    """R16, the 100k's family (JLCPCB stock checked 2026-12-11)."""
    return resistor("470k", ref=ref, lcsc="C25790", mpn="0402WGF4703TCE", size="0402")


def r_4k7(*, ref):
    return resistor("4.7k", ref=ref, lcsc="C25900", mpn="0402WGF4701TCE", size="0402")


def r_33r(*, ref):
    return resistor("33", ref=ref, lcsc="C25105", mpn="0402WGF330JTCE", size="0402")


def r_5k1(*, ref):
    """USB-C sink CC pull-down (PWR-05)."""
    return resistor("5.1k", ref=ref, lcsc="C25905", mpn="0402WGF5101TCE", size="0402")


def cap(value, *, ref):
    """Capacitors by value. HV panel rails get 50 V parts (DSP-17)."""
    choice = {
        # TDK's automotive twin of Rev A's C2012X7R1H475K (out of stock at
        # LCSC 2026-12-11): the same 1.25 mm body and the same DC-bias curve,
        # about 2.0 uF at 20 V (TDK product center, VERIFY 28).
        "4.7uF 50V": ("Capacitor_SMD:C_0805_2012Metric", "C694229", "CGA4J1X7R1H475KT0Y0N"),
        "1uF 25V": ("Capacitor_SMD:C_0603_1608Metric", "C106858", "CC0603KRX7R8BB105"),
        "10uF 25V": ("Capacitor_SMD:C_0603_1608Metric", "C596327", "CC0603MRX5R8BB106"),
        # Samsung, JLCPCB Basic, in place of Yageo CC0402KRX7R9BB104 (C131394,
        # Extended): the same 100 nF 50 V X7R 0402 (2026-12-13, cost).
        "100nF 50V": ("Capacitor_SMD:C_0402_1005Metric", "C307331", "CL05B104KB54PNC"),
        # BQ25180 IN and BAT: at least 1 uF must survive DC bias (TI Table 9-2).
        # Samsung's curve: 2.03 uF at 5.9 V (VBUS OVP), 2.76 uF at 4.2 V (VERIFY 19).
        "4.7uF 16V": ("Capacitor_SMD:C_0603_1608Metric", "C19666", "CL10A475KO8NNNC"),
        # TPS610997 VOUT under the cover display, which allows 1.0 mm (spec 3.3):
        # TI SLVSD88M 8.2.2.5's own choice, two GRM188R60J106ME84 (0.8 mm thick,
        # picked for its DC-bias capacitance), C3836354 being the J-reel of it.
        "10uF 6.3V": ("Capacitor_SMD:C_0603_1608Metric", "C3836354", "GRM188R60J106ME84J"),
        # TPS63802 VOUT: one 22 uF, at least 7 uF effective above 2.3 V (TI 10.2.2.3).
        # TPS610997 VOUT: two, for 10 uF effective at 5 V (TI SLVSD88M 6.3).
        "22uF 25V": ("Capacitor_SMD:C_0805_2012Metric", "C45783", "CL21A226MAQNNNE"),
        # TPS61161 VOUT: TI's example is 1 uF 50 V 0805 X7R (GRM21BR71H105K).
        "1uF 50V": ("Capacitor_SMD:C_0805_2012Metric", "C28323", "CL21B105KBFNNNE"),
        # TPS61161 COMP (TI 8.2.1.2.4).
        "220nF 16V": ("Capacitor_SMD:C_0402_1005Metric", "C16772", "CL05B224KO5NNNC"),
        # LS032 DISP, Sharp LD-29205C Figure 10-1: 560 pF is the recommended minimum.
        "560pF 50V": ("Capacitor_SMD:C_0402_1005Metric", "C107029", "CC0402KRX7R9BB561"),
    }[value]
    fp, lcsc, mpn = choice
    return _part("Device", "C", value=value, footprint=fp, lcsc=lcsc, mpn=mpn, ref=ref)


def ferrite_220r(*, ref):
    """220 ohm at 100 MHz, 1.4 A (DSP-14)."""
    return _part("Device", "FerriteBead_Small", value="220R@100MHz",
                 footprint="Inductor_SMD:L_0603_1608Metric", lcsc="C80165",
                 mpn="BLM18PG221SN1D", ref=ref)


def power_flag(*, ref):
    """Tells ERC a net is driven where no power_out pin can, such as GND."""
    return _part("power", "PWR_FLAG", value="PWR_FLAG", footprint="", ref=ref)


def r_0r(*, ref):
    return resistor("0", ref=ref, lcsc="C17168", mpn="0402WGF0000TCE", size="0402")


def extcomin_buffer(*, ref):
    """Nexperia 74LVC1G17GM, a single Schmitt buffer in SOT886 (XSON6, 1 x 1.45
    x 0.5 mm, so it fits under the cover display): 1 n.c., 2 A, 3 GND, 4 Y,
    5 n.c., 6 VCC (datasheet Table 3). Squares the RTC's 60 to 100 ns CLKOUT
    edges for the LS032's 50 ns EXTCOMIN limit (VERIFY 5)."""
    return _part("dyadink", "74LVC1G17GM,115", value="74LVC1G17GM",
                 footprint="dyadink:XSON-6_L1.5-W1.0-P0.50-BL", lcsc="C548294",
                 mpn="74LVC1G17GM,115", ref=ref)


def _not_assembled(p):
    """Bare copper or an unfitted footprint: nothing for the assembler to buy
    or place. The symbol must say so too, or KiCad's parity check objects."""
    p.exclude_from_bom = True
    return p


def fiducial(*, ref):
    """A bare copper fiducial for the placement machine: three a side that
    carries SMD parts (FAB-FIDUCIAL; Rev B, dip-lly.16). KiCad's 1 mm dot
    in a 2 mm mask opening; no net, nothing to buy."""
    return _not_assembled(_part("Mechanical", "Fiducial", value="Fiducial",
                                footprint="Fiducial:Fiducial_1mm_Mask2mm", ref=ref))


def mounting_hole(*, ref):
    """A plated M2 hole on GND for a screw into the case's boss along the
    fore edge (dip-lly.1). KiCad's ISO 7380 land: 2.2 mm drill, 3.5 mm pad,
    so an M2 button head (3.5 mm) set 2.35 mm in from the board edge clears
    the panel beside it. Nothing to buy or place."""
    return _not_assembled(_part("Mechanical", "MountingHole_Pad", value="MountingHole",
                                footprint="MountingHole:MountingHole_2.2mm_M2_ISO7380_Pad",
                                ref=ref))


def test_pad(*, ref):
    return _not_assembled(_part("Connector", "TestPoint", value="TestPoint",
                                footprint="TestPoint:TestPoint_Pad_D1.0mm", ref=ref))


# --- power (schematic.md 3.1, parts checked 2026-09-25) ------------------------

def usb_c(*, ref):
    """Rev B (dip-lly.8): SHOU HAN TYPE-C 16PFS 2JCB0.8-H7.45, mid-mount for a
    0.8 mm board, its 2.50 mm nose standing past the board edge so it meets
    the case's outer face. Drawing (2021-10-27): notch 10.20 wide, 4.95 deep
    (10.40 on our board, for JLCPCB's regular outline);
    signal pads 1.00 long from the notch's inner edge, trimmed here with the
    shell pads to stand 0.20 off it. easyeda's pins renumbered to Rev A's (A1B12, B4A9,
    one shell pin 0 named SHIELD) so the golden netlist holds."""
    return _part("dyadink", "TYPE-C16PFS2JCB0.8-H7.45IPX8", value="TYPE-C 16PFS 2JCB0.8-H7.45",
                 footprint="dyadink:USB-C-SMD_SHOUHAN_TYPE-C-16PFS-2JCB0.8-H7.45",
                 lcsc="C3020051", mpn="TYPE-C 16PFS 2JCB0.8-H7.45 IPX8", ref=ref)


def vbus_tvs(*, ref):
    """5 V standoff, VBR 6.2 V min, clamps 9.8 V at 5 A (decided 2026-09-25)."""
    # KiCad draws a unidirectional TVS as a Zener; D_TVS is bidirectional.
    return _part("Device", "D_Zener", value="ESD5V0D3", footprint="Diode_SMD:D_SOD-323",
                 lcsc="C668924", mpn="ESD5V0D3-TP", ref=ref)


def usb_esd(*, ref):
    """Pins named from ST's USBLC6-2SC6 datasheet; easyeda numbered them only."""
    return _part("dyadink", "USBLC6-2SC6", value="USBLC6-2SC6",
                 footprint="dyadink:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL", lcsc="C7519",
                 mpn="USBLC6-2SC6", ref=ref)


def charger(*, ref):
    return _part("dyadink", "BQ25180YBGR", value="BQ25180YBGR",
                 footprint="dyadink:DSBGA-8_L1.6-W0.9-R2-C4-P0.40-BL", lcsc="C3682423",
                 mpn="BQ25180YBGR", ref=ref)


def buck_boost(*, ref):
    return _part("dyadink", "TPS63802DLAR", value="TPS63802DLAR",
                 footprint="dyadink:VSON-10_L3.0-W2.0-P0.50-TL", lcsc="C2845237",
                 mpn="TPS63802DLAR", ref=ref)


def buck_boost_inductor(*, ref):
    """0.47 uH, 5.5 A saturation: TI Table 10-2 lists it. Eq. 2 peak at 1.5 A
    load (DSP-18) from 3.0 V is about 2.0 A, 2.45 A with TI's 20 % margin."""
    return _part("Device", "L", value="0.47uH", footprint="dyadink:IND-SMD_L2.0-W1.6-1",
                 lcsc="C668312", mpn="DFE201612E-R47M=P2", ref=ref)


def fuel_gauge(*, ref):
    """Pin 5 renamed ALRT from easyeda's ~{ALRT}, as the datasheet names it."""
    return _part("dyadink", "MAX17048G+T10", value="MAX17048G+T10",
                 footprint="dyadink:TDFN-8_L2.0-W2.0-P0.50-BL-EP1.2", lcsc="C2682616",
                 mpn="MAX17048G+T10", ref=ref)


def net_tie(*, ref):
    return _not_assembled(_part("Device", "NetTie_2", value="NetTie_2",
                                footprint="NetTie:NetTie-2_SMD_Pad0.5mm", ref=ref))


# --- frontlight (schematic.md 3.4) ---------------------------------------------

def led_driver(*, ref):
    """TPS61161: 1 FB, 2 COMP, 3 GND, 4 SW, 5 CTRL, 6 VIN, 7 exposed pad."""
    return _part("dyadink", "TPS61161DRVR", value="TPS61161DRVR",
                 footprint="dyadink:WSON-6_L2.0-W2.0-P0.65-TL-EP", lcsc="C324075",
                 mpn="TPS61161DRVR", ref=ref)


def led_inductor(*, ref):
    """22 uH, 1.15 A saturation: above the TPS61161's 0.84 A maximum switch
    current limit, which TI's own 0.75 A example part is not."""
    return _part("Device", "L", value="22uH", footprint="dyadink:IND-SMD_L5.0-W5.0_SWPA5040S",
                 lcsc="C96915", mpn="SWPA5020S220MT", ref=ref)


def led_diode(*, ref):
    """40 V, 0.5 A: one of TI's two named diodes for the TPS61161."""
    return _part("Diode", "MBR0540", value="MBR0540", footprint="Diode_SMD:D_SOD-123",
                 lcsc="C77337", mpn="MBR0540", ref=ref)


def r_rset(*, ref):
    """14.0 ohm: 200 mV / 14.0 = 14.3 mA, under the 15 mA string limit (FLT-02)."""
    return resistor("14.0", ref=ref, lcsc="C423238", mpn="0402WGF140JTCE", size="0402")


# --- cover display (schematic.md 3.5) -------------------------------------------

def lcd_boost(*, ref):
    """TPS610997, fixed 5.0 V. Balls A1 VIN, A2 GND, B1 SW, B2 VOUT, C1 EN, C2 FB."""
    return _part("dyadink", "TPS610997YFFR", value="TPS610997YFFR",
                 footprint="dyadink:DSBGA-6_L1.2-W0.9-R3-C2-P0.40-BL", lcsc="C2072359",
                 mpn="TPS610997YFFR", ref=ref)


def lcd_boost_inductor(*, ref):
    """2.2 uH, 1.31 A saturation, 1.0 mm tall: covers the 1.25 A maximum current
    limit, and TI lists the VLS201610CX family for VOUT above 3 V."""
    return _part("Device", "L", value="2.2uH", footprint="dyadink:IND-SMD_L2.0-W1.6",
                 lcsc="C2041554", mpn="VLS201610CX-2R2M-1", ref=ref)


def fpc_10(*, ref):
    return _part("dyadink", "FH34SRJ-10S-0.5SH", value="FH34SRJ-10S-0.5SH(50)",
                 footprint="dyadink:FFC-SMD_10P-P0.50_FH34SRJ-10S-0.5SH",
                 lcsc="C324723", mpn="FH34SRJ-10S-0.5SH(50)", ref=ref)


def fpc_6(*, ref):
    return _part("dyadink", "FH34SRJ-6S-0.5SH", value="FH34SRJ-6S-0.5SH(50)",
                 footprint="dyadink:FFC-SMD_6P-P0.50_FH34SRJ-6S-0.5SH",
                 lcsc="C224194", mpn="FH34SRJ-6S-0.5SH(50)", ref=ref)


# --- peripherals (schematic.md 3.6) --------------------------------------------

def rtc_supercap(*, ref):
    """Seiko CPH3225A, 11 mF 3.3 V chip EDLC, the RTC's backup (Rev B,
    dip-60s). Pad 1 is positive. Seiko spec
    STDE-B-CPH3225A1AG-0019-1: 3.3 V max charge, 4.0 uAh nominal (3.5 min
    at 24 C, 2.1 at -20 and 60 C), 160 ohm; drawing 3048 CPH1 for the land.
    The RV-3032 charges it from VDD through its Schottky (DSM, TCM = 01), to
    about 3.05 V, under the 3.3 V limit. JLCPCB lists it as C6048128
    (Extended, SMT; found 2026-12-13), but cannot assemble it: it cancelled
    a pre-order on 2026-12-29."""
    return _part("Device", "C_Polarized", value="CPH3225A 11mF 3.3V",
                 footprint="dyadink:CPH3225A_Seiko", lcsc="C6048128", mpn="CPH3225A", ref=ref)


def rtc(*, ref):
    """RV-3032-C7, replacing the unstocked RV-3028-C7 (decided 2026-09-25).
    Rev B takes the TA-QA (C5366550): QA is Micro Crystal's AEC-Q200
    automotive grade of the same part, QC the commercial (datasheet ordering
    information), and Rev A's QC had no stock on 2026-12-11 (VERIFY 28)."""
    return _part("dyadink", "RV-3032-C732.768KHZ-2.5PPM-TA-QC", value="RV-3032-C7",
                 footprint="dyadink:OSC-SMD_8P-L3.2-W1.5-P0.90-BL", lcsc="C5366550",
                 mpn="RV-3032-C7-32.768KHZ-2.5PPM-TA-QA", ref=ref)


def sd_switch(*, ref):
    """TPS22917: 1 VIN, 2 GND, 3 ON, 4 CT, 5 QOD, 6 VOUT (TI SLVSDW8B Table 6-1)."""
    return _part("dyadink", "TPS22917DBVR", value="TPS22917DBVR",
                 footprint="dyadink:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR", lcsc="C2681320",
                 mpn="TPS22917DBVR", ref=ref)


def sd_esd(*, ref):
    """TPD4E05U06: four independent channels on 1, 2, 4, 5; 6, 7, 9, 10 are
    NC pads for straight-through routing (TI Table 4-2)."""
    return _part("dyadink", "TPD4E05U06DQAR_C138714", value="TPD4E05U06DQAR",
                 footprint="dyadink:USON-10_L2.5-W1.0-P0.50-BL", lcsc="C138714",
                 mpn="TPD4E05U06DQAR", ref=ref)


def microsd(*, ref):
    """Push-pull, 1.42 mm (decided 2026-09-25). Pads 9, 10, 13, 14 are the shell
    (G1 to G4); 11 and 12 the normally open card-detect switch (Molex
    SD-104031-001), named here by how they are wired."""
    return _part("dyadink", "1040310811", value="104031-0811",
                 footprint="dyadink:SIM-SMD_8P-1040310811", lcsc="C585350",
                 mpn="104031-0811", ref=ref)


def hall(*, ref):
    """DRV5032FA: omnipolar 4.8 mT, 20 Hz, push-pull. The variant is chosen on
    the printed prototype (INP-03); every SOT-23 variant shares this pinout."""
    return _part("dyadink", "DRV5032FADBZR", value="DRV5032FA",
                 footprint="dyadink:SOT-23-3_L2.9-W1.3-P0.95-LS2.4-BR", lcsc="C140921",
                 mpn="DRV5032FADBZR", ref=ref)


def button(*, ref):
    """EVQP7A01P, 2.2 N: the reset switch's footprint at a firmer force
    (decided 2026-09-25). Same symbol; pins 1/1' and 2/2' joined inside."""
    return _part("dyadink", "EVQP7J01P", value="EVQP7A01P",
                 footprint="dyadink:SW-SMD_EVQP7J01P", lcsc="C79167", mpn="EVQP7A01P",
                 ref=ref)


def pogo_row(*, ref):
    """J8: 6-pad row at 1.27 mm for a pogo clip, never fitted (schematic.md 3.2)."""
    p = _part("Connector_Generic", "Conn_01x06", value="UART pogo",
              footprint="Connector_PinHeader_1.27mm:PinHeader_1x06_P1.27mm_Vertical", ref=ref)
    p.dnp = True
    return _not_assembled(p)


def wire_switch(sw, net, gnd):
    """Both pads of each side of an EVQP7 switch. SKiDL reads sw["1'"] as pin
    1, so the pins are picked by exact number."""
    pin = {p.num: p for p in sw.pins}
    net += pin["1"], pin["1'"]
    gnd += pin["2"], pin["2'"]


# --- half-b (schematic.md 4) ----------------------------------------------------

def battery_connector(*, ref):
    """SH 1.0 4-pin, side entry; 5 and 6 are the mounting pads (Rev B,
    dip-lly.6): Megastar ZX-SH1.0-4PWT, the 4-pin of Rev A's ZX-SH1.0-3PWT.
    Its drawing (v2.0): 20 mOhm contacts, 1.0 A, 3.15 +/-0.2 mm tall,
    signal pads 0.5 x 1.7 at 1.0 pitch and mount pads 1.2 x 2.5 at +/-2.6,
    rows 3.40 apart, which the easyeda footprint matches. Neither it nor the
    ZX-SH1.0-4PJK housing's drawing numbers the contacts: pad 1 is EasyEDA's,
    at the same end as Rev A's, and the plug is wired to it on the board."""
    return _part("dyadink", "ZX-SH1.0-4PWT", value="ZX-SH1.0-4PWT",
                 footprint="dyadink:CONN-SMD_4P-P1.00_MEGASTAR_ZX-SH1.0-4PWT", lcsc="C7430446",
                 mpn="ZX-SH1.0-4PWT", ref=ref)


# --- MCU (schematic.md 3.2) ---------------------------------------------------

def esp32_module(*, ref):
    """ESP32-S3-WROOM-1U-N16R8 (MCU-01). Symbol pins checked against Espressif's
    WROOM-1/1U datasheet Table 3-1, 2026-09-25: 41 pins, UART0 named RXD0/TXD0."""
    return _part("dyadink", "ESP32-S3-WROOM-1U-N16R8", value="ESP32-S3-WROOM-1U-N16R8",
                 footprint="dyadink:WIRELM-SMD_ESP32-S3-WROOM-1U", lcsc="C3013946",
                 mpn="ESP32-S3-WROOM-1U-N16R8", ref=ref)


def reset_switch(*, ref):
    """Side-actuated, 1.35 mm tall, 1.6 N: the pinhole reset, pressed through
    the bottom edge (decided 2026-09-25). Pins 1/1' and 2/2' are each joined
    inside the switch (Panasonic EVQP7 datasheet, circuit diagram)."""
    return _part("dyadink", "EVQP7J01P", value="EVQP7J01P",
                 footprint="dyadink:SW-SMD_EVQP7J01P", lcsc="C2828254",
                 mpn="EVQP7J01P", ref=ref)


# --- panel booster (DSP-16, schematic.md 3.3) ---------------------------------

def booster_inductor(*, ref):
    """47 uH, 0.35 A saturation (Sunlord SWPA catalogue, rev 2022-05-15). The
    SSD1677 spec publishes no RESE threshold; its reference L1, Sumida
    CDRH2D18/LDNP-470NC, saturates at 0.20 A (VERIFY 18, decided 2026-09-26)."""
    return _part("Device", "L", value="47uH", footprint="dyadink:IND-SMD_SWPA3015S",
                 lcsc="C83435", mpn="SWPA3015S470MT", ref=ref)


def booster_fet(*, ref):
    """Si1308EDL, Good Display's reference part (decided 2026-09-24), 1 G, 2 S,
    3 D (VERIFY 15). Rev B: its own SC-70 land; Rev A's dual land also took an
    AO3400A (schematic.md 3.8)."""
    return _part("Transistor_FET", "Si1308EDL", value="Si1308EDL",
                 footprint="Package_TO_SOT_SMD:SOT-323_SC-70", lcsc="C469327",
                 mpn="SI1308EDL-T1-GE3", ref=ref)


def booster_diode(*, ref):
    """MBR0530: the only stocked part meeting DSP-16's VF <= 430 mV at 500 mA."""
    return _part("Diode", "MBR0530", value="MBR0530", footprint="Diode_SMD:D_SOD-123",
                 lcsc="C82046", mpn="MBR0530T1G", ref=ref)


# --- connectors ------------------------------------------------------------

def fpc_24(*, ref):
    return _part("dyadink", "FH34SRJ-24S-0.5SH", value="FH34SRJ-24S-0.5SH(50)",
                 footprint="dyadink:FFC-SMD_24P-P0.50_FH34SRJ-24S-0.5SH",
                 lcsc="C324726", mpn="FH34SRJ-24S-0.5SH(50)", ref=ref)


def fpc_fingers_30(*, ref):
    """One contact end of Rev B's hinge flex: bare fingers that mate with an
    FH34D-30S (dip-lly.25), whose notches are in the board outline. Part of
    the flex itself, so nothing to buy or place."""
    return _not_assembled(_part("Connector_Generic", "Conn_01x30", value="FPC 30 fingers",
                                footprint="dyadink:FPC_Fingers_30P_P0.50_FH34D", ref=ref))


def fpc_30(*, ref):
    """Rev B's hinge connector: the tab-lock FH34D-30S (dip-lly.25), since the
    hinge flex kept working out of the FH34SRJ-30S whatever its stiffener
    (dip-3jm.39). The FPC's side notches catch on lock contacts 31 and 32,
    outside contacts 1 and 30. Pads from Hirose's pattern (FH34 catalogue
    p10: n+2 contacts 0.3 x 0.8 at 0.5 pitch, tabs 33 and 34 0.4 x 0.8
    between E 17.1 and F 17.9), not EasyEDA's tabs (0.37 at +/-8.69); its
    courtyard is the 18.0 x 3.8 body plus 0.25."""
    return _part("dyadink", "FH34D-30S-0.5SH", value="FH34D-30S-0.5SH(50)",
                 footprint="dyadink:FPC-SMD_30P-P0.50_FH34D-30S-0.5SH-50",
                 lcsc="C24118878", mpn="FH34D-30S-0.5SH(50)", ref=ref)


# --- antenna relay (schematic.md 3.10) -----------------------------------------

def ufl(*, ref):
    """Hirose U.FL-R-SMT-1(10) receptacle (JLCPCB stock checked 2026-10-06).
    KiCad's stock footprint matches Hirose's land (U.FL catalogue 2025-08,
    p12): SIG 1.0 x 1.05 as pad 1, the two GND pads 1.05 x 2.2 as pad 2, and
    no copper between the GND pads. Hirose numbers no pins; pad 1 is SIG by
    KiCad's Conn_Coaxial convention."""
    return _part("Connector", "Conn_Coaxial", value="U.FL-R-SMT-1(10)",
                 footprint="Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical",
                 lcsc="C88373", mpn="U.FL-R-SMT-1(10)", ref=ref)
