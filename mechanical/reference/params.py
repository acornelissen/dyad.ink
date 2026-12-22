"""Every number the reference model uses, in millimetres.

Each value cites its source: a requirement ID in docs/spec.md, or a row of the
confirmed panel geometry table in mechanical/reference/README.md. A value the
spec does not fix is marked PLACEHOLDER with the reason, and is listed in the
README's Placeholders section. Change a placeholder by deciding it, then
update both places.
"""

import math
import os

# Which board revision the outlines are for. Rev A's boards are ordered
# (rev-a.2) and both cases are built round them, so A stays the default.
# DYADINK_REV=B gives Rev B's halves and boards (dip-lly), which the KiCad
# projects now carry; `mise run model` writes both. The cases are Rev A's
# only: case.py refuses Rev B.
REV = os.environ.get("DYADINK_REV", "A")
if REV not in ("A", "B"):
    raise ValueError(f"DYADINK_REV is {REV!r}: A or B")
REV_B = REV == "B"
# Which revision hardware/*/place.toml holds. The tests that hold a board's
# placement to the model run only in that revision; it turns to B when the
# Rev B layout moves the parts (dip-lly.11).
PLACE_REV = "B"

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
# is set for its sheet, flush with the rim, so nothing lifts at a step. Now the tempered glass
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

MIN_WALL = 1.2  # MEC-07: minimum wall thickness

# Rev B, PHY-01 77.6 x 119.3 (Albert, 2026-12-11, dip-lly.5), edge by edge
# from the panel: the spine face 5.05, the fore face 10.15, each end face
# 7.0. The half here is the MEC-07 box the boards sit in, as on Rev A: the
# CNC case's 4.4 mm end walls (CNC_END_WALL) stand 3.2 past it at each end,
# and its fore face stands REV_B_MAGNET_STRIP past it for the closure
# magnets, Rev A's CNC_HALF_WIDTH - HALF_WIDTH.
REV_B_EDGES = {"spine": 5.05, "fore": 10.15, "end": 7.0}
REV_B_END_WALL = 4.4
REV_B_MAGNET_STRIP = 78.8 - 75.0

# PLACEHOLDER: Rev A: PHY-01 said "approximately 75 x 118", and the boards were ordered at it. Rev B: PHY-01's width less the magnet strip; the fore bosses (dip-lly.1) may move the board's fore edge.
HALF_WIDTH = REV_B_EDGES["spine"] + PANEL_WIDTH + REV_B_EDGES["fore"] - REV_B_MAGNET_STRIP if REV_B else 75.0
# PLACEHOLDER: Rev A: PHY-01 said "approximately 75 x 118", and the boards were ordered at it. Rev B: PHY-01's length less the end walls' excess over MEC-07, the panel centred.
HALF_LENGTH = PANEL_LENGTH + 2 * (REV_B_EDGES["end"] - (REV_B_END_WALL - MIN_WALL)) if REV_B else 118.0

# PLACEHOLDER: Rev A: the spec did not split the width beyond the panel between spine and fore-edge; the hinge (2026-09-27) was sized round the centred panel. Rev B: PHY-01's spine edge.
PANEL_HINGE_MARGIN = REV_B_EDGES["spine"] if REV_B else (HALF_WIDTH - PANEL_WIDTH) / 2
# PLACEHOLDER: the spec does not split the length beyond the panel between top and bottom; centred until the case in Fusion sets it.
PANEL_BOTTOM_MARGIN = (HALF_LENGTH - PANEL_LENGTH) / 2
if REV_B:
    # Rev B (Albert, 2026-12-12, dip-lly.22): the shorter half would leave the
    # display's top 6.9 mm from the antenna edge, so it moves down until
    # MCU-03's 10 mm holds, to the 0.1 mm below: the strip under it is 26.9.
    COVER_DISPLAY_BOTTOM_STRIP = math.floor((HALF_LENGTH - 10.0 - COVER_DISPLAY_LENGTH) * 10) / 10
# How far past the cavity's bottom face the bottom wall is pocketed behind
# the two FPC folds. Rev B (Albert, 2026-12-12, dip-lly.23): the 3.8 mm
# bottom margin leaves the folds too little room, so the case's 4.4 mm end
# wall is relieved behind them, away from its screws, as far as leaves
# MEC-07's wall at the outer face.
FPC_FOLD_WALL_POCKET = REV_B_END_WALL - 2 * MIN_WALL if REV_B else 0.0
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
if REV_B:
    # Rev B's narrower half brings the antenna keep-out 0.6 nearer MENU, and
    # at 12.5 SW1's inner pads stand 0.4 inside it: 11.5 clears them by 0.6.
    FUNCTION_BUTTON_FROM_CORNER = 11.5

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
if REV_B:
    # Rev B's J1 is the SHOU HAN TYPE-C 16PFS 2JCB0.8-H7.45 IPX8 (LCSC
    # C3020051, dip-lly.8). Its drawing's recommended PCB layout: a notch
    # 10.20 wide and 4.95 deep, the face 2.50 past the board edge.
    USB_NOTCH_WIDTH = 10.20
    USB_NOTCH_DEPTH = 4.95
    # Its face stands 2.50 past the board edge (the same drawing). Rev B's
    # case thins the bottom wall round the opening until the face meets the
    # outer face (Albert, 2026-12-12, dip-lly.8): BOARD_TO_WALL less than
    # that. Confirm the reach on a sample before the case is cut.
    USB_FACE_REACH = 2.50
    # Under the turned module J1's pads ended 0.70 below the module's, too
    # little to route D+, D- and CC out (Albert, 2026-12-12): J1 moves to the
    # bottom edge between the FPC notch and the fore edge, its shell pads
    # 0.5 from the notch (the shell pad's own shape reaches 0.07 past its
    # box) and 0.37 above the bottom edge, as the drawing has them.
    USB_NOTCH_CENTRE_X = 64.78
    # The microSD (J2) then has no bottom-edge place: it turns 90 degrees
    # above J1, its card through the fore wall, centred this high (Albert,
    # 2026-12-12; spec line 79). SD_CENTRE_X is Rev A's alone.
    SD_FORE_Y = 20.2

# --------------------------------------------------------------------------
# Parts not chosen yet. Nothing is modelled for these; they are listed so
# the gap stays visible.
# --------------------------------------------------------------------------

# Hinge barrel (MEC-04, MEC-15), decided with Albert 2026-09-27: 11 mm across,
# its axis on the closed mid-plane, 3 mm outside the spine edge, so the swept
# knuckles clear both boards and both panels.
HINGE_BARREL_DIAMETER = 11.0
HINGE_AXIS_OFFSET = 3.0
# The print's pins keep this cartridge's knuckle layout. Friction cartridge (MEC-04), decided with Albert 2026-10-07: Southco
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
if REV_B:
    # Hirose FH34 catalogue p10: G for the FH34D-30S, +/-0.05 (dip-lly.25); the
    # FH34SRJ-30S's was 15.5 (p9, VERIFY 24).
    HINGE_FLEX_WIDTH = 16.5
HINGE_FLEX_TIP_RADIUS = 0.2  # Hirose FH34 catalogue p8: R0.2 +/-0.1 on the tip corners
# Rev B's FH34D-30S (dip-lly.25): a notch in each side of each tip for the
# connector's lock contacts, (depth, from the tip, to the tip), its corners
# R0.1 (Hirose FH34 catalogue p10, the FH34D's recommended FPC).
HINGE_FLEX_NOTCH = (0.73, 0.65, 1.17) if REV_B else None
HINGE_FLEX_NOTCH_RADIUS = 0.1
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
# path with it to 26.2 mm, so the frames case takes a longer flex (Albert
# ordering, 2026-11-14, dip-3jm.36).
PRINT_HINGE_FLEX_LENGTH = 27.0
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
CELL_TO_BOARD = 1.0  # Rev A: the gap from the datasheet cell to the cut edge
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
CELL_CUT = REV_A_CELL_CUT
if REV_B:
    # Rev B turns J4 into the cut edge (dip-lly.2), so the plug room goes and
    # the cell moves down with the top wall: its far end still in the wall's
    # CELL_WALL_POCKET, the cut edge CELL_TO_BOARD below its PCM end (size
    # study, dip-lly.5): 43.89 up from the half's bottom.
    CELL_CUT_EDGE = HALF_LENGTH - MIN_WALL + CELL_WALL_POCKET - CELL_SIZE[1] - CELL_TO_BOARD
    CELL_CUT = (REV_A_CELL_CUT[0], HALF_LENGTH - MIN_WALL - BOARD_TO_WALL - CELL_CUT_EDGE)
    # Rev B (dip-lly.11): half-b's J1, the 30-way FH34D standing along y,
    # drops until its retention tab is HINGE_TAB_TO_CUT clear of the cut
    # edge, as Rev A's was (docs/schematic.md 3.7), to the 0.1 mm below.
    # Main's J6 stands HINGE_CONN_JOG above it, which the flex's jog takes
    # up: Rev A's was 0.6, but Rev B's turned module reaches 27.6 under J6's
    # courtyard (Albert, 2026-12-12). The tab-lock FH34D-30S (dip-lly.25) is
    # 1.0 longer than the FH34SRJ-30S: its tab is 8.75 from the origin, 0.4
    # wide (FPC-SMD_30P-P0.50_FH34D-30S-0.5SH-50, Hirose's land, FH34
    # catalogue p10), and its courtyard starts 9.25 below it, so J1 drops 0.5
    # and J6 rises 0.5: a 2.5 jog, the least that clears both (Albert,
    # 2026-12-18). The FH34SRJ-30S's tab was at 8.25 and its jog 1.5.
    FH34_30_TAB_REACH = 8.75 + 0.4 / 2
    HINGE_TAB_TO_CUT = 0.5
    _j1 = math.floor((CELL_CUT_EDGE - HINGE_TAB_TO_CUT - FH34_30_TAB_REACH) * 10) / 10
    HINGE_CONN_JOG = 2.5
    # J4 turns 90 degrees into a notch in the cut edge (dip-lly.2): the plug
    # lies in the notch, mating parallel to the cell's PCM end and facing the
    # spine, so the leads, which leave that end CELL_LEADS_FROM out, run
    # straight into its back (Albert, 2026-12-12). Megastar ZX-SH1.0-4PJK
    # (NPJK drawing, rev A): 5.00 long, 7.00 wide. Neither drawing gives the
    # mated length, so the notch takes the whole plug, FPC_CLEARANCE beyond
    # its lead end and either side. J4's mating face stands at the notch's
    # spine end, 0.5 back for the copper-to-edge rule: the ZX-SH1.0-4PWT
    # drawing's body front is level with its tabs' ends.
    J4_PLUG = (5.00, 7.00)
    J4_NOTCH = (
        CELL_LEADS_FROM - J4_PLUG[0] - FPC_CLEARANCE,  # from the spine: the notch's end, by J4
        CELL_LEADS_FROM,  # the plug's lead end
        CELL_CUT_EDGE - J4_PLUG[1] - 2 * FPC_CLEARANCE,  # up from the bottom
    )
    HINGE_CONN_Y = {"A": round(_j1 + HINGE_CONN_JOG, 1), "B": _j1}

# --------------------------------------------------------------------------
# Rev A print case (FDM on the H2D: PETG, with PLA as the support interface,
# Albert 2026-11-04; matte PLA until then), decided with Albert
# 2026-10-19 (dip-3jm): each half is a tray (outer face, walls, board
# ledges, hinge knuckles) and a bezel (panel and cover pockets) on top of
# it. The hinge turns on 1.5 mm piano wire. Values marked "print" are
# choices for this print, not spec values; the spec still governs the CNC
# case.
#
# One print case (Albert, 2026-11-29, dip-3jm.43): printed frames screwed
# over the glass (dip-3jm.36), no leatherette recess, on the small pin hinge
# (dip-3jm.40). Every other variant (vinyl covers, the recess, the 11 mm
# barrel, ST-5A hinges, MJF and the first SLA) went with it; git has them.
# The barrel is as small as the 1.5 mm pins allow (PRINT_BARREL_DIAMETER),
# its axis as near the spine as the other half's knuckles allow
# (case.hinge_axis), so nothing of the hinge turns inside the spine face and
# the frames run out to it and take screws along the spine
# (FRAME_SCREW_SPINE_Y).
#
# Two processes print it (Albert, 2026-11-29, dip-3jm.44): "fdm", PETG on the
# H2D, or "sla", resin at JLC3DP, a rehearsal before a Form Studio 1.
# DYADINK_PROCESS chooses, read once here so everything derived agrees, and
# `mise run case:sla` sets it. A value that differs is written
# `<sla> if SLA else <fdm>` beside its reason. JLC3DP's resin rules, read
# 2026-11-28 (jlc3dp.com/help/article/3d-printing-design-guideline): +/-0.2
# mm within 100 mm and +/-0.3 % above; holes print up to 0.3 small; 0.2 mm
# between assembled parts and 0.5 between moving ones; over 1.5 mm of wall
# round fasteners; nothing thinner than 0.8 (their quote page); no part
# under 5 x 5 x 5 mm (9600 resin, read 2026-11-27).
PROCESS = os.environ.get("DYADINK_PROCESS", "fdm")
if PROCESS not in ("fdm", "sla"):
    raise ValueError(f"DYADINK_PROCESS is {PROCESS!r}: fdm or sla")
SLA = PROCESS == "sla"
# The flex clamp variant (2026-12-05, dip-3jm.39): the hinge flex kept
# working out of its connectors, so each tray's flex slot gets a floor at
# the flex's underside, just past the connector, and a strip of foam tape on
# top of the flex fills the gap to the bezel's flat underside, which presses
# it down. A rib under the bezel would put the bezel off the bed, so the foam
# fills the gap instead. DYADINK_FLEX_CLAMP=1 (`mise run case:clamp`)
# chooses it, with either process.
FLEX_CLAMP = os.environ.get("DYADINK_FLEX_CLAMP", "0") == "1"
# Compact FDM keeps the glass and boards, trades the inserts for direct
# pilots and moves the bezel screws inwards (dip-3jm.49).
COMPACT = os.environ.get("DYADINK_COMPACT", "0") == "1"
if COMPACT and SLA:
    raise ValueError("the compact case is FDM only")
SLA_TOLERANCE = (0.2, 100.0, 0.003)  # JLC3DP: mm up to this span, then this share of it
#
# Reworked 2026-11-03 (dip-3jm.17): the first print's 0.3 mm bezel floor
# barely printed, its snaps let go and the boards rattled. The print is for
# feel and firmware, so it may be thicker and longer (Albert). The tray's
# walls now stop at the board's back face and the bezel covers the whole
# outline on top of them, with a full floor under the panel. The board sits
# in a lip round its edge. Each half's bezel, board and panel go in
# together; M2 screws into heat-set inserts hold its fore-edge and the spine
# end of its top and bottom edges.
# --------------------------------------------------------------------------

# print: the H2D's 0.4 mm nozzle. A feature under one line wide, or a wall
# under two, prints ragged or not at all (dip-3jm.2).
PRINT_NOZZLE = 0.4
# The narrowest a wall, rib or ridge may be: two lines on the H2D.
PRINT_MIN_FEATURE = 2 * PRINT_NOZZLE

# No covering on the print (Albert, 2026-11-01, dip-3jm.11). The plastic
# outer face takes the covering's place at the stack's outer plane, so both
# floors are the 0.6 mm leather recess thicker and the halves lie level
# open flat. The cover window sits flush in a pocket in Half A's face.
# Both faces stand 0.1 past that plane, so a 0.7 mm glass window would
# still leave FLOOR_MIN of ledge under the display (Albert, 2026-11-02,
# dip-s5l.10). The pocket is now cut for the 0.3 mm window and
# PRINT_WINDOW_SHEET_TOL in whole layers, 0.4 mm (PRINT_WINDOW_POCKET), which
# leaves 0.7: over FLOOR_MIN, so the face stays where it is.
# sla: 0.4 further out, so every floor skin left under a pocket, FLOOR_MIN,
# is JLC3DP's 0.8 with nothing inside moved; each half is that much thicker.
PRINT_FACE_Z = -0.5 if SLA else -0.1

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
BEZEL_ARC_GAP = 0.4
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
# Heat-set inserts and screws (Albert's stock, 2026-11-03): M2 x 4 long,
# 3.5 OD. print: the hole is the usual 0.3 under the OD; print a test boss.
INSERT_LENGTH = 4.0
INSERT_OD = 3.5
INSERT_HOLE = 3.2
INSERT_HOLE_EXTRA = 0.5  # print: hole past the insert, for melt and the screw tip
# sla: resin cracks round a heat-set insert, so the bezel screws are M2 x 5
# self-tappers straight into a pilot as deep as the insert's hole (Albert,
# 2026-11-28), with JLC3DP's 1.5 mm of wall round it. 1.6, as the frames'
# pilots; resin holes print up to 0.3 small, so drill each to 1.6. The
# screws stay on the inserts' axes, so the outline is the FDM case's and
# 2.0 stands round each pilot.
SCREW_PILOT = 1.6
SCREW_HOLE = SCREW_PILOT if SLA or COMPACT else INSERT_HOLE
SCREW_LAYOUT_DIAMETER = SCREW_PILOT if COMPACT else INSERT_HOLE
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
# far from the spine: MEC-07's wall round the counterbore inside the 11 mm
# barrel's arc the bezel had until the small hinge. Half A's bottom one stands fore of the USB-C opening instead.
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
FLOOR_MIN = 0.8 if SLA else 0.4  # print: thinnest floor left under a pocket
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
# sla: one 0.2 mm groove is crisp in resin and leaves JLC3DP's 0.8 of floor.
BOARD_MARK = (1.0, 0.2) if SLA else (1.0, 0.4)

# Bezel
BEZEL_GAP = 0.2 if SLA else 0.1  # print: bezel edge to the inside of the wall; sla: JLC3DP assembled
# Every case (print and CNC) seats the same cover glass, so these hold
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
# (TEMPERED_COVER_TOL, TEMPERED_WINDOW_TOL). sla: glass can't be trimmed, so
# the pocket takes it printed as small as SLA_TOLERANCE allows, 0.35 on a
# cover's length, with 0.15 over.
PRINT_GLASS_GAP = 0.25 if SLA else COVER_GAP
FPC_FOLD_GAP = 0.5  # print: case to each FPC fold zone

# Frames (Albert, 2026-11-14, dip-3jm.36). Printed black frames lie over the glass, cover its edges, the panel's
# border and the FPC folds at the bottom, and hold it down, each on its own
# screws into the plastic. The two halves meet on the inner frames, so the
# hinge axis, the rims' meeting plane and everything set from them stand
# FRAME_THICKNESS higher.
FRAME_THICKNESS = 1.0
# print: each inner frame's spine edge stands this far in from the spine
# face. Flush, its corner caught the other half's knuckles as the book
# closed (Albert, 2026-12-05); back by this, they turn SWEEP_GAP plus about
# as much clear of it. The spine screws can't move in with it, their pilots
# held 0.8 from the glass pocket, so their countersinks keep 1.0 to the
# edge at the face, not MEC-07's 1.2 (Albert accepted, 2026-12-05).
# sla: none; its SWEEP_GAP is already 0.5, and JLC3DP's 0.8 wall round
# the spine countersinks leaves nothing to give.
FRAME_SPINE_SETBACK = 0.0 if SLA else 0.2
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
# PLACEHOLDER: the pilot for a thread-forming M2 in PETG; try it in a test piece and open it if the screw binds or the boss splits.
FRAME_SCREW_PILOT = 1.6
FRAME_SCREW_TIP = 0.3  # print: pilot past the screw's tip
# Lengths, head included as countersunk screws are measured: the inner
# frames' through the frame into the bezel, the front frame's through the
# frame and the floor into a boss.
FRAME_SCREW_LENGTH = 4.0
FRONT_SCREW_LENGTH = 5.0
# Each inner frame's ten screws stand on the middle line of the bezel's
# strip round the cover pocket (case.frame_screw_points), most near the
# corners, where the frames lift: one in each fore corner, where the
# six-screw frames lifted (Albert, 2026-11-25), and one near each spine
# corner, where the ten-screw frames lifted, their nearest screws 13 to 26
# mm off, and caught the other half's knuckles closing (Albert,
# 2026-12-05). Between them one in the top strip and one in the bottom,
# midway between the corner screws, and two along the fore-edge between
# the bezel screws (Albert, 2026-12-05: no more than covers the lifting).
FRAME_SCREW_END_X = 39.0
FRAME_SCREW_FORE_Y = (42.0, 91.0)
# Two along the spine strip, where the frames bulged and kept the
# book from closing (Albert, 2026-11-27), MEC-07's wall in from the spine
# face round the countersink (case.frame_screw_points). The strip is too
# narrow for MEC-07 both ways, so beside the glass's 0.4 mm ledge each pilot
# keeps two lines (0.8) towards the glass (Albert). Along it, as even as the
# end screws allow with each countersink 2 mm off the flex span; Albert to
# confirm.
FRAME_SCREW_SPINE_Y = (30.0, 85.0)
# y of the spine corners' screws, bottom then top, on the spine screws' line,
# as near each corner as the pilot's wall allows on either process
# (searched, 2026-12-05): past the cover pocket's end, clear of the bezel
# screws' counterbores, about 7 to 8 mm from the corner. On Half A's bottom
# the USB-C opening and the board's parts under the bezel push it to 16.8
# mm, still nearer than the 25.8 it had.
# The shorter top strip brings the bezel counterbore closer to both pilots.
_FRAME_TOP_Y = 121.6 if COMPACT else 122.3
FRAME_SCREW_SPINE_CORNER_Y = {"A": (11.5, _FRAME_TOP_Y), "B": (2.6, _FRAME_TOP_Y)}
# (x, y) of the fore corners' screws, top then bottom, as near each corner
# as MEC-07's wall allows round the countersink, to the frame's rounded
# corner and to the closure magnet's hole, on either process (searched,
# 2026-11-25): about 7 mm from the corner. Their own strips' middle lines
# put the countersink 0.3 from the edge.
FRAME_SCREW_CORNERS = ((72.3, 123.6), (72.0, -0.48)) if COMPACT else ((74.4, 123.72), (74.0, -0.72))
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
# Both outer faces take Albert's leatherette, 0.5 mm thick (2026-11-14),
# on the flat face, 0.5 mm proud (Albert, 2026-11-24): a recess curled the
# FDM trays off the bed, since the PETG face never bonds to the PLA support
# under it. The front frame and the mark stand on the face; the leatherette
# is cut round them, laid by hand (LEATHERETTE_REGISTRATION).
LEATHERETTE_THICKNESS = 0.5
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
# print: a little friction (Albert, 2026-12-10). Mid each run knuckle the
# bore closes to the wire's size for PIN_DRAG_BAND, so the pin drags there.
# Too stiff: run a 1.5 or 1.6 mm drill through. sla: none; resin holes print
# up to 0.3 small and resin cracks under a press.
PIN_BORE_DRAG = PIN_BORE_RUN if SLA else 1.5
PIN_DRAG_BAND = 2.0
PIN_DEPTH = 6.0  # print: how far each pin reaches into the middle knuckle
KNUCKLE_GAP = 0.5 if SLA else 0.4  # print: axial gap between knuckles; sla: JLC3DP moving
# 5.0, which leaves 1.65 mm round the run bore, four 0.4 mm lines (Albert,
# 2026-11-27).
PRINT_BARREL_DIAMETER = 5.0
# print: radial gap round the barrel where the other half's knuckles turn.
# sla: JLC3DP's 0.5 for moving parts. It moves the axis 0.2 further out from
# the spine (case.hinge_axis); the sweep still passes outside the spine face.
SWEEP_GAP = 0.5 if SLA else 0.3
FLEX_GAP = 0.5  # print: hinge flex to the slots and the knuckle ends
FLEX_SLOT_HEIGHT = 1.2  # print: spine wall slot, centred on the flex's height
# Flex clamp variant (FLEX_CLAMP): any 2 mm foam tape, cut to the flex's
# width and stuck to the bezel's underside over the slot. Between the flex
# and the bezel it squeezes to about 1.27 mm, a third, so it grips without
# a stack-up of print tolerance letting it go slack.
FLEX_CLAMP_FOAM = 2.0
# The floor's outer edge, where the flex turns out of the slot open flat,
# is rounded at least the flex's bend limit (HINGE_FLEX_MIN_BEND).
FLEX_CLAMP_EDGE_RADIUS = 0.5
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
# print: bore round the plunger's body, each side. Sand a plunger that sticks.
# sla: 0.2 too, under JLC3DP's 0.5 for moving parts: at 0.5 the page pair's
# bores stand 0.6 apart, under MEC-07, and a square plunger turns in its
# bore (2026-11-28).
PLUNGER_BORE_GAP = 0.2
PLUNGER_NOSE = (2.0, 1.2, 0.35)  # print: width along the wall, height, length
PLUNGER_FLANGE = (0.6, 1.0)  # print: beyond the body at the sides and below; thickness, 0.6 of it the taper
CAP_PROUD = 0.75  # print: tune on the print (ERG-05)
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
CAP_CHAMFER = 0.3  # round each cap's face, on the bed
# sla: the six plungers on one runner, since a page plunger (7.2 x 3.8 x
# 6.75) is under JLC3DP's 5 x 5 x 5 mm smallest part. Each hangs on a gate
# from the middle of its flange's lower edge, which sits hidden in the wall,
# so the nub left when it is cut off and sanded flush never shows. Gates 1.0
# across, past JLC3DP's 0.8 (as the old CNC case's cap sprue, 2026-11-27).
SPRUE_GATE = (1.0, 1.5)  # across, long
SPRUE_RAIL = 1.6  # square
SPRUE_PITCH = 10.0  # along the rail
BORE_MOUTH_CHAMFER = 0.3  # round each bore's mouth, as the case's bevels
# A shallow dish in the fore-edge round each page pair, so a thumb finds it:
# length along the wall, height, depth.
SCALLOP = (17.0, 3.7, 0.4)  # 3.7: inside the band between the face's bevel and the seam's line
# The switch is 1.35 tall (Panasonic datasheet; its STEP model agrees);
# the knob is taken at mid-height.
SWITCH_KNOB_HEIGHT = 1.35 / 2
# SW4, the pinhole reset (EVQP7J01P) in main's bottom edge (main place.toml).
RESET_X = 22.5 if REV_B else 23.6
RESET_HOLE = 1.5 if SLA else 1.2  # print; sla: holes print up to 0.3 small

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
USB_MASK_THICKNESS = 0.05  # maximum dry film on the exposed PCB edges only
# J2, Molex 104031-0811, card slot centred on the socket (main place.toml).
# Rev B: the card leaves through the fore wall at SD_FORE_Y, so there is no
# bottom-wall slot.
SD_CENTRE_X = None if REV_B else 66.3
SD_CARD_WIDTH = 11.0  # microSD
SD_SLOT_GAP = 0.3  # print
# Rev A FDM: side clearance for fine tweezer tips and a flared lower
# notch for a tip beneath the card. The outer face stays intact.
SD_JAW_GAP = 1.1  # each side of the card
SD_JAW_REACH = 2.5  # in from the board's edge
SD_TIP_WIDTH = 4.0
SD_TIP_FLARE = 0.6  # each side, over the outermost 1 mm
# SLA and CNC (dip-3jm.31): a notch under the middle of the card slot, through the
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
# breaks.
DISPLAY_GUIDE = (1.6, 1.2, 0.8)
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
# Espressif's WROOM-1U datasheet v1.8 Figure 10-2 has it. That is (6.0, 7.13)
# from the module's origin in its own frame, U1 then at (12.5, 20.4) turned
# 180; Rev B turns U1 to 90 at (12.75, 17.85) (main place.toml), which
# carries the offset to (-7.13, 6.0).
UFL_CENTRE = (12.75 - 7.13, 17.85 + 6.0) if REV_B else (6.5, 13.27)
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
# down to FLOOR_MIN.
CABLE_GROOVE_FLOOR = 1.0
# print: the top wall left outside the antenna cable's gutter.
ANTENNA_GUTTER_WALL = 2.0

# Parts that reach past the stack's 3.2 mm at their datasheet maximum: the
# floor under them is pocketed (MEC-11, decided with Albert 2026-10-20,
# dip-ayx). (board-view courtyard x0, x1, y0, y1; height max; source).
TALL_PARTS_REV_A = {
    "A": [((2.70, 22.30, 10.25, 30.33), 3.2 + 0.15, "U1, Espressif ESP32-S3-WROOM-1U v1.8 10.1: 3.2 +/- 0.15")],
    # Which way J4's plug enters is not drawn, so its pocket reaches 4 mm
    # beyond the courtyard both ways (half-b courtyard).
    "B": [((37.01, 42.99, 42.66 - 4.0, 48.75 + 4.0), 3.15 + 0.2, "J4, Megastar ZX-SH1.0-3PWT v2.0: 3.15 +/- 0.2")],
}
# Rev B (dip-lly.24): the courtyards on the Rev B boards (main.kicad_pcb U1,
# half-b.kicad_pcb J4, 2026-12-14). J4 turns 90 degrees into the cut edge's
# notch (dip-lly.2) and its plug enters from the notch, the fore side, so
# its pocket reaches 4 mm past the courtyard that way only.
TALL_PARTS_REV_B = {
    "A": [((2.62, 22.71, 8.08, 27.67), 3.2 + 0.15, "U1, Espressif ESP32-S3-WROOM-1U v1.8 10.1: 3.2 +/- 0.15")],
    "B": [((49.49 - 4.0, 55.58, 36.42, 43.41), 3.15 + 0.2, "J4, Megastar ZX-SH1.0-4PWT v2.0: 3.15 +/- 0.2")],
}
TALL_PARTS = TALL_PARTS_REV_B if REV_B else TALL_PARTS_REV_A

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
HALL_SENSOR_XY = (66.735, 67.465) if REV_B else (68.0, 70.0)  # main place.toml, U8; Half A's local frame is the board view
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
PRINT_TRIGGER_MAGNET = (6.0, 4.0)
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
# The mark, debossed in Half B's back, centred low on it. The back's
# leatherette is cut round it with this much gap.
MARK_TEXT = "dyad.ink"
MARK_SIZE = 7.0  # font size: the smallest whose strokes all print a line wide
MARK_DEPTH = 0.4  # two layers
MARK_CENTRE = (40.0, 14.0)
MARK_LEATHERETTE_GAP = 1.5

# print: the leatherette's rim (Albert, 2026-11-30), printed apart and glued
# on to each outer face's flat round its edge: a body LEATHERETTE_RIM_WIDTH
# less LEATHERETTE_RIM_LAP wide on the face, and a lip LEATHERETTE_RIM_LAP
# wide over the leatherette's cut edge, so it never shows. The lip stands
# off the face by the leatherette and its tape (MEC-11). The front frame's
# opening and the mark's keep their registration gap, with no rim.
LEATHERETTE_RIM_WIDTH = 2.0  # as the old printed border and MEC-21's
LEATHERETTE_RIM_LAP = 1.0
LEATHERETTE_RIM_LIP = 0.4  # two layers
LEATHERETTE_TAPE = 0.1
# print: the leatherette is laid by hand: its openings stand this far round
# what they clear, and its edge this far short of the rim's body, under the
# lip, so laid this far off true it neither meets the body nor shows.
LEATHERETTE_REGISTRATION = 0.3
LEATHERETTE_EDGE_INSET = LEATHERETTE_RIM_WIDTH - LEATHERETTE_RIM_LAP + LEATHERETTE_REGISTRATION
# print: the leatherette wrap (Albert, 2026-12-05): front and back in one
# piece, joined by a tab across the spine over the open flex span, which
# covers the hinge flex closed. The tab is cut taut over the flex closed,
# with no slack (2026-12-12): position is taken up when it is glued.
# print: an inner frame's play on its screws, which its opening allows for.
FRAME_PLAY = 0.3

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
# M2 CNC case (dip-s5l.19), built in cnc_case.py as a direct port of the
# three-part print case to 6061-T6 at JLCCNC (MEC-01): per half the print's
# tray, bezel and inner frame, and Half A's front frame (Albert, 2026-11-30:
# the three-part print "works perfectly"; dip-s5l.18's two-part build had
# merged the bezel into the frame). The print's geometry is the default and
# its numbers are used where they hold; values marked "cnc" are what metal
# changes, CNC_ prefixed, each with its reason.
# --------------------------------------------------------------------------

# PHY-01: 78.8 x 129.9 per half. The width is the spine face to the fore
# face. The length is the print's cavity, the half's 118 with the measured
# cell's 0.5 (CELL_WALL_POCKET) and the plug's PLUG_ROOM, MEC-07's walls at
# its ends, and the end walls CNC_END_WALL thick, which hold a tapped M1.6
# with MEC-07 round it (PHY-01, MEC-08).
CNC_HALF_WIDTH = 78.8
CNC_HALF_LENGTH = HALF_LENGTH + CELL_WALL_POCKET + PLUG_ROOM  # the cavity and a MEC-07 wall at each end
CNC_END_WALL = 4.4
# JLCCNC's CNC machining design guideline (read 2026-11-01): the smallest
# inside corner radius is depth / 10 + 0.5, and R0.5 is possible down to
# 3 mm deep. Metal walls: 0.8 mm recommended, 0.5 the absolute minimum.
CNC_RADIUS_SHALLOW = 0.5
CNC_MIN_WEB = 0.5
CNC_WEB = 0.8
# cnc: the cutter for every cut from the tray's top, 4.6 mm deep at most
# (the walls' top to the display's face, 0.96 by the rule).
CNC_RADIUS_DEEP = 1.2
# MEC-11 asks a 2 to 3 mm border; MEC-21 makes the fore-edge's the same,
# the 1.0 mm chamfer (FACE_CHAMFER) and a 1.0 mm brushed flat.
LEATHER_BORDER = 2.0
MEC11_TALL_PART_FLOOR = 0.8  # MEC-11: floor left under the module and J4
# cnc (PHY-02, Albert, 2026-11-30, dip-s5l.19): three metal parts with a
# floor under the panel make the book 19.8 mm, so the bezel is open under
# the panel, whose back is taped to the board inside the bezel's pocket
# walls, and the cover's pocket moves from the bezel into the inner frame's
# underside, a seat as wide as the glass under a lap over its border, as the
# two-part case had it. The bezel is the panel's height, its top level with
# the thickest panel's front, and the cover lies on it, taped to the lap.
# Both tapes are the thin transfer tape the panels use.
CNC_PANEL_TAPE = 0.1
CNC_COVER_TAPE = 0.1
# PLACEHOLDER: how far J1's upper shell-leg joints stand proud of the board's back face, under the panel's glass; unmeasured, so taken as CNC_PANEL_TAPE, the most the panel's tape leaves them. Measure a board.
USB_LEG_PROUD = 0.1
# cnc: between metal parts that slide past each other: the bezel's and the
# inner frame's spine faces to the stop feet, which stand beside them above
# the tray's walls. The print's meet at zero.
CNC_FRAME_GAP = 0.1
# MEC-17: the skin of the inner frame over each closure magnet, inside its
# 0.3 to 0.5. The print's pockets open at the rim (a skin printed as a
# ragged bridge, dip-3jm.2); metal takes MEC-17's skin.
CNC_MAGNET_SKIN = 0.4
# cnc: every screw is a countersunk M1.6 into a tapped hole (MEC-08: no
# self-tappers or inserts in aluminium). The bezel's five go where the
# print's heat-set inserts are, into the tray; the inner frame's ten where
# the print's pilots are, into the bezel. An M2 does not fit PHY-01's fore
# wall with MEC-07 round its thread. ISO 7046 M1.6: head 3.0 across, 0.96
# high, so FRAME_THICKNESS seats it flush. Verify the head against the
# screws bought.
CNC_SCREW_THREAD = 1.6
CNC_SCREW_HEAD = 3.0
CNC_SCREW_HEAD_HEIGHT = 0.96
CNC_COUNTERSINK = CNC_SCREW_HEAD + 0.2  # as the print's, so the head sits flush
CNC_SCREW_CLEARANCE = 1.8  # M1.6 close fit
CNC_SCREW_TAP_DRILL = 1.25  # M1.6 coarse
CNC_SCREW_TAP_BEYOND = 0.5  # cnc: thread past the screw's tip
# Lengths, head included as countersunk screws are measured: the bezel's
# through the 2.0 mm bezel into the tray's walls, 3.0 of thread; the inner
# frame's through the frame into the bezel, tapped through it, stopping
# 1.0 short of its underside, under which lie the tray's walls and, along
# the spine, the board: 1.0 of thread, about three turns. M1.6 countersunk
# is stocked in 2 and 3 mm, not 2.5 (RS, Westfield, Zoro, searched
# 2026-11-30), and a relief under an x 3's tip doesn't fit the walls, so
# x 2 (Albert, 2026-11-30).
CNC_BEZEL_SCREW_LENGTH = 5.0
CNC_FRAME_SCREW_LENGTH = 2.0
# cnc: y of the inner frame's two fore-edge screws. The print's 42 would
# break into the L-PREV bore's upper half, which lies in the bezel here
# (cnc_case.CAP_Z), so it moves below the page pair, MEC-07 off its bore.
CNC_FRAME_SCREW_FORE_Y = (38.0, 91.0)
# cnc: the rest of the inner frame's screws as the print had them before
# its spine corners took screws (2026-12-05); not yet ported (dip-s5l).
CNC_FRAME_SCREW_TOP_X = (13.0, 45.0)
CNC_FRAME_SCREW_BOTTOM_X = {"A": (25.5, 45.0), "B": (13.0, 45.0)}
CNC_FRAME_SCREW_SPINE_Y = (30.0, 85.0)
# cnc: the front frame round the cover window, as the print's (MEC-13):
# FRONT_FRAME_THICKNESS proud of Half A's face, lapping the window glass.
# Four countersunk M1.6 x 5 from outside at FRONT_FRAME_SCREWS, tapped into
# bosses from the tray's floor, blind CNC_FRONT_TAP_TOP_GAP under each boss's
# top. The leather recess leaves a flat island under it, so the covering
# butts its edge.
CNC_FRONT_SCREW_LENGTH = 5.0
CNC_FRONT_TAP_TOP_GAP = 0.5
# cnc: the cover window, bare 0.3 mm tempered glass (Albert, 2026-11-25),
# bonded flush on thin double-sided tape (MEC-13), so its pocket is 0.4 deep
# and the ledge over the display 0.6, past JLCCNC's 0.5.
CNC_WINDOW_TAPE = 0.1
CNC_WINDOW_POCKET = PRINT_WINDOW_SHEET + CNC_WINDOW_TAPE
CNC_FPC_FLOOR_Z = 1.15  # cnc: display FPC pocket's floor, 0.55 over the recess

# Hinge (MEC-04, MEC-15): the print's small pin hinge in metal. A hardened
# steel dowel, ISO 8734, through each end, pressed into the owning half's end
# and middle knuckles and running in the other half's knuckle between them.
# (diameter, length): the pin reaches through the end knuckle and the other
# half's into the middle knuckle, CNC_KNUCKLE_END a knuckle as the print's.
CNC_PIN = (1.5, 16.0)
CNC_KNUCKLE_END = 3.5  # the print's knuckle, the cartridge layout's half length
# PLACEHOLDER: the press bore for the dowel in the owning half; its fit and tolerance go on the MEC-02 drawing.
CNC_PIN_BORE_PRESS = 1.5
# PLACEHOLDER: the running bore in the other half; its fit and tolerance go on the MEC-02 drawing.
CNC_PIN_BORE_RUN = 1.55
CNC_KNUCKLE_GAP = 0.2  # cnc: axial, between knuckles
CNC_SWEEP_GAP = 0.3  # cnc: round the barrel where the other half's knuckles turn, the print's
# cnc: the hinge axis stands this far above the rim, so the closed rims part
# 0.2 at the spine and meet first at the fore-edge, where the magnets pull.
# At 0 the rims would meet flat, and any excess at a rim's spine corner,
# 2.3 mm from the axis, would hold the fore-edge open 35 times as far: 0.05
# of machining or board tolerance there holds it 1.8 mm open, as the print's
# bezels did (dip-3jm.23). 0.1 takes 0.2 of excess between the halves
# (Albert accepted it, 2026-11-30).
CNC_HINGE_RAISE = 0.1
# cnc: the flex is thin, so its cutout is smaller than the print's (Albert,
# 2026-11-25): the gap to each knuckle end, and the spine wall's slot below it.
CNC_FLEX_GAP = 0.5  # per end, including the wrap registration allowance
CNC_WRAP_RUN = 20.0  # trial free length between x=0 exits, measured on the sheet mid-plane
CNC_FLEX_SLOT_BELOW = 0.3
# cnc: the hinge flex for this case: its worst path (cnc_case.flex_path),
# 21.6 mm, and HINGE_FLEX_SLACK, as the two-part case's. Open flat its spare
# loops up between the spine faces, under the bezels.
CNC_HINGE_FLEX_LENGTH = 22.6
# Rev B's flex (dip-lly.11, 30 ways, dip-lly.7): one board per case, at each
# case's Rev A length. The connectors move down, but the flex's path across
# the spine (hinge_flex_run, the half's thickness, the axis) is Rev A's, so
# the lengths carry over until the Rev B case says otherwise (test_revb.py).
REV_B_HINGE_FLEX_LENGTHS = (CNC_HINGE_FLEX_LENGTH, PRINT_HINGE_FLEX_LENGTH)

# Board support: the print's lip and ledges (BOARD_LIP_GAP, LEDGE_REACH),
# clear of the keep-outs with JLCCNC's cutter round every notch.
CNC_PAD_SLIVER = 0.3  # cnc: no ledge narrower than twice this, JLCCNC's 0.5 minimum and more
# Buttons: the print's plungers, in JLC3DP resin on a sprue (Albert,
# 2026-11-29). The board drops straight in, so the nose needs no swing gap.
CNC_PLUNGER_GAP = 0.15
CNC_PLUNGER_NOSE = (2.0, 1.2, 0.5)
CNC_CAP_PROUD = 0.6
# cnc: the antenna (MEC-03, dip-s5l.6), its spine end and lower long edge.
# X keeps it 10 mm clear of MENU's bore (MCU-03); Y keeps it inside the
# leather recess.
CNC_ANTENNA_X0 = 14.5
CNC_ANTENNA_Y0 = 112.9
CNC_ANTENNA_NOTCH = (3.0, 3.0)  # cnc: width and reach, for the cable to bend up out of the opening
# cnc: Half B's cell. Ribs locate it on the two sides the walls don't, where
# the print's ledges did: JLCCNC's cutter round the cell's keep-out leaves
# none. The floor is let down between the board's cut edge and the cell for
# its leads, splices and tails (print: dip-3jm.22), as far as JLCCNC's
# minimum allows.
CNC_CELL_GUIDE_GAP = 0.3
CNC_CELL_GUIDE_WIDTH = 1.0
CNC_CELL_GUIDE_TOP = 3.0
CNC_CELL_RECESS_Z = 1.1
# cnc: the trigger magnet for U8: one 5 x 2 N52 disc, as docs/schematic.md
# sizes it. The closed gap (cnc_case.hall_gap, 8.23 mm) is inside its 7.5 to
# 8.3, and the disc gives 2.18 times U8's trip field there, past the print's
# PRINT_HALL_MARGIN (case.hall_field).
CNC_TRIGGER_MAGNET = TRIGGER_MAGNET
