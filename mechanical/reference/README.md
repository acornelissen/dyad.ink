# Reference model

A parametric model of the dyad.ink envelope, written in build123d. This model exists so that KiCad and Fusion work from the same numbers, and so those numbers are asserted by tests. It also builds the Rev A print case (below), an FDM case round the boards as ordered, and is where the M2 CNC case is built (decided 2026-10-30, dip-ydb): that geometry is rehearsed in black MJF PA12 (MEC-09), and Fusion imports its STEP only for the brushed finish, the MEC-02 drawing and the JLCCNC order (dip-s5l).

## Outputs

| File | Consumer |
|---|---|
| `mechanical/exports/envelope.step` | Import into Fusion as a reference body |
| `mechanical/exports/board-main.dxf` | KiCad board outline, Half A, with keep-out under the cover display |
| `mechanical/exports/board-half-b.dxf` | KiCad board outline, Half B |
| `mechanical/exports/envelope.stl` | Print on the H2D for a proportions check |
| `mechanical/exports/hinge-flex-<length>.dxf` | The hinge flex laid flat: the CNC case's three, and the print's for each cover variant (25 vinyl, 27 frames) |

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

## Rev A print case

Assembly: `docs/print-case-assembly.md`.

Decided with Albert 2026-10-19 (dip-3jm): a printed case for the H2D, matte PLA at first and PETG from the third print (PLA as the support interface), built here in `case.py` rather than in Fusion, so it fits the Rev A boards as ordered and its fit is asserted by `tests/test_case.py`. It is extra to the JLC3DP fit check (MEC-09), not a replacement.

```sh
mise run case         # STLs, cover DXFs and case-closed.step into mechanical/exports/case (not committed)
mise run case:mjf     # the MJF PA12 variant's STLs and case-closed.step into mechanical/exports/case-mjf
mise run case:frame   # the frames variant (frames screwed over the glass) into case-frame; case:mjf-frame for MJF
mise run case:parts   # after a board changes: re-read part heights into board_parts.json
mise run figures      # redraw case-stack, case-plan and sandwich in docs/figures from the model
```

Each half is a **tray** (outer face, walls up to the board's back face, the lip and ledges the board sits in, inserts, knuckles, stop feet) and a **bezel** on top of it, the whole outline wide (panel, cover and closure magnet pockets on a 1.0 mm floor). Reworked after the first print, whose 0.3 mm bezel floor barely printed, whose snaps let go and whose boards rattled (dip-3jm.17), and again after the second, which had no room for the antenna's plug and cable (dip-3jm.19), whose boards were hard to place and keep in place (dip-3jm.20), whose bezels lifted at the spine end (dip-3jm.21), and which had no room for the cell's plug and leads (dip-3jm.22). The print is for feel and firmware, so it is thicker and longer than the spec's half where that helps.

The boards have no holes, so they are clamped: each sits in a lip 0.2 mm off its outline at board height, on ledges level with its component face, taped to the bezel's floor, which lands on the walls (no preload since dip-3jm.23). The bezel, board and panel go in together, swung down about the hinge axis like a closing page: the panel's tails join the board to the panel through the bezel's floor, so they can't go in one at a time. The bezel's spine edge is an arc round the axis, so it tucks under both halves' knuckle barrels, which hold it down; five M2 screws into heat-set inserts in the tray hold the rest, three through its fore band and one at the spine end of each of the top and bottom walls. `board_parts.json` holds every part's box from the boards' STEP, so the lip, ledges and floor pockets keep clear of real parts, and each part's keep-out reaches fore by the way it swings in (`case.swing_shift`).

| Piece | Prints | Notes |
|---|---|---|
| `tray-a.stl`, `tray-b.stl` | Outer face down | For the Southco ST-5A-10S-33 hinges. Support under the outside of the barrel, and in Half A's window pocket. Five heat-set inserts: three in the fore-edge, one at the spine end of the top and of the bottom wall |
| `bezel-a.stl`, `bezel-b.stl` | Floor down | 1.0 mm floor; 0.2 mm layers are fine |
| `button-page.stl` (four), `button-round.stl` (two) | Standing on the cap | The button plungers. No support |
| `jig-1-strip.stl` to `jig-4-window-width.stl` | Hook up | Scoring bars, one per cut of the clear sheet: the hook catches the sheet's edge and the piece is the bar's width (dip-3wu) |
| `inner-cover.dxf` | Cut two | MEC-23's tempered glass, 65 x 117, or 0.6 mm picture-frame acrylic scored and snapped to it |
| `cover-window.dxf` | Cut one | The same glass or sheet, 49 x 75, flush in a pocket in Half A's face |

Bench parts: two Southco ST-5A-10S-33 hinges; four 5 x 2 mm closure magnets; two 5 x 2 mm trigger magnets, stacked; ten M2 x 4 mm heat-set inserts, 3.5 mm OD, and ten M2 x 5 screws, socket or pan head.

How it departs from the spec, on purpose:

- **Cover glass.** One set, two panel covers and the window, fits this case, the MJF rehearsal and the CNC case (MEC-23). `model.cover_glass()` and `model.window_glass()` are the outlines, 0.7 mm with R0.5 corners; each case cuts its pockets COVER_GAP round them. The print's pockets stay square, so a square-cut acrylic sheet fits too. The printed frame's opening, `model.cover_glass_opening()`, hides the panel's ledge, LED strip and light-guide edges at every worst-case shift and never reaches the viewing area (dip-s5l.10).
- **No covering.** The FDM case is bare plastic (Albert, 2026-11-01). The outer face takes the covering's place and stands 0.1 mm past it, so each floor is 0.7 mm thicker and the halves lie level open flat. The cover window sits in a 0.4 mm pocket, the 0.3 mm glass rounded up to whole 0.2 mm layers so it sits 0.1 below the face, never proud, leaving a 0.7 mm ledge under the display; the ledge overhangs the pocket, so it prints on support (dip-3jm.11, dip-s5l.10).
- **Thicker.** The bezel's floor is 1.0 mm, five layers, in place of the stack's 0.3 mm clearance, so the panel and the rim stand 0.7 mm higher: 9.4 mm a half, face to rim. The hinge axis stands 0.3 mm above the rim (dip-3jm.23), so the closed rims part by 0.6 mm: the bezels' spine corners meet first, 5.9 mm from the axis, so anything a bezel stands proud there props the fore-edge open 14 times as far. It stood at 0.6 for a reprint whose bezels stood up to 1.3 mm proud there together; that print's crush ribs pushed the boards off position, they are gone, and Albert brought the gap back down (2026-11-19). The rise without the ribs is not measured yet. 19.4 closed (PHY-02 asks 17.5). The board and everything under it keep the stack's heights. The closed gap from the trigger magnet to U8 opens from 8.2 to 10.2 mm, past the schematic's 7.5 to 8.3, so the print is held to the field instead: two stacked 5 x 2 discs give 9.7 mT on axis, 2.03 times U8's 4.8 mT trip point (`case.hall_field`, the datasheet's Eq. 2 that the schematic uses).
- **Bezel on the walls.** The tray's walls stop at the board's back face and the bezel sits on them, out to the outer faces, so its edges are 5 to 9 mm of solid instead of a frame inside 1.2 mm walls. Its floor closes the top of the round button bores. Over the USB-C receptacle's four through-hole shell legs, the only such joints on either board, the floor is let in 0.6 mm in a slot each side of the opening, so their solder can't hold that corner of the bezel up (dip-3jm.30).
- **A lip round the board.** At board height the tray is solid out to the walls from 0.2 mm off the board's bounding box, clear of the keep-outs. The keep-outs leave little of it on Half A's bottom edge (USB-C, reset, microSD, the FPC folds), its spine edge along U1 and its top edge (the antenna cable), and Half B's top edge (the cell cut-out); the lip on the other edges and the tape to the bezel place it there. No ledge stands under the FPC notch's inner edge, between the panel's two tails, nor beside Half A's reset switch: what the keep-outs left there was a peg and a fin under two lines wide, 3.2 mm tall. Half A's bottom insert stands 1.2 mm from the reset pinhole, which crosses the wall at its height.
- **Nothing grips the board's edge** (dip-3jm.20). Crush ribs on the walls stood 0.15 mm into the board's outline so it would click in. On the bench they were too tight and pushed the boards off position (Albert, 2026-11-13), so they are gone: the lip stands 0.2 mm off the board all round and a test holds the tray to that. Before it goes in, each board is taped to the underside of its bezel's floor, so the sandwich is one rigid piece: a 1.0 mm wide, 0.4 mm deep groove there, two layers so first-layer squish can't close it, traces the board's outline to show where it goes, and thin transfer tape on the flat floor along the board's fore, top and bottom margins holds it, so the tape lifts nothing (dip-3jm.23). Guides that stood below the floor were ruled out: the bezel prints floor down.
- **Swung in, held by the knuckles.** Raised 0.7 mm, the board's spine edge stands outside the barrels' radius, so the barrels are whole again and hang over the bezel's spine edge, an arc 0.4 mm outside them, one line wide, since the barrels' undersides print as drooping overhangs (dip-3jm.23). Lifted about 0.6 mm, a bezel meets them; the tests swing each sandwich in from 60 degrees and lift each bezel against them.
- **Screws.** Five M2 x 5 per half into M2 x 4 inserts with MEC-07's wall all round, heads in a 4.4 mm counterbore below the rim. Three go through the bezel's fore band, at y 13, 72 and 110, the end ones as close to the closure magnets as their clearance allows, since the magnets pull the bezel's fore corners up (dip-3jm.23); the fore-edge stands out to 79.7 so the inserts in the tray and the counterbores in the bezel both keep that wall. Screws on the fore-edge alone let the bezel lift at the spine end (dip-3jm.21), so one more goes in at the spine end of the top and of the bottom wall, 6.5 mm from the spine, and both walls stand out 5 mm to take them: the case runs from y -5.0 to 128.5. Half A's bottom one stands just fore of the USB-C opening; every insert on Half A is over 10 mm from the antenna (MCU-03).
- **Half A's bottom wall runs straight** (dip-3jm.27). The USB-C plug enters a 12.75 x 6.9 mm pocket through the full wall, USB-IF's largest overmould (12.35 x 6.5) with 0.2 mm round it, its mouth flared at 45 degrees and its lower edge in the face's bevel; the card slot runs through, with a 3 mm notch under its middle for a tweezer tip under the card (dip-3jm.31): a T in the end face, nothing on the outer face. The reset pinhole runs through the full wall.
- **Finish** (dip-3jm.31). 45 degree chamfers on the fore, top and bottom edges: 1.0 mm round each outer face, the fore-edge too (MEC-20 since 2026-11-14: a 1.5 mm one there met the rest awkwardly on the end edges), 0.5 mm round each rim, and 0.4 mm each side of the tray-bezel joint, so it reads as a V shadow line rather than a step. The spine edge is the hinge's: rim and seam bevels stop where the bezel's arc starts, and each outer face's spine edge, where it meets the stop feet, is rounded 1.0 mm. Each knuckle's ends are chamfered 0.3 mm, the reset pinhole has a 2.4 mm countersink, and `dyad.ink` is debossed 0.4 mm in Half B's back, 7 mm high so every stroke prints at least a line wide, mirrored in plan so it reads from outside, with the back vinyl cut round it.
- **Rounded outer corners.** The fore corners are rounded 7.7 mm at the bottom and 8.2 at the top: as large as keeps MEC-07's wall round the cavity's corners.
- **Antenna cable** (dip-3jm.19). The plug, mated on U1's U.FL, stands 2.5 mm off the module and reaches 4 mm from the receptacle's axis (Hirose U.FL catalogue p2, U.FL-LP-068); the floor is pocketed under that reach, and fore by the way it swings in. The 1.13 mm cable (Kyocera AVX W3 datasheet) leaves the pocket in a stub let into the floor down to its 0.4 mm minimum, under U1's can, then runs in a groove 0.7 mm deep that leaves 1.0 mm of floor: up the spine wall past U1, stepping inboard of the spine ledge in the flex span, up to a bay in the top spine corner, then to the antenna's spine end. The whole channel was 0.4 mm of floor at first, for 95 mm along the spine, and Half A's floor snapped along it with the hinges in (Albert, 2026-11-19, dip-3jm.38); nothing hangs within 1.7 mm of the cable in the groove. Behind the antenna a gutter, 10 mm wide, cut into the top wall on the full floor, takes the cable as it leaves the antenna's top edge and the spare length. The route to the antenna's spine end is about 119 mm, so the shortest cable (146 mm) reaches an exit anywhere in the half of the antenna nearer the spine; the datasheet doesn't give where on its edge the cable leaves. The ledges give way along the channel past U1 and in the corner bay.
- **Room for the cell's plug** (dip-3jm.22). Seated in J4, the plug and its wire bend reach 5 mm past half-b's cut-out edge (Albert, measured on the second print, 2026-11-04; 3 mm, his first estimate, was too little), where the cell lay. Both halves' cavities are 5 mm longer at the top, and the cell moves up with the top wall. Between the cut edge and the cell, from J4 and the leads' exit to the cell's far side, the floor is let down to its 0.4 mm minimum for the leads, splices and tails, and J4's pocket, where the plug lies, goes down as far, so the leads run between them on the flat. The ledge under the cut edge stops flush with the recess's wall: it hung 0.25 mm over it. The leads leave the PCM end on the cell's fore side and run along the cut edge to J4, so no ledge stands under the cut edge from J4 to the inner corner, nor under the board's inner edge for 2.5 mm past the PCM end (Albert's sketch); the ledge along the cell carries on beyond.
- **Hinge on ST-5A cartridges** (`case.tray(half, st5a=True)`). The trays `mise run case` writes, and the closed book's, take Southco ST-5A-10S-33 hinges, the ones ordered (Albert, 2026-11-14), to try the M2 hinge's feel and fitting before metal. Each end is Half A's 7.15 lug and Half B's 16.0 knuckle with a blind 7.45 pocket; Half A's middle knuckles are that much shorter. Half B's key slot points down into the 3.3 mm neck where the barrel leaves the tray, the only place an 11 mm barrel has plastic for it, and splits the neck for the pocket's depth: at 9.0 the knuckle stood on 1.55 mm of whole neck and both snapped off there on the first open and close (Albert, 2026-11-19, dip-3jm.37), so it now runs 8.55 mm past the pocket's blind end. The lug was the adapter's 4.15 pocket alone and broke too easily, a ring split by its key slot (Albert, 2026-11-17): the hinge now sits 3.0 mm deeper and a printed plug (`case.st5a_plug`, `hinge-plug`, print two) closes the lug's outer end, keyed, pressed in flush, 0.1 mm short of the adapter. Its body and key are the cartridge's own 5.5 and 2.3, so it fits as the cartridge does. The MJF variant keeps the 4.15 lug. The hinges are pressed in, not bonded (Albert, 2026-11-13): PETG gives, a snug key slot carries the torque with no play, and epoxy in 6.0 mm bores with 3.0 mm slots did neither. Bores are the body's own 5.5 mm, which prints tight and opens with a 5.5 mm drill, as the pin bores do; key slots are 2.4 mm for the 2.3 mm key. Where bore meets slot the corners are rounded R1.3, past the R1.0 fillets at the key's root, which Southco's STEP model shows and the drawing figures recorded here did not. The lug's key slot runs out through the barrel, since it would otherwise leave a wall under two printed lines, so the lug grips lightly and Half B's knuckle, with 2.3 mm of wall round its bore, does the holding.
- **Hinge on pins** (`case.tray(half)`, still modelled and tested, no longer written: the figures and most tests stand on it). Three knuckles at each end as in MEC-04, a pin through each end, pressed into the owning half (1.4 mm bore; drill to 1.5 if tight) and running in the other (1.7 mm). The middle knuckle (`MIDDLE_KNUCKLE_HALF`, A first) stops short of the flex span: the other half's flex enters the knuckle at every angle from 0 to 180 degrees, so a closed tube there would cut it. Stop feet under the barrel meet on the axis plane at 180 degrees (dip-ctw); the rims stop it at 0. Off the flex span the feet run up to the barrel, so no support is trapped under it (dip-3jm.9). Where Half A's middle knuckle sweeps past Half B's spine wall beside the cell, with no lip behind the wall, it stops 0.7 mm below the board's back face, where it is still two lines wide: at full height the sweep left its top a feather edge, beside the 0.3 mm sweep gap. Where a lip backs the wall, the two stop 0.47 mm below the board's back face, where they are two lines wide together, so the lip there stands 0.33 mm up the board's edge. Both are lower since the axis came down to 0.3 above the rim (2026-11-19): the barrels sweep 0.3 mm deeper into the spine walls.
- **Buttons are plungers in bores** (dip-3jm.16), as the CNC case plans (dip-s5l.5). The wall round each switch is solid back to the board, with a bore through it; a separate printed plunger rides in it, 0.2 mm clear. Its cap stands 0.75 mm proud, elongated for the page pairs (6.0 x 2.6 mm) and round for MENU and SELECT (3.2 mm, ERG-03), as big as the walls allow (dip-3jm.31): the page pair's bores keep 1.2 mm between them, and each cap sits 1.1 mm below its switch, midway between the face's bevel and the seam's line, its nose stepping up to the knob. Each cap's face and each bore's mouth is chamfered 0.3 mm, and a 0.4 mm dish in the fore-edge round each page pair lets a thumb find it without looking. Inside, a flange stops it falling out, its outward face a 45 degree taper that seats in the bore's mouth, and a 2 x 1.2 mm nose meets the knob 0.3 mm off, under the board's edge, so the flange never reaches the board when pressed. Fully pressed (0.3 plus the switch's 0.2), the cap still stands 0.25 proud. The 0.3 covers the knob's swing as the sandwich goes in. The top wall's plungers are 5.7 mm longer, through the thicker wall. Plungers print standing on their caps. The first print's nubs on wall tongues spanned 4 to 5 mm of air.
- **Bigger than the half.** 79.7 x 133.5 against the half's 75 x 118: the fore-edge for the inserts, the top for the cell's plug, with 1.2 mm behind the cell's pocket in the top wall, and the top and bottom walls for the spine-end inserts. A 0.4 mm skin round each closure magnet broke on an earlier print (dip-3jm.13), so every pocket and insert keeps MEC-07's 1.2 mm. The trigger magnet's boss wall is 1.2 mm too.
- **Closure magnets** are 5 x 2 mm only, in the bezel's fore-edge corners, each with 1.2 mm of wall all round. The fore-edge screws hold the bezel down against their pull. 6 and 8 mm (MEC-18) do not fit beside a centred panel. The pockets open at the rim, because a 0.4 mm skin over them printed as a ragged bridge (dip-3jm.2), and each disc is pressed in flush with it, so the closed halves' discs pull hardest (Albert, 2026-11-09).
- **Cover display on a ledge.** The display sits face down over a 0.5 mm ledge in Half A's floor, which also shades its border (SUN-06); the aperture is the active area at every tolerance (Sharp LD-29205C Fig. 14-1). The window only covers the aperture, instead of holding the display through 0.3 mm tape (dip-3jm.4). Nothing is stuck to the display's face (DSP-12): foam pads on the board hold its rear glass perimeter, cut so it sits 0.1 to 0.3 mm clear of the ledge and the pads never squeeze its back (dip-3jm.7, assembly guide section 6). Low guides on the floor, 1.6 mm wide, 1.2 mm high and 0.2 mm off the glass with a 0.8 mm lead-in along their tops, which leaves them a flat top two lines wide, fence it on all four sides wherever the board's parts and the antenna cable leave room, so it drops into place as the sandwich folds in and can't creep on its pads.
- **Covers** are MEC-23's plain tempered rectangles, 117 x 65 over each panel and 75 x 49 for the window, as listed; not measured yet (dip-3jm.32). Each pocket stands `PRINT_GLASS_GAP` off its glass, square cornered. The inner cover lies centred across the panel's pocket and along the bezel, 2.5 mm from the screw heads' counterbores at either end, and laps the panel's pocket 1.07 mm at the sides, 2.8 at the bottom and 8.3 at the top. The window lies centred across the display and 1.0 mm above its centre, lapping the aperture 2.3 mm at the top and 3.9 at the bottom; any higher and its pocket opens into the antenna cable's channel. The ledges' depth waits for the glass's thickness. The CNC case keeps its custom outlines until dip-s5l.15.
- **Clear sheet** is what a hobbyist can buy: 0.6 mm picture-frame acrylic for the inner covers, flush with the rim on a ledge set for it (dip-3jm.31; MEC-19's 0.2 below stays for the CNC case), so the mask vinyl lies flat across the joint, and for the cover window. 0.7 mm acrylic (3.3) is hard to find. The ledges are now set for 0.3 mm tempered glass protectors, silicone included (`PRINT_COVER_SHEET`, the set on order, not yet measured; dip-3jm.32): 0.4 mm deep, whole layers, so the glass sits 0.1 below the rim.

Things to check on the print: that each board drops into its lip without forcing, and doesn't move or rattle once screwed; that each sandwich still swings in without forcing; that the bezels stay down at the spine end and at the fore corners against the magnets' pull; that the inserts went in straight and hold; that the antenna's plug and cable fit their pocket and channel and the spare lies in the gutter; that a USB-C plug seats through its pocket; that U8 still trips reliably at the wider gap (INP-03); that the plungers slide freely, don't rattle, and feel right (ERG-05); that a USB-C plug's overmould enters the 12.75 x 6.9 mm opening far enough to seat (the receptacle face is 1.7 mm inside the outer face); that tweezers pull the microSD card through the T-slot.

### MJF PA12 variant

The same case for MJF PA12 at 3DPeople (Albert, 2026-11-14, dip-3jm.35): a nicer copy of the print case, separate from the CNC case's MJF rehearsal (dip-wvq). `DYADINK_PROCESS=mjf` chooses it when `params.py` is read, and `mise run case:mjf` writes the trays, bezels, buttons and closed book; the jigs and cut sheets are the FDM run's. Their design guide (3dpeople.uk/design-guide and /pa12-nylon-mjf, read 2026-11-14) asks 1.0 mm of every wall and edge, 1.5 mm of a through hole, 0.2 mm between parts that fit together and 0.4 mm of an engraving.

Their guaranteed tolerance (3dpeople.uk/tolerance-accuracy, read 2026-11-14) is ±0.3 mm or ±0.3 %, whichever is greater, with 95 % of parts inside ±0.2 %. Only the glass pockets are widened for it, since glass can't be trimmed (Albert, 2026-11-14): 0.25 mm a side, not 0.15. Every fit is untested, and at the guaranteed limit some close up:

| Fit | Slack in the model | Tolerance on its span | At the limit |
|---|---|---|---|
| Board in the tray's lip (71.6 x 114.6) | 0.4 | 0.30, 0.34 | 0.1 and 0.06 left |
| Panel in its pocket (62.9 x 105.9) | 0.5, 0.6 nominal; 0.2 at the drawing's largest panel | 0.30, 0.32 | clear nominally; 0.1 tight on the largest panel |
| Cover glass in its pocket (65.5 x 117.5) | 0.5 | 0.30, 0.35 | 0.2 and 0.15 left, for the glass's own error |
| Window glass in its pocket (49.5 x 75.5) | 0.5 | 0.30 | 0.2 left |
| Screws through the bezel (holes 126.7 apart) | 0.4 on the diameter | 0.38 a part | open the bezel's holes if tray and bezel differ |
| Knuckles along the spine (133.5) | 0.3 a joint | 0.40 a tray | file a knuckle's end if the trays differ |
| Hinge bore, 5.5 | pressed | 0.3 | drill a tight one, CA a loose one |
| Buttons, magnets, cover display | 0.2, 0.1, 0.2 a side | 0.3 | their free fit is 0.2, close fit 0.1 |

Order all four pieces together, so tray and bezel, and both trays, come out alike. The reset pinhole runs 6.2 mm through solid wall, for which their rule asks 2.1 mm, not 1.5: clear it with a 1.5 mm drill. The inserts are Albert's own 3.5 mm ones in 3.2 mm holes with 1.2 mm of wall, as in the FDM case; 3DPeople's fitted M2 inserts want a 3.1 mm hole 4.4 deep, 2.0 mm of wall and 25 mm of access round each (3dpeople.uk/threaded-inserts-service), which this case does not give.

What differs from the FDM case, each beside its value in `params.py` or under `p.MJF` in `case.py`:

- **Outer faces 0.6 mm further out**, so every skin left under a floor pocket is 1.0 mm (the display's ledge 1.1) and nothing inside moves: 10.0 mm a half, 20.6 closed. The caps centre in the taller walls, 0.3 mm lower, so its buttons are its own.
- **Narrow things are 1.0 mm**, not two 0.4 mm lines: the display guides' tops, the ridge by the cable's corner bay, the floor round each screw hole, the spine wall's crest. Where a lip backs that crest, wall and lip stop 0.62 mm below the board's back face, where they are 1.0 mm together, which leaves the lip 0.18 mm up the board's edge beside the other half's knuckles. Ledge stretches the keep-outs leave under 1.0 mm go (a short stub near Half A's bottom fore corner, and Half B's under the cut edge beside the spine).
- **Bezels.** The spine edge, a feather under the barrels, is blunted to 1.0 mm, and its arc stands 0.3 mm off the barrels, not 0.4, since nothing droops. The cover's ledge stops short of each panel tail's fold, where it was a 0.3 mm skin. The slots over the USB-C receptacle's legs go through the floor.
- **Tray A.** The microSD slot is open to the seam, where 0.65 mm of wall stood over it, and the bezel closes it. The reset pinhole is 1.5 mm.
- **Hinge pockets.** The blind key slot stops 0.25 mm past the key's tip, which leaves 0.75 mm of barrel outside it; an 11 mm barrel allows no more.

Still under 1.0 mm, for 3DPeople to judge at the quote: the engraved board groove in the bezels' 1.0 mm floor (0.6 left under a 1.0 mm line), 0.7 mm over the reset pinhole, the 0.75 mm outside each blind key slot, the buttons' flange rims (0.5), and the run-outs where chamfers meet the screw counterbores and bore mouths.

### Frames variant

Printed black frames screwed down over the glass in place of the vinyl (Albert, 2026-11-14, dip-3jm.36), for either process. `DYADINK_COVERS=frame` chooses it when `params.py` is read; `mise run case:frame` and `mise run case:mjf-frame` write the trays, bezels, the three frames, buttons and closed book into `case-frame` and `case-mjf-frame`. Each frame prints face down, so its countersinks open downwards.

- **Inner frames**, 1.0 mm thick (3DPeople's thinnest wall), out to the bezel's edges and open over the vinyl's window. Each laps its cover glass at least 3.3 mm a side and covers the bezel's screw heads and the panel's FPC folds. The bezel under it is the vinyl case's, so the glass still sits flush with its top and the frame bears on it.
- **The halves meet on the frames**, so the rim, the hinge axis and everything set from them stand 1.0 mm higher: 21.4 mm closed on FDM, 22.6 on MJF, before the leatherette's border. The hinge flex's worst path grows from 23.8 to 25.7 mm, so the variant takes a 27 mm flex (`PRINT_FRAME_FLEX_LENGTH`); the 25 mm one is 0.7 short. The trigger magnet sits 2.0 further from U8, so it grows to two 6 x 2 N52 discs (1.82 times the trip field; two 5 x 2 would give 1.29). The closure magnets come up through the frames, still flush, so their pull is the vinyl case's.
- **Inner frame screws**: six M2 x 4 countersunk self-tappers each, straight into 1.6 mm pilots in the bezel (Albert: screws into the plastic, no inserts), two in the top strip, two in the bottom, two along the fore-edge between the bezel screws. The spine side has 2 mm of bezel between the hinge arc and the cover pocket, so the spine bar is held only at its ends. The pilots stop 0.3 past the screw's tip, over 0.4 mm of bezel on FDM; on MJF, where that would be under 1.0, they run through.
- **Front frame**, 1.5 mm proud of Half A's face round the cover window, so it guards the glass's face too. It laps the window glass 2.0 mm or more a side and opens over the aperture. Four M2 x 5 countersunk self-tappers come in from outside, through the face, into blind pilots in bosses that stand from the tray's floor to 0.3 mm under the board, where the board has no part as it swings in: at y 53 and 100, 9.5 from the spine and at 65.5. The spine side's corners are taken by a tall part and the antenna cable's channel. The front frame stands 1.0 mm proud of the leatherette.
- **Leatherette recess** (Albert, 2026-11-14). Both outer faces take his 0.5 mm leatherette in a recess: a raised border, 2.0 mm wide (the 1.0 mm chamfer and a 1.0 mm flat, as MEC-21's on the CNC case) and 0.5 mm tall, runs round each face's edge, so the leatherette lies flush with it. Each half is 0.5 mm thicker: 23.0 mm closed on FDM, 24.2 on MJF. `leatherette-front.dxf` and `leatherette-back.dxf` are one piece each, 0.3 mm inside the recess and open round the front frame (its corners rounded as the frame's) or the mark.
- **Edges.** Each frame's face carries a 0.5 mm chamfer round its outside (the rim's, on the inner frames) and 0.3 mm round its opening, where it steps down on to the glass (`FRAME_WINDOW_CHAMFER`).

## M2 CNC case

Decided with Albert 2026-10-30 (dip-kh4, dip-ydb, dip-wvq): each half is a 6061 tray and a 6061 inner frame (2026-11-08: the case has no plastic parts), screwed into tapped M2 along the fore wall with no snap groove, its spine end held by the knuckles if the bench test agrees (2026-11-08), built here in `cnc_case.py` round the Rev A boards and printed first in black MJF PA12 as the MEC-09 fit check. Fusion only brushes the trays and draws them for JLCCNC. Epic dip-s5l.

```sh
mise run cnc   # tray-a and tray-b as STEP and STL into mechanical/exports/cnc (not committed)
```

The trays so far (dip-s5l.2). Still to come: the frame (.3).

- **Machinable by construction.** Every cut goes straight in from the rim, the outer face or through a wall, and its plan is a union of shapes a cutter sweeps: R1.5 from the rim, R0.5 from the face and through the walls (JLCCNC: depth / 10 + 0.5, R0.5 to 3 mm deep). `tests/test_cnc_case.py` slices each tray and checks every slice against the cutter, and that each cut from the rim or face has no undercut.
- **Cavity 5.5 mm longer at the top** (123.5 between the old end faces, `CNC_HALF_LENGTH`): 0.5 so Half B's measured cell needs no pocket in the 1.2 mm top wall (MEC-07), and 5 more so the cell clears its plug, which reaches past half-b's cut-out edge once seated in J4 (dip-s5l.11, as on the print). The boards and panels keep their places; the cell moves up. The cell is centred across its slot, so its square corner clears the cavity's R1.5 corner.
- **Board pads, not ledges.** A band round the walls, from each wall to 1 mm under the board's edge, notched clear of every part, connector and switch by the cutter's own sweep.
- **Floors.** 1.0 mm under the recess (MEC-11), 0.8 mm under the module and J4, which then clear by 0.05 mm at datasheet maximum. That is inside JLCCNC's ±0.1 mm standard tolerance, so the MEC-02 drawing must call out those two pockets' depth.
- **Antenna plug and cable** (dip-s5l.13). The U.FL plug on U1 reaches z 0.8, so the floor opens right through under it, a round hole inside the recess that the covering hides (MEC-11). The cable has no channel, since the floor under the leather has no depth to give: it lies on the floor, beside U1 where the spine pads are notched, then inboard of the spine pad, to the middle of the antenna's lower edge, with the antenna flipped so its cable leaves that way. Only U1 hangs low enough to touch it. The spare length, 15 to 23 mm, lies in S-bends on the free floor beside the display pocket.
- **Antenna window** (MEC-03, dip-s5l.6). An opening through Half A's floor, inside the leather recess so nothing shows, 0.3 mm clear of the antenna all round, with the top wall whole. The antenna sits in it, its back stuck to the covering's adhesive, so the covering goes on first and the antenna comes off with it. A 3 mm notch at the middle of the lower edge lets the cable, which leaves that edge sideways, bend up over the floor.
- **Frame screws** (MEC-08, dip-s5l.3). Five blind tapped M2 per half, 5 deep from the rim: three along the fore wall at y 13, 72 and 110, one in each end wall by the spine. Both end walls are 4.4 thick for them (`CNC_END_WALL`), which takes the halves to 129.9 long with the cavity where it was; the USB-C plug now has to enter 4.9 past the outer face. Half A's bottom screw stands fore of the USB-C opening.
- **Cell** (Half B). Ribs 1.0 wide locate it on the two sides the walls don't, 0.3 clear and lower than the cell, the lower one stopping short of where its leads leave the PCM. Between the board's cut edge and the cell the floor is let down to 0.5, JLCCNC's minimum, for the leads, splices and tails (print: dip-3jm.22).
- **Hinge** (MEC-04, dip-s5l.4). One Southco ST-5A-10S-33 per end. Along the spine: A's 4.15 lug, B's barrel to the flex span, the open flex span, A's barrel, B's 4.15 lug, with 0.2 joints. Each hinge goes in from the outer end, housing first, through the lug into the barrel's blind 7.45 pocket, book closed (J-ST-5A notes E, F), and is bonded with retaining compound kept off its split. The pockets are plain, at JLCCNC's standard tolerance: bore 5.7, key slot 2.5 wide with corners for its depth, sized to clear the cartridge with the pocket 0.1 small (`CNC_HINGE_POCKET`). That is not Southco's press-fit prep, so one needs a bench test. The barrel's key slot points 60 degrees down into the web; the lug's mirrors it so they line up as fitted, and leaves about 0.63 at its corner, under MEC-07's 1.2 and over JLCCNC's 0.5. Barrels are flat both sides (MEC-15), 4.2 either side of the axis: at the spine wall's inside face so the boards drop straight in and a cutter from the rim reaches every wall, and the same on the far side so a board also lifts straight out of the hinged book when it lies open. The frame's spine end is held by screws instead.
- **Buttons** (INP-01, dip-s5l.5). Six aluminium caps in bores, two shapes (`cap-page`, four off; `cap-round`, two off), sized as on the print (dip-3jm.31) but centred on the body thickness (MEC-22). Each has a straight flange, stopped by the wall behind it, and a nose 0.15 off the knob. The page pair's bores go through the 5 mm fore wall into one flange pocket cut from the rim, in a 0.4 mm dish in the fore-edge. MENU and SELECT stand 5 mm in from the top wall, so a boss from the wall carries each bore; it runs on to the top pad on its fore side. The frame has to cover the pocket on the rim and clear the boss (z 7.3).
- **Hinge stops** (PHY-04, dip-ctw). The ST-4A turns 360 degrees, so the case stops it: the rims close the book, and two feet per half, 2.6 high under the barrel, meet on the plane through the axis when open flat. They stay off the flex span, which bows down past the outer face open flat (y 34.65 to 48.75, each foot's cove stopping there). Their outer edge carries MEC-24's chamfer. Each foot-face error of 0.1 mm tilts the open book about 0.8 degrees, so the MEC-02 drawing calls them out.
- **Leather recess.** 0.6 deep, a 2.0 mm border on every side (MEC-16's radius is under the R0.5 cutter past 2.2), the fore-edge too: the 1.0 mm chamfer and a 1.0 mm brushed flat (MEC-21).
- **Chamfered edges** (MEC-20, MEC-24): at 45°, 1.0 mm round the whole outer face, the fore-edge, its corners and the spine alike, and 0.5 mm round the rim (2026-11-14; until then 0.5 mm round both and 1.5 mm along the fore-edge, which ended awkwardly on the end edges). The end-mill corner test leaves those bands to the chamfer tests.
- **Cover display.** As on the print: the display rests face down on a 0.3 mm ledge round the aperture (the stack's tape layer), under a window the display's size, flush in a 0.7 mm pocket. The FPC's pocket leaves 0.55 mm over the recess beyond the display's edge, JLCCNC's minimum being 0.5.
- **Trigger magnet** in a rib from the fore wall: a boss on its own would leave a gap to the wall narrower than the cutter.
- **As wide as the print** (78.8 at the fore face, `cnc_case.FORE`), so the frame's fore corners can hold the closure magnets with MEC-07's wall all round, as the print's bezel does (dip-3jm.15, Albert 2026-11-03). Only the outside moves: the fore wall is 5 mm of solid, still 0.5 mm off the board's edge, so it locates the board with no ribs and gives the button caps a 5 mm bore (dip-s5l.5). About 10 g of aluminium a half; it can be pocketed from the rim between the buttons later.
- **Frame corner pockets.** Above the board's back face, each fore corner is cut back from the rim to MEC-07's wall, room for the frame's magnet corner and its gap (`frame_corner_pockets`). They stop at the board, so it still drops straight in and stays located.
- **No closure magnets in the tray.** They go in blind pockets in the aluminium frame's fore corners (dip-s5l.3), pulling through its skin as MEC-17 asks.
- **Walls round USB-C and microSD** stay 1.2 mm. MEC-07 asks for thicker, but the board is 0.5 mm from the wall, so there is no room inside. A full 1.2 mm wall is left above each opening to the rim.

## Rev B size study

`revb.py` (dip-lly.5) asks how far each edge of a half can come in once Rev B mounts its boards on SMT standoffs under the panel, turns J4 and moves the cell down. Run `uv run python mechanical/reference/revb.py` for the table; `tests/test_revb.py` holds it to the CNC case's rules. It is a study, not a model of Rev B.

## Alternative 2 hinge study

`hinge_alt2.py` (dip-3jm.29) asks whether the hinge flex can be hidden at every angle in a closed barrel on the Rev A boards as ordered. Half A's flex enters a knuckle of A's, Half B's enters one of B's about 30 mm lower down, and between them the flex wraps the axis as a helix that winds half a turn as the book opens. Half B's end jogs across B's tray floor and reaches J1 by two U-turns. Run `uv run python mechanical/reference/hinge_alt2.py` for the numbers; `tests/test_hinge_alt2.py` holds them to the bend rules, the closed barrel, the boards' parts and cell, and the flex's pin order. It changes nothing in `case.py`.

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

- `HALF_WIDTH` = 75.0: PHY-01 says approximately 75 mm.
- `HALF_LENGTH` = 118.0: PHY-01 says approximately 118 mm.
- `PANEL_HINGE_MARGIN` = 6.315: the width beyond the panel, split evenly between spine and fore-edge. The hinge (2026-09-27) was sized round this split; the CNC case sets it.
- `PANEL_BOTTOM_MARGIN` = 6.335: the length beyond the panel, split evenly between top and bottom.
- `FPC_THICKNESS` = 0.3: not stated at the fold; 0.3 is the thickness at the contacts, stiffener included (Good Display, 2026-10-08), so it errs thick.
- `FPC_BEND_RADIUS_MAX` = 2.5: the largest bend radius the connector positions take. Each tail ends where it would at this radius with no straight drop, and a tighter bend drops further before it turns. Good Display's minimum is 1.0 (2026-10-08), so this is only how loosely the real fold may set; if the fit check shows it sets looser, the connectors move down.
- `FPC_CLEARANCE` = 0.5: from each FPC to the notch it folds through, from the fold to the case wall, and the margin on its part keep-out.
- `FH34_FPC_END` = 1.25: where an inserted FPC's end sits above the FH34SRJ footprint origin. The catalogue gives no insertion depth; the fold's straight drop takes up the error.
- `FH34_SLOT_HEIGHT` = 0.5: the FPC's mid-plane below the board inside an FH34SRJ, which is 1.0 mm high. Not drawn. Sets where the hinge flex leaves each connector.
- `HINGE_FLEX_END_LENGTH` = 4.0: the straight, stiffened length at each end of the hinge flex, Hirose's 2.5 mm stiffener plus 1.5 mm.
- `HINGE_FLEX_SLACK` = 1.0: hinge flex length over its tightest closed path. The printed prototype sets the real slack (MEC-09), and three lengths are made: `HINGE_FLEX_VARIANTS`.
- `ANTENNA_WINDOW_LENGTH` = 25.0: the MCU-03 minimum.
- `ANTENNA_WINDOW_HEIGHT` = 8.0: the MCU-03 minimum.
- `ANTENNA_WINDOW_CENTRE_X` = 37.5: centred on Half A's top edge; MEC-03 sets it in CAD. The top edge itself is settled: the bottom edge was ruled out on 2026-10-01 (dip-4dx).
- `RELAY_BOARD_SIZE` = 16.0 × 7.0: M2's antenna relay board, sized round two U.FL-R-SMT-1 courtyards 10 mm apart with 1.2 mm to each edge, and mounted by tape. Its place in the case is set in `case.py` (dip-4dx, dip-s5l.6).
- `FUNCTION_BUTTON_FROM_CORNER` = 12.5: the midpoint of ERG-02's 10 to 15 mm.
- `MAGNET_DIAMETER` = 8.0: the largest MEC-18 candidate, so the keep-out errs large.
- `MAGNET_INSET` = 6.0: magnet centre from the fore-edge and from the end edge.
- `BOARD_TO_WALL` = 0.5: board edge to the inside of the wall.
- `BOARD_CORNER_RADIUS` = 1.0: board outline corners.
- `COVER_GLASS_TOL` = 0.1: the glass maker's outline tolerance, until the quote (dip-s5l.9).
- `COVER_PRINT_REGISTRATION` = 0.1: the printed border's registration to the glass edge, until the quote (dip-s5l.9).
- `VINYL_THICKNESS` = 0.15: the print's black vinyl mask, adhesive included (dip-3jm.26). Albert measured 0.15 with the backing paper on (2026-11-16), so it errs thick; measure a piece stuck down. The closed book's rim gap takes a layer on each rim.
- `FRONT_FRAME_THICKNESS` = 1.5: how proud the frames variant's front frame stands of Half A's face, the least that seats a countersunk M2 head. Albert's call on the look (dip-3jm.36).
- `FRAME_SCREW_PILOT` = 1.6: the frames' pilot holes for M2 thread-forming screws in PETG and PA12. Try it in a test piece; open it if the screw binds or the boss splits.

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
| Active area (DWG) | 55.68 × 92.80, 3.34 from the left edge, 9.79 above the bottom edge | |
| Mylar (DWG) | x 0.30 to 62.07, from 4.8 above the bottom edge, with tabs reaching 8.0 below it at x 0.30 to 8.00 and 53.87 to 62.07 | Front view only. Good Display, 2026-10-08 (second reply): protective film with pull-tabs, removed before assembly, so nothing in the case allows for it |
| Bending area | Marked on the panel FPC immediately below the glass edge | Good Display, 2026-10-08: bending starts at the glass edge, on both FPCs |
| Minimum bend radius | 1.0 inner, both FPCs | Good Display, 2026-10-08 (MEC-06). `FPC_BEND_RADIUS` |
| Thickness at the contacts | 0.3, stiffener included, both FPCs | Good Display, 2026-10-08. Matches the FH34SRJ's 0.3 mm FPC |
| Contact side | Panel FPC: front, stiffener on the back. Frontlight FPC: back | Good Display, 2026-10-08. Either works in an FH34SRJ, which contacts both faces |

**Still unknown:**
- FPC thickness at the fold, where there is no stiffener.
- The driver IC's exact outline. The DWG does not draw it, and Good Display will not give it: they say the light bar already covers it.
- Whether a real panel matches the drawing. Check one with calipers when the panels arrive.
