# Reference model

A parametric model of the dyad.ink envelope, written in build123d. This model exists so that KiCad and Fusion work from the same numbers, and so those numbers are asserted by tests. It also builds the Rev A print case (below), an FDM case round the boards as ordered, and is where the M2 CNC case is built (decided 2026-10-30, dip-ydb), the print case ported to aluminium: Fusion imports its STEP only for the brushed finish, the MEC-02 drawing and the JLCCNC order (dip-s5l).

## Outputs

| File | Consumer |
|---|---|
| `mechanical/exports/envelope.step` | Import into Fusion as a reference body |
| `mechanical/exports/board-main.dxf` | KiCad board outline, Half A, with keep-out under the cover display |
| `mechanical/exports/board-half-b.dxf` | KiCad board outline, Half B |
| `mechanical/exports/board-main-revb.dxf`, `board-half-b-revb.dxf` | The same for Rev B (below) |
| `mechanical/exports/envelope.stl` | Print on the H2D for a proportions check |
| `mechanical/exports/hinge-flex-<length>.dxf` | The hinge flex laid flat: the model's three, and the print case's 27 |

## Build

```sh
mise run model       # rewrite the four exports
mise run test:mech   # the tests, as CI runs them
```

The exports are checked in. `tests/test_exports.py` fails when they no longer match `params.py`, so change a number, run `mise run model`, and commit both. The build is deterministic: an unchanged model leaves the files byte for byte unchanged.

| File | What |
|---|---|
| `params.py` | Every number, each citing its requirement ID or panel table row |
| `model.py` | The solids and board outlines, built from `params.py` |
| `build.py` | Writes the exports |
| `tests/` | The spec, asserted |

## Rev B

`DYADINK_REV=B` builds Rev B's halves and boards (dip-lly); A, the default, is Rev A's, which both cases are built round. `mise run model` writes both revisions' board DXFs, and `scripts/check.sh` runs the tests that hold for both with Rev B's own (`tests/test_revb.py`). `case.py` refuses Rev B: Rev B's case is not built yet.

- **Halves:** PHY-01 77.6 x 119.3 (Albert, 2026-12-11, dip-lly.5): from the panel, the spine face 5.05, the fore face 10.15, each end face 7.0. The model's half is the MEC-07 box inside the CNC case's 4.4 mm end walls and its 3.8 mm magnet strip, 73.77 x 112.93; the boards keep Rev A's 1.7 inset, 70.37 x 109.53.
- **J1 (USB-C):** C3020051's notch, 10.20 x 4.95 (dip-lly.8), at x 64.78 between the FPC notch and the fore edge: under the turned module its pads had 0.70 to route through (Albert, 2026-12-12). The microSD (J2) turns 90 degrees above it, its card through the fore wall centred 20.2 up (`SD_FORE_Y`).
- **Half-b:** cut 43.89 up for the cell, which moves down with the top wall (dip-lly.2); the FH34D hinge connectors sit at y 34.4 (J1) and 36.9 (J6), giving a 2.5 mm jog on the 16.5 mm wide flex (dip-lly.25).
- **Placement:** `place.toml` holds Rev B's layout since 2026-12-12 (`params.PLACE_REV`), so the tests that hold a board's placement to the model run in Rev B. `board_parts.json` stays Rev A's, read from the boards as ordered: `mise run case:parts` would now read Rev B's.
- **J4:** its plug lies in a 5.5 x 8.0 notch in half-b's cut edge, its lead end 30 from the spine where the cell's leads leave, J4 0.5 back from the notch's end facing the fore edge, so the plug heads for the spine (dip-lly.2).
- **Hinge flex path:** `KEEPOUT_HINGE_FLEX` keeps parts off the flex's way in, from the spine edge to J6 and J1, across its 16.5 and FPC_CLEARANCE either side (dip-lly.16).
- **Case work** The board outlines, placement constraints and hinge flex outlines are in the model. The [wire-spine study](sketch_wire_spine.py) remains available for reference. The Rev B decision in dip-lly.17 carries forward the field build’s single flex, foam clamp and leatherette bridge. A complete Rev B enclosure remains open.
- **Decided 2026-12-12 (Albert):** the cover display moves down to a 26.9 mm strip, so its top stays MCU-03's 10 mm from the antenna edge (dip-lly.22); the case's bottom end wall is pocketed 2.0 behind the panel FPC folds, leaving MEC-07 at the outer face (`FPC_FOLD_WALL_POCKET`, dip-lly.23); the bottom wall round USB-C thins to 2.0 so J1's face meets the outer face (`USB_FACE_REACH`, dip-lly.8). The two walls are for Rev B's case to cut.

## Rev A print case

Assembly: `docs/print-case-assembly.md`.

Decided with Albert 2026-10-19 (dip-3jm): a printed case for the H2D, matte PLA at first and PETG from the third print (PLA as the support interface), built here in `case.py` rather than in Fusion, so it fits the Rev A boards as ordered and its fit is asserted by `tests/test_case.py`. It is extra to the JLC3DP fit check (MEC-09), not a replacement.

```sh
mise run case         # STLs, cover and leatherette DXFs and case-closed.step into mechanical/exports/case (not committed)
mise run case:parts   # after a board changes: re-read part heights into board_parts.json
mise run figures      # redraw case-stack, case-plan and sandwich in docs/figures from the model
```

The 9 December Rev A field build (`6748918`) uses a free-running pin hinge, ten heat-set inserts, printed frames over the glass, a foam clamp and a one-piece leatherette wrap. The printed tray retains the local component clearance from the field board even though the later board export omits that component. See the [assembly guide](../../docs/print-case-assembly.md) for H2D settings, the one-piece wrap and its matching rims.

Each half is a **tray** (outer face, walls up to the board's back face, the lip and ledges the board sits in, inserts, knuckles, stop feet), a **bezel** on top of it and an **inner frame** on the bezel, the whole outline wide (panel, cover and closure magnet pockets on a 1.0 mm floor). Reworked after the first print, whose 0.3 mm bezel floor barely printed, whose snaps let go and whose boards rattled (dip-3jm.17), and again after the second, which had no room for the antenna's plug and cable (dip-3jm.19), whose boards were hard to place and keep in place (dip-3jm.20), whose bezels lifted at the spine end (dip-3jm.21), and which had no room for the cell's plug and leads (dip-3jm.22). The print is for feel and firmware, so it is thicker and longer than the spec's half where that helps.

The boards have no holes, so they are clamped: each sits in a lip 0.2 mm off its outline at board height, on ledges level with its component face, taped to the bezel's floor, which lands on the walls (no preload since dip-3jm.23). The bezel, board and panel go in together: the panel's tails join the board to the panel through the bezel's floor, so they can't go in one at a time. Nothing of the small hinge turns inside the spine face, so the sandwich drops straight in; five M2 screws into heat-set inserts in the tray hold it, three through its fore band and one at the spine end of each of the top and bottom walls, and the inner frame's spine screws hold its spine edge. `board_parts.json` holds every part's box from the boards' STEP, so the lip, ledges and floor pockets keep clear of real parts, and each part's keep-out reaches fore by the way it swings in (`case.swing_shift`).

| Piece | Prints | Notes |
|---|---|---|
| `tray-a.stl`, `tray-b.stl` | Outer face down | On 1.5 mm piano wire pins, the trays to print (Albert, 2026-11-19). Support under the outside of the barrel, and in Half A's window pocket. Five heat-set inserts: three in the fore-edge, one at the spine end of the top and of the bottom wall |
| `bezel-a.stl`, `bezel-b.stl` | Floor down | 1.0 mm floor; 0.2 mm layers are fine |
| `frame-a.stl`, `frame-b.stl`, `frame-front.stl` | Face down | The inner frames and the front frame, so each countersink opens downwards. No support |
| `button-page.stl` (four), `button-top.stl` (two) | Standing on the cap | The button plungers. No support |
| `jig-1-strip.stl` to `jig-4-window-width.stl` | Hook up | Scoring bars, one per cut of the clear sheet: the hook catches the sheet's edge and the piece is the bar's width (dip-3wu) |
| `jig-5-display.stl` | Face down, legs up | Places the cover display on its double-sided pads, on the sandwich: registered on the board's fore, top and spine edges, its window `DISPLAY_GAP` off the glass as the floor's guides are, so the display is stuck down where they expect it. Its plate stands 2.3 mm off the board, over every part 2.0 mm or lower, and opens round the ESP32 module and the FPC's fold (Albert, 2026-11-25: two displays lost to torn ribbons while the loose display rode on them) |
| `inner-cover.dxf` | Cut two | MEC-23's tempered glass, 65 x 117, or 0.6 mm picture-frame acrylic scored and snapped to it |
| `cover-window.dxf` | Cut one | The same glass or sheet, 50 x 75, in a pocket in Half A's face |
| `leatherette-wrap.dxf` | Cut one | 0.5 mm leatherette with a 13.5 mm wide tab and 26.3 mm free between the spine edges, allowing 1 mm of slack when closed. Tape the faces only. |
| `rim-a-wrap.stl`, `rim-b-wrap.stl` | Visible face down, no support | The rims open where the tab crosses the spine. Glue the 1 mm body to each flat face and leave the 1 mm lip free over the wrap. |

Bench parts: 1.5 mm piano wire for two 16.5 mm pins; four 5 x 2 mm closure magnets; two 6 x 2 mm N52 trigger magnets, stacked; ten M2 x 4 mm heat-set inserts, 3.5 mm OD, and ten M2 x 5 screws, socket or pan head; twenty M2 x 4 countersunk self-tappers for the inner frames and four M2 x 5 for the front frame; the 27 mm hinge flex.

How it departs from the spec, on purpose:

- **Cover glass.** One set, two panel covers and the window, fits this case and the CNC case (MEC-23). `model.cover_glass()` and `model.window_glass()` are the outlines, 0.7 mm with R0.5 corners; each case cuts its pockets COVER_GAP round them. The print's pockets stay square, so a square-cut acrylic sheet fits too. The printed frame's opening, `model.cover_glass_opening()`, hides the panel's ledge, LED strip and light-guide edges at every worst-case shift, and lies inside the active area so the grey band round it never shows (SUN-01, 2026-11-24) (dip-s5l.10).
- **No leather recess.** The outer face takes the covering's recess and stands 0.1 mm past it (Albert, 2026-11-01), and the leatherette lies on it (see Frames), so each floor is 0.7 mm thicker and the halves lie level open flat. The cover window sits in a 0.6 mm pocket, the 0.4 mm glass and 0.2 for its tolerance in whole 0.2 mm layers, so it sits 0.2 below the face, never proud, leaving a 0.5 mm ledge under the display, over the 0.4 minimum, so the face did not move out for it; the ledge overhangs the pocket, so it prints on support (dip-3jm.11, dip-s5l.10).
- **Thicker.** The bezel's floor is 1.0 mm, five layers, in place of the stack's 0.3 mm clearance, so the panel and the rim stand 0.7 mm higher: 9.4 mm a half, face to rim. The hinge axis stands 0.6 mm above the rim (dip-3jm.23), so the closed rims part by 1.2 mm: the bezels' spine corners meet first, 5.9 mm from the axis, so anything a bezel stands proud there props the fore-edge open 14 times as far, and the reprint's bezels stood up to 1.3 mm proud there together, which held the fore-edge 11.5 mm open at 0.3. That print's crush ribs pushed the boards off position, so once they had gone the gap came down to 0.6 mm (2026-11-19); that print did not close either, and Albert brought it back (2026-11-20). Its rise was not measured. 22.0 closed with the inner frames, before the leatherette (PHY-02 asks 17.5). The board and everything under it keep the stack's heights. The closed gap from the trigger magnet to U8 opens from 8.2 to 10.8 mm, past the schematic's 7.5 to 8.3, so the print is held to the field instead: two stacked 5 x 2 discs give 8.4 mT on axis, 1.76 times U8's 4.8 mT trip point (`case.hall_field`, the datasheet's Eq. 2 that the schematic uses).
- **Bezel on the walls.** The tray's walls stop at the board's back face and the bezel sits on them, out to the outer faces, so its edges are 5 to 9 mm of solid instead of a frame inside 1.2 mm walls. Its floor closes the top of the round button bores. Over the USB-C receptacle's four through-hole shell legs, the only such joints on either board, the floor is let in 0.6 mm in a slot each side of the opening, so their solder can't hold that corner of the bezel up (dip-3jm.30).
- **A lip round the board.** At board height the tray is solid out to the walls from 0.2 mm off the board's bounding box, clear of the keep-outs. The keep-outs leave little of it on Half A's bottom edge (USB-C, reset, microSD, the FPC folds), its spine edge along U1 and its top edge (the antenna cable), and Half B's top edge (the cell cut-out); the lip on the other edges and the tape to the bezel place it there. No ledge stands under the FPC notch's inner edge, between the panel's two tails, nor beside Half A's reset switch: what the keep-outs left there was a peg and a fin under two lines wide, 3.2 mm tall. Half A's bottom insert stands 1.2 mm from the reset pinhole, which crosses the wall at its height.
- **Nothing grips the board's edge** (dip-3jm.20). Crush ribs on the walls stood 0.15 mm into the board's outline so it would click in. On the bench they were too tight and pushed the boards off position (Albert, 2026-11-13), so they are gone: the lip stands 0.2 mm off the board all round and a test holds the tray to that. Before it goes in, each board is taped to the underside of its bezel's floor, so the sandwich is one rigid piece: a 1.0 mm wide, 0.4 mm deep groove there, two layers so first-layer squish can't close it, traces the board's outline to show where it goes, and thin transfer tape on the flat floor along the board's fore, top and bottom margins holds it, so the tape lifts nothing (dip-3jm.23). Guides that stood below the floor were ruled out: the bezel prints floor down.
- **Screws.** Five M2 x 5 per half into M2 x 4 inserts with MEC-07's wall all round, heads in a 4.4 mm counterbore below the rim. Three go through the bezel's fore band, at y 13, 72 and 110, the end ones as close to the closure magnets as their clearance allows, since the magnets pull the bezel's fore corners up (dip-3jm.23); the fore-edge stands out to 79.7 so the inserts in the tray and the counterbores in the bezel both keep that wall. Screws on the fore-edge alone let the bezel lift at the spine end (dip-3jm.21), so one more goes in at the spine end of the top and of the bottom wall, 6.5 mm from the spine, and both walls stand out 5 mm to take them: the case runs from y -5.0 to 128.5. Half A's bottom one stands just fore of the USB-C opening; every insert on Half A is over 10 mm from the antenna (MCU-03).
- **Half A's bottom wall runs straight** (dip-3jm.27). The USB-C plug enters a 12.55 x 6.7 mm pocket through the full wall, USB-IF's largest overmould (12.35 x 6.5) with 0.1 mm round it (0.2 was just too big, 2026-11-25), its ends full round since 2026-11-25 so less of the board shows, its mouth flared at 45 degrees and its lower edge in the face's bevel; the card slot runs through, with a 3 mm notch under its middle for a tweezer tip under the card (dip-3jm.31): a T in the end face, nothing on the outer face. The reset pinhole runs through the full wall.
- **Finish** (dip-3jm.31). 45 degree chamfers on the fore, top and bottom edges: 1.0 mm round each outer face, the fore-edge too (MEC-20 since 2026-11-14: a 1.5 mm one there met the rest awkwardly on the end edges), 0.5 mm round each rim, and 0.4 mm each side of the tray-bezel joint, so it reads as a V shadow line rather than a step. The spine edge is the hinge's: rim and seam bevels stop where the bezel's arc starts, and each outer face's spine edge, where it meets the stop feet, is rounded 1.0 mm. Each knuckle's ends are chamfered 0.3 mm, the reset pinhole has a 2.4 mm countersink, and `dyad.ink` is debossed 0.4 mm in Half B's back, 7 mm high so every stroke prints at least a line wide, mirrored in plan so it reads from outside, with the back's leatherette cut round it.
- **Rounded outer corners.** The fore corners are rounded 7.7 mm at the bottom and 8.2 at the top: as large as keeps MEC-07's wall round the cavity's corners.
- **Antenna cable** (dip-3jm.19). The plug, mated on U1's U.FL, stands 2.5 mm off the module and reaches 4 mm from the receptacle's axis (Hirose U.FL catalogue p2, U.FL-LP-068); the floor is pocketed under that reach, and fore by the way it swings in. The 1.13 mm cable (Kyocera AVX W3 datasheet) leaves the pocket in a stub let into the floor down to its 0.4 mm minimum, under U1's can, then runs in a groove 0.7 mm deep that leaves 1.0 mm of floor: up the spine wall past U1, stepping inboard of the spine ledge in the flex span, up to a bay in the top spine corner, then to the antenna's spine end. The whole channel was 0.4 mm of floor at first, for 95 mm along the spine, and Half A's floor snapped along it with the hinges in (Albert, 2026-11-19, dip-3jm.38); nothing hangs within 1.7 mm of the cable in the groove. Behind the antenna a gutter, 10 mm wide, cut into the top wall on the full floor, takes the cable as it leaves the antenna's top edge and the spare length. The route to the antenna's spine end is about 119 mm, so the shortest cable (146 mm) reaches an exit anywhere in the half of the antenna nearer the spine; the datasheet doesn't give where on its edge the cable leaves. The ledges give way along the channel past U1 and in the corner bay.
- **Room for the cell's plug** (dip-3jm.22). Seated in J4, the plug and its wire bend reach 5 mm past half-b's cut-out edge (Albert, measured on the second print, 2026-11-04; 3 mm, his first estimate, was too little), where the cell lay. Both halves' cavities are 5 mm longer at the top, and the cell moves up with the top wall. Between the cut edge and the cell, from J4 and the leads' exit to the cell's far side, the floor is let down to its 0.4 mm minimum for the leads, splices and tails, and J4's pocket, where the plug lies, goes down as far, so the leads run between them on the flat. The ledge under the cut edge stops flush with the recess's wall: it hung 0.25 mm over it. The leads leave the PCM end on the cell's fore side and run along the cut edge to J4, so no ledge stands under the cut edge from J4 to the inner corner, nor under the board's inner edge for 2.5 mm past the PCM end (Albert's sketch); the ledge along the cell carries on beyond.
- **Hinge on pins** (since 2026-11-19; the ST-5A hinges' torque was too much for the plastic, dip-3jm.37). Nothing holds the book at an angle: the closure magnets keep it shut and the stop feet set it flat. Three knuckles at each end as in MEC-04, a pin through each end, pressed into the owning half (1.4 mm bore; drill to 1.5 if tight) and running in the other (1.7 mm). The middle knuckle (`MIDDLE_KNUCKLE_HALF`, A first) stops short of the flex span: the other half's flex enters the knuckle at every angle from 0 to 180 degrees, so a closed tube there would cut it. Stop feet under the barrel meet on the axis plane at 180 degrees (dip-ctw); the rims stop it at 0. The feet run up to the barrel, so no support is trapped under it (dip-3jm.9), and stop short across the flex span (y 34.65 to 48.75), as the old CNC case's did: open flat the 25 mm flex's spare looped about 5.2 mm down between the spine walls, and feet meeting under it pinched it (dip-3jm.39, 2026-11-20). The leatherette is cut round the gap.
- **Buttons are plungers in bores** (dip-3jm.16), as the old CNC case had them (dip-s5l.5). The wall round each switch is solid back to the board, with a bore through it; a separate printed plunger rides in it, 0.2 mm clear. Its cap stands 0.75 mm proud, elongated for the page pairs (6.0 x 2.6 mm) and square for MENU and SELECT (4.0 wide x 3.2 high, 0.3 corners, ERG-03), as big as the walls allow (dip-3jm.31): they were round, 3.2 mm, until the round plunger turned in its bore and its nose, off its axis, swung off the knob, so they pressed worse than the page pair (Albert, 2026-11-25). Neither shape can turn now. The page pair's bores keep 1.2 mm between them, and each cap sits 1.1 mm below its switch, midway between the face's bevel and the seam's line, its nose stepping up to the knob. Each cap's face and each bore's mouth is chamfered 0.3 mm, and a 0.4 mm dish in the fore-edge round each page pair lets a thumb find it without looking. Inside, a flange stops it falling out, its outward face a 45 degree taper that seats in the bore's mouth, and a 2 x 1.2 mm nose meets the knob 0.3 mm off, under the board's edge, so the flange never reaches the board when pressed. Fully pressed (0.3 plus the switch's 0.2), the cap still stands 0.25 proud. The 0.3 covers the knob's swing as the sandwich goes in. The top wall's plungers are 5.7 mm longer, through the thicker wall. Plungers print standing on their caps. The first print's nubs on wall tongues spanned 4 to 5 mm of air.
- **Bigger than the half.** 79.7 x 133.5 against the half's 75 x 118: the fore-edge for the inserts, the top for the cell's plug, with 1.2 mm behind the cell's pocket in the top wall, and the top and bottom walls for the spine-end inserts. A 0.4 mm skin round each closure magnet broke on an earlier print (dip-3jm.13), so every pocket and insert keeps MEC-07's 1.2 mm. The trigger magnet's boss wall is 1.2 mm too.
- **Closure magnets** are 5 x 2 mm only, in the bezel's fore-edge corners, each with 1.2 mm of wall all round. The fore-edge screws hold the bezel down against their pull. 6 and 8 mm (MEC-18) do not fit beside a centred panel. The pockets open at the rim, because a 0.4 mm skin over them printed as a ragged bridge (dip-3jm.2), and each disc is pressed in flush with it, so the closed halves' discs pull hardest (Albert, 2026-11-09).
- **Cover display on a ledge.** The display sits face down over a 0.5 mm ledge in Half A's floor, which also shades its border (SUN-06); the aperture is the active area at every tolerance (Sharp LD-29205C Fig. 14-1). The window only covers the aperture, instead of holding the display through 0.3 mm tape (dip-3jm.4). Nothing is stuck to the display's face (DSP-12): foam pads on the board hold its rear glass perimeter, cut so it sits 0.1 to 0.3 mm clear of the ledge and the pads never squeeze its back (dip-3jm.7, assembly guide section 6). Low guides on the floor, 1.6 mm wide, 1.2 mm high and 0.2 mm off the glass with a 0.8 mm lead-in along their tops, which leaves them a flat top two lines wide, fence it on all four sides wherever the board's parts and the antenna cable leave room, so it drops into place as the sandwich folds in and can't creep on its pads.
- **Covers** are MEC-23's plain tempered rectangles, 117 x 65 over each panel and 75 x 50 for the window (dip-3jm.32). Albert measured the set on 2026-11-19: the covers are as listed, the window is 1 mm wider than its listing's 75 x 49, and 0.4 mm thick; 0.3 with its silicone peeled off, as it picked up dust (2026-11-25). Each pocket stands `PRINT_GLASS_GAP` off its glass a side, square cornered, and takes the tolerance he asked for on top, shared between the two sides: 0.1 on a cover's width and length (65.4 x 117.4; the 65.3 x 117.3 that printed fitted), 0.2 on the window's (50.5 x 75.5). The window's pocket is 0.4 mm deep, the next whole layer over its glass (`PRINT_WINDOW_SHEET_TOL` is 0): the bare glass lay loose in the 0.6 mm pocket cut for 0.4 and 0.2 over it, so a shim of thin double-sided tape takes up the 0.1 and the front frame clamps it. The covers' pockets stay 0.4 deep: the covers sit perfectly flat in them (Albert, 2026-11-19), so they take nothing on their thickness. The inner cover lies centred across the panel's pocket and along the bezel, 2.5 mm from the screw heads' counterbores at either end, and laps the panel's pocket 1.07 mm at the sides, 2.8 at the bottom and 8.3 at the top. The window lies centred across the display and 1.0 mm above its centre, lapping the aperture 3.3 mm at the sides, 2.3 at the top and 3.9 at the bottom; any higher and its pocket opens into the antenna cable's channel. The CNC case keeps its custom outlines until dip-s5l.15.
- **Clear sheet** is what a hobbyist can buy: 0.6 mm picture-frame acrylic for the inner covers, flush with the bezel's top on a ledge set for it (dip-3jm.31; MEC-19's 0.2 below stays for the CNC case), and for the cover window. 0.7 mm acrylic (3.3) is hard to find. The ledges are now set for the tempered glass protectors (dip-3jm.32), silicone included, in whole layers: 0.3 mm over the panels (`PRINT_COVER_SHEET`) in a 0.4 mm pocket, so a cover sits 0.1 below the rim, and 0.3 for the window (`PRINT_WINDOW_SHEET`), its silicone peeled off, in a 0.4 mm pocket, so it sits 0.1 below the face on its shim.

Things to check on the print: that each board drops into its lip without forcing, and doesn't move or rattle once screwed; that each sandwich drops in without forcing; that the bezels and frames stay down at the spine and at the fore corners against the magnets' pull, and the book closes; that the inserts went in straight and hold; that the antenna's plug and cable fit their pocket and channel and the spare lies in the gutter; that a USB-C plug seats through its pocket; that U8 still trips reliably at the wider gap (INP-03); that the plungers slide freely, don't rattle, and feel right (ERG-05); that a USB-C plug's overmould enters the 12.55 x 6.7 mm opening far enough to seat (the receptacle face is 1.7 mm inside the outer face); that tweezers pull the microSD card through the T-slot.

#### A-04 machining limits

- `CNC_PIN_BORE_PRESS` is 1.50 mm nominal in Half A. Use the A-04 drawing for the finished fit.
- `CNC_PIN_BORE_RUN` is 1.55 mm nominal in Half B. Check both bores against the same dowel.
- `USB_LEG_PROUD` is the 0.50 mm design limit for untrimmed joints. Verify actual clearance before fitting the panel.

## Frames

Printed black frames screwed down over the glass (Albert, 2026-11-14, dip-3jm.36), in place of the black vinyl masks the case had before. Each frame prints face down, so its countersinks open downwards.

- **Inner frames**, 1.0 mm thick, out to the bezel's edges. Each opens inside the panel's active area at every tolerance (0.75 mm in across, 0.8 along, about six pixels a side), since a grey band runs inside the drawing's viewing area up to the pixels (Albert's photo of a bare panel, 2026-11-24; `case.frame_window`). Each laps its cover glass at least 5.4 mm a side and covers the bezel's screw heads, the panel's grey border, the frontlight strip and the FPC folds. The glass sits flush with the bezel's top and the frame bears on it.
- **The halves meet on the frames**, so the rim, the hinge axis and everything set from them stand 1.0 mm higher: 22.0 mm closed. The field build used 27 mm artwork. See the [revised hinge lengths](#rev-a-hinge-flex-lengths) before ordering. The trigger magnet sits 2.0 further from U8, so it is two 6 x 2 N52 discs (1.61 times the trip field; two 5 x 2 would give 1.14). The closure magnets come up through the frames, flush.
- **Inner frame screws**: ten M2 x 4 countersunk self-tappers each, straight into 1.6 mm pilots in the bezel (Albert: screws into the plastic, no inserts): one in each fore corner, where the six-screw frames lifted (Albert, 2026-11-25), one near each spine corner, where the ten-screw frames lifted and caught the other half's knuckles (Albert, 2026-12-05; Half A's bottom one 16.8 mm off, past the USB-C opening), one midway along the top strip and one along the bottom, two along the fore-edge between the bezel screws, and two along the spine (below). Each frame's spine edge stands 0.2 mm in from the spine face (FRAME_SPINE_SETBACK; FDM only), so the knuckles turn 0.5 clear of it, and the spine countersinks keep 1.0 to it rather than MEC-07's 1.2 (Albert accepted). The pilots stop 0.3 past the screw's tip, over 0.4 mm of bezel.
- **Front frame**, 1.5 mm proud of Half A's face round the cover window, so it guards the glass's face too. It laps the window glass 2.0 mm or more a side and opens over the aperture; the glass lies 0.2 mm below the face under it. Four M2 x 5 countersunk self-tappers come in from outside, through the face, into blind pilots in bosses that stand from the tray's floor to 0.3 mm under the board, where the board has no part: at y 53 and 100, 9.5 from the spine and at 65.5. The spine side's corners are taken by a tall part and the antenna cable's channel. The front frame stands 1.0 mm proud of the leatherette.
- **Leatherette.** The one-piece wrap covers both flat faces. Glue the printed rims around the outer edges, leaving the tab free across the hinge. The lips stand 0.6 mm off the face and overlap the wrap by 0.7 mm.
- **Edges.** Each frame's face carries a 0.5 mm chamfer round its outside (the rim's, on the inner frames) and 0.3 mm round its opening, where it steps down on to the glass (`FRAME_WINDOW_CHAMFER`).

### Small hinge

Albert, 2026-11-27 (dip-3jm.40): thin frames bulged at the spine and kept the book from closing on the 11 mm barrel. The knuckles are a 5.0 mm barrel on the 1.5 mm pins, 1.65 mm (four lines) round the 1.7 run bore. The axis stands 0.6 above the rim and 2.73 outside the spine edge, as near as the other half's knuckles allow: their sweep passes 0.3 clear of each rim's spine corner, so nothing of the hinge turns inside the spine face. Closed, the spine stands 5.2 mm proud of the spine edge; open flat the spine edges are 5.5 apart. The bezels and frames have no spine arc and run out to the spine face, and the sandwich drops straight in. Each frame takes two screws along the spine, 1.2 mm in from the spine face round the countersink (x 3.2), at y 30 and 85; each countersink stands 2 mm off the flex span. The strip is 4.8 wide, too narrow for MEC-07 both ways: beside the glass's 0.4 mm ledge at the bezel's top each pilot keeps 0.8 (two lines) towards the glass (Albert).

**Hinge flex clamp** (dip-3jm.46). The slot floor supports the flex up to 1.45 mm from the connector mouth, with an R0.5 outer edge. Stick 2 mm foam tape under the bezel beside the board. It compresses to about 1.27 mm against the flex. The printed clamp retains its original 0.50 mm slot height. Check compression on the assembled boards.

### Rev A hinge flex lengths

The plot and table below compare the field print and the earlier A-02 hinge. For the wider A-04, see [the revised fold](#m2-cnc-case).

![Socket section and hinge sweep](../exports/rev-a-hinge-fit.png)

Measure tip to tip including both stiffened ends. At J6 and J1 the footprint origin is 4.50 mm inside the case spine. The [24-pin STEP](../../hardware/lib/dyadink.3dshapes/FFC-SMD_24P-P0.50_FH34SRJ-24S-0.5SH-H1.0.step) has a mouth at Y = −1.55 and a stop at −0.05 mm, checked between contacts and near the slot edge. Full seating gives 1.50 mm insertion and 4.45 mm from spine to tip on each half. The old 5.75 mm estimate added 2.60 mm overall. The nominal slot centre is 0.494 mm above the mounting plane.

The [Hirose FH34SRJ catalogue](https://www.hirose.com/product/p/CL0580-1255-6-50) shows 1.50 ± 0.30 mm of exposed contact and a 2.50 ± 0.30 mm stiffener on pp. 8–9. Those dimensions do not specify insertion tolerance. Check the seating line as shown on p. 17. The [Rev B FH34D](https://www.hirose.com/en/product/p/CL0580-1279-0-50) has only a box model here. Its seat remains unverified.

Shortest planar path in mm at 0.01° intervals, allowing R0.42 bends in the 0.07 mm body. The CNC sweep includes the 0.50 mm ledge.

| Case | Closed | Peak | Flat | Trial length | Spare at peak |
|---|---:|---:|---:|---:|---:|
| 9 December FDM | 22.57 | 23.40 at 40.65° | 14.37 | 24.50 | 1.10 |
| CNC A-02 | 18.67 | 19.44 at 46.63° | 13.47 | 20.50 | 1.06 |

The 25 and 27 mm cables leave 1.60 and 3.60 mm respectively at the FDM peak. Try the existing 25 mm cable first. Keep the 0.60 mm lateral jog when making samples. The planar sweep ignores twist, foam compression and seating variation. With the R2.10 repeated-bend target the minimum peaks rise to 24.57 and 20.60 mm before slack. Neither shorter trial meets that target. Check bends and cycle life before ordering a batch.

Mark each end at the socket mouth fully seated. Check for movement and continuity through 40–50°, then check for pinching closed and a protruding loop flat. Repeat with the one-piece wrap temporarily taped on. The trial lengths have no released artwork.


## M2 CNC case

**A-04 wider hinge** (dip-03y). The 7.00 mm gap allows the 20.50 mm flex to roll into the open slot. Keep both ends flat over the stiffeners. Let the bend move up to 1.50 mm inboard. At that limit the shortest R2.10 path peaks at 19.898 mm at 82.21°. The A-04 trial accepts 0.60 mm nominal reserve in exchange for 0.415 mm clearance below the rim. The closed assembly includes a 13.1 mm wide envelope covering both socket positions. See the [sweep and physical checks](../../docs/cnc-release.md#cable-choice).

Run `mise run cnc:order` to regenerate `mechanical/exports/cnc/JLCCNC-A-04.zip`. [Order guide](jlccnc/ORDER.md) · [Receiving checks and USB-C estimate](jlccnc/INSPECTION.md).

See the [first aluminium case release plan](../../docs/cnc-release.md) for the Rev A drawing review, physical checks and Rev B differences.

The A-04 case ports the three-part print to 6061-T6 with an integral panel ledge on Half A for the existing Rev A boards. `cnc_case.py` builds it on `case.py`'s boards, keep-outs, parts, panel and glass; `params.py`'s "M2 CNC case" section holds its own numbers, `CNC_` prefixed where they differ from the print's. The print's geometry is the default; what metal and PHY-02 change is listed below. The two-part build it replaces (56e964e, dip-s5l.18) merged the bezel into the frame, so the board had 0.5 mm of play to the walls and the panel was held by tape alone; its machinability tests, offset helpers, hinge, plungers, openings, antenna window, front frame and coverings are reused here.

```sh
mise run cnc   # STEP and STL of every part, the one-piece wrap DXF and case-closed.step into mechanical/exports/cnc (not committed)
```

| Part | Made | What it is |
|---|---|---|
| `tray-a`, `tray-b` | 6061-T6, JLCCNC | The print's tray: the outer face with its leather recess, the walls up to the board's back face, the lip 0.2 off the board and the ledges under its edge, the floor pockets, the knuckles and stop feet, the bores' lower halves, five tapped M1.6 for the bezel. Half A: the cover display's window, ledge, aperture and guides, USB-C, microSD with its tweezer notch, reset, the U.FL plug's opening, the antenna window and the front frame's bosses; Half B: the cell's guides and lead recess and the trigger magnet's boss |
| `bezel-a`, `bezel-b` | 6061-T6, JLCCNC | 2.50 mm on A including a 0.50 mm panel ledge, 2.00 mm on B. Each bezel clamps its board, locates the panel and carries the closure magnets. Fasteners include five countersunk M1.6 into the tray, ten tapped holes for the inner frame |
| `frame-a`, `frame-b` | 6061-T6, JLCCNC | The print's inner frame, 1.0 mm on the bezel, out to the spine face, with the cover in a seat in its underside under a 0.6 mm lap, its opening inside the active area (SUN-01); 0.4 mm of it over each closure magnet (MEC-17); ten countersunk M1.6 into the bezel |
| `frame-front` | 6061-T6, JLCCNC | As the print's: 1.5 mm proud of Half A's face, lapping the cover window, four countersunk M1.6 from outside into bosses tapped from the face (MEC-13) |
| `plunger-sprue` | JLC3DP resin | The print's six plungers at this case's lengths, on one runner |
| `leatherette-wrap.dxf` | One-piece covering (MEC-14) | Outside up, window on the right, 0.4 mm clear of the front frame |

The ordered resin rehearsal (dip-s5l.21) predates the one-piece wrap. Rehearse the revised tray pair before machining.

**Hinge wrap (dip-s5l.27).** Cut the CNC pattern at 1:1 in mm. It measures 174.1 × 125.9 mm. The exposed bridge is 20.5 × 13.5 mm between the two spine faces. The outline includes the extra 2 mm across each border. Both trays now carry the 0.6 mm recess through the spine border at the flex. The 14.1 mm opening leaves 0.3 mm nominal clearance per end. Keep the R0.5 roots on the pattern and the recess.

Start with a paper template. With the book closed, align the window and both inset panels. Use temporary tape on the faces only. Leave the strip across both borders and the entire hinge free. The closed STEP models 0.5 mm leatherette over 0.1 mm tape and two tangent bends. The 20.5 mm run is a trial length for the CNC stack. Check the [cable and fold](../../docs/cnc-release.md#one-piece-wrap-trial) before final bonding.

Bench parts: two 1.5 x 16 mm hardened dowels (ISO 8734); ten M1.6 x 5 countersunk screws (ISO 7046) for the bezels, twenty M1.6 x 2 for the inner frames and four M1.6 x 4 for the front frame; four 5 x 2 N52 closure magnets and one for the trigger; a trial 20.5 mm Rev A hinge flex (`CNC_HINGE_FLEX_LENGTH`); thin transfer tape; epoxy. The print's display jig (`jig-5-display.stl`, `mise run case`) places the cover display: it registers on the board.

How it goes together: the closure magnets are epoxied into the bezels' pockets, poles opposite between the halves, and the trigger magnet into Half B's boss. The plungers go into their bores from inside the tray. Each board is taped to its bezel's underside, on the groove; the panel goes into the bezel's pocket, tape down, on to the 2 mm perimeter ledge on A or the board on B, its tails through the bezel into the board; the sandwich drops into the tray on to the ledges, inside the lip, and five screws hold it. The cover goes on the bezel round the panel; the inner frame over it, the cover's border taped to its lap, ten screws. The halves join on the two dowels, pressed through Half A's end knuckle and Half B's into Half A's middle knuckle at each end. Then the cover window on its tape into its pocket and the front frame over it.

Machinable by construction (`tests/test_cnc_case.py`, `test_cnc_bezel.py`, `test_cnc_frame.py`): every cut goes straight in from one side. The tray from its top, the outer face, through a wall or along the spine; the bezel from its top, its underside, or through its fore, top and bottom faces (the bores' upper halves, USB-C's top); the inner frame from its top or underside. Each plan is opened by JLCCNC's cutter for its depth (depth / 10 + 0.5, R0.5 to 3 mm deep: R1.2 from the tray's top, R0.5 from the outer face, in the bezel and in the frame, more through the end walls and the top bores), so every keep-out is cut a cutter's radius round, and what stands in the tray's cavity (ledges, guides, bosses) has no gap a cutter can't enter. The tests slice each part at the heights of its cuts and hold every slice to the cutter and to the one above it, so nothing is undercut.

A-04 keeps 78.8 × 129.9 mm per half (PHY-01). Face to rim is 9.1 mm on A and 8.6 on B. The closed book measures 17.7 mm at the fore-edge and 17.9 at the spine, exceeding PHY-02. Allow 19.4 over the window frame. The barrel is 3.95 mm, the 1.55 running bore and MEC-07; its axis 3.500 outside the spine edge and 0.1 above the rim, so the spine stands 5.475 proud closed. The cover lies 0.7 under the rim (MEC-19). The 8.73 mm gap to U8 exceeds the original 8.3 target. Verify sleep and wake on the actual boards.

How it departs from the print, and why:

- **Half A panel support.** Tape the panel to the 0.50 mm ledge, interrupted for J1 and both tails. B retains tape directly on the PCB. The cover sits under the 0.6 mm frame lap. The flat bezel roof leaves 0.70 mm above the USB opening.
- **J1 under the glass.** At x 15.62, y 7.80 the panel sits 0.60 mm above the board. [Measure the joints](jlccnc/INSPECTION.md) and check panel tail reach before bonding.
- **Tapped M1.6 throughout** (MEC-08: no inserts or self-tappers in aluminium; an M2 doesn't fit PHY-01's fore wall with MEC-07 round its thread). The bezel's five where the print's heat-set inserts are, countersunk into its top, under the inner frame, which covers them as the print's does, M1.6 x 5 with 2.5 of thread in A and 3.0 in B. The inner frame's ten where the print's pilots are, tapped through the bezel: M1.6 x 2, 1.0 of thread, so the tip stops at least 1.0 short of the bezel's underside (2.5 isn't stocked, and a relief under an x 3's tip doesn't fit the walls), under which lie the tray's walls and, along the spine, the board. The print's fore inserts stand MEC-07 off the board's lip and the fore face stands out round them (79.7); PHY-01 holds it at 78.8 here, so they stand at x 76.0, as far out as keeps JLCCNC's recommended 0.8 from the countersink to the joint's V, which leaves MEC-07 to the fore face and to the lip. The end walls are 4.4, not the print's 6.2, so each end screw's countersink keeps JLCCNC's 0.5 to the joint's V and its thread 1.1 to the cavity, under MEC-07 (below). The inner frame's fore screws are at y 38 and 91, not 42: at 42 it would break into L-PREV's bore. Its corner screws are recomputed by the print's rule for this outline: (72.45, -0.08) and (72.45, 123.58).
- **The outline is PHY-01's**, 78.8 x 129.9 against the print's 79.7 x 133.5: the end walls are CNC_END_WALL, and the fore corners take the print's rule, R5.9.
- **Closure magnets under a skin** (MEC-17): blind in the bezel from its top, 1.0 of bezel on A and 0.5 on B under them, on up into the inner frame's underside, which leaves 0.4 over them. The print's open at the rim, as a printed skin was ragged (dip-3jm.2). Placed by the print's rule: (74.0, 5.1) and (74.0, 118.4).
- **Button bores stay at Z 4.30 mm** on both halves, centred on B and 0.25 mm below centre on A, so each crosses the joint: its lower half in the tray, its upper in the bezel (the page bores' top 0.2, MENU's and SELECT's 0.5), which runs on past the bore's end over the plunger's travel. The print sets its caps between the face's bevel and the seam (`case.cap_centre_z`), in the tray alone, but there the leather recess under the flanges' pockets would leave 0.3 of floor. MENU and SELECT's caps take R1.2 corners, the print's R0.3, as their bores run 8.75 mm through the top wall and the lip (JLCCNC's R1.4); still square, so they can't turn (ERG-03).
- **Every inside corner takes JLCCNC's cutter.** The lip and the ledges stand a cutter's radius (1.2) off every keep-out, not on it, so the ledges are shorter than the print's (three sides or more still hold each board). The panel's pocket is dog-boned; the cover's seat follows the glass's R1 corners (the print's pocket is square, for square-cut acrylic); the flanges' pockets are a cutter's radius wider than the flanges; the display guides stop 1.3 short of the display pocket's corners, so its dog-bones clear them, and fill to the front frame's bosses where the gap between was under a cutter.
- **The folds' openings run through the bezel**, under the cover. The board's groove is the print's, kept MEC-07 off every thread and 0.5 off the panel's pocket and the folds.
- **The stop feet stand 0.1 off the spine face above the walls** (CNC_FRAME_GAP), so the bezel and frame go in past them at JLCCNC's tolerance; the print's meet at zero.
- **Kept from the two-part build, not the print**: the cover in the frame's seat (above), the leather recess depth (MEC-10, MEC-11), the antenna in a window through the floor (MEC-03; the print's lies on its plastic floor) and its cable route on the floor, the U.FL opening through the floor, the cell's guides (the cutter's radius round the cell's keep-out leaves the print's ledges none there), the hinge on dowels (`CNC_PIN_BORE_PRESS` and `CNC_PIN_BORE_RUN` nominal, CNC_HINGE_RAISE 0.1), the plungers on a sprue, the microSD slot's full round ends (1.89 tall, R0.94), the window pocket for bare 0.3 mm glass, the front frame, the single trigger disc.
- **Dropped from the two-part build**: the panel jigs (the bezel's pocket places the panel), the hat, skirt and corner blocks, the top switches' bosses (the lip carries the top bores), the end walls' second screws.

How it departs from the spec, and why:

- **MEC-05** The pocket walls locate both panels without a jig. Only Half B retains the direct board bond.
- **MEC-07**: the end screws' threads keep 1.1 to the cavity, under 1.2, within the exception accepted for the two-part case's end walls on 2026-11-30; here the countersinks keep 0.5 to the joint's V, where there they kept it to the rim's chamfer.
- **MEC-08**: the inner frames take two screws along the spine again, into the bezel, as the print's; the spec says they have none. Their screws take a diameter of thread, under the 1.5 the others take.
- **Thin features** The USB roof is 0.70, the panel ledge and B magnet floors 0.50, the microSD roof 0.56 and the magnet skins 0.40 mm. Obtain shop approval.
- **Open flex** A-04 uses a rolling R2.10 flex path and a single inward leatherette fold. The 7.00 mm gap leaves 0.415 mm to the rim at the crown. Verify the real fold and cable life with the wrap attached.

### A-04 machining limits

- `CNC_PIN_BORE_PRESS` is 1.50 mm nominal in Half A. Use the A-04 drawing for the finished fit.
- `CNC_PIN_BORE_RUN` is 1.55 mm nominal in Half B. Check both bores against the same dowel.
- `USB_LEG_PROUD` is the 0.50 mm design limit for untrimmed joints. Verify actual clearance before fitting the panel.

## Frames

- **Half, local:** x from the spine, y up from the bottom edge, z from the outer face towards the inner cover. Half A reads the panel drawing mirrored, because its inside faces the other way when the book is closed. The same holds for Half A's solids: built in this frame they are its mirror image, so the print STLs write each half as it lies in the open book (`build_case.print_piece`, dip-3jm.6).
- **STEP:** the closed book seen from the front cover. Spine on the left, z up from Half B's outer face. Each body is labelled (`half A`, `panel B`, `panel FPC fold A`, `cover display`, and so on).
- **Board DXFs:** each board seen from its half's outer face, which is the component side (the 3.3 stack puts the parts between the PCB and the floor). Origin at the bottom-left corner of the half's outline, in mm. Half A's spine is on the left, Half B's on the right.

DXF layers: `OUTLINE` (with the notch both panel FPCs fold through), `KEEPOUT_COVER_DISPLAY` (main board only; the 3.3 layout rule), `KEEPOUT_FPC_FOLD` (the folds reach through the PCB's height), `KEEPOUT_FPC_TAIL` (no parts under each tail between the notch and its connector; one closed loop per section), `KEEPOUT_ANTENNA` (main board only; MCU-03), `KEEPOUT_MAGNET` (MEC-18), `BUTTONS` (a cross where each button meets the case edge; a page pair is marked at its centre).

## Practice

Every dimension that the spec constrains is asserted in `tests/`. Write the assertion first, watch it fail, then change the model. Parameters that are not yet confirmed are marked `PLACEHOLDER` in `params.py` and listed below. `tests/test_placeholders.py` fails if the two lists differ.

## Placeholders

Neutral, provisional values so the exports build. None of them is decided.

Rev A is ordered with these values (decided 2026-10-08, dip-cat): its boards' outlines and placements follow from them, and the Rev A cases are built round those boards. They stay open for Rev B.

- `HALF_WIDTH` = 75.0: PHY-01 said approximately 75 mm. Rev B: 73.77, PHY-01's 77.57 less the magnet strip; the fore bosses (dip-lly.1) may move the board's fore edge.
- `HALF_LENGTH` = 118.0: PHY-01 said approximately 118 mm. Rev B: 112.93, PHY-01's length less the end walls' excess over MEC-07.
- `PANEL_HINGE_MARGIN` = 6.315: the width beyond the panel, split evenly between spine and fore-edge. The hinge (2026-09-27) was sized round this split; the CNC case sets it. Rev B: PHY-01's 5.05.
- `PANEL_BOTTOM_MARGIN` = 6.335: the length beyond the panel, split evenly between top and bottom.
- `FPC_THICKNESS` = 0.3: not stated at the fold; 0.3 is the thickness at the contacts, stiffener included (Good Display, 2026-10-08), so it errs thick.
- `FPC_BEND_RADIUS_MAX` = 2.5: the largest bend radius the connector positions take. Each tail ends where it would at this radius with no straight drop, and a tighter bend drops further before it turns. Good Display's minimum is 1.0 (2026-10-08), so this is only how loosely the real fold may set; if the fit check shows it sets looser, the connectors move down.
- `FPC_CLEARANCE` = 0.5: from each FPC to the notch it folds through, from the fold to the case wall, and the margin on its part keep-out.
- `FH34_FPC_END` = 1.25 and `FH34_SLOT_HEIGHT` = 0.5 remain legacy layout assumptions. The Rev A hinge sweep uses the STEP seat above.
- `HINGE_FLEX_END_LENGTH` = 4.0: the straight, stiffened length at each end of the hinge flex, Hirose's 2.5 mm stiffener plus 1.5 mm.
- `HINGE_FLEX_SLACK` = 1.0: hinge flex length over its tightest closed path. The printed prototype sets the real slack (MEC-09), and three lengths are made: `HINGE_FLEX_VARIANTS`.
- `ANTENNA_WINDOW_LENGTH` = 25.0: the MCU-03 minimum.
- `ANTENNA_WINDOW_HEIGHT` = 8.0: the MCU-03 minimum.
- `ANTENNA_WINDOW_CENTRE_X` = 37.5: centred on Half A's top edge; MEC-03 sets it in CAD. The top edge itself is settled: the bottom edge was ruled out on 2026-10-01 (dip-4dx).
- `RELAY_BOARD_SIZE` = 16.0 × 7.0: M2's antenna relay board, sized round two U.FL-R-SMT-1 courtyards 10 mm apart with 1.2 mm to each edge, and mounted by tape. Its place in the case is set in `case.py` (dip-4dx, dip-s5l.6).
- `FUNCTION_BUTTON_FROM_CORNER` = 12.5: the midpoint of ERG-02's 10 to 15 mm. Rev B: 11.5, so MENU's pads clear the antenna keep-out.
- `MAGNET_DIAMETER` = 8.0: the largest MEC-18 candidate, so the keep-out errs large.
- `MAGNET_INSET` = 6.0: magnet centre from the fore-edge and from the end edge.
- `BOARD_TO_WALL` = 0.5: board edge to the inside of the wall.
- `BOARD_CORNER_RADIUS` = 1.0: board outline corners.
- `COVER_GLASS_TOL` = 0.1: the glass maker's outline tolerance, until the quote (dip-s5l.9).
- `COVER_PRINT_REGISTRATION` = 0.1: the printed border's registration to the glass edge, until the quote (dip-s5l.9).
- `FRONT_FRAME_THICKNESS` = 1.5: how proud the front frame stands of Half A's face, the least that seats a countersunk M2 head. Albert's call on the look (dip-3jm.36).
- `FRAME_SCREW_PILOT` = 1.6: the frames' pilot holes for M2 thread-forming screws in PETG. Try it in a test piece; open it if the screw binds or the boss splits.

## Known conflicts

Resolved in spec v0.29 (2026-09-24):

- **PHY-02 against MEC-19.** PHY-02 is now 17.5 mm. With MEC-19's rim step the body is 17.2 mm nominal and 17.4 mm with both panels at +0.1 mm, so 0.1 mm of margin remains. `tests/test_stack.py` asserts both.
- **The strip below the cover display.** 3.1 now sets the display towards the top edge. Its bottom edge is 30 mm up (`COVER_DISPLAY_BOTTOM_STRIP`) and its top edge stays at least 10 mm clear of the antenna window (MCU-03). Both are asserted in `tests/test_layout.py`.

Still open, tracked in beads: the unallocated 2.1 mm under the display, the thin wall round the antenna window, and the magnet keep-outs in the bottom strip. Half B's board beside the cell is settled: the Jauch cell (`CELL_SIZE`) stands in Half B's top corner by the spine and the board is an L round it.

## FPC route to the connectors

Decided 2026-09-27 (dip-a2w). Each panel FPC and frontlight tail leaves the glass's bottom edge, folds 180 degrees through a notch in the board's bottom edge, and lies over the component side up to its FH34SRJ. The fold axis runs along the glass edge, so each contact keeps its x: pin 1, on the left in the drawing's front view, is on the right in the board view, which is where an FH34SRJ at rotation 0 has pad 1. `model.fpc_connectors` gives each connector's position; `tests/test_fpc.py` holds both boards' `place.toml` to it.

## Panel geometry (confirmed)

Source: Good Display drawing GDEQ0426T82-FL01C, dated 2025-09-25, from a high-resolution export supplied by Albert on 2026-09-24. It is the same drawing as page 5 of specification rev 1.0. Good Display's CAD file of the same drawing (`docs/datasheets/GDEQ0426T82-FL01C.dwg`, received 2026-10-08) is drawn at 1:1 in mm and was read on 2026-10-08 with ezdxf, after converting it to DXF with the ODA File Converter. Its geometry agrees with every value below to 0.01 mm. The rows marked DWG come only from it. Its note 7: unspecified tolerances are ±0.2.

Each dimension was matched to its feature by measuring the image against the panel outline (4.39 px/mm). Every printed value agreed with the measurement to within 0.12 mm, so the numbers come from the drawing and the measurement only confirms which feature each one labels.

**Datum:** front view, display face towards the viewer, FPC edge at the bottom. x is measured from the left edge of the EPD glass, y downwards from its bottom edge.

| Feature | Value | Notes |
|---|---|---|
| EPD outline | 62.37 ±0.15 × 105.33 ±0.2 | |
| Light guide outline | 61.40 ±0.15 × 104.10 ±0.2 | 0.47 in from the right edge, 0.10 from the top |
| AG film outline | 61.00 ±0.15 × 99.68 ±0.2 | 0.42 in from the right edge, 0.35 from the top |
| Thickness | 1.8 ±0.1 | AG 0.285, LGP 0.40, OCA 0.175, EPD 0.93 |
| Frontlight FPC tail | x 10.00 to 13.50, 24.35 long | Width 3.50 ±0.1. 6 contacts at 0.50 pitch, 0.30 wide, 2.50 from pin 1 to pin 6. Pin 1 nearest the left edge |
| Panel FPC, wide section | x 17.83 to 41.34 | 41.34 is 62.37 − 21.03 from the back view. The 4.34 gap to the frontlight tail cross-checks it. DWG: 17.834 to 41.334, overlapping the glass by 1.15 at the bond |
| Panel FPC, taper | Full width to 13.60 (left) and 14.65 (right) from the glass edge; narrow from 16.749 | DWG. `PANEL_FPC_TAPER_END`; the tail keep-out's wide part runs to 17.3 |
| Panel FPC, connector end | x 24.85 to 37.35, 24.00 long | Width 12.50. Pin 1 on the left, pin 24 on the right. Contacts drawn on the front face; stiffener hatched on the back. DWG: contacts 20.85 to 23.85 from the glass edge; stiffener outline 18.00 to 24.00, hatched 20.00 to 24.00 |
| Bending area (DWG) | 0.40 to 3.00 below the glass edge, panel FPC | Good Display says bending starts at the glass edge |
| Backplane ledge (DWG) | 0.2 to 3.7 above the glass's bottom edge, x 0.2 to 62.17; 7.2 deep between x 9.49 and 52.87, chamfered out to 8.29 and 54.07 | Where the front plane stops (its edge 4.0 and 7.5 up). The driver IC is not drawn. Good Display, 2026-10-08 (second reply): it is already covered by the light bar, the frontlight LED strip below |
| Light guide over the ledge (DWG) | Light guide from 1.13 above the bottom edge, bonded (OCA) from 7.65; AG film from 5.30 | So the ledge sits under the light guide's unbonded overhang, about 0.45 below it |
| Frontlight LED strip (DWG) | x 0.5 to 61.9, 0.15 to 4.8 above the bottom edge, on the light guide's front face | The frontlight FPC; its tail leaves it at x 10.0 to 13.5 |
| Viewing area (DWG) | 56.88 × 94.00, 2.74 from the left edge, 9.19 above the bottom edge | |
| Active area (DWG) | 55.68 × 92.80, 3.34 from the left edge, 9.79 above the bottom edge | A grey band runs from about 2.0 mm in from the glass edge up to it, inside the viewing area (Albert's photo, 2026-11-24). `PANEL_ACTIVE_AREA`, `PANEL_ACTIVE_FROM` |
| Mylar (DWG) | x 0.30 to 62.07, from 4.8 above the bottom edge, with tabs reaching 8.0 below it at x 0.30 to 8.00 and 53.87 to 62.07 | Front view only. Good Display, 2026-10-08 (second reply): protective film with pull-tabs, removed before assembly, so nothing in the case allows for it |
| Bending area | Marked on the panel FPC immediately below the glass edge | Good Display, 2026-10-08: bending starts at the glass edge, on both FPCs |
| Minimum bend radius | 1.0 inner, both FPCs | Good Display, 2026-10-08 (MEC-06). `FPC_BEND_RADIUS` |
| Thickness at the contacts | 0.3, stiffener included, both FPCs | Good Display, 2026-10-08. Matches the FH34SRJ's 0.3 mm FPC |
| Contact side | Panel FPC: front, stiffener on the back. Frontlight FPC: back | Good Display, 2026-10-08. Either works in an FH34SRJ, which contacts both faces |

**Still unknown:**
- FPC thickness at the fold, where there is no stiffener.
- The driver IC's exact outline. The DWG does not draw it, and Good Display will not give it: they say the light bar already covers it.
- Whether a real panel matches the drawing. Check one with calipers when the panels arrive.
