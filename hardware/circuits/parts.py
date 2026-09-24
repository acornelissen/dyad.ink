"""Every part Diptynch uses, chosen once.

Each function returns a SKiDL part with its value, footprint, and the LCSC and
MPN fields JLCPCB assembly needs. A choice made here was checked against
docs/schematic.md and live JLCPCB stock on the date in its comment; change it
here and nowhere else.
"""

import builtins
from pathlib import Path

from skidl import KICAD10, Part, lib_search_paths, set_default_tool

# SKiDL publishes these through builtins rather than its module; re-exported
# here so circuit modules can import them like anything else.
NC = builtins.NC

REPO = Path(__file__).resolve().parents[2]

set_default_tool(KICAD10)
lib_search_paths[KICAD10].append(str(REPO / "hardware" / "lib"))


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


def link_0402(*, ref):
    """0 ohm link, 1 A jumper rating (Yageo RC_L V.14, UNI-ROYAL V.7)."""
    return resistor("0", ref=ref, lcsc="C17168", mpn="0402WGF0000TCE", size="0402")


def cap(value, *, ref):
    """Capacitors by value. HV panel rails get 50 V parts (DSP-17)."""
    choice = {
        "4.7uF 50V": ("Capacitor_SMD:C_0805_2012Metric", "C5159426", "C2012X7R1H475KT0A0E"),
        "1uF 25V": ("Capacitor_SMD:C_0603_1608Metric", "C106858", "CC0603KRX7R8BB105"),
        "10uF 25V": ("Capacitor_SMD:C_0603_1608Metric", "C596327", "CC0603MRX5R8BB106"),
        "100nF 50V": ("Capacitor_SMD:C_0402_1005Metric", "C131394", "CC0402KRX7R9BB104"),
    }[value]
    fp, lcsc, mpn = choice
    return _part("Device", "C", value=value, footprint=fp, lcsc=lcsc, mpn=mpn, ref=ref)


def ferrite_220r(*, ref):
    """220 ohm at 100 MHz, 1.4 A (DSP-14)."""
    return _part("Device", "FerriteBead_Small", value="220R@100MHz",
                 footprint="Inductor_SMD:L_0603_1608Metric", lcsc="C80165",
                 mpn="BLM18PG221SN1D", ref=ref)


def test_pad(*, ref):
    return _part("Connector", "TestPoint", value="TestPoint",
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", ref=ref)


# --- panel booster (DSP-16, schematic.md 3.3) ---------------------------------

def booster_inductor(*, ref):
    """47 uH. VERIFY 18: NR3015-size 47 uH parts are rated 280 to 350 mA, below
    DSP-16's 500 mA; the part waits on the SSD1677 peak-current threshold.
    Footprint is the NR3015 class the spec names."""
    return _part("Device", "L", value="47uH", footprint="Inductor_SMD:L_Taiyo-Yuden_NR-30xx",
                 ref=ref)


def booster_fet(*, ref):
    """Si1308EDL, Good Display's reference part (decided 2026-09-24)."""
    return _part("Transistor_FET", "Si1308EDL", value="Si1308EDL",
                 footprint="Package_TO_SOT_SMD:SOT-323_SC-70", lcsc="C469327",
                 mpn="SI1308EDL-T1-GE3", ref=ref)


def booster_diode(*, ref):
    """MBR0530: the only stocked part meeting DSP-16's VF <= 430 mV at 500 mA."""
    return _part("Diode", "MBR0530", value="MBR0530", footprint="Diode_SMD:D_SOD-123",
                 lcsc="C82046", mpn="MBR0530T1G", ref=ref)


# --- connectors ------------------------------------------------------------

def fpc_24(*, ref):
    return _part("diptynch", "FH34SRJ-24S-0.5SH", value="FH34SRJ-24S-0.5SH(50)",
                 footprint="diptynch:FFC-SMD_24P-P0.50_FH34SRJ-24S-0.5SH",
                 lcsc="C324726", mpn="FH34SRJ-24S-0.5SH(50)", ref=ref)
