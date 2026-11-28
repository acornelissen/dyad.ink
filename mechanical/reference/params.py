"""Every number the reference model uses, in millimetres.

Each value cites its source: a requirement ID in docs/spec.md, or a row of the
confirmed panel geometry table in mechanical/reference/README.md. A value the
spec does not fix is marked PLACEHOLDER with the reason, and is listed in the
README's Placeholders section. Change a placeholder by deciding it, then
update both places.
"""

import math
import os

# The print case's covers (Albert, 2026-11-14, dip-3jm.36): "vinyl", black
# vinyl masks over each bezel's face and Half A's outer face, or "frame",
# printed frames screwed down over the glass in their place (see "Frames").
# DYADINK_COVERS chooses, read once here like DYADINK_PROCESS, and `mise run
# case:frame` sets it. A value that differs is written `<frame> if FRAMED
# else <vinyl>` beside its reason. "frame-recess" is the frames with the
# leatherette recess on FDM too, its border printed apart and glued on (see
# LEATHERETTE_RECESS), a variant to try (Albert, 2026-11-25); `mise run
# case:frame-recess`.
COVERS = os.environ.get("DYADINK_COVERS", "vinyl")
if COVERS not in ("vinyl", "frame", "frame-recess"):
    raise ValueError(f"DYADINK_COVERS is {COVERS!r}: vinyl, frame or frame-recess")
FRAMED = COVERS in ("frame", "frame-recess")

# --------------------------------------------------------------------------
# Panel: GDEQ0426T82-FL01C (DSP-04, README panel table)
# --------------------------------------------------------------------------

PANEL_WIDTH = 62.37  # README panel table: EPD outline 62.37 ±0.15
PANEL_WIDTH_TOL = 0.15  # README panel table
PANEL_LENGTH = 105.33  # README panel table: EPD outline 105.33 ±0.2
PANEL_LENGTH_TOL = 0.2  # README panel table
PANEL_THICKNESS = 1.8  # README panel table: thickness 1.8 ±0.1
PANEL_THICKNESS_TOL = 0.1  # README panel table: thickness 1.8 ±0.1

# FPCs leave the glass's bottom edge. x from the glass's left edge, in the
# panel's front view (display face towards the viewer, FPC edge at the bottom).
PANEL_FPC_X = (17.83, 41.34)  # README panel table: panel FPC, wide section
FL_FPC_X = (10.00, 13.50)  # README panel table: frontlight FPC tail

# --------------------------------------------------------------------------
# Cover display: LS032B7DD02 (DSP-05)
# --------------------------------------------------------------------------

COVER_DISPLAY_WIDTH = 47.02  # DSP-05 outline
COVER_DISPLAY_LENGTH = 76.00  # DSP-05 outline
COVER_DISPLAY_THICKNESS = 0.705  # DSP-05 outline
# 3.1 (v0.29): set towards the top edge. Decided 2026-09-24: the display's
# bottom edge 30 mm from Half A's bottom edge, for the 3.3 layout rule's strip.
COVER_DISPLAY_BOTTOM_STRIP = 30.0
# The display's FPC tail (Sharp LD-29205C Figure 14-1, read 2026-10-06,
# dip-d9r): it leaves the glass's bottom edge, folds back under the display
# and plugs into J5 on main.
COVER_DISPLAY_FPC_LENGTH = 13.63  # Fig. 14-1: tail end 13.63 past the glass edge
COVER_DISPLAY_FPC_LENGTH_TOL = 0.5  # Fig. 14-1: +/-0.5
COVER_DISPLAY_FPC_WIDTH = 9.47  # Fig. 14-1, centred on the glass (23.51 of 47.02)
COVER_DISPLAY_FPC_STIFFENER = 4.5  # Fig. 14-1: stiffened end, 0.3 thick, +/-0.5
COVER_DISPLAY_FPC_BEND_RADIUS = 0.45  # Fig. 14-1 note: recommended bend radius
# DSP-11: bend only 0.8 to 6.0 mm from the glass edge, inner radius 0.45 or
# more, never towards the front polariser. The shortest tail bends at 0.8.
COVER_DISPLAY_FPC_STRAIGHT = 0.8
COVER_DISPLAY_FPC_BEND_MAX = 6.0
# Active area (Sharp LD-29205C Figure 14-1, read 2026-10-27, dip-3jm.4):
# centred across the glass (23.51 +/- 0.15 of 47.02), its centre 39.784
# +/- 0.15 from the glass's FPC (bottom) edge.
COVER_DISPLAY_ACTIVE = (42.672, 68.072)  # DSP-05: width, length
COVER_DISPLAY_ACTIVE_FROM_FPC_EDGE = 39.784  # Fig. 14-1: to the active area's centre
COVER_DISPLAY_ACTIVE_TOL = 0.15  # Fig. 14-1

# --------------------------------------------------------------------------
# Stack per half, spec 3.3. Listed from the inner face outwards.
# --------------------------------------------------------------------------

STACK_HALF_A_MODULE = {
    "inner cover": 0.7,  # 3.3
    "panel": PANEL_THICKNESS,  # 3.3
    "clearance": 0.3,  # 3.3
    "pcb": 0.8,  # 3.3
    "module": 3.2,  # 3.3: ESP32-S3 module height
    "floor": 1.0,  # 3.3, MEC-11: floor of at least 1.0 mm
    "leather recess": 0.6,  # 3.3, MEC-11: recess depth 0.6 mm
}

STACK_HALF_A_UNDER_DISPLAY = {
    "inner cover": 0.7,  # 3.3
    "panel": PANEL_THICKNESS,  # 3.3
    "clearance": 0.3,  # 3.3
    "pcb": 0.8,  # 3.3
    "parts": 1.0,  # 3.3 and layout rule: parts 1 mm or lower
    "lcd": 0.7,  # 3.3 (DSP-05 gives 0.705)
    "tape": 0.3,  # 3.3
    "cover window": 0.7,  # 3.3, MEC-13
}

STACK_HALF_B = {
    "inner cover": 0.7,  # 3.3
    "panel": PANEL_THICKNESS,  # 3.3
    "clearance": 0.3,  # 3.3
    "cell": 4.0,  # 3.3: "~4 mm cell"
    "floor": 1.0,  # 3.3, MEC-11
    "leather recess": 0.6,  # 3.3, MEC-11
}

# --------------------------------------------------------------------------
# Case features that set the thickness
# --------------------------------------------------------------------------

COVER_BELOW_RIM = 0.2  # MEC-19: inner covers about 0.2 mm below the rim
# print (Albert, 2026-11-07, dip-3jm.31): the clear sheet he uses is 0.6 mm
# acrylic, and on the ledge sized for 0.7 glass it sat 0.3 below the rim, so
# the thin transfer tape under it adds nothing measurable. The print's ledge
# is set for its sheet, flush with the rim, so the mask vinyl lies flat
# across the joint instead of lifting at a step. Now the tempered glass
# protectors (dip-3jm.32): the covers over the panels are taken as 0.3 mm,
# silicone included (Albert, 2026-11-16), and the window measured 0.4
# (Albert, 2026-11-19). Albert peeled the window's silicone off, as it
# picked up dust, and it is 0.3 without (2026-11-25).
PRINT_COVER_SHEET = 0.3
PRINT_WINDOW_SHEET = 0.3
PRINT_COVER_TAPE = 0.0
PRINT_COVER_BELOW_RIM = 0.0
# print: the window's pocket takes its glass this much over its thickness.
# 0.2 from 2026-11-19, so a thick piece never stood proud; the bare glass
# then lay loose in its 0.6 mm pocket under the front frame (Albert,
# 2026-11-25), so it takes none: whole layers leave 0.1, which a shim of
# thin double-sided tape on the pocket's floor takes up. The covers over the
# panels take none either: they sit perfectly flat in their 0.4 mm pockets
# (Albert, 2026-11-19, after 0.2 was tried on them too).
PRINT_WINDOW_SHEET_TOL = 0.0
# The H2D's layer height. Every pocket a cover sits in is cut to whole layers,
# rounded up so the cover never stands proud: the slicer would round a
# 0.3 mm step anyway. The glass sits up to a layer below flush.
PRINT_LAYER = 0.2


def _whole_layers(depth):
    return math.ceil(depth / PRINT_LAYER - 1e-6) * PRINT_LAYER


PRINT_COVER_POCKET = _whole_layers(PRINT_COVER_TAPE + PRINT_COVER_SHEET)
PRINT_WINDOW_POCKET = _whole_layers(PRINT_COVER_TAPE + PRINT_WINDOW_SHEET + PRINT_WINDOW_SHEET_TOL)

# --------------------------------------------------------------------------
# Outline and layout of each half
#
# Local frame of a half: x from the spine, y up from the bottom edge, z from
# the outer face towards the inner cover.
# --------------------------------------------------------------------------

# PLACEHOLDER: PHY-01 says "approximately 75 x 118"; final size set with the case in Fusion.
HALF_WIDTH = 75.0
# PLACEHOLDER: PHY-01 says "approximately 75 x 118"; final size set with the case in Fusion.
HALF_LENGTH = 118.0

MIN_WALL = 1.2  # MEC-07: minimum wall thickness

# PLACEHOLDER: the spec does not split the width beyond the panel between spine and fore-edge; the hinge (2026-09-27) was sized round the centred panel, and the case in Fusion sets the split.
PANEL_HINGE_MARGIN = (HALF_WIDTH - PANEL_WIDTH) / 2
# PLACEHOLDER: the spec does not split the length beyond the panel between top and bottom; centred until the case in Fusion sets it.
PANEL_BOTTOM_MARGIN = (HALF_LENGTH - PANEL_LENGTH) / 2
# Both panels' FPCs leave the glass's bottom edge and fold through a notch in
# the board's bottom edge (decided 2026-09-27, dip-a2w; README FPC route).
PANEL_FPC_EDGE = "bottom"

# MEC-06: Good Display, 2026-10-08: 1 mm minimum inner radius for the panel
# and frontlight FPCs, with the bending area starting at the glass edge.
FPC_BEND_RADIUS = 1.0
# PLACEHOLDER: FPC thickness at the fold not stated; 0.3 is the thickness at the contacts with the stiffener (Good Display, 2026-10-08), so it errs thick.
FPC_THICKNESS = 0.3

# The tails' own lengths, from the glass edge to the end (README panel table).
PANEL_FPC_LENGTH = 24.00  # README panel table: panel FPC, 24.00 long
PANEL_FPC_TAIL_X = (24.85, 37.35)  # README panel table: panel FPC, connector end
FL_FPC_LENGTH = 24.35  # README panel table: frontlight FPC tail, 24.35 long
# Good Display's DWG (received 2026-10-08): the panel FPC's taper ends, and
# its 12.50 wide end begins, 16.749 from the glass edge. Note 7 on the
# drawing: unspecified tolerances are +/-0.2.
PANEL_FPC_TAPER_END = 16.749
PANEL_DRAWING_TOLERANCE = 0.2
# DWG: the viewing area, width and length, and its offset from the glass's
# left edge (front view) and its bottom edge (README panel table).
PANEL_VIEWING_AREA = (56.88, 94.00)
PANEL_VIEWING_FROM = (2.74, 9.19)
# DWG: the active area, the same way (README panel table). A grey band runs
# from about 2.0 mm in from the glass edge up to it, inside the viewing area
# (Albert's photo of a bare panel, 2026-11-24).
PANEL_ACTIVE_AREA = (55.68, 92.80)
PANEL_ACTIVE_FROM = (3.34, 9.79)
# Where the wide part of the tail keep-out ends. Kept at the value the boards
# were laid out with, which was measured off the JPG; it clears the DWG's
# taper end by 0.55, more than the tolerance (test_fpc.py).
PANEL_FPC_WIDE_LENGTH = 17.3
# PLACEHOLDER: the largest bend radius the connector positions still take; how loosely the real fold sets above the 1 mm minimum.
FPC_BEND_RADIUS_MAX = 2.5
# PLACEHOLDER: clearance from each FPC to the notch it folds through, and to the part keep-out beside it.
FPC_CLEARANCE = 0.5

# Each tail ends in a Hirose FH34SRJ (J3/J4 on main, J2/J3 on half-b),
# drawn from its footprint's origin with the leads towards +y in the board
# view and the FPC entering from -y (Hirose FH34 catalogue p6 and p18: leads
# at the back, FPC inserted at the front beside the retention tabs).
# The footprint's courtyard front, below the origin: KLC's 0.25 past the
# retention tabs, 0.15 past the housing's front face (1.75, the footprint's
# body line). A tail's corridor stops there; the strip in front of the
# housing is the connector's own ground.
FH34_COURTYARD = 1.9
# PLACEHOLDER: where an inserted FPC's end sits, above the origin; the catalogue gives no insertion depth, and the fold's straight drop takes up the error.
FH34_FPC_END = 1.25

# PLACEHOLDER: MCU-03 minimum length; final window size and position set in CAD (MEC-03).
ANTENNA_WINDOW_LENGTH = 25.0
# PLACEHOLDER: MCU-03 minimum height; final window size set in CAD (MEC-03).
ANTENNA_WINDOW_HEIGHT = 8.0
# PLACEHOLDER: MEC-03 sets the position in CAD; centred for now. The window stays on the top edge: the bottom edge has no 25 mm stretch clear of J1, the FPC notch and J2 (2026-10-01, dip-4dx).
ANTENNA_WINDOW_CENTRE_X = HALF_WIDTH / 2
ANTENNA_CLEARANCE = 10.0  # MCU-03: no metal within 10 mm of the antenna face
# M2's antenna relay board (MCU-02, dip-4dx): two U.FL receptacles joined by
# a 50 ohm trace, so the module's lead meets the antenna's 100 mm cable.
# Fusion places it; the model draws only the outline KiCad reads.
# PLACEHOLDER: two U.FL-R-SMT-1 courtyards (4.35 x 5.0, KiCad's footprint) 10 mm apart, 1.2 mm from each edge; mounted by tape, no holes.
RELAY_BOARD_SIZE = (16.0, 7.0)

# --------------------------------------------------------------------------
# Buttons (ERG-01, ERG-02)
# --------------------------------------------------------------------------

PAGE_PAIR_FRACTION_DOWN = 0.60  # ERG-02: pair centred about 60% down the edge
# PLACEHOLDER: ERG-02 allows 10 to 15 mm from the outer top corner; midpoint until the prototype (ERG-05).
FUNCTION_BUTTON_FROM_CORNER = 12.5

# --------------------------------------------------------------------------
# Closure magnets (MEC-17, MEC-18)
# --------------------------------------------------------------------------

# PLACEHOLDER: MEC-18 tests 5, 6 and 8 mm discs; the largest, so the keep-out is conservative.
MAGNET_DIAMETER = 8.0
# PLACEHOLDER: MEC-17 says near the fore-edge corners; centre this far from the fore-edge and the end edge.
MAGNET_INSET = 6.0
MAGNET_TO_INDUCTOR = 10.0  # MEC-18: at least 10 mm from the inductors

# --------------------------------------------------------------------------
# Boards
# --------------------------------------------------------------------------

# PLACEHOLDER: board-to-wall clearance not in the spec.
BOARD_TO_WALL = 0.5
# PLACEHOLDER: board corner radius not in the spec.
BOARD_CORNER_RADIUS = 1.0

# J1, the mid-mount USB-C receptacle, sits in a notch in Half A's bottom edge
# with its face flush with the edge. SHOU HAN TYPE-C 16P CB0.8 drawing,
# recommended PCB layout: 9.24 wide; 2.10 from the edge to the front holes
# plus 4.60 to the notch's end.
USB_NOTCH_WIDTH = 9.24
USB_NOTCH_DEPTH = 2.10 + 4.60
# J1 in main's place.toml, the position the board is routed with.
USB_NOTCH_CENTRE_X = 10.0

# --------------------------------------------------------------------------
# Parts not chosen yet. Nothing is modelled for these; they are listed so
# the gap stays visible.
# --------------------------------------------------------------------------

# Hinge barrel (MEC-04, MEC-15), decided with Albert 2026-09-27: 11 mm across,
# its axis on the closed mid-plane, 3 mm outside the spine edge, so the swept
# knuckles clear both boards and both panels.
HINGE_BARREL_DIAMETER = 11.0
HINGE_AXIS_OFFSET = 3.0
# Superseded for the CNC case by CNC_HINGE_CARTRIDGE (2026-11-08); the print's
# pins keep this knuckle layout. Friction cartridge (MEC-04), decided with Albert 2026-10-07: Southco
# ST-4A-3S-33, two per end, binned. The ST-4A-8S-33 chosen on 2026-10-04 was
# out of stock; the 3S has the same cross-section and panel prep, and is the
# part TD-ST-4-J tested (20,000 cycles, 200 N radial). Its +/-67% torque
# spread is why the 8S was preferred, so only cartridges measured at
# fit_min_nm or more are fitted: four of those keep MEC-04's 0.1 N.m floor.
# Two keyed halves per cartridge, one pressed into each half's knuckle, so
# each cartridge needs its own split between the halves: three knuckles per
# end. Figures from Southco's trade drawing J-ST-4A rev G; boss and cycle
# life from the hinge catalogue. Southco answered on 2026-10-06 (for the
# ST-4A): a full 360 degrees, torque within +/-20% over 20,000 cycles,
# single-use once pressed in; no tests in printed parts, no temperature figure.
HINGE_CARTRIDGE = {
    "part": "Southco ST-4A-3S-33",
    "torque_nm": 0.0339,  # 0.3 in-lbf, static, both directions
    "torque_tol_nm": 0.0226,  # +/- 0.2 in-lbf, so 0.011 to 0.056 N.m each
    "fit_min_nm": 0.025,  # binning floor, about 0.22 in-lbf: measure each and fit only these
    "half_length": 3.5,  # L/2, L = 7
    "adapter_depth_max": 3.40,  # adapter's pocket, drawing note E
    "housing_depth_max": 3.40,  # housing's pocket, drawing note E
    "bore": 4.0,  # polymer prep, +/-0.03, 1/2 degree max draft
    "key_width": 1.47,  # key slot, +/-0.03
    "key_reach": 3.7,  # polymer prep, key slot's end from the axis, +/-0.1
    "metal_key_reach": 3.8,  # metal prep, +/-0.1; 3.96 bore with ribs, no draft
    "min_boss": 6.35,
    "cycles": 20000,  # 0 to 180 degrees and back, TD-ST-4-J (tested on the 3S)
    "torque_life_tol": 0.20,  # +/- fraction of static torque over the 20,000 cycles
    "radial_load_n": 200,  # applied once to one hinge, TD-ST-4-J
    "rotation_deg": 360,  # no internal stop
    "single_use": True,  # once pressed in, not to be pressed out and refitted
}
# Two cartridges in the knuckles at each end of the spine.
HINGE_CARTRIDGES_PER_END = 2
# The flex crosses the spine coiled inside the hollow middle knuckle, between
# the cartridge knuckles (decided with Albert 2026-09-27). The bore is as large
# as MEC-07's 1.2 mm wall allows. Which half owns the middle knuckle, and the
# flex's slack, are set on the printed prototype (MEC-09).
HINGE_FLEX_BORE = HINGE_BARREL_DIAMETER - 2 * MIN_WALL
# Hinge flex (spec 4.7), from main's J6 through the middle knuckle to half-b's
# J1. J6 sits at board-view (4.5, 42.0) on main and J1 mirrored at 4.5 from
# half-b's spine, y 41.4 (docs/schematic.md 3.7); both open towards the spine.
HINGE_CONN_FROM_SPINE = 4.5  # each connector's origin from its board's spine edge
HINGE_CONN_Y = {"A": 42.0, "B": 41.4}  # docs/schematic.md 3.7, flex pin order
HINGE_FLEX_WIDTH = 12.5  # Hirose FH34 catalogue p9: G for 24 positions, +/-0.05
HINGE_FLEX_TIP_RADIUS = 0.2  # Hirose FH34 catalogue p8: R0.2 +/-0.1 on the tip corners
# JLCPCB single-layer flex, 25 um PI, 0.5 oz copper, 12.5/15 um coverlay: 0.07 mm (order form, 2026-11-05; dip-3jm.23).
# Rev A's 36 mm flexes are NextPCB's 0.1 mm build (dip-0qh).
HINGE_FLEX_THICKNESS = 0.07
# JLCPCB's single-layer rule, at least 6x total thickness. NextPCB recommends 30x (3 mm) for 10k+ dynamic
# cycles (2026-10-09): the closed wrap meets it, the open loops don't. Which governs is open (dip-jky).
HINGE_FLEX_MIN_BEND = 6 * HINGE_FLEX_THICKNESS
# PLACEHOLDER: where the FPC's mid-plane sits below the board inside an FH34SRJ, which is 1.0 mm high; not drawn.
FH34_SLOT_HEIGHT = 0.5
# PLACEHOLDER: straight, stiffened length at each end before the flex may bend: Hirose's 2.5 mm stiffener plus 1.5.
HINGE_FLEX_END_LENGTH = 4.0
# PLACEHOLDER: length over the tightest closed path, so the flex never pulls on a connector.
HINGE_FLEX_SLACK = 1.0
# Three lengths, five of each (decided with Albert 2026-09-27): the printed
# prototype sets the slack (MEC-09). +8 was proposed, but its spare length
# open is a 7.2 mm loop in the 8.6 mm bore, so the steps are 2 mm.
HINGE_FLEX_VARIANTS = (0.0, 2.0, 4.0)
# print (dip-3jm.23): the print's middle knuckle is open across the flex
# span (dip-1qi), so the flex crosses the spine free instead of coiling in a
# bore, and 36 mm creased and stood out of the spine. Its shortest path,
# from wall slot to wall slot round the axis, is 17.5 mm open flat and at
# most 23.9 mm part open (case.print_flex_path), 24.4 since the hinge rose
# to 0.6; this covered it with HINGE_FLEX_SLACK (Albert, 2026-11-05).
# frame: the inner frames raise the hinge axis FRAME_THICKNESS, and the worst
# path with it to 26.2 mm, so the variant takes its own, longer flex (Albert
# ordering, 2026-11-14, dip-3jm.36). build.py writes both outlines.
PRINT_VINYL_FLEX_LENGTH = 25.0
PRINT_FRAME_FLEX_LENGTH = 27.0
PRINT_HINGE_FLEX_LENGTH = PRINT_FRAME_FLEX_LENGTH if FRAMED else PRINT_VINYL_FLEX_LENGTH
# print: the flex's spare over its worst path. Under HINGE_FLEX_SLACK,
# itself a placeholder, since the hinge rose to 0.6 (Albert, 2026-11-07).
# frame: 27 mm leaves 0.8.
PRINT_HINGE_FLEX_SLACK = 0.6
# All six buttons are Panasonic EVQP7A01P, side-actuated (INP-01, decided
# 2026-09-25, docs/schematic.md); the pinhole reset is EVQP7J01P.
# Caps and bores are set in Fusion (ERG-03, ERG-05); buttons are marked as
# points only.

# Half B's cell, width x length x thickness (PWR-01, decided 2026-09-27): Jauch
# LP305166JH+PCM. Width and thickness are datasheet maxima; 3.3 is the thickness
# after cycling (3.0 new). Length is the delivered cell, PCM included, measured
# 2026-10-30: 1.34 mm over the datasheet's 66.0 (dip-3jm.8).
# It stands portrait in Half B's top corner by the spine; the board is an L round it.
CELL_SIZE = (51.5, 67.34, 3.3)
# Rev A's half-b was ordered round the datasheet cell plus a 1.0 mm gap: the L
# is cut this far (across, down) from the board's top spine corner at the inset.
REV_A_CELL_CUT = (52.5, 67.0)
# Rev A print (dip-3jm.8): the cell's top end sits this deep in the top wall,
# so the measured cell fits the ordered board. The print's top wall stands
# out as far again, so MEC-07's wall stays behind it (dip-3jm.13). Not for
# the CNC case.
CELL_WALL_POCKET = 0.5
# Rev A print (dip-3jm.10): the cell's leads and NTC leads leave its PCM end
# on the side away from the spine. The ledge under the board's cut edge
# stops this far from the spine, so they lie flat on the floor; Albert cut
# it back to about here on the bench (2026-11-01).
CELL_LEADS_FROM = 30.0

# --------------------------------------------------------------------------
# Rev A print case (FDM on the H2D: PETG, with PLA as the support interface,
# Albert 2026-11-04; matte PLA until then), decided with Albert
# 2026-10-19 (dip-3jm): each half is a tray (outer face, walls, board
# ledges, hinge knuckles) and a bezel (panel and cover pockets) on top of
# it. The hinge turns on 1.5 mm piano wire. Values marked "print" are
# choices for this print, not spec values; the spec still governs the CNC
# case.
#
# The print case is built for one of two processes (Albert, 2026-11-14,
# dip-3jm.35): "fdm", the H2D, or "mjf", PA12 at 3DPeople, whose design guide
# asks 1.0 mm of every wall and edge, where the H2D prints two 0.4 mm lines.
# DYADINK_PROCESS chooses, read once here, so everything derived from these
# values agrees; `mise run case:mjf` sets it. A value that differs is written
# `<mjf> if MJF else <fdm>` beside its reason. 3DPeople's rules, read
# 2026-11-14 (3dpeople.uk/design-guide, /pa12-nylon-mjf): walls and edges 1.0
# mm; through holes 1.5 mm plus 1 mm per 10 mm deep; parts that fit together
# 0.2 mm free, 0.1 close; engraving 0.4 mm wide and deep; flat parts up to
# about A5. Their guaranteed tolerance (/tolerance-accuracy, read in a
# browser the same day): +/-0.3 mm or +/-0.3 %, whichever is greater, with
# 95 % of parts inside +/-0.2 %. Only the glass pockets are widened for it
# (PRINT_GLASS_GAP): the README's MJF section sets each fit against it.
#
# A third, "sla", is resin at JLC3DP (Albert, 2026-11-28, dip-3jm.41), a
# rehearsal before a Form Studio 1. It follows JLC3DP's resin rules, read
# 2026-11-28 (jlc3dp.com/help/article/3d-printing-design-guideline): +/-0.2
# mm within 100 mm and +/-0.3 % above; holes print up to 0.3 small; 0.2 mm
# between assembled parts and 0.5 between moving ones; over 1.5 mm of wall
# round fasteners; nothing thinner than 0.8 (their quote page). MJF's 1.0 mm
# minimums meet that last rule, so SLA takes MJF's geometry wherever a value
# is written `<mjf> if SERVICE else <fdm>`, and its own where `if SLA`.
PROCESS = os.environ.get("DYADINK_PROCESS", "fdm")
if PROCESS not in ("fdm", "mjf", "sla"):
    raise ValueError(f"DYADINK_PROCESS is {PROCESS!r}: fdm, mjf or sla")
MJF = PROCESS == "mjf"
SLA = PROCESS == "sla"
SERVICE = MJF or SLA  # printed by a service to its rules, not on the H2D
if SLA and FRAMED:
    raise ValueError("DYADINK_PROCESS=sla is for the vinyl covers only")
# The print's hinge (Albert, 2026-11-27): "standard", the 11 mm barrel on
# the model's axis, or "small", a barrel as small as the 1.5 mm pins allow
# (PRINT_BARREL_DIAMETER), its axis as near the spine as the other half's
# knuckles allow (case.hinge_axis). With "small" nothing of the hinge turns
# inside the spine face, so the frames run out to it and take screws along
# the spine (FRAME_SCREW_SPINE_Y). DYADINK_HINGE chooses; `mise run
# case:frame-small` and `case:frame-recess-small` set it. Frames on FDM only.
HINGE = os.environ.get("DYADINK_HINGE", "standard")
if HINGE not in ("standard", "small"):
    raise ValueError(f"DYADINK_HINGE is {HINGE!r}: standard or small")
SMALL_HINGE = HINGE == "small"
if SMALL_HINGE and (SERVICE or not FRAMED):
    raise ValueError("DYADINK_HINGE=small is for the frames variants on FDM")
MJF_TOLERANCE = (0.3, 0.003)  # 3DPeople: mm, or this share of the dimension if greater
#
# Reworked 2026-11-03 (dip-3jm.17): the first print's 0.3 mm bezel floor
# barely printed, its snaps let go and the boards rattled. The print is for
# feel and firmware, so it may be thicker and longer (Albert). The tray's
# walls now stop at the board's back face and the bezel covers the whole
# outline on top of them, with a full floor under the panel. The board sits
# in a lip round its edge. Each half's bezel, board and panel swing in about
# the hinge axis like a closing page, so the bezel's spine edge, an arc round
# the axis, tucks under the knuckle barrels; M2 screws into heat-set inserts
# hold its fore-edge and the spine end of its top and bottom edges.
# --------------------------------------------------------------------------

# print: the H2D's 0.4 mm nozzle. A feature under one line wide, or a wall
# under two, prints ragged or not at all (dip-3jm.2).
PRINT_NOZZLE = 0.4
# The narrowest a wall, rib or ridge may be: two lines on the H2D, 3DPeople's
# minimum wall in MJF.
PRINT_MIN_FEATURE = 1.0 if SERVICE else 2 * PRINT_NOZZLE

# No covering on the print (Albert, 2026-11-01, dip-3jm.11). The plastic
# outer face takes the covering's place at the stack's outer plane, so both
# floors are the 0.6 mm leather recess thicker and the halves lie level
# open flat. The cover window sits flush in a pocket in Half A's face.
# Both faces stand 0.1 past that plane, so a 0.7 mm glass window would
# still leave FLOOR_MIN of ledge under the display (Albert, 2026-11-02,
# dip-s5l.10). The pocket is now cut for the 0.3 mm window and
# PRINT_WINDOW_SHEET_TOL in whole layers, 0.4 mm (PRINT_WINDOW_POCKET), which
# leaves 0.7: over FLOOR_MIN, so the face stays where it is.
# mjf: 0.6 further out, so every floor skin left under a pocket, FLOOR_MIN,
# is 3DPeople's 1.0 mm with nothing inside moved; each half is that much
# thicker (Albert, 2026-11-14: the case may grow to meet their rules).
PRINT_FACE_Z = -0.7 if SERVICE else -0.1

# print (dip-3jm.17): the bezel's floor between board and panel, in place of
# the stack's 0.3 mm clearance: five 0.2 mm layers. Everything above the
# board stands this much less 0.3 higher, the rim and hinge axis with it.
PRINT_BEZEL_FLOOR = 1.0
# dip-3jm.17: the cell's plug, seated in J4, reaches past half-b's cut-out
# edge into where the cell lay. Albert measured plug and wire bend at 5 mm on
# the second print (2026-11-04, dip-3jm.22); 3 mm, his first estimate, was too
# little. Both halves of the print and of the CNC case (dip-s5l.11) are this
# much longer at the top and the cell moves up with the top wall.
PLUG_ROOM = 5.0
# print (dip-3jm.22): between the cut edge and the cell, from where the leads
# leave the PCM end to its far side, the floor is let down to FLOOR_MIN so the
# leads, their splices and the plug's tails lie below the cell's top. J4's
# pocket, where the plug lies, goes down as far, so the leads run between
# them on the flat (Albert, 2026-11-14). The leads leave the PCM end on the cell's fore side and run along the board's
# cut edge to J4, so no ledge stands under the cut edge from J4 to the inner
# corner, nor under the board's inner edge for this far past the PCM end
# (Albert's sketch, 2026-11-04); the ledge under the inner edge carries on
# from there.
PCM_LEADS_CLEAR = 2.5
# print: the lip round the board, at board height, this far off its outline.
BOARD_LIP_GAP = 0.2
# print: how far the ledges stand into the board's nominal place. None: the
# board is taped to the bezel, so it can't rattle, and the bezel lands on its
# walls rather than riding 0.1 high on the board (Albert, 2026-11-05,
# dip-3jm.23).
BOARD_PRELOAD = 0.0
# print: the bezel's spine edge is an arc round the hinge axis this far
# outside the barrels, so both halves' knuckles hold it down. One line wide:
# the barrels' undersides print as overhangs and droop, and 0.15 left the
# bezels sitting on the barrels instead of under them (dip-3jm.23).
# mjf: nothing droops, and the bezel's edge is blunted to 1.0 mm thick
# (case.bezel), which moves where the barrels meet it; 0.3, as SWEEP_GAP,
# keeps the lift they allow near 0.5 mm.
BEZEL_ARC_GAP = 0.3 if SERVICE else 0.4
# print (dip-3jm.23): the hinge axis stands this far above the rim, so the
# closed rims part by twice it. The bezels' spine corners meet first, 5.9 mm
# from the axis, so a bezel riding high there props the fore-edge open 14
# times as far: at 0.3 the reprint stood 11.5 mm open (Albert, 2026-11-07).
# 0.6 takes all but 0.1 of the bench rise below and leaves the 25 mm flex
# on order 0.62 spare; 0.8 would take it all but leave the flex 0.26
# (Albert chose 0.6). It came down to 0.3 on 2026-11-19, once the crush ribs
# that pushed that print's boards off position had gone; the print without
# them did not close at 0.3 either, so it is back at 0.6 (Albert,
# 2026-11-20). Its rise was not measured, so the 2026-11-07 figure stands.
PRINT_HINGE_RAISE = 0.6
# print: both bezels' rise at the spine together, the worst at any one y on
# Albert's bench (2026-11-07: Half A +0.8 and B +0.5 at y 103.5). AS1, Half
# A +1.6 at y 20 by the USB-C end, is left out: one corner, followed up on
# its own.
PRINT_BENCH_SPINE_RISE = 1.3
# print: the most that rise may prop the closed fore-edge open, past the
# rims' own gap.
PRINT_FORE_PROP_MAX = 1.5
# Heat-set inserts and screws (Albert's stock, 2026-11-03): M2 x 4 long,
# 3.5 OD. print: the hole is the usual 0.3 under the OD; print a test boss.
# mjf: the same hole, for the same inserts, set by Albert. 3DPeople's own M2
# inserts, fitted by them, want a 3.1 hole 4.4 deep with 2.0 mm of wall round
# it (/threaded-inserts-service, read 2026-11-14); these have MEC-07's 1.2.
INSERT_LENGTH = 4.0
INSERT_OD = 3.5
INSERT_HOLE = 3.2
INSERT_HOLE_EXTRA = 0.5  # print: hole past the insert, for melt and the screw tip
# sla: resin cracks round a heat-set insert, so the screws are M2 x 5
# self-tappers straight into a pilot hole as deep as the insert's, with
# JLC3DP's 1.5 mm of wall round it (Albert, 2026-11-28). 1.6, as the inner
# frames' pilots; their holes print up to 0.3 small, so drill each to 1.6.
# The screws stay on the inserts' axes, which leaves 2.0 round the pilot.
SCREW_PILOT = 1.6
SCREW_HOLE = SCREW_PILOT if SLA else INSERT_HOLE
SCREW_WALL = 1.5 if SLA else MIN_WALL  # round the screw's hole in the tray
SCREW_LENGTH = 5.0  # M2 x 5, socket or pan head
SCREW_CLEARANCE = 2.4  # print: through the bezel
# print: counterbore for the head, below the rim. ISO 4762 M2 heads are 3.8
# across and 2.0 tall, ISO 7045 pan heads 4.0 and 1.6.
SCREW_HEAD_BORE = (4.4, 2.2)
# print: y of the fore-edge screws, clear of the page buttons and the
# closure magnets. The end ones stand as close to the magnets
# as their 8 mm clearance allows: the magnets pull the bezels' fore corners
# up and a PETG bezel flexes, so at 20 and 100 the corners stood off their
# trays (Albert, 2026-11-05, dip-3jm.23).
# sla: the end ones 0.1 further out, since BEZEL_GAP and MAGNET_POCKET_GAP
# bring the magnets 0.2 nearer.
FORE_SCREWS_Y = (13.1, 72.0, 109.9) if SLA else (13.0, 72.0, 110.0)
# print (dip-3jm.21): screws on the fore-edge alone let the bezel's spine
# edge lift. Each half also takes one at the spine end of its top and bottom
# walls, which stand out far enough to hold an insert outside the board. This
# far from the spine: MEC-07's wall round the counterbore inside the bezel's
# spine arc. Half A's bottom one stands fore of the USB-C opening instead.
SPINE_SCREW_X = 6.5
# print: Half A's bottom screw stands this far fore of the USB-C opening,
# plus MEC-07's wall and the counterbore (dip-3jm.21). On the print the
# reset pinhole's wall holds its insert nearer still (case.screw_points).
USB_SCREW_MARGIN = 1.0
# print: fore-edge corners in plan. The board's corner (1.0 radius, 1.7 in)
# keeps its 0.5 mm clearance to a 1.5 mm inner radius under a 1.2 mm wall.
# The outer corners are rounded further where the top and bottom walls stand
# out (case.outer_outline, dip-3jm.21).
CASE_CORNER_RADIUS = MIN_WALL + BOARD_TO_WALL + BOARD_CORNER_RADIUS

# Board support. Ledges run along the walls under the board's component
# face, clear of every part (board_parts.json); the bezel's floor presses the
# board's other face down on to them.
LEDGE_REACH = 1.0  # print: how far the ledges reach in under the board edge
PART_CLEARANCE = 0.3  # print: case to any part's box, in plan
PART_FLOOR_GAP = 0.15  # print: case floor to a part's underside, where the floor is pocketed
FLOOR_MIN = 1.0 if SERVICE else 0.4  # print: thinnest floor left under a pocket
# print (dip-3jm.20): each board is taped to the underside of its bezel's
# floor before the sandwich goes in, so bezel, panel and board go in as one
# rigid piece. A shallow groove in that face traces the board's outline,
# BOARD_LIP_GAP outside it, to show where the board goes; the tray's lip
# stands the same gap off it. Nothing grips the board's edge: crush ribs that
# bit 0.15 mm into it were too tight on the bench and pushed the boards off
# position (Albert, 2026-11-13). The tape is the thin transfer tape
# the panels use, straight on the flat floor (Albert, 2026-11-05, dip-3jm.23).
# The bezel prints floor down, so the groove is in the first layers on the
# bed: 0.2 deep, one layer, squished shut, so two layers and 2.5 lines.
# (width, depth)
BOARD_MARK = (1.0, 0.4)

# Bezel
BEZEL_GAP = 0.2 if SLA else 0.1  # print: bezel edge to the inside of the wall; sla: JLC3DP assembled
# Every case (print, MJF and CNC) seats the same cover glass, so these hold
# for all of them (dip-s5l.10).
PANEL_POCKET_GAP = 0.1  # beyond the panel's worst-case outline (README panel table)
COVER_LEDGE = 1.0  # the inner cover overlaps the panel pocket by this all round (MEC-05)
COVER_GAP = 0.15  # glass to its pocket, each side
# MEC-23: one set of glass, two panel covers and the window, fits every case
# (Albert, 2026-11-02). Corners rounded, since a sharp corner is where
# strengthened glass chips. The print's ledges are set for the tempered
# protectors below (PRINT_COVER_SHEET); its pockets stay square-cornered,
# so a square-cut sheet fits too.
COVER_GLASS_THICKNESS = 0.7
COVER_GLASS_CORNER = 0.5
# PLACEHOLDER: the glass maker's outline tolerance; set from the quote (dip-s5l.9).
COVER_GLASS_TOL = 0.1
# PLACEHOLDER: the printed border's registration to the glass edge; set from the quote (dip-s5l.9).
COVER_PRINT_REGISTRATION = 0.1
# print (MEC-23, decided 2026-11-08, dip-ni5; dip-3jm.32): the covers are
# plain consumer tempered glass rectangles, (width, length): one over each
# panel, one for the cover display window. Albert measured the set on
# 2026-11-19: the covers are as listed, the window is 75 x 50, not the
# listing's 75 x 49. Thicknesses: PRINT_COVER_SHEET, PRINT_WINDOW_SHEET. The
# CNC case keeps the custom outlines above until dip-s5l.15.
TEMPERED_COVER = (65.0, 117.0)
TEMPERED_WINDOW = (50.0, 75.0)
# cnc: the covers' corners are about R1 (Albert, 2026-11-25), so a cutter
# can seat them with no dog-bones. The window is taken as the same.
TEMPERED_CORNER = 1.0
# print (Albert, 2026-11-19): what each pocket takes on its glass's width and
# on its length, shared between the two sides, on top of PRINT_GLASS_GAP. The
# cover pockets printed at 65.3 x 117.3 fitted; 0.1 more for tolerance.
TEMPERED_COVER_TOL = 0.1
TEMPERED_WINDOW_TOL = 0.2
# print (dip-3jm.32, 2026-11-07): the window sits this far towards the top
# from the display's centre. The aperture sits high on the display, and
# centred the glass would lap its top by 1.3 mm; any higher and the window's
# pocket opens into the antenna cable's channel in the floor.
TEMPERED_WINDOW_RISE = 1.0
# print: glass to its pocket, each side, before the glass's own tolerance
# (TEMPERED_COVER_TOL, TEMPERED_WINDOW_TOL). mjf: glass can't be trimmed
# (Albert, 2026-11-14), so the pocket takes it when printed as small as
# MJF_TOLERANCE allows, 0.35 mm on its length, with 0.15 over. The vinyl
# laps the joint and hides the gap.
PRINT_GLASS_GAP = 0.25 if SERVICE else COVER_GAP
FPC_FOLD_GAP = 0.5  # print: case to each FPC fold zone

# Frames (FRAMED; Albert, 2026-11-14, dip-3jm.36). In place of the vinyl,
# printed black frames lie over the glass, cover its edges, the panel's
# border and the FPC folds at the bottom, and hold it down, each on its own
# screws into the plastic. The two halves meet on the inner frames, so the
# hinge axis, the rims' meeting plane and everything set from them stand
# FRAME_THICKNESS higher; the bezel under each frame is the vinyl case's.
# 1.0: 3DPeople's thinnest wall, so both processes print it (Albert).
FRAME_THICKNESS = 1.0
# The front frame stands proud of Half A's outer face round the cover
# window, so it guards the glass's face too (Albert). Its screws come in
# from outside, through the face, into bosses inside the tray. Thick enough
# to sink a countersunk head and keep 0.3 under it.
# PLACEHOLDER: Albert's call on the look; 1.5 is the least that seats the head.
FRONT_FRAME_THICKNESS = 1.5
# print: frame screws are M2 countersunk self-tappers, straight into the
# plastic, no inserts (Albert, 2026-11-14). ISO 7046 M2 head: 3.8 across at
# 90 degrees; the countersink is cut 0.2 wider so the head sits flush.
FRAME_SCREW_HEAD = 3.8
FRAME_COUNTERSINK = FRAME_SCREW_HEAD + 0.2
# PLACEHOLDER: the pilot for a thread-forming M2 in PETG and PA12; try it in a test piece and open it if the screw binds or the boss splits.
FRAME_SCREW_PILOT = 1.6
FRAME_SCREW_TIP = 0.3  # print: pilot past the screw's tip
# Lengths, head included as countersunk screws are measured: the inner
# frames' through the frame into the bezel, the front frame's through the
# frame and the floor into a boss.
FRAME_SCREW_LENGTH = 4.0
FRONT_SCREW_LENGTH = 5.0
# Each inner frame's eight screws stand on the middle line of the bezel's
# strip round the cover pocket (case.frame_screw_points): two in the top
# strip, two in the bottom, two along the fore-edge between the bezel
# screws, and one in each fore corner, where the six-screw frames lifted
# (Albert, 2026-11-25). The spine side has 2 mm of bezel between the hinge arc and the
# cover pocket, too little for a pilot, so the spine bar is held at its
# ends, as near them as the bezel screws' counterbores allow: on Half A's
# bottom strip that is fore of its bezel screw, which stands fore of the
# USB-C opening (case.screw_points).
FRAME_SCREW_TOP_X = (13.0, 45.0)
FRAME_SCREW_BOTTOM_X = {"A": (25.5, 45.0), "B": (13.0, 45.0)}
FRAME_SCREW_FORE_Y = (42.0, 91.0)
# small: two more on the spine strip, where the frames bulged and kept the
# book from closing (Albert, 2026-11-27), MEC-07's wall in from the spine
# face round the countersink (case.frame_screw_points). The strip is too
# narrow for MEC-07 both ways, so beside the glass's 0.4 mm ledge each pilot
# keeps two lines (0.8) towards the glass (Albert). Along it, as even as the
# end screws allow with each countersink 2 mm off the flex span; Albert to
# confirm.
FRAME_SCREW_SPINE_Y = (30.0, 85.0) if SMALL_HINGE else ()
# (x, y) of the fore corners' screws, top then bottom, as near each corner
# as MEC-07's wall allows round the countersink, to the frame's rounded
# corner and to the closure magnet's hole, on either process (searched,
# 2026-11-25): about 7 mm from the corner. Their own strips' middle lines
# put the countersink 0.3 from the edge.
FRAME_SCREW_CORNERS = ((74.4, 123.72), (74.0, -0.72))
# (x, y) of the front frame's screws, in Half A's local frame: where Half
# A's board has no part to clear a boss under it (dip-3jm.36). The spine
# side's corners are taken by a tall part at the bottom and the antenna
# cable's channel at the top, so the screws stand level across the window,
# as far apart as both sides allow with 0.3 mm to spare: the spine side is
# clear from y 51 to 104.5, the fore side 48 to 66.5 and 73.5 to 110.
FRONT_FRAME_SCREWS = ((9.5, 53.0), (9.5, 100.0), (65.5, 53.0), (65.5, 100.0))
FRONT_BOSS_BOARD_GAP = 0.3  # print: a boss's top to the board's component face
# print: the front frame's edge, past the window glass, and its corners.
FRONT_FRAME_MARGIN = 3.0
FRONT_FRAME_CORNER = 2.0
FRONT_FRAME_CHAMFER = 0.5  # print: round the outer edge of its face
# frame: both outer faces take Albert's leatherette, 0.5 mm thick
# (2026-11-14). On MJF it lies in a recess: a raised border FACE_BORDER wide
# and as tall as the leatherette runs round each face's edge, so it lies
# flush (Albert). The border is FACE_CHAMFER and a 1.0 mm flat, as MEC-21's
# on the CNC case. On FDM the face is flat and the leatherette lies on it as
# the vinyl does, 0.5 mm proud (Albert, 2026-11-24): face down, only the
# border's flat stood on the bed, the PETG face did not bond to the PLA fill
# in the recess, and the trays curled off it.
# frame-recess keeps the recess on FDM by printing the border apart, a ring
# lying flat on the bed, glued on to the tray's flat face (Albert,
# 2026-11-25): a 4.0 mm flat and slicer support in the recess curled just
# as the 1.0 mm flat had, since the PETG face never bonds to PLA under it.
# The front frame and the mark stand on the face; the leatherette is cut
# round them, laid by hand (VINYL_REGISTRATION).
LEATHERETTE_THICKNESS = 0.5
FDM_RECESS = COVERS == "frame-recess" and not MJF
LEATHERETTE_RECESS = FRAMED and (MJF or FDM_RECESS)
FACE_BORDER = 2.0
# print: round each frame's opening at its face, where it steps down on to
# the glass, so the edge reads softly (Albert, 2026-11-14). The outer edges
# carry RIM_CHAMFER and FRONT_FRAME_CHAMFER.
FRAME_WINDOW_CHAMFER = 0.3

# Hinge (MEC-04 layout, pins instead of cartridges). Each end keeps the
# cartridge layout's three knuckles: the knuckle's own half, the other's,
# the first's again. The middle knuckle belongs to MIDDLE_KNUCKLE_HALF and
# is left open where the hinge flex crosses (FLEX_SPAN), so the other half's
# flex can enter at any angle. Which half owns it is MEC-09's open question.
MIDDLE_KNUCKLE_HALF = "A"  # print: decided with Albert 2026-10-19; set "B" for the other print
# The pins are Albert's 1.5 mm piano wire.
PIN_BORE_PRESS = 1.4  # print: in the owning half's knuckles; drill to 1.5 if tight
PIN_BORE_RUN = 1.7  # print: in the other half's knuckles
PIN_DEPTH = 6.0  # print: how far each pin reaches into the middle knuckle
KNUCKLE_GAP = 0.5 if SLA else 0.3  # print: axial gap between knuckles; sla: JLC3DP moving
# small: 5.0, which leaves 1.65 mm round the run bore, four 0.4 mm lines
# (Albert, 2026-11-27).
PRINT_BARREL_DIAMETER = 5.0 if SMALL_HINGE else HINGE_BARREL_DIAMETER
# print, ST-5A variant: pockets for CNC_HINGE_CARTRIDGE, pressed in (Albert,
# 2026-11-13; bonded with epoxy in 6.0 mm bores before that). The bore is the
# body's own diameter: FDM holes print undersize, so it comes out tight, and a
# 5.5 mm drill opens it to size, as with the pins. The key slot is 0.1 over
# the key, snug as printed, so the key carries the torque without play.
# root_relief rounds the corner where bore meets slot, past the R1.0 fillets
# at the key's root.
# mjf: the same pocket. MJF holes do not print undersize as FDM's do, and
# 3DPeople guarantee no better than +/-0.3 mm, so the fit is untested: the
# drill opens a tight bore, and a loose one wants a drop of CA. The blind slot stops
# 0.25 past the key's tip, not 0.55: the barrel left outside it is then 0.75
# mm, the most an 11 mm barrel allows, where 4.6 left 0.45.
# plug (Albert, 2026-11-17): Half A's 4.15 mm end lug, a ring split by its
# key slot, broke too easily on the FDM print. The hinge now sits this much
# deeper and a printed plug closes the lug's outer end, keyed, pressed in
# flush: body and key the cartridge's own (5.5, 2.3), so it fits as the
# cartridge does. mjf: no plug; PA12 is tougher, and that case is unchanged.
# knuckle (dip-3jm.37; Albert, 2026-11-19): Half B's key slot points down
# into the 3.3 mm neck where its barrel leaves the tray, the only place an
# 11 mm barrel has plastic for it, and splits that neck for the pocket's
# 7.45 mm. At 9 long the knuckle had 1.55 mm of whole neck, and both snapped
# off there on the FDM print's first open and close. 16 leaves 8.55 mm whole,
# taken from Half A's middle knuckles. mjf: the same slot in the same neck,
# so the same length.
PRINT_ST5A = {"bore": 5.5, "key_width": 2.4, "pocket_reach": 4.3 if SERVICE else 4.6, "knuckle": 16.0, "root_relief": 1.3,
              "plug": 0.0 if SERVICE else 3.0, "plug_body": 5.5, "plug_key": 2.3}
# print: radial gap round the barrel where the other half's knuckles turn.
# sla: 0.3, under JLC3DP's 0.5 for moving parts: at 0.5 the sweep took Half
# A's spine lip down to 0.2 mm where the other half's knuckles pass. Sand the
# sweep if it rubs (2026-11-28, dip-3jm.41).
SWEEP_GAP = 0.3
FLEX_GAP = 0.5  # print: hinge flex to the slots and the knuckle ends
FLEX_SLOT_HEIGHT = 1.2  # print: spine wall slot, centred on the flex's height
# cnc: the flex is thin, so its cutout is smaller than the print's (Albert,
# 2026-11-25): the gap to each knuckle end, and the spine wall's slot below it.
CNC_FLEX_GAP = 0.25
CNC_FLEX_SLOT_BELOW = 0.3
# Stop feet below the barrel. They meet on the axis plane at 180 degrees, so
# the case sets the stop (dip-ctw); the rims meet at 0. The CNC case's stand
# this high; the print case's run up to the rim, off the flex span.
STOP_FOOT_TOP = 2.6

# Buttons: a printed plunger per switch in a bore through the wall, solid
# round it back to the board (dip-3jm.16; the CNC case's caps in bores,
# dip-s5l.5). Its cap stands proud outside (ERG-03), a flange inside stops
# it falling out, and a nose meets the knob under the board's edge, so the
# flange stays clear of the board when pressed. It prints standing on its
# cap, the flange's outward face a 45 degree taper. The first print's nubs
# on wall tongues spanned 4 to 5 mm of air. The EVQP7A01P travels 0.2 mm at
# 2.2 N (Panasonic datasheet).
# Switch positions and the way each knob faces, from main and half-b's
# place.toml, in each half's local frame. Knob tips come from
# board_parts.json.
SWITCHES = {
    "A": {"L-NEXT": ("fore", 43.4), "L-PREV": ("fore", 51.0), "MENU": ("top", 62.7)},
    "B": {"R-NEXT": ("fore", 43.4), "R-PREV": ("fore", 51.0), "SELECT": ("top", 62.7)},
}
SWITCH_TRAVEL = 0.2  # Panasonic EVQP7A01P datasheet
# print: plunger's nose to the knob at rest. As the sandwich swings in, a
# knob stands up to 0.1 mm fore of its place while level with the plunger,
# and nothing holds a plunger out until the board is in. 0.15 left 0.05 mm
# and the knobs caught; 0.5 would meet the 0.4 mm rule but rattle. Halfway,
# on Albert's call, 2026-11-09.
PLUNGER_GAP = 0.3
# print: bore round the plunger's body, each side. sla: 0.2, under JLC3DP's
# 0.5 for moving parts: at 0.5 the page pair's bores stand 0.6 apart, under
# MEC-07, and a square plunger turns in its bore. Sand a plunger that sticks.
PLUNGER_BORE_GAP = 0.2
PLUNGER_NOSE = (2.0, 1.2, 0.35)  # print: width along the wall, height, length
PLUNGER_FLANGE = (0.6, 1.0)  # print: beyond the body at the sides and below; thickness, 0.6 of it the taper
CAP_PROUD = 0.75  # print: tune on the print (ERG-05)
# cnc: the board drops straight in past metal caps, so no swing to clear.
CNC_PLUNGER_GAP = 0.15
CNC_PLUNGER_NOSE = (2.0, 1.2, 0.5)
CNC_CAP_PROUD = 0.6
# print: elongated page caps, length x height, and the MENU and SELECT caps'
# diameter (ERG-03). As big as the walls allow (Albert, 2026-11-07, dip-3jm.31:
# 5.0 x 1.8 and 2.6 were too small to find): the page pair's bores keep
# MEC-07's wall between them, and each cap sits below its switch, midway
# between the face's bevel and the seam's line (case.cap_centre_z).
PAGE_CAP = (6.0, 2.6)
# print: MENU and SELECT's caps, width along the top wall x height, and their
# corners' radius. Square, not round (Albert, 2026-11-25): the
# round plunger turned in its bore and its nose, 1.3 mm off its axis, swung
# off the knob, so those buttons pressed worse than the page pair.
TOP_CAP = (4.0, 3.2)
TOP_CAP_CORNER = 0.3
# cnc: the same square cap in aluminium. Its bore runs about 8.5 mm through
# the top wall and its boss, so JLCCNC's corner rule (depth / 10 + 0.5) gives
# the bore R1.4 corners, and the cap's corners are that less the bore's gap.
CNC_TOP_CAP_CORNER = 1.2
CAP_CHAMFER = 0.3  # round each cap's face, on the bed
BORE_MOUTH_CHAMFER = 0.3  # round each bore's mouth, as the case's bevels
# A shallow dish in the fore-edge round each page pair, so a thumb finds it:
# length along the wall, height, depth.
SCALLOP = (17.0, 3.7, 0.4)  # 3.7: inside the band between the face's bevel and the seam's line
# The switch is 1.35 tall (Panasonic datasheet; its STEP model agrees);
# the knob is taken at mid-height.
SWITCH_KNOB_HEIGHT = 1.35 / 2
# SW4, the pinhole reset (EVQP7J01P) in main's bottom edge (main place.toml).
RESET_X = 23.6
RESET_HOLE = 1.5 if SERVICE else 1.2  # print; mjf: 3DPeople's smallest through hole

# Openings in Half A's bottom wall (main place.toml).
# J1: SHOU HAN drawing: the housing is flush with the PCB's panel-side face
# and 3.16 tall; the shell, 8.34 x 2.56, sits 0.27 in from that face.
USB_SHELL_CENTRE_DROP = 0.27 + 2.56 / 2  # below the PCB's panel-side face
# J1's four shell legs are through-hole, the only such joints on either board
# (main.kicad_pcb, footprint USB-C-SMD_TYPE-C-16P-CB0.8-073): 5.62 either side
# of its centre, 2.10 and 6.10 in from the board's edge, on pads 1.2 wide and
# up to 2.4 long. Their joints stand proud of the board's back face.
USB_LEG_OFFSET_X = 5.62
USB_LEG_FROM_EDGE = (2.10, 6.10)
USB_LEG_PAD = (1.2, 2.4)
# print (dip-3jm.30): the bezel's floor is let in over the legs, this far
# round their pads, as deep as leaves FLOOR_MIN of floor.
USB_LEG_RELIEF = 0.5
# USB-IF USB Type-C Compliance Document rev 1.2 (2017-08-22), Figure B-1,
# full-featured plug: overmold/insulator width (dimension 1) 12.35 max and
# height (dimension 14) 6.5 max.
USB_OVERMOULD_MAX = (12.35, 6.5)
# Room for any compliant overmould with 0.1 mm round it (Albert,
# 2026-11-09: cables didn't fit the 11 x 5 opening; 2026-11-25: 0.2 round
# it, round-ended, was just too big). Under the plug it
# reaches into the face's bevel, accepted. Its ends are full round (Albert,
# 2026-11-25): the square-cornered opening showed too much of the board, and
# overmoulds round their ends. One at the limit with square corners no
# longer passes; the next FDM build tries his cables.
USB_OPENING = (USB_OVERMOULD_MAX[0] + 0.2, USB_OVERMOULD_MAX[1] + 0.2)
USB_OPENING_RADIUS = USB_OPENING[1] / 2
# cnc: the print's opening (2026-11-25). The CNC body is thinner: the tray
# keeps 0.5 mm over it under the 0.7 lip ring, MEC-07's 1.2 in all.
CNC_USB_OPENING = USB_OPENING
# J2, Molex 104031-0811, card slot centred on the socket (main place.toml).
SD_CENTRE_X = 66.3
SD_CARD_WIDTH = 11.0  # microSD
SD_SLOT_GAP = 0.3  # print
# print (dip-3jm.31): a notch under the middle of the card slot, through the
# wall only, for a tweezer tip under the card's tail (Albert, 2026-11-07:
# tweezers are fine). Width along the wall, depth below the slot.
SD_TWEEZER_NOTCH = (3.0, 1.2)
# print (dip-3jm.27), the straight bottom edge: the USB-C pocket's mouth
# widens this much each side at the face, at 45 degrees.
USB_MOUTH_FLARE = 0.8

# Half A's floor.
DISPLAY_GAP = 0.2  # print: floor pocket round the cover display
# print (Albert, 2026-11-09): low walls on Half A's floor round the cover
# display, DISPLAY_GAP off its glass, so it drops into place as the sandwich
# folds in and can't creep on its foam pads. Width, height above the floor,
# and the 45 degree lead-in on the inner top edge: a display placed up to
# DISPLAY_GAP plus that out still lands on the slope. Wide enough to leave a
# flat top of two lines above the lead-in: at 1.2 it was one, a ridge that
# breaks. mjf: wider by 0.2, so the flat top is PRINT_MIN_FEATURE.
DISPLAY_GUIDE = (1.8 if SERVICE else 1.6, 1.2, 0.8)
# They run where the board's parts leave room over them (board_parts.json):
# the top edge from this x, clear of the antenna cable's channel round the
# spine corner, the fore edge from this y, the spine edge from this y, and
# the bottom edge's runs in x either side of the FPC.
DISPLAY_GUIDE_TOP_FROM = 21.5
DISPLAY_GUIDE_FORE_FROM = 47.0
DISPLAY_GUIDE_SPINE_FROM = 32.0
DISPLAY_GUIDE_BOTTOM = ((23.5, 31.0), (44.5, 57.0))
# print: a jig that places the cover display on its pads, on the sandwich
# before it goes in (Albert, 2026-11-25: two displays lost to torn ribbons
# while the loose display rode on the ribbon). It lies on the board's
# component side, registered on its fore, top and spine edges, with the
# display's window DISPLAY_GAP off the glass, as the floor's guides, so the
# display lands where they expect it and they never push it. It is lifted
# off once the display is stuck down. Its plate stands over every part 2.0
# mm or lower with PART_CLEARANCE, so its underside is this far off the
# board, and its face this far, deep enough that its window's straight wall
# spans the display's edge on its pads (case.display_jig).
DISPLAY_JIG_UNDER = 2.3
DISPLAY_JIG_HEIGHT = 4.6
DISPLAY_JIG_LEAD = 0.6  # 45 degree lead-in round the window at its face
DISPLAY_JIG_BORDER = 2.0  # plate below the glass's FPC edge, for its bottom wall
DISPLAY_JIG_EDGE_GAP = 0.15  # each leg's face to the board's edge
DISPLAY_JIG_LEG = (4.0, 2.5)  # along the edge, thickness
# Where the legs stand: along the fore and spine edges (y), along the top edge
# (x). Clear of the bezel's screws and closure magnets, the switches that
# overhang the fore and top edges, and on the spine edge
# of the hinge flex's span (case.flex_span).
DISPLAY_JIG_LEGS = {"fore": (62.0, 95.0), "top": (25.0, 50.0), "spine": (70.0, 100.0)}
# print: the display rests face down on a ledge in the floor, the first
# layers on the bed, which also shades its border (SUN-06). The aperture
# through the face is the active area plus its position tolerance and
# DISPLAY_GAP, so no pixel is hidden (dip-3jm.4).
# M1 antenna (buy-list): Kyocera AVX W3P35X8W04-U150D3B0A, 35.2 x 8.5 x 0.4,
# on a flat spot inside Half A's top edge. print: a 0.3 mm locating pocket.
ANTENNA_SIZE = (35.2, 8.5)
ANTENNA_POCKET_DEPTH = 0.3
ANTENNA_POCKET_GAP = 0.3
# The antenna's cable plugs into U1's U.FL (dip-3jm.19). The receptacle's
# centre in Half A's local frame: board_parts.json's box for it (5.10 to 7.90,
# 11.87 to 14.66, from the board's STEP), 3 mm in from the module's edge as
# Espressif's WROOM-1U datasheet v1.8 Figure 10-2 has it.
UFL_CENTRE = (6.5, 13.27)
UFL_RECEPTACLE_HEIGHT = 1.25  # WROOM-1U datasheet v1.8 Figure 10-3: 1.25 +/- 0.15
# Hirose U.FL catalogue p1, U.FL-R-SMT-1 with U.FL-LP-068 (1.13 mm cable):
# mated height 2.4 (2.5 max); the plug reaches 4 from the receptacle's axis.
UFL_MATED_HEIGHT = 2.5
UFL_PLUG_REACH = 4.0
# Kyocera AVX W3 family datasheet TDS-ANT-0056 rev 1 (2024-02-09), appendix
# p4 and p6: cable code 3 is 1.13 mm; U150 is 150 +/- 4 mm from the connector
# to the antenna's edge. The cable leaves one long edge; the drawing gives no
# position along it.
ANTENNA_CABLE_OD = 1.13
ANTENNA_CABLE_LENGTH = (150.0, 4.0)
CABLE_CHANNEL_GAP = 0.3  # print: each side of the cable, in its channel
# print (dip-3jm.38): the floor left under the cable's groove along the spine
# and in the corner bay. The whole channel was let in to FLOOR_MIN, 0.4 mm,
# and Half A's floor snapped along it with the hinges in (Albert,
# 2026-11-19): every load the spine wall carries crossed two layers there.
# Nothing hangs low over those runs (the board's underside is 3.2 mm above
# the floor, J6's 2.2), so the groove is 0.7 deep, over half the cable, and
# leaves five layers. Only the plug's pocket and the stub under U1's can go
# down to FLOOR_MIN. mjf: FLOOR_MIN is already 1.0, so nothing changes.
CABLE_GROOVE_FLOOR = 1.0
# print: the top wall left outside the antenna cable's gutter.
ANTENNA_GUTTER_WALL = 2.0

# Parts that reach past the stack's 3.2 mm at their datasheet maximum: the
# floor under them is pocketed (MEC-11, decided with Albert 2026-10-20,
# dip-ayx). (board-view courtyard x0, x1, y0, y1; height max; source).
TALL_PARTS = {
    "A": [((2.70, 22.30, 10.25, 30.33), 3.2 + 0.15, "U1, Espressif ESP32-S3-WROOM-1U v1.8 10.1: 3.2 +/- 0.15")],
    # Which way J4's plug enters is not drawn, so its pocket reaches 4 mm
    # beyond the courtyard both ways (half-b courtyard).
    "B": [((37.01, 42.99, 42.66 - 4.0, 48.75 + 4.0), 3.15 + 0.2, "J4, Megastar ZX-SH1.0-3PWT v2.0: 3.15 +/- 0.2")],
}

# Magnets. Closure (MEC-17): one in each of the bezel's fore-edge corners.
# Beside a centred panel the corner has 4.9 mm between the panel pocket and
# the wall, so only the 5 mm candidate fits; 6 and 8 do not (dip-hpb). The skin over
# the pocket printed as a ragged two-layer bridge, so on the print the
# pocket opens at the rim instead (dip-3jm.2). The disc sits flush with the
# rim, so the closed halves' discs meet and pull hardest (Albert, 2026-11-09).
# A 0.4 mm side skin broke on the print, so the print's fore-edge stands out
# past HALF_WIDTH far enough for a full wall all round (dip-3jm.13). The
# magnets sit in the bezel, not the tray, so nothing in the tray stands over
# the board and it drops straight in (dip-3jm.15).
CLOSURE_MAGNET = (5.0, 2.0)  # diameter, thickness
MAGNET_POCKET_GAP = 0.2 if SLA else 0.1  # print: radial; sla: JLC3DP assembled
MAGNET_GLUE = 0.1  # print: pocket's depth beyond the disc, for the glue it is pressed flush on
MAGNET_SIDE_SKIN = MIN_WALL  # print: to the outside faces and the cover pocket
# Trigger magnet for U8 (docs/schematic.md U8, decided 2026-09-30): a 5 x 2
# N52 disc behind Half B's panel, facing U8, which main's place.toml puts at
# (68.0, 70.0). The schematic sizes it for a 7.5 to 8.3 mm closed gap.
TRIGGER_MAGNET = (5.0, 2.0)
HALL_SENSOR_XY = (68.0, 70.0)  # main place.toml, U8; Half A's local frame is the board view
HALL_GAP_RANGE = (7.5, 8.3)  # docs/schematic.md U8
# docs/schematic.md U8: the DRV5032FA trips at 4.8 mT; the 5 x 2 N52 disc's
# Br is 1.43 T. The print's thicker bezels open the gap past HALL_GAP_RANGE,
# so it is held to this much of the trip field instead (dip-3jm.17).
HALL_TRIP_FIELD = 4.8e-3
TRIGGER_MAGNET_BR = 1.43
PRINT_HALL_MARGIN = 1.4
# print (dip-3jm.23): the raised hinge opens the closed gap to 10.8 mm, where
# one 5 x 2 disc gives 1.07 times the trip field. Two of the same discs,
# stacked, give 1.76.
# frame: the inner frames open it 2.0 further, to 12.8 mm, where the pair
# gives 1.14 times; two 6 x 2 N52 discs give 1.61 (dip-3jm.36).
PRINT_TRIGGER_MAGNET = (6.0, 4.0) if FRAMED else (5.0, 4.0)
TRIGGER_BOSS_WALL = MIN_WALL  # print


# Finish (Albert, 2026-11-07, dip-3jm.31). Chamfers at 45 degrees on the
# fore, top and bottom edges; the spine edge is the hinge's. They print
# cleanly on the bed, where a round would leave a lip.
# Each outer face carries this all round, the fore-edge too, on the print
# and, as MEC-20 and MEC-24's, on the CNC case (Albert, 2026-11-14): MEC-20's
# 1.5 mm along the fore-edge ended awkwardly on the end edges.
FACE_CHAMFER = 1.0
# print: a round on each outer face's spine edge, where it meets the stop
# feet, to soften it (Albert, 2026-11-14; 0.5 was too slight). As large as
# FACE_CHAMFER, so it meets the end edges' chamfers evenly; on the bed each
# layer still steps out less than a line's width.
SPINE_FILLET = 1.0
RIM_CHAMFER = 0.5  # round each rim: closed, the seam reads as a small V
SEAM_CHAMFER = 0.4  # each side of the tray-bezel joint: a V shadow line
KNUCKLE_END_CHAMFER = 0.3  # round the top of each knuckle's ends
RESET_COUNTERSINK = 2.4  # print: across, at the face, 90 degrees
# The mark, debossed in Half B's back, centred low on it. The back vinyl is
# cut round it with this much gap.
MARK_TEXT = "dyad.ink"
MARK_SIZE = 7.0  # font size: the smallest whose strokes all print a line wide
MARK_DEPTH = 0.4  # two layers
MARK_CENTRE = (40.0, 14.0)
MARK_VINYL_GAP = 1.5

# print (Albert, 2026-11-06, dip-3jm.26): thin matte black self-adhesive craft
# vinyl over each bezel's inner face, cut on the H2D's cutting module. It
# covers the rim and screw heads, laps over the step on to the clear sheet
# and holds it, and hides the panel's border, frontlight edge and FPC strip.
# Unlisted. Albert measured 0.15 mm with the backing paper on (2026-11-16),
# so applied it is thinner; 0.15 is the worst case for every clearance.
# PLACEHOLDER: the vinyl's applied thickness, adhesive included, backing off; measure it stuck down.
VINYL_THICKNESS = 0.15
VINYL_EDGE_INSET = 0.3  # print: in from every edge of the bezel's face, so no edge lifts
VINYL_REGISTRATION = 0.3  # print: laid by hand to the bezel's edges
VINYL_CUT_GAP = 3.0  # print: between the four strips of a frame in its cut file (Albert, 2026-11-07)

# Scoring jig for the clear sheet (Albert, 2026-10-25, dip-3wu). 0.6 mm
# acrylic is past the H2D blade's 0.5 mm limit, so it is scored by hand and
# snapped. Each cut has its own bar: its hook catches a straight edge of the
# sheet and the knife runs along its far edge, so the piece is the bar's
# width. Cut order: a strip the cover's length off the sheet's short side,
# both covers off the strip, then the window from the offcut.
SHEET_SIZE = (304.8, 203.2)  # print: 12 x 8 inch picture-frame acrylic (Albert, 2026-10-25)
JIG_THICKNESS = 3.0  # print
JIG_HOOK_WIDTH = 2.0  # print: hook lip in plan
JIG_HOOK_DROP = 0.4  # print: under the thinnest sheet (0.5 mm PETG), so the bar sits flat on it
JIG_OVERRUN = 5.0  # print: bar past each end of the score line, so the knife starts off the sheet

# --------------------------------------------------------------------------
# M2 CNC case (dip-s5l): a 6061 tray per half and a snap-in black inner
# frame (dip-kh4), built in cnc_case.py (dip-ydb) and printed first in black
# MJF PA12 as the MEC-09 fit check (dip-wvq). Values marked "cnc" are choices
# for the machined case, not spec values.
# --------------------------------------------------------------------------

# Half B's measured cell leaves 0.7 mm of top wall at 118 long
# (CELL_WALL_POCKET). The CNC halves are that much longer instead, at the
# top only, so MEC-07's 1.2 mm wall holds and the boards and panels keep
# their places (Albert, 2026-11-01). They are PLUG_ROOM longer again so
# the cell clears its plug in J4 (Albert, 2026-11-03, dip-s5l.11).
CNC_HALF_LENGTH = HALF_LENGTH + CELL_WALL_POCKET + PLUG_ROOM
# JLCCNC's CNC machining design guideline (read 2026-11-01): the smallest
# inside corner radius is depth / 10 + 0.5, and R0.5 is possible down to
# 3 mm deep. Metal walls: 0.8 mm recommended, 0.5 the absolute minimum.
CNC_RADIUS_SHALLOW = 0.5  # cnc: cuts up to 3 mm deep, from the outer face or through a wall
CNC_RADIUS_DEEP = 1.5  # cnc: cuts from the rim, up to 7.6 mm deep (1.26 by the rule)
# MEC-11 asks 2 to 3 mm. MEC-16 takes the border off the 2.7 mm outer corner
# radius, which leaves under R0.5 past a 2.2 mm border; 2.0 leaves R0.7.
LEATHER_BORDER = 2.0
MEC11_TALL_PART_FLOOR = 0.8  # MEC-11: floor left under the module and J4
# cnc: the antenna's spine end and lower long edge (dip-s5l.6). X keeps it
# 10 mm clear of MENU's bore (MCU-03); Y keeps it inside the leather recess.
# cnc: the hinge (MEC-04, decided with Albert 2026-11-08): one per end.
# Southco drawing J-ST-5A rev G sheets 1 and 2 (metal panel prep) and
# performance data TD-ST-5-J. The drawing's metal prep (metal_bore, key_width,
# key_reach, 8 R0.3 crush ribs) is not what is cut: see CNC_HINGE_POCKET.
CNC_HINGE_CARTRIDGE = {
    "part": "Southco ST-5A-10S-33",
    "torque_nm": 0.113,
    "torque_tol_nm": 0.023,
    "length": 11.8,
    "housing": 7.5,
    "adapter": 4.25,
    "housing_depth_max": 7.45,  # note E
    "adapter_depth_max": 4.15,  # note E
    "metal_bore": 5.445,  # +/-0.03, no draft
    "key_width": 2.254,  # +/-0.03, no draft
    "key_reach": 4.35,  # +/-0.1, from the bore's centre
    "axis_offset": 0.45,  # rotation axis from the bore's centre, away from the key
    "body": 5.5,  # sheet 1, reference only: measure a sample
    "key": 2.3,  # sheet 1, reference only
    "key_tip": 4.05,  # sheet 1: key's end from the bore's centre
    "key_tip_radius": 0.5,  # sheet 1: 2X R0.5 on the key's end
    # Southco's STEP model (step/Southco-ST-5A-10S-33.step, 2019-01-23): 2X R1.0
    # where the key meets the body. It draws the body 5.5 and the key tip at
    # 4.05, as sheet 1 does, and the key 2.27 wide.
    "key_root_radius": 1.0,
    "radial_load_n": 223,  # applied once, TD-ST-5-J
    "cycles": 20000,  # closed to 180 degrees and back, TD-ST-5-J
}
CNC_KNUCKLE_GAP = 0.2  # cnc: the cartridge stands 0.15 proud of its two pockets
# cnc: plain pockets at JLCCNC's standard +/-0.1, the cartridge bonded in with
# retaining compound (Albert, 2026-11-08): not Southco's press fit, so bench
# test one (dip-s5l). Sized to clear the cartridge with the pocket 0.1 small.
# The barrel's slot end is full round, R1.25 for its 7.45 mm depth, so it
# reaches further to clear the key's corners.
# root_relief rounds the two corners where bore meets slot, past the key's
# R1.0 root fillets, as the print's pockets do (dip-s5l.17). Cut along the
# bore with the slot's cutter, it costs no more than a sharp corner.
CNC_HINGE_POCKET = {"bore": 5.7, "key_width": 2.5, "reach": {"lug": 4.4, "barrel": 4.65}, "root_relief": 1.3}
CNC_FPC_FLOOR_Z = 1.15  # cnc: display FPC pocket's floor, 0.55 over the recess
# cnc: both end walls, thick enough for a tapped M2 with MEC-07's 1.2 either
# side (M2 thread 2.0), so the frame's spine end can be screwed down (Albert,
# 2026-11-08). The cavity keeps its place; the halves grow outwards.
CNC_END_WALL = 4.4
# cnc: the frame's screws are countersunk M1.6 into tapped holes (MEC-08,
# Albert, 2026-11-25). An M2's 3.8 mm head, at the middle of the 4.4 mm end
# walls where MEC-07 puts its thread, broke into the rim's chamfer. ISO 7046
# M1.6: head 3.0 across, 0.96 high. Each hole stands as far inboard as
# MEC-07's wall round its thread allows. Verify the head against the screws
# bought.
CNC_SCREW_THREAD = 1.6
CNC_SCREW_HEAD = 3.0
CNC_SCREW_HEAD_HEIGHT = 0.96
CNC_COUNTERSINK = CNC_SCREW_HEAD + 0.2  # as the print's, so the head sits flush
CNC_SCREW_CLEARANCE = 1.8  # M1.6 close fit, through the frame's band
CNC_SCREW_LENGTH = 4.0  # head included, as countersunk screws are measured
CNC_SCREW_TAP = (1.25, 5.0)  # cnc: M1.6 tap drill, depth from the ring's seat on the wall
# cnc: the inner frame (dip-s5l.3), two 6061 parts as the print's bezel and
# frame are (Albert, 2026-11-25). The lower frame sits in the cavity: it
# clamps the board, locates the panel in its pocket and carries the cover on
# shoulders beside it. The lip ring, CNC_RING thick, lies over it and over
# the fore and end walls out to the outer faces, and laps the cover's edges,
# so only metal and the opening show (SUN-01). The walls stop CNC_RING below
# the rim, a V shadow line at the joint as on the print; the spine wall
# stays full height for the knuckles, both parts CNC_FRAME_GAP inside it.
# 0.7: thin enough that the rim stays where it was, thick enough to machine.
CNC_RING = 0.7
CNC_FRAME_GAP = 0.1
# cnc: the lower frame has no floor under the panel, which aluminium can't
# make 0.3 mm thick. The panel's back is taped to the board's back face, its
# front 0.1 under the cover at nominal thickness, touching it at +0.1.
CNC_PANEL_TAPE = 0.1
# cnc: the ring's own screws into the lower frame, along its fore strip
# between the walls' screws (y), countersunk M1.6 x 2.5: a 2.0 deep tapped
# hole leaves 0.3 above the board. Its spine strip has no room for one
# beside the other half's barrel sweep, so it is held at its ends (Albert,
# 2026-11-25: screws only).
CNC_RING_SCREWS_Y = (30.0, 91.0)
CNC_RING_SCREW_X = 71.9
CNC_RING_SCREW_LENGTH = 2.5
CNC_RING_TAP = (1.25, 2.0)
# cnc: the front frame round the cover window, as the print's frames variant
# has (Albert, 2026-11-25): aluminium, FRONT_FRAME_THICKNESS proud of Half
# A's face, lapping the window glass. Four countersunk M1.6 x 5 from outside
# at FRONT_FRAME_SCREWS, tapped into bosses from the tray's floor, blind
# CNC_FRONT_TAP_TOP_GAP under each boss's top. The leather recess leaves a
# flat island under it, so the covering butts its edge.
CNC_FRONT_SCREW_LENGTH = 5.0
CNC_FRONT_TAP_TOP_GAP = 0.5
CNC_MAGNET_SKIN = 0.4  # MEC-17: 0.3 to 0.5 mm of the ring over each closure magnet
CNC_ANTENNA_X0 = 14.5
CNC_ANTENNA_Y0 = 112.9
CNC_MIN_WEB = 0.5  # JLCCNC's absolute minimum metal wall (read 2026-11-01)
CNC_ANTENNA_NOTCH = (3.0, 3.0)  # cnc: width and reach, for the cable to bend up out of the opening
# cnc: Half B's cell. Ribs locate it on the two sides the walls don't, and the
# floor is let down between the board's cut edge and the cell for its leads,
# splices and tails (print: dip-3jm.22), as far as JLCCNC's minimum allows.
CNC_CELL_GUIDE_GAP = 0.3
CNC_CELL_GUIDE_WIDTH = 1.0
CNC_CELL_GUIDE_TOP = 3.0
CNC_CELL_RECESS_Z = 1.1
# The cover display rests face down on an aluminium ledge round the
# aperture, as on the print, and the window sits flush in a pocket in the
# outer face over it (Albert, 2026-11-01). The ledge is the stack's 0.3 mm
# tape layer (3.3). The window is the display's outline, so MEC-21's 6 mm of
# leather fits between it and the lip, where a 1.5 mm border would leave 4.9.
# The print takes the same window (dip-s5l.10).
WINDOW_THICKNESS = STACK_HALF_A_UNDER_DISPLAY["cover window"]
DISPLAY_LEDGE = STACK_HALF_A_UNDER_DISPLAY["tape"]
# cnc: the window is MEC-23's tempered rectangle, bare, 0.3 mm (Albert,
# 2026-11-25), bonded flush on thin double-sided tape (MEC-13), so its
# pocket is 0.4 deep and the ledge over the display 0.6, past JLCCNC's 0.5.
CNC_WINDOW_TAPE = 0.1
CNC_WINDOW_POCKET = PRINT_WINDOW_SHEET + CNC_WINDOW_TAPE
# MEC-24: a 45 degree chamfer round the rim's perimeter. The outer face's is
# FACE_CHAMFER, which with LEATHER_BORDER leaves MEC-21's 1.0 mm brushed
# flat on every side of the recess.
EDGE_CHAMFER = 0.5
# Board support: pads along the walls under the board's edge, clear of the
# keep-outs. A pad shorter than this along the wall is left out.
PAD_MIN = 2.0  # cnc
# No pad within this of a switch along its wall, for the caps' bores (dip-s5l.5).
BUTTON_KEEPOUT = 4.0  # cnc
