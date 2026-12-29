"""Add main's hand-placed copper: what the router and stitcher leave out.

Run with KiCad's Python after the route, on the board mise run route made.
Everything is added locked, once: a second run changes nothing. Positions are
KiCad page millimetres. Each item was judged by measurement (dip-lly.28).
"""

import os
import sys

import pcbnew
from pcbnew import FromMM

F_CU = pcbnew.F_Cu
VIA, DRILL = 0.45, 0.30  # the board's one via

# net, width, points
TRACKS = [
    # U3's output to its capacitor C8, on the surface: TI SLVSEU9D 12.1 asks
    # for wide, direct traces, and the router joined them only through In2.
    ("3V3", 0.8, [(47.960, 124.285), (49.335, 123.485)]),
    ("3V3", 0.45, [(47.960, 124.285), (48.450, 124.720)]),  # to its second via
    # U2's SYS to C5, beside the via that carries the whole system current.
    ("SYS", 0.45, [(41.575, 111.575), (41.475, 110.675)]),
    # Panel A's booster: C10 straight to L1, as half-b has it.
    ("3V3", 0.6, [(67.685, 120.435), (67.685, 122.785)]),
    # C2 beside the module's 3V3 pin, off the pin's own via.
    ("3V3", 0.5, [(25.130, 137.925), (24.900, 138.700), (24.725, 139.400)]),
    ("GND", 0.5, [(26.275, 139.400), (27.150, 139.600)]),
]
VIAS = [
    ("3V3", 48.450, 124.720),  # the 3V3 rail's second via at U3
    # Between the module's nine ground pads, never in one (dip-jbn). The
    # fourth gap, (30.88, 130.35), is over EPD_DC on B.Cu.
    ("GND", 30.880, 128.950),
    ("GND", 32.280, 128.950),
    ("GND", 32.280, 130.350),
    # Each of J1's shell pads to the ground plane, beside it.
    ("GND", 91.000, 141.200),
    ("GND", 91.000, 139.700),
    ("GND", 78.750, 140.300),
    ("GND", 27.150, 139.600),  # C2's ground
]


def point(x, y):
    return pcbnew.VECTOR2I(FromMM(x), FromMM(y))


def add(board):
    have = set()
    for t in board.GetTracks():
        if isinstance(t, pcbnew.PCB_VIA):
            have.add((t.GetNetname(), t.GetPosition().x, t.GetPosition().y))
        else:
            ends = {(p.x, p.y) for p in (t.GetStart(), t.GetEnd())}
            have.add((t.GetNetname(), t.GetWidth(), frozenset(ends)))
    added = 0
    for name, width, points in TRACKS:
        for a, b in zip(points, points[1:]):
            a, b = point(*a), point(*b)
            if (name, FromMM(width), frozenset({(a.x, a.y), (b.x, b.y)})) in have:
                continue
            track = pcbnew.PCB_TRACK(board)
            track.SetStart(a)
            track.SetEnd(b)
            track.SetLayer(F_CU)
            track.SetWidth(FromMM(width))
            place(board, track, name)
            added += 1
    for name, x, y in VIAS:
        at = point(x, y)
        if (name, at.x, at.y) in have:
            continue
        via = pcbnew.PCB_VIA(board)
        via.SetPosition(at)
        via.SetDrill(FromMM(DRILL))
        via.SetWidth(FromMM(VIA))
        place(board, via, name)
        added += 1
    return added


def place(board, item, name):
    net = board.FindNet(name)
    if net is None:
        raise ValueError(f"No net {name}")
    item.SetNet(net)
    item.SetLocked(True)
    board.Add(item)


if __name__ == "__main__":
    path = sys.argv[1]
    pcb = pcbnew.LoadBoard(path)
    if pcb is None:
        raise RuntimeError(f"Cannot read {path}")
    count = add(pcb)
    if count and not pcbnew.SaveBoard(path, pcb):
        raise RuntimeError(f"Cannot write {path}")
    print(f"main copper: {count} added", flush=True)
    os._exit(0)  # pcbnew can crash on teardown once zones are filled
