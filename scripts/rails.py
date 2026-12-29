"""Add snap-off rails to a rigid board, for the fab package only.

JLCPCB's Standard assembly needs 5 mm rails. It does not say how it joins
its own to a single board, and Rev A's were V-scored along the edge where the
side switches overhang (dip-2o2). These are drawn in the outline instead, so
the order needs no instruction: 5 mm down each long side, over a 2 mm routed
gap, held by tabs with a row of 0.5 mm holes, with the tooling holes
and fiducials the assembly line looks for. The top and bottom stay clear
for SW1 and the USB-C. The board's own outline, parts and origin do not move,
so the BOM and placement file are the board's own.

Run with KiCad's Python: rails.py IN.kicad_pcb OUT.kicad_pcb
"""

import sys
from pathlib import Path

GAP = 2.0  # a routed slot, its ends full rounds
RAIL = 5.0
# A tab at its narrowest; the round slot ends widen it by GAP. JLCPCB's least
# for a tab with snap holes, which it wants 0.5 to 0.8 across, 0.2 to 0.3 apart.
NECK = 5.0
BITE, PITCH, BITES = 0.5, 0.8, 7
# The holes sit this far outside the edge, so what is left of a snapped tab
# stands under the 0.5 mm between board and case.
BITE_OUT = 0.1
TOOLING = 2.0
# For the assembly line's camera: 1 mm copper in a 2 mm opening, centred this
# far in from the panel's edge. One corner goes without, so a panel turned
# round is seen to be.
FIDUCIAL, FIDUCIAL_OPENING, FIDUCIAL_IN = 1.0, 2.0, 3.85
FIDUCIAL_FROM_END = 12.0
PART_CLEARANCE = 0.5  # along the edge, from a tab's root to a courtyard
EDGE_BAND = 2.0  # parts within this of the edge count
# Snapping a tab strains the board beside it, which cracks chip parts and
# their joints. A fiducial or a test pad does not mind, nor does a socket, so
# long as none of its signal pads is beside the neck.
TOLERANT = ("J", "FID", "TP")

# Tab centres, y on the KiCad page, clear of the parts near each edge.
# Half B's cell cutout is filled: the right rail alone would hang from the
# lower half. `cutout` holds the filler to the arm beside the cell. Main's
# lowest on the right is beside J2's unused DAT1 and its ground tab, between
# D0 and R2.
TABS = {
    "main": {"left": (45, 70, 94), "right": (58.5, 79, 132.3)},
    "half-b": {"left": (60, 78, 114, 134), "right": (126, 138), "cutout": (45, 75)},
}


def add(path, out):
    import pcbnew
    from pcbnew import FromMM, ToMM, VECTOR2I

    name = Path(path).stem
    board = pcbnew.LoadBoard(str(path))
    edges = [d for d in board.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
    width = edges[0].GetWidth()
    holes = []

    def at(x, y):
        return VECTOR2I(FromMM(x), FromMM(y))

    def shape(kind):
        item = pcbnew.PCB_SHAPE(board, kind)
        item.SetLayer(pcbnew.Edge_Cuts)
        item.SetWidth(width)
        board.Add(item)
        return item

    def line(a, b):
        item = shape(pcbnew.SHAPE_T_SEGMENT)
        item.SetStart(at(*a))
        item.SetEnd(at(*b))

    def arc(a, mid, b):
        shape(pcbnew.SHAPE_T_ARC).SetArcGeometry(at(*a), at(*mid), at(*b))

    def hole(x, y, diameter):
        part = pcbnew.FOOTPRINT(board)
        holes.append(part)
        part.SetReference(f"RAIL{len(holes)}")
        part.Reference().SetVisible(False)
        part.SetAttributes(
            pcbnew.FP_EXCLUDE_FROM_BOM
            | pcbnew.FP_EXCLUDE_FROM_POS_FILES
            | pcbnew.FP_BOARD_ONLY
        )
        pad = pcbnew.PAD(part)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
        pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        pad.SetSize(VECTOR2I(FromMM(diameter), FromMM(diameter)))
        pad.SetDrillSize(VECTOR2I(FromMM(diameter), FromMM(diameter)))
        pad.SetLayerSet(pcbnew.PAD.UnplatedHoleMask())
        part.Add(pad)
        board.Add(part)
        part.SetPosition(at(x, y))

    def fiducial(x, y):
        part = pcbnew.FOOTPRINT(board)
        holes.append(part)
        part.SetReference(f"RAIL{len(holes)}")
        part.Reference().SetVisible(False)
        part.SetAttributes(
            pcbnew.FP_EXCLUDE_FROM_BOM
            | pcbnew.FP_EXCLUDE_FROM_POS_FILES
            | pcbnew.FP_BOARD_ONLY
        )
        pad = pcbnew.PAD(part)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        pad.SetProperty(pcbnew.PAD_PROP_FIDUCIAL_GLBL)
        pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        pad.SetSize(VECTOR2I(FromMM(FIDUCIAL), FromMM(FIDUCIAL)))
        opening = FromMM((FIDUCIAL_OPENING - FIDUCIAL) / 2)
        pad.SetLocalSolderMaskMargin(opening)
        pad.SetLocalClearance(opening)
        layers = pcbnew.LSET()
        layers.AddLayer(pcbnew.F_Cu)
        layers.AddLayer(pcbnew.F_Mask)
        pad.SetLayerSet(layers)
        part.Add(pad)
        board.Add(part)
        part.SetPosition(at(x, y))

    def side(x):
        """The one straight edge that runs down x: (shape, top, bottom)."""
        found = [
            e for e in edges
            if e.GetShape() == pcbnew.SHAPE_T_SEGMENT
            and all(abs(ToMM(p.x) - x) < 0.002 for p in (e.GetStart(), e.GetEnd()))
            and e.GetLength() > FromMM(20)
        ]  # fmt: skip
        if len(found) != 1:
            raise ValueError(f"{name}: no single straight edge at x {x}")
        ys = sorted(ToMM(p.y) for p in (found[0].GetStart(), found[0].GetEnd()))
        return found[0], *ys

    def tab_edge(x, out_dir, tabs, start, stop):
        """Cut a straight edge at x for its tabs, and return the matching
        far side of the slot: the spans of the rail's inner edge."""
        item, top, bottom = side(x)
        far, mid = x + out_dir * GAP, x + out_dir * GAP / 2
        spans, y_near, y_far = [], top, start
        for y in sorted(tabs):
            up, down = y - NECK / 2 - GAP / 2, y + NECK / 2 + GAP / 2
            if up < y_near or down > bottom:
                raise ValueError(f"{name}: tab at {y} runs off its edge")
            for part in board.GetFootprints():
                box = part.GetCourtyard(pcbnew.F_CrtYd).BBox()
                if part.GetReference().startswith(TOLERANT):
                    for pad in part.Pads():
                        pad_box = pad.GetBoundingBox()
                        near = pad_box.GetRight() if out_dir > 0 else pad_box.GetLeft()
                        if (
                            pad.GetNetname() not in ("", "GND")
                            and not pad.GetNetname().startswith("unconnected-")
                            and part.GetReference().startswith("J")
                            and abs(ToMM(near) - x) < EDGE_BAND
                            and ToMM(pad_box.GetTop()) < y + NECK / 2
                            and ToMM(pad_box.GetBottom()) > y - NECK / 2
                        ):
                            raise ValueError(
                                f"{name}: tab at {y} is beside "
                                f"{part.GetReference()}.{pad.GetNumber()}"
                            )
                    continue
                if not part.GetCourtyard(pcbnew.F_CrtYd).OutlineCount():
                    continue
                near = box.GetRight() if out_dir > 0 else box.GetLeft()
                if (
                    abs(ToMM(near) - x) < EDGE_BAND
                    and ToMM(box.GetTop()) < down + PART_CLEARANCE
                    and ToMM(box.GetBottom()) > up - PART_CLEARANCE
                ):
                    raise ValueError(f"{name}: tab at {y} is beside {part.GetReference()}")
            line((x, y_near), (x, up))
            spans.append((y_far, up))
            arc((x, up), (mid, up + GAP / 2), (far, up))
            arc((x, down), (mid, down - GAP / 2), (far, down))
            for n in range(BITES):
                hole(x + out_dir * BITE_OUT, y + (n - (BITES - 1) / 2) * PITCH, BITE)
            y_near = y_far = down
        line((x, y_near), (x, bottom))
        spans.append((y_far, stop))
        # A deleted item's Python handle is dead: drop it from the list too.
        edges[:] = [e for e in edges if e is not item]
        board.Delete(item)
        return far, spans

    box = [p for e in edges for p in (e.GetStart(), e.GetEnd())]
    left, right = (ToMM(f(p.x for p in box)) for f in (min, max))
    top, bottom = (ToMM(f(p.y for p in box)) for f in (min, max))
    tabs = TABS[name]

    inner, spans = tab_edge(left, -1, tabs["left"], top, bottom)
    outer = inner - RAIL
    for a, b in spans:
        line((inner, a), (inner, b))
    line((inner, top), (outer, top))
    line((outer, top), (outer, bottom))
    line((outer, bottom), (inner, bottom))

    outer = right + GAP + RAIL
    if "cutout" in tabs:
        # The filler runs from the arm's slot to the rail, GAP above the
        # lower half, its inner corner rounded for the cutter.
        verticals = {
            round(ToMM(e.GetStart().x), 3)
            for e in edges
            if e.GetShape() == pcbnew.SHAPE_T_SEGMENT
            and abs(e.GetStart().x - e.GetEnd().x) < 10
            and e.GetLength() > FromMM(20)
        }
        (arm,) = [x for x in verticals if left + 1 < x < right - 1]
        _, right_top, _ = side(right)
        floor = min(
            ToMM(p.y) for e in edges for p in (e.GetStart(), e.GetEnd()) if ToMM(p.x) > arm + 1
        )
        shelf = floor - GAP
        inner, spans = tab_edge(right, 1, tabs["right"], shelf + 1, bottom)
        r = 1 - 0.5**0.5
        arc((inner - 1, shelf), (inner - r, shelf + r), (inner, shelf + 1))
        filler, arm_spans = tab_edge(arm, 1, tabs["cutout"], top, shelf)
        for a, b in arm_spans:
            line((filler, a), (filler, b))
        line((filler, shelf), (inner - 1, shelf))
        start = filler
    else:
        inner, spans = tab_edge(right, 1, tabs["right"], top, bottom)
        start = inner
    for a, b in spans:
        line((inner, a), (inner, b))
    line((start, top), (outer, top))
    line((outer, top), (outer, bottom))
    line((outer, bottom), (inner, bottom))

    for x in (left - GAP - RAIL / 2, right + GAP + RAIL / 2):
        for y in (top + RAIL, bottom - RAIL):
            hole(x, y, TOOLING)
    outer_left, outer_right = left - GAP - RAIL, right + GAP + RAIL
    fiducial(outer_left + FIDUCIAL_IN, top + FIDUCIAL_FROM_END)
    fiducial(outer_left + FIDUCIAL_IN, bottom - FIDUCIAL_FROM_END)
    fiducial(outer_right - FIDUCIAL_IN, bottom - FIDUCIAL_FROM_END)

    # Not refilled: the pours keep the shape the gates checked.
    if not pcbnew.SaveBoard(str(out), board):
        raise RuntimeError(f"Cannot write {out}")


if __name__ == "__main__":
    import wx

    wx.App(False)
    add(sys.argv[1], sys.argv[2])
