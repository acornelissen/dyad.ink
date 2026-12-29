"""Paste and coverlay openings that follow a maker's drawing, not the pad.

Each is a pad with no number on the paste or mask layer alone, and the copper
pad it serves carries no opening of its own there.
"""

import re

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
