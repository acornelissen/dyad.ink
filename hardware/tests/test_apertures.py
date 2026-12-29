"""Paste and coverlay openings that follow a maker's drawing, not the pad.

Each is a pad with no number on the paste or mask layer alone, and the copper
pad it serves carries no opening of its own there.
"""

import re
import tomllib

import pytest

from scripts import fab

LIB = fab.ROOT / "hardware/lib/dyadink.pretty"
PAD = re.compile(
    r'\(pad "([^"]*)" smd \w+\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*'
    r"\(size ([-\d.]+) ([-\d.]+)\)(?:\s*\(roundrect_rratio [\d.]+\))?\s*\(layers ([^)]*)\)"
)


def pads(name):
    text = (LIB / f"{name}.kicad_mod").read_text()
    found = [
        (number, *(float(v) for v in at_size), set(re.findall(r'"([^"]+)"', layers)))
        for number, *at_size, layers in PAD.findall(text)
    ]
    assert len(found) == text.count("(pad ")
    return found


@pytest.mark.parametrize(
    "name,contacts",
    [
        ("FFC-SMD_6P-P0.50_FH34SRJ-6S-0.5SH", 6),
        ("FFC-SMD_10P-P0.50_FH34SRJ-10S-0.5SH", 10),
        ("FFC-SMD_24P-P0.50_FH34SRJ-24S-0.5SH", 24),
        ("FPC-SMD_30P-P0.50_FH34D-30S-0.5SH-50", 32),
    ],
)
def test_fh34_contacts_print_hirose_paste(name, contacts):
    # Hirose FH34 catalogue p8 (FH34SRJ) and p10 (FH34D): a 0.25 x 0.65
    # opening for each 0.3 x 0.8 contact, the 3.3 over both rows unchanged,
    # so it keeps the pad's outer end. The tabs print in full.
    found = pads(name)
    copper = [p for p in found if p[3:5] == (0.3, 0.8)]
    paste = [p for p in found if p[5] == {"F.Paste"}]
    tabs = [p for p in found if p[3:5] == (0.4, 0.8)]
    assert len(copper) == len(paste) == contacts and len(tabs) == 2
    assert all(p[5] == {"F.Cu", "F.Mask"} for p in copper)
    assert all("F.Paste" in p[5] for p in tabs)
    assert {(p[1], -1.325, 0.25, 0.65) for p in copper} == {p[1:5] for p in paste}
    assert {p[2] - p[4] / 2 for p in copper} == {-1.65}


def test_wson_6_exposed_pad_prints_ti_paste():
    # TI DRV0006A stencil example (tps61161.pdf p39): two 1.0 x 0.7 windows
    # at +/-0.45, 88% of the exposed pad.
    found = pads("WSON-6_L2.0-W2.0-P0.65-TL-EP")
    (exposed,) = [p for p in found if p[0] == "7"]
    assert exposed[5] == {"F.Cu", "F.Mask"}
    assert sorted(p[1:5] for p in found if p[5] == {"F.Paste"}) == [
        (0, -0.45, 1.0, 0.7),
        (0, 0.45, 1.0, 0.7),
    ]


def test_flex_end_has_one_coverlay_window():
    # Hirose FH34 catalogue p10: the uncovered area is 1.5 +/-0.3 from the
    # tip across the whole width G, 16.5. NextPCB replaced one opening per
    # finger with a single window to 1.60 on Rev A (dip-jky). It runs 0.25
    # past the tip and sides, so the outline's tolerance leaves no strip.
    found = pads("FPC_Fingers_30P_P0.50_FH34D")
    (window,) = [p for p in found if "F.Mask" in p[5]]
    number, x, y, across, along, layers = window
    assert (number, layers) == ("", {"F.Mask"})
    assert (x, across) == (0, 17.0)
    assert (y - along / 2, y + along / 2) == pytest.approx((-0.25, 1.60))
    assert len([p for p in found if p[5] == {"F.Cu"}]) == 30


def test_flex_outer_fingers_stand_off_the_lock_notch():
    # JLCPCB cuts gold fingers back to 0.2 from the flex's edge
    # (flex-pcb-capabilities, read 2026-12-29). The FH34D's notch is 0.70
    # deep (HINGE_FLEX_NOTCH) in a tip 16.5 wide, so its floor is 7.55 from
    # the centre line. Only the outer flank of fingers 1 and 30 gives way.
    copper = {p[0]: p[1:5] for p in pads("FPC_Fingers_30P_P0.50_FH34D") if p[5] == {"F.Cu"}}
    for number, side in (("1", 1), ("30", -1)):
        x, _, across, _ = copper[number]
        assert side * x + across / 2 == pytest.approx(7.55 - 0.20)
        assert side * x - across / 2 == pytest.approx(7.25 - 0.15)
    assert all(copper[str(n)][2] == 0.3 for n in range(2, 30))


def test_usb_c_pads_stand_off_the_notch():
    # JLCPCB: copper 0.2 from a routed edge. The notch's end is at y -1.65
    # and the leads run 0.80 from the shell's rear at -1.50, so each still
    # covers 0.45 of its pad.
    signal = [p for p in pads("USB-C-SMD_SHOUHAN_TYPE-C-16PFS-2JCB0.8-H7.45") if p[0] != "0"]
    assert len(signal) == 12
    for _, _, y, _, along, _ in signal:
        assert (y - along / 2, y + along / 2) == pytest.approx((-2.65, -1.85))


@pytest.mark.parametrize("length", ["20.5", "27"])
def test_flex_says_what_its_stiffeners_are(length):
    # JLCPCB reads stiffeners off their own layer and wants the material and
    # thickness written there, clear of the board (flex-pcb-capabilities,
    # "Other EDA Software", read 2026-12-29). The side is ours to add: on the
    # front they would cover the contacts.
    process = tomllib.loads((fab.ROOT / "kforge.toml").read_text())["boards"]["hinge-flex"]
    text = (fab.ROOT / f"hardware/hinge-flex/hinge-flex-revb-{length}.kicad_pcb").read_text()
    notes = [b for b in text.split("\n\t(gr_text ")[1:] if '(layer "User.3")' in b[:400]]
    assert len(notes) == 1
    says = notes[0].split('"')[1].replace("\\n", " ")
    assert process["stiffener_side"] == "B" and "BOTTOM" in says
    assert process["stiffener_material"] in says.split()
    assert f"{process['stiffener_thickness_mm']}mm" in says
