# Reference model

[Download the finished models](../) or use the commands below to regenerate them locally. The output paths below refer to the working build folders.

A parametric model of the dyad.ink envelope, written in build123d. This model exists so that KiCad and Fusion work from the same numbers, and so those numbers are asserted by tests. The [Rev B case](../../docs/rev-b-fdm.md) has its own generator and component capture. The model also builds the Rev A print case (below), an FDM case round the boards as ordered, and is where the M2 CNC case is built (decided 2026-10-30, dip-ydb), the print case ported to aluminium: Fusion imports its STEP only for the brushed finish, the MEC-02 drawing and the JLCCNC order (dip-s5l).

## Outputs

| File | Consumer |
|---|---|
| `mechanical/exports/envelope.step` | Import into Fusion as a reference body |
| `mechanical/exports/board-main.dxf` | KiCad board outline, Half A, with keep-out under the cover display |
| `mechanical/exports/board-half-b.dxf` | KiCad board outline, Half B |
| `mechanical/exports/board-main-revb.dxf`, `board-half-b-revb.dxf` | The same for Rev B (below) |
| `mechanical/exports/revb-fdm/` | Rev B assemblies, print files, one-piece wrap, fastener sections and renders. Rebuild locally with `mise run case:revb` and `mise run case:revb-render`. |
| `mechanical/exports/envelope.stl` | Print on the H2D for a proportions check |
| `mechanical/exports/hinge-flex-25.dxf`, `hinge-flex-22.1.dxf` | Flat Rev A outlines for FDM and CNC respectively. Geometry only |
| `mechanical/exports/cover-glass-panel.{dxf,step}`, `cover-glass-window.{dxf,step}` | AliExpress glass fit references. Each DXF contains the outline and each STEP a single solid |

## Build

```sh
mise run model       # regenerate the reference exports
mise run test:mech   # the tests, as CI runs them
```

The reference files from `mise run model` are checked in. The separate case builds stay local under `mechanical/exports/`. `tests/test_exports.py` fails when they no longer match `params.py`, so change a number, run `mise run model`, and commit both. The build is deterministic: an unchanged model leaves the files byte for byte unchanged.

| File | What |
|---|---|
| `params.py` | Every number, each citing its requirement ID or panel table row |
| `model.py` | The solids and board outlines, built from `params.py` |
| `build.py` | Writes the exports |
| `tests/` | The spec, asserted |

## Rev B

Use `mise run case:revb` for [the Rev B FDM prototype](../../docs/rev-b-fdm.md). It sets `DYADINK_REV=B`, runs [fit and closure checks](check_revb.py), builds [the case](revb_case.py) and draws [six sections](revb_sections.py). `mise run model` generates the board outlines for both revisions. The default `mise run case` and `mise run cnc` still build Rev A.

The [routed boards](../../docs/rev-b-order.md) measure 70.37 × 109.53 mm. The printed body is 78.6 × 122 mm per half and 22 mm closed across the wrap. The shell and carrier locate on a 0.8 mm perimeter step. The PCB nuts bear on the board, with 0.60 mm above them. Three spine ears reduce the longest fixing interval to 38 mm. Check the 0.20 mm clearance between the panel backer and the board on the first print.

The dimensions below use the board layout frame. The FDM model adds 4 mm to board y coordinates. The 77.6 × 119.3 mm target is a separate size study.

- **Halves:** PHY-01 77.6 x 119.3 (Albert, 2026-12-11, dip-lly.5): from the panel, the spine face 5.05, the fore face 10.15, each end face 7.0. The model's half is the MEC-07 box inside the CNC case's 4.4 mm end walls and its 3.8 mm magnet strip, 73.77 x 112.93; the boards keep Rev A's 1.7 inset, 70.37 x 109.53.
- **J1 (USB-C):** C3020051's notch, 10.40 x 4.95 (dip-lly.8; the maker's is 10.20, opened for JLCPCB's regular outline), at x 64.78 between the FPC notch and the fore edge: under the turned module its pads had 0.70 to route through (Albert, 2026-12-12). The microSD (J2) turns 90 degrees above it, its card through the fore wall centred 20.2 up (`SD_FORE_Y`).
- **Half-b:** cut 43.89 up for the cell, which moves down with the top wall (dip-lly.2); the FH34D hinge connectors sit at y 34.4 (J1) and 36.9 (J6), giving a 2.5 mm jog on the 16.5 mm wide flex (dip-lly.25).
- **Placement:** `place.toml` holds Rev B's layout since 2026-12-12 (`params.PLACE_REV`), so the tests that hold a board's placement to the model run in Rev B. `board_parts.json` stays Rev A's, verified against `76e124a44`, which corrects three component models after `rev-a.2`. Run `mise run case:parts` with full Git history to compare every box without changing the saved capture. The temporary STEP exports exclude mated plugs. Run `mise exec -- bash scripts/revb-parts.sh` to verify the separate Rev B capture.
- **J4:** its plug lies in a 5.5 x 8.0 notch in half-b's cut edge, its lead end 30 from the spine where the cell's leads leave, J4 0.5 back from the notch's end facing the fore edge, so the plug heads for the spine (dip-lly.2).
- **Hinge flex path:** `KEEPOUT_HINGE_FLEX` keeps parts off the flex's way in, from the spine edge to J6 and J1, across its 16.5 and FPC_CLEARANCE either side (dip-lly.16).
- **Case work** The board outlines, placement constraints and hinge flex outlines are in the model. The [wire-spine study](sketch_wire_spine.py) remains available for reference. The Rev B decision in dip-lly.17 carries forward the single flex and leatherette bridge. The [Rev B FDM prototype](../../docs/rev-b-fdm.md) has its own assembly, wrap and fit checks.
- **Printed assembly.** The LCD starts 31.4 mm up the shell, including the 4 mm offset and a further 0.5 mm to clear the radio. The top antenna recess clears it by 13.55 mm. The USB-C nose sits 3.05 mm inside the bottom edge with a plug recess. The microSD slot is centred 24.2 mm up the fore-edge.
- **Hinge.** [The sweep](revb_route.py) models the 20.5 mm cable, 24.8 mm unbonded bridge and a 5.47 mm gap. Use the updated wrap DXF for the three spine tabs per side. See the [physical checks and radius limit](../../docs/rev-b-fdm.md#what-the-checks-establish).

## Rev A print case

Assembly: `docs/print-case-assembly.md`.

Use PETG-CF on the H2D with a hardened 0.4 mm nozzle and 0.2 mm layers. Use PLA only for support interfaces and set 900 mm³ flushing volume in both directions. See the [assembly guide](../../docs/print-case-assembly.md) for part orientation and support placement.

```sh
mise run case         # STLs, cover and leatherette DXFs and case-closed.step into mechanical/exports/case (not committed)
mise run case:parts   # verify pinned Rev A part heights without overwriting board_parts.json
mise run figures      # redraw case-stack, case-plan and sandwich in docs/figures from the model
```

The current Rev A print uses a free-running pin hinge, ten heat-set inserts, printed frames over the glass, a hinge flex secured with strong adhesive tape and a one-piece leatherette wrap. The 5.47 mm gap matches the field hinge in `6748918`. Cycle the taped cable and wrap before relying on the fold. The printed tray retains the local component clearance from the field board even though the later board export omits that component. See the [assembly guide](../../docs/print-case-assembly.md) for H2D settings, the one-piece wrap and its matching rims.

Each half is a **tray** (outer face, walls up to the board's back face, the lip and ledges the board sits in, inserts, knuckles, stop feet), a **bezel** on top of it and an **inner frame** on the bezel, the whole outline wide (panel, cover and closure magnet pockets on a 1.0 mm floor). Reworked after the first print, whose 0.3 mm bezel floor barely printed, whose snaps let go and whose boards rattled (dip-3jm.17), and again after the second, which had no room for the antenna's plug and cable (dip-3jm.19), whose boards were hard to place and keep in place (dip-3jm.20), whose bezels lifted at the spine end (dip-3jm.21), and which had no room for the cell's plug and leads (dip-3jm.22). The print is for feel and firmware, so it is thicker and longer than the spec's half where that helps.

The boards have no holes, so they are clamped: each sits in a lip 0.2 mm off its outline at board height, on ledges level with its component face, taped to the bezel's floor, which lands on the walls (no preload since dip-3jm.23). The bezel, board and panel go in together: the panel's tails join the board to the panel through the bezel's floor, so they can't go in one at a time. Nothing of the small hinge turns inside the spine face, so the sandwich drops straight in; five M2 screws into heat-set inserts in the tray hold it, three through its fore band and one at the spine end of each of the top and bottom walls, and the inner frame's spine screws hold its spine edge. `board_parts.json` holds every part's box from the boards' STEP, so the lip, ledges and floor pockets keep clear of real parts, and each part's keep-out reaches fore by the way it swings in (`case.swing_shift`).

| Piece | Prints | Notes |
|---|---|---|
| `tray-a.stl`, `tray-b.stl` | Outer face down | On 1.5 mm piano wire pins, the trays to print (Albert, 2026-11-19). Support under the outside of the barrel, and in Half A's window pocket. Five heat-set inserts: three in the fore-edge, one at the spine end of the top and of the bottom wall |
| `bezel-a.stl`, `bezel-b.stl` | Floor down | 1.0 mm floor; 0.2 mm layers are fine |
| `frame-a.stl`, `frame-b.stl`, `frame-front.stl` | Face down | The inner frames and the front frame, so each countersink opens downwards. No support |
| `button-page.stl` (four), `button-top.stl` (two) | Standing on the cap | The button plungers. No support |
| `jig-5-display.stl` | Face down, legs up | Places the cover display on its double-sided pads, on the sandwich: registered on the board's fore, top and spine edges, its window `DISPLAY_GAP` off the glass as the floor's guides are, so the display is stuck down where they expect it. Its plate stands 2.3 mm off the board, over every part 2.0 mm or lower, and opens round the ESP32 module and the FPC's fold (Albert, 2026-11-25: two displays lost to torn ribbons while the loose display rode on them) |
| `inner-cover.dxf` | Fit reference | Two purchased 117 × 65 mm tempered glass panel covers |
| `cover-window.dxf` | Fit reference | One purchased 75 × 50 mm tempered glass window |
| `leatherette-wrap.dxf` | Cut one | 0.5 mm leatherette with a 13.5 mm wide tab and the original 26.301 mm bridge between spine edges. Tape the faces only and guide the bridge into one inward fold. |
| `rim-a-wrap.stl`, `rim-b-wrap.stl` | Visible face down, no support | The rims open where the tab crosses the spine. Glue the 1 mm body to each flat face and leave the 1 mm lip free over the wrap. |

Bench parts: 1.5 mm piano wire for two 16.5 mm pins; four 5 x 2 mm closure magnets; two 6 x 2 mm N52 trigger magnets, stacked; ten M2 x 4 mm heat-set inserts, 3.5 mm OD, and ten M2 x 5 screws, socket or pan head; twenty-one M2 x 4 countersunk self-tappers, twenty for the inner frames and one for the bottom of the front frame, and four M2 x 5 for its sides; the 25 mm hinge flex.

How it departs from the spec, on purpose:

- **Glass.** Both FDM and CNC use the same clear tempered glass protectors from [AliExpress item 1005012988087817](https://www.aliexpress.com/item/1005012988087817.html) (MEC-23). Before fitting, warm all three loose protectors with a hot air gun away from the reader and cell. Gently peel off the softened silicone adhesive to avoid damaging the glass. Measure each piece after it cools. The window ordered as 75 × 49 mm measured 75 × 50 mm. See the [buy list](../../docs/buy-list.md#glass-covers).
- **Outer faces.** The FDM case has no leather recess. The wrap lies on the flat faces under the printed rim lips. The window pocket is 0.40 mm deep, leaving 0.70 mm of material between its floor and the display ledge.
- **Stack.** A 1.0 mm bezel floor and a 1.0 mm inner frame put the rim 10.4 mm above each bare outer face. The hinge axis sits 0.6 mm above the rim, giving a nominal 22.0 mm closed spine thickness before the wrap. The fore edges close first. Check the Hall sensor with both trigger magnets fitted.
- **Bezel on the walls.** The tray's walls stop at the board's back face and the bezel sits on them, out to the outer faces, so its edges are 5 to 9 mm of solid instead of a frame inside 1.2 mm walls. Its floor closes the top of the round button bores. Over the USB-C receptacle's four through-hole shell legs, the only such joints on either board, the floor is let in 0.6 mm in a slot each side of the opening, so their solder can't hold that corner of the bezel up (dip-3jm.30).
- **A lip round the board.** At board height the tray is solid out to the walls from 0.2 mm off the board's bounding box, clear of the keep-outs. The keep-outs leave little of it on Half A's bottom edge (USB-C, reset, microSD, the FPC folds), its spine edge along U1 and its top edge (the antenna cable), and Half B's top edge (the cell cut-out); the lip on the other edges and the tape to the bezel place it there. No ledge stands under the FPC notch's inner edge, between the panel's two tails, nor beside Half A's reset switch: what the keep-outs left there was a peg and a fin under two lines wide, 3.2 mm tall. Half A's bottom insert stands 1.2 mm from the reset pinhole, which crosses the wall at its height.
- **Nothing grips the board's edge** (dip-3jm.20). Crush ribs on the walls stood 0.15 mm into the board's outline so it would click in. On the bench they were too tight and pushed the boards off position (Albert, 2026-11-13), so they are gone: the lip stands 0.2 mm off the board all round and a test holds the tray to that. Before it goes in, each board is taped to the underside of its bezel's floor, so the sandwich is one rigid piece: a 1.0 mm wide, 0.4 mm deep groove there, two layers so first-layer squish can't close it, traces the board's outline to show where it goes, and thin transfer tape on the flat floor along the board's fore, top and bottom margins holds it, so the tape lifts nothing (dip-3jm.23). Guides that stood below the floor were ruled out: the bezel prints floor down.
- **Screws.** Five M2 x 5 per half into M2 x 4 inserts with MEC-07's wall all round, heads in a 4.4 mm counterbore below the rim. Three go through the bezel's fore band, at y 13, 72 and 110, the end ones as close to the closure magnets as their clearance allows, since the magnets pull the bezel's fore corners up (dip-3jm.23); the fore-edge stands out to 79.7 so the inserts in the tray and the counterbores in the bezel both keep that wall. Screws on the fore-edge alone let the bezel lift at the spine end (dip-3jm.21), so one more goes in at the spine end of the top and of the bottom wall, 6.5 mm from the spine, and both walls stand out 5 mm to take them: the case runs from y -5.0 to 128.5. Half A's bottom one stands just fore of the USB-C opening; every insert on Half A is over 10 mm from the antenna (MCU-03).
- **Half A's bottom wall runs straight** (dip-3jm.27). The USB-C plug enters a 12.55 x 6.7 mm pocket through the full wall, USB-IF's largest overmould (12.35 x 6.5) with 0.1 mm round it (0.2 was just too big, 2026-11-25), its ends full round since 2026-11-25 so less of the board shows, its mouth flared at 45 degrees and its lower edge in the face's bevel; the card slot runs through, with a 3 mm notch under its middle for a tweezer tip under the card (dip-3jm.31): a T in the end face, nothing on the outer face. The reset pinhole runs through the full wall.
- **Finish** (dip-3jm.31). 45 degree chamfers on the fore, top and bottom edges: 1.0 mm round each outer face, the fore-edge too (MEC-20 since 2026-11-14: a 1.5 mm one there met the rest awkwardly on the end edges), 0.5 mm round each rim, and 0.4 mm each side of the tray-bezel joint, so it reads as a V shadow line rather than a step. The spine edge is the hinge's: rim and seam bevels stop at the knuckle sweep, and each outer face's spine edge, where it meets the stop feet, is rounded 1.0 mm. Each knuckle's ends are chamfered 0.3 mm, the reset pinhole has a 2.4 mm countersink, and `dyad.ink` is debossed 0.4 mm in Half B's back, 7 mm high so every stroke prints at least a line wide, mirrored in plan so it reads from outside, with the back's leatherette cut round it.
- **Rounded outer corners.** The fore corners are rounded 7.7 mm at the bottom and 8.2 at the top: as large as keeps MEC-07's wall round the cavity's corners.
- **Antenna cable** (dip-3jm.19). The plug, mated on U1's U.FL, stands 2.5 mm off the module and reaches 4 mm from the receptacle's axis (Hirose U.FL catalogue p2, U.FL-LP-068); the floor is pocketed under that reach, and fore by the way it swings in. The 1.13 mm cable (Kyocera AVX W3 datasheet) leaves the pocket in a stub let into the floor down to its 0.4 mm minimum, under U1's can, then runs in a groove 0.7 mm deep that leaves 1.0 mm of floor: up the spine wall past U1, stepping inboard of the spine ledge in the flex span, up to a bay in the top spine corner, then to the antenna's spine end. The whole channel was 0.4 mm of floor at first, for 95 mm along the spine, and Half A's floor snapped along it with the hinges in (Albert, 2026-11-19, dip-3jm.38); nothing hangs within 1.7 mm of the cable in the groove. Behind the antenna a gutter, 10 mm wide, cut into the top wall on the full floor, takes the cable as it leaves the antenna's top edge and the spare length. The route to the antenna's spine end is about 119 mm, so the shortest cable (146 mm) reaches an exit anywhere in the half of the antenna nearer the spine; the datasheet doesn't give where on its edge the cable leaves. The ledges give way along the channel past U1 and in the corner bay.
- **Room for the cell's plug** (dip-3jm.22). Seated in J4, the plug and its wire bend reach 5 mm past half-b's cut-out edge (Albert, measured on the second print, 2026-11-04; 3 mm, his first estimate, was too little), where the cell lay. Both halves' cavities are 5 mm longer at the top, and the cell moves up with the top wall. Between the cut edge and the cell, from J4 and the leads' exit to the cell's far side, the floor is let down to its 0.4 mm minimum for the leads, splices and tails, and J4's pocket, where the plug lies, goes down as far, so the leads run between them on the flat. The ledge under the cut edge stops flush with the recess's wall: it hung 0.25 mm over it. The leads leave the PCM end on the cell's fore side and run along the cut edge to J4, so no ledge stands under the cut edge from J4 to the inner corner, nor under the board's inner edge for 2.5 mm past the PCM end (Albert's sketch); the ledge along the cell carries on beyond.
- **Hinge on pins** (since 2026-11-19; the ST-5A hinges' torque was too much for the plastic, dip-3jm.37). Nothing holds the book at an angle: the closure magnets keep it shut and the stop feet set it flat. Three knuckles at each end as in MEC-04, a pin through each end, pressed into the owning half (1.4 mm bore; drill to 1.5 if tight) and running in the other (1.7 mm). The middle knuckle (`MIDDLE_KNUCKLE_HALF`, A first) stops short of the flex span: the other half's flex enters the knuckle at every angle from 0 to 180 degrees, so a closed tube there would cut it. Stop feet under the barrel meet on the axis plane at 180 degrees (dip-ctw); the rims stop it at 0. The feet run up to the barrel, so no support is trapped under it (dip-3jm.9), and stop short across the flex span (y 34.65 to 48.75), as the old CNC case's did: open flat the 25 mm flex's spare looped about 5.2 mm down between the spine walls, and feet meeting under it pinched it (dip-3jm.39, 2026-11-20). The one-piece leatherette bridge spans the gap.
- **Buttons are plungers in bores** (dip-3jm.16), as the old CNC case had them (dip-s5l.5). The wall round each switch is solid back to the board, with a bore through it; a separate printed plunger rides in it, 0.2 mm clear. Its cap stands 0.75 mm proud, elongated for the page pairs (6.0 x 2.6 mm) and square for MENU and SELECT (4.0 wide x 3.2 high, 0.3 corners, ERG-03), as big as the walls allow (dip-3jm.31): they were round, 3.2 mm, until the round plunger turned in its bore and its nose, off its axis, swung off the knob, so they pressed worse than the page pair (Albert, 2026-11-25). Neither shape can turn now. The page pair's bores keep 1.2 mm between them, and each cap sits 1.1 mm below its switch, midway between the face's bevel and the seam's line, its nose stepping up to the knob. Each cap's face and each bore's mouth is chamfered 0.3 mm, and a 0.4 mm dish in the fore-edge round each page pair lets a thumb find it without looking. Inside, a flange stops it falling out, its outward face a 45 degree taper that seats in the bore's mouth, and a 2 x 1.2 mm nose meets the knob 0.3 mm off, under the board's edge, so the flange never reaches the board when pressed. Fully pressed (0.3 plus the switch's 0.2), the cap still stands 0.25 proud. The 0.3 covers the knob's swing as the sandwich goes in. The top wall's plungers are 5.7 mm longer, through the thicker wall. Plungers print standing on their caps. The first print's nubs on wall tongues spanned 4 to 5 mm of air.
- **Bigger than the half.** 79.7 x 133.5 against the half's 75 x 118: the fore-edge for the inserts, the top for the cell's plug, with 1.2 mm behind the cell's pocket in the top wall, and the top and bottom walls for the spine-end inserts. A 0.4 mm skin round each closure magnet broke on an earlier print (dip-3jm.13), so every pocket and insert keeps MEC-07's 1.2 mm. The trigger magnet's boss wall is 1.2 mm too.
- **Closure magnets** are 5 x 2 mm only, in the bezel's fore-edge corners, each with 1.2 mm of wall all round. The fore-edge screws hold the bezel down against their pull. 6 and 8 mm (MEC-18) do not fit beside a centred panel. The pockets open at the rim, because a 0.4 mm skin over them printed as a ragged bridge (dip-3jm.2), and each disc is pressed in flush with it, so the closed halves' discs pull hardest (Albert, 2026-11-09).
- **Cover display on a ledge.** The display sits face down over a 0.70 mm ledge in Half A's floor, which also shades its border (SUN-06); the aperture is the active area at every tolerance (Sharp LD-29205C Fig. 14-1). The window only covers the aperture, instead of holding the display through 0.3 mm tape (dip-3jm.4). Nothing is stuck to the display's face (DSP-12): foam pads on the board hold its rear glass perimeter, cut so it sits 0.1 to 0.3 mm clear of the ledge and the pads never squeeze its back (dip-3jm.7, assembly guide section 6). Low guides on the floor, 1.6 mm wide, 1.2 mm high and 0.2 mm off the glass with a 0.8 mm lead-in along their tops, which leaves them a flat top two lines wide, fence it on all four sides wherever the board's parts and the antenna cable leave room, so it drops into place as the sandwich folds in and can't creep on its pads.
- **Inner covers.** Seat each bare 117 × 65 mm cover on the bezel ledge under the inner frame. The 117.4 × 65.4 mm pocket is 0.40 mm deep. The model allows 0.30 mm for the cover. Verify the bare thickness before closing the frame.
- **Window.** The 75 × 50 mm glass measured 0.40 mm with silicone and 0.30 mm after peeling it off to prevent dust pickup. About 0.10 mm double-sided tape on the ledge brings the bare glass flush in the 75.5 × 50.5 × 0.40 mm pocket. Keep adhesive off the display.

Things to check on the print: that each board drops into its lip without forcing, and doesn't move or rattle once screwed; that each sandwich drops in without forcing; that the bezels and frames stay down at the spine and at the fore corners against the magnets' pull, and the book closes; that the inserts went in straight and hold; that the antenna's plug and cable fit their pocket and channel and the spare lies in the gutter; that a USB-C plug seats through its pocket; that U8 still trips reliably at the wider gap (INP-03); that the plungers slide freely, don't rattle, and feel right (ERG-05); that a USB-C plug's overmould enters the 12.55 x 6.7 mm opening far enough to seat (the receptacle face is 1.7 mm inside the outer face); that tweezers pull the microSD card through the T-slot.

### Printed frames

Printed black frames screwed down over the glass (Albert, 2026-11-14, dip-3jm.36), in place of the black vinyl masks the case had before. Each frame prints face down, so its countersinks open downwards.

- **Inner frames**, 1.0 mm thick, out to the bezel's edges. Each opens inside the panel's active area at every tolerance (0.75 mm in across, 0.8 along, about six pixels a side), since a grey band runs inside the drawing's viewing area up to the pixels (Albert's photo of a bare panel, 2026-11-24; `case.frame_window`). Each laps its cover glass at least 5.4 mm a side and covers the bezel's screw heads, the panel's grey border, the frontlight strip and the FPC folds. The frame overlaps the glass perimeter. Check that the frame seats fully without loading the panel.
- **The halves meet on the frames**, so the rim, the hinge axis and everything set from them stand 1.0 mm higher: 22.0 mm closed. Use the [25 mm hinge flex](#rev-a-hinge-flex-lengths). The trigger magnet sits 2.0 further from U8, so it is two 6 x 2 N52 discs (1.61 times the trip field; two 5 x 2 would give 1.14). The closure magnets come up through the frames, flush.
- **Inner frame screws**: ten M2 x 4 countersunk self-tappers each, straight into 1.6 mm pilots in the bezel (Albert: screws into the plastic, no inserts): one in each fore corner, where the six-screw frames lifted (Albert, 2026-11-25), one near each spine corner, where the ten-screw frames lifted and caught the other half's knuckles (Albert, 2026-12-05; Half A's lower spine screw at local y = 11.5 mm, past the USB-C opening), one midway along the top strip and one along the bottom, two along the fore-edge between the bezel screws, and two along the spine (below). Each frame's spine edge stands 0.2 mm in from the spine face (FRAME_SPINE_SETBACK; FDM only), and the spine countersinks keep 1.0 to it rather than MEC-07's 1.2 (Albert accepted). The pilots stop 0.3 past the screw's tip, over 0.4 mm of bezel.
- **Front frame**, 1.5 mm proud of Half A's face round the cover window, so it guards the glass's face too. It laps the window glass 2.0 mm or more a side and opens over the aperture; the window glass sits flush with the outer face under it. Four M2 x 5 countersunk self-tappers come in from outside, through the face, into blind pilots in bosses that stand from the tray's floor to 0.3 mm under the board, where the board has no part: at y 53 and 100, 9.5 from the spine and at 65.5. The spine side's corners are taken by a tall part and the antenna cable's channel. A fifth, M2 x 4, holds the middle of the bottom at (37.5, 25), where the frame lifted and the glass slid out (Albert, 2026-12-30, dip-3jm.59): its boss stops 3.2 mm off the face, under the parts there, and the frame's bottom bar is 7.2 mm deeper for it. The CNC frame has no fifth screw. The front frame stands 1.0 mm proud of the leatherette.
- **Leatherette.** The one-piece wrap covers both flat faces. Glue the printed rims around the outer edges, leaving the tab free across the hinge. The lips stand 0.6 mm off the face and overlap the wrap by 0.7 mm.
- **Edges.** Each frame's face carries a 0.5 mm chamfer round its outside (the rim's, on the inner frames) and 0.3 mm round its opening, where it steps down on to the glass (`FRAME_WINDOW_CHAMFER`).

### Small hinge

Albert, 2026-11-27 (dip-3jm.40): thin frames bulged at the spine and kept the book from closing on the 11 mm barrel. The knuckles are a 5.0 mm barrel on the 1.5 mm pins, 1.65 mm (four lines) round the 1.7 run bore. The pin axis is at X = −2.735 mm and Z = 10.90 mm, 0.60 mm above the rim. The barrel projects 5.235 mm past the spine face when closed. The spine faces are 5.47 mm apart when flat. The bezels and frames have no spine arc and run out to the spine face, and the sandwich drops straight in. Each frame takes two screws along the spine, 1.2 mm in from the spine face round the countersink (x 3.2), at y 30 and 85; each countersink stands 2 mm off the flex span. The strip is 4.8 wide, too narrow for MEC-07 both ways: beside the glass's 0.4 mm ledge at the bezel's top each pilot keeps 0.8 (two lines) towards the glass (Albert).

**Hinge flex retention.** Seat and lock the flex, then tape each stationary end with strong adhesive tape. The printed slot floor from dip-3jm.46 remains, with its R0.5 outer edge and original 0.50 mm slot height. Keep the tape edge at least 0.85 mm inboard of each spine face so the bend can move freely.

### Rev A hinge flex lengths

Use a **25 mm Rev A flex** for the FDM case. Keep the 0.60 mm lateral jog. The outline is a mechanical reference. Confirm the [25 mm KiCad layout](../../hardware/hinge-flex/hinge-flex-25.kicad_pcb) is released before ordering. For CNC A-06, see [the CNC fold](#m2-cnc-case).

Measure tip to tip including both stiffened ends. At J6 and J1 the footprint origin is 4.50 mm inside the case spine. The [24-pin STEP](../../hardware/lib/dyadink.3dshapes/FFC-SMD_24P-P0.50_FH34SRJ-24S-0.5SH-H1.0.step) has a mouth at Y = −1.55 and a stop at −0.05 mm, checked between contacts and near the slot edge. Full seating gives 1.50 mm insertion and 4.45 mm from spine to tip on each half. The old 5.75 mm estimate added 2.60 mm overall. The nominal slot centre is 0.494 mm above the mounting plane.

The [Hirose FH34SRJ catalogue](https://www.hirose.com/product/p/CL0580-1255-6-50) shows 1.50 ± 0.30 mm of exposed contact and a 2.50 ± 0.30 mm stiffener on pp. 8–9. Those dimensions do not specify insertion tolerance. Check the seating line as shown on p. 17. The [Rev B FH34D](https://www.hirose.com/en/product/p/CL0580-1279-0-50) has only a box model here. Its seat remains unverified.

The FDM trial uses the original 26.301 mm bridge and 0.07 mm flex. The cable lifts off 0.12–0.70 mm inside each slot. At those positions the shortest R2.10 path peaks at 24.245 mm closed, leaving 0.755 mm spare. Storing the full 25 mm takes a tighter bend past 100°, down to R1.80 flat. The crown clears the rim by 0.090 mm. Minimum wrap clearance is 0.334 mm near 162°. The wrap shoulders rise 1.15 mm beyond the back covering flat. Check on a table.

Mark both seated ends at the socket mouths. Check for movement and intermittent continuity through the full sweep in both directions. Repeat with the wrap temporarily taped and inspect for drag and wear before bonding.

## M2 CNC case

**[A-06](../rev-a/cnc/) is the current Rev A CNC release. Hold machining pending [physical checks and shop acceptance](../../docs/cnc-release.md#before-machining).** Keep earlier parts separate. A-06 changes the outer floors, panel ledge, frames, screw lengths, magnet pockets, cable and wrap.

Use the [22.10 mm Rev A trial cable outline](../exports/hinge-flex-22.1.dxf) with a 0.60 mm jog. Keep the stiffeners flat and leave 1.50 mm free inside each slot. The spine gap is 4.55 mm flat. The [modeled fold](cnc_route.py) holds R2.10 through 150° and reaches R1.789 flat. The closed assembly includes a 13.1 mm wide envelope covering both socket positions. Check the [physical fit](jlccnc/INSPECTION.md) on the new stack.

Run `mise run cnc:order` to regenerate `mechanical/exports/cnc/JLCCNC-A-06.zip`. [Order guide](jlccnc/ORDER.md) · [Receiving checks and USB-C estimate](jlccnc/INSPECTION.md).

Run `mise run cnc:walls -- --a06 mechanical/exports/cnc/JLCCNC-A-06/01-metal` to check the seven exported solids. The A-06 check requires the enclosed microSD roof at its specified location, area and thickness. Omit `--a06` to flag every planar overlap below 0.80 mm, including the roof. Inspect curved surfaces and edge transitions separately.

See the [first aluminium case release plan](../../docs/cnc-release.md) for the Rev A drawing review, physical checks and Rev B differences.

The A-06 case ports the three-part print to 6061-T6 with an integral panel ledge on Half A for the existing Rev A boards. `cnc_case.py` builds it on `case.py`'s boards, keep-outs, parts, panel and glass; `params.py`'s "M2 CNC case" section holds its own numbers, `CNC_` prefixed where they differ from the print's. The print's geometry is the default; what metal and PHY-02 change is listed below. The two-part build it replaces (56e964e, dip-s5l.18) merged the bezel into the frame, so the board had 0.5 mm of play to the walls and the panel was held by tape alone; its machinability tests, offset helpers, hinge, plungers, openings, antenna window, front frame and coverings are reused here.

```sh
mise run cnc   # STEP and STL of every part, the one-piece wrap DXF and case-closed.step into mechanical/exports/cnc (not committed)
```

| Part | Made | What it is |
|---|---|---|
| `tray-a`, `tray-b` | 6061-T6, JLCCNC | The print's tray: the outer face with its leather recess, the walls up to the board's back face, the lip 0.2 off the board and the ledges under its edge, the floor pockets, the knuckles and stop feet, the bores' lower halves, five tapped M1.6 for the bezel. Half A: the cover display's window, ledge, aperture and guides, USB-C, microSD with its tweezer notch, reset, the U.FL plug's opening, the antenna window and the front frame's bosses; Half B: the cell's guides and lead recess and the trigger magnet's boss |
| `bezel-a`, `bezel-b` | 6061-T6, JLCCNC | 2.80 mm on A including a 0.80 mm panel ledge, 2.00 mm on B. Each bezel clamps its board, locates the panel and carries the closure magnets. Fasteners include five countersunk M1.6 into the tray, ten tapped holes for the inner frame |
| `frame-a`, `frame-b` | 6061-T6, JLCCNC | The inner frame, 1.70 mm on the bezel, out to the spine face, with the cover in a seat in its underside under a 1.30 mm lap, its opening inside the active area (SUN-01); 0.80 mm over each closure magnet; ten countersunk M1.6 into the bezel |
| `frame-front` | 6061-T6, JLCCNC | As the print's: 1.5 mm proud of Half A's face, lapping the cover window, four countersunk M1.6 from outside into bosses tapped from the face (MEC-13) |
| `plunger-sprue` | JLC3DP resin | The print's six plungers at this case's lengths, on one runner |
| `leatherette-wrap.dxf` | One-piece covering (MEC-14) | Outside up, window on the right, 0.4 mm clear of the front frame |

The ordered resin rehearsal (dip-s5l.21) predates the one-piece wrap. Rehearse the revised tray pair before machining.

**Hinge wrap (dip-s5l.27).** Cut the CNC pattern at 1:1 in mm. It measures 176.45 × 125.9 mm. The exposed bridge is 22.85 × 13.5 mm between the two spine faces. The outline includes the extra 2 mm across each border. Both trays now carry the 0.6 mm recess through the spine border at the flex. The 14.1 mm opening leaves 0.3 mm nominal clearance per end. Keep the R0.5 roots on the pattern and the recess.

Start with a paper template. With the book closed, align the window and both inset panels. Use temporary tape on the faces only. Leave the strip across both borders and the entire hinge free. The closed STEP models 0.5 mm leatherette over 0.1 mm tape and two tangent bends. The 22.85 mm run is a trial length for the CNC stack. Check the [cable and fold](jlccnc/INSPECTION.md) before final bonding.

**Bench parts**

- Two Ø1.5 × 16 mm hardened dowels (ISO 8734).
- ISO 7046 countersunk screws, M1.6 × 6 for bezel A (five), M1.6 × 5 for bezel B (five), M1.6 × 3 for the inner frames (twenty) and M1.6 × 4 for the front frame (four). See [engagement and blind depths](jlccnc/INSPECTION.md#hardware-and-receiving-checks).
- Four Ø5 × 2 mm N52 closure magnets and one Ø5 × 3 mm N52 wake magnet for Half B.
- One 22.10 mm Rev A trial flex, thin transfer tape and epoxy. Use the print's display jig (`jig-5-display.stl`, `mise run case`) to locate the cover display on the board.

**Assembly after the dry fit**

1. Check closure polarity and wake operation before bonding. Epoxy the four closure discs into the bezel pockets and the wake magnet into Half B’s boss.
2. Insert the plungers from inside the trays. Align the boards using the interrupted outline grooves. Apply thin transfer tape on the flat bezel surface under each board.
3. Route the panel tails to the boards. Tape the A panel to the 2 mm perimeter ledge, clear of the J1 reliefs and tail openings. Tape the B panel to the board. Lower each assembly inside its tray lip and secure it with the five correct screws for that side.
4. Tape each cover to its inner frame’s glass lip. Seat the frames on the bezels and install ten screws per frame. Verify that the glass clears the panel.
5. Join the halves on the two matched dowels. Each passes through A’s outer knuckle and B’s running bore into A’s blind land. Fit the outer window on its tape, then install the front frame.

The cutter tests in `tests/test_cnc_case.py`, `test_cnc_bezel.py` and `test_cnc_frame.py` compare sections at selected cutting depths. [The wall check](cnc_walls.py) flags opposing planar faces less than 0.80 mm apart. Review curved features, edge transitions, thread diameters and tool access separately. Run `mise run cnc:walls -- --a06 mechanical/rev-a/cnc/01-metal` on the published set. The enclosed microSD roof on A remains the only flagged planar section and needs explicit shop acceptance at 0.565 mm nominal.

A-06 keeps the 78.8 × 129.9 mm outline. Face to rim measures 10.80 mm on A and 9.60 on B. The closed book measures 20.40 mm at the fore-edge and 20.60 at the spine, exceeding PHY-02. Allow 22.10 over the window frame. The 3.95 mm barrel axis stays 2.273 mm outside the spine and 0.10 above the rim. The cover now lies 1.40 mm below the rim. The 10.43 mm gap to U8 exceeds the 8.3 mm target. Verify sleep and wake on hardware.

How it departs from the print, and why:

- **Half A panel support.** Tape the panel to the 0.80 mm ledge, interrupted for J1 and both tails. B retains tape directly on the PCB. The flat USB-C roof measures 1.00 mm before the mouth flare and seam bevel.
- **J1 under the glass.** Two 0.90 mm deep slots clear four shell joints and break through the ledge. The spine slot opens the panel corner relief and leaves 1.00 mm of support. At x 15.62, y 7.80 the panel sits 0.90 mm above the board. [Measure the joints](jlccnc/INSPECTION.md) and check panel tail reach before bonding.
- **Tapped M1.6 throughout.** Ten screws through each inner frame engage 1.30 mm of bezel and stop at least 0.70 mm before the underside. Keep the screw axes unchanged. The finer 0.10 mm seam leaves 0.80 mm beside the end countersinks.
- **The outline is PHY-01's**, 78.8 x 129.9 against the print's 79.7 x 133.5: the end walls are CNC_END_WALL, and the fore corners take the print's rule, R5.9.
- **Closure magnets.** Each 5 × 2 mm magnet sits under a 0.80 mm skin. The pockets leave 1.60 mm of bezel A and 0.80 mm of bezel B. Check closure force across both skins before bonding.
- **Button bores.** Keep the 4.30 mm centre in the PCB model coordinates. The extra stock grows outwards. The controls retain the same position relative to their switches.
- **Cutter clearance.** The lip and the ledges stand a cutter's radius (1.2) off every keep-out, not on it, so the ledges are shorter than the print's (three sides or more still hold each board). The panel's pocket is dog-boned; the cover's seat follows the glass's R1 corners (the print's pocket has square corners); the flanges' pockets are a cutter's radius wider than the flanges; the display guides stop 1.3 short of the display pocket's corners, so its dog-bones clear them, and fill to the front frame's bosses where the gap between was under a cutter.
- **The folds** pass through openings under the cover. Stop the PCB groove short of the magnet pockets, spine edge, fold openings and J1 slots to prevent thin strips.
- **The stop feet stand 0.1 off the spine face above the walls** (CNC_FRAME_GAP), so the bezel and frame go in past them at JLCCNC's tolerance; the print's meet at zero.
- **Kept from the two-part build, not the print**: the cover in the frame's seat (above), the leather recess depth (MEC-10, MEC-11), the antenna in a window through the floor (MEC-03; the print's lies on its plastic floor) and its cable route on the floor, the U.FL opening through the floor, the cell's guides (the cutter's radius round the cell's keep-out leaves the print's ledges none there), the hinge on dowels (`CNC_PIN_BORE_PRESS` and `CNC_PIN_BORE_RUN` nominal, CNC_HINGE_RAISE 0.1), the plungers on a sprue, the microSD slot's full round ends (1.89 tall, R0.94), the window pocket for bare 0.3 mm glass, the front frame, the single trigger disc.
- **Dropped from the two-part build**: the panel jigs (the bezel's pocket places the panel), the hat, skirt and corner blocks, the top switches' bosses (the lip carries the top bores), the end walls' second screws.

How it departs from the spec, and why:

- **MEC-05** The pocket walls locate both panels without a jig. Only Half B retains the direct board bond.
- **MEC-07** The end threads keep 1.10 mm to the cavity. The end countersinks keep 0.80 mm to the seam.
- **MEC-08** The inner frames retain two screws along the spine and less than 1.5 diameters of thread engagement.
- **Edge treatment** A has a square tray top edge, a 0.50 mm outer chamfer and a 0.10 mm USB lead-in. The port mouth retains 0.80 mm nominal. The Ø1.20 mm reset bore has a Ø1.35 mm countersink. B keeps the 1.00 mm outer chamfer.
- **Open flex** The modeled crown clears the rim by 0.0608 mm and the inward leatherette fold by about 0.067 mm flat. Verify cable retention and life with the actual wrap.

### A-06 machining limits

- `CNC_PIN_BORE_PRESS` is 1.50 mm nominal in Half A. Use the A-06 drawing for the finished fit.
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

- `HALF_WIDTH` = 75.0: PHY-01 said approximately 75 mm. Rev B: 73.77, PHY-01's 77.57 less the magnet strip; the board mounting holes (dip-lly.1) constrain the board's fore edge.
- `HALF_LENGTH` = 118.0: PHY-01 said approximately 118 mm. Rev B: 112.93, PHY-01's length less the end walls' excess over MEC-07.
- `PANEL_HINGE_MARGIN` = 6.315: the width beyond the panel, split evenly between spine and fore-edge. The hinge (2026-09-27) was sized round this split; the CNC case sets it. Rev B: PHY-01's 5.05.
- `PANEL_BOTTOM_MARGIN` = 6.335: the length beyond the panel, split evenly between top and bottom.
- `FPC_THICKNESS` = 0.3: not stated at the fold; 0.3 is the thickness at the contacts, stiffener included (Good Display, 2026-10-08), so it errs thick.
- `FPC_BEND_RADIUS_MAX` = 2.5: the largest bend radius the connector positions take. Each tail ends where it would at this radius with no straight drop, and a tighter bend drops further before it turns. Good Display's minimum is 1.0 (2026-10-08), so this is only how loosely the real fold may set; if the fit check shows it sets looser, the connectors move down.
- `FPC_CLEARANCE` = 0.5: from each FPC to the notch it folds through, from the fold to the case wall, and the margin on its part keep-out.
- `FH34_FPC_END` = 1.25 mm in the legacy layout.
- `FH34_SLOT_HEIGHT` = 0.5 mm in that layout. The Rev A hinge sweep uses the STEP seat above.
- `HINGE_FLEX_END_LENGTH` = 4.0: the straight, stiffened length at each end of the hinge flex, Hirose's 2.5 mm stiffener plus 1.5 mm.
- `HINGE_FLEX_SLACK` and `HINGE_FLEX_VARIANTS` describe the historical board envelope only. See [Rev A hinge flex lengths](#rev-a-hinge-flex-lengths) for both cases.
- `ANTENNA_WINDOW_LENGTH` = 25.0: the MCU-03 minimum.
- `ANTENNA_WINDOW_HEIGHT` = 8.0: the MCU-03 minimum.
- `ANTENNA_WINDOW_CENTRE_X` = 37.5: centred on Half A's top edge; MEC-03 sets it in CAD. The top edge itself is settled: the bottom edge was ruled out on 2026-10-01 (dip-4dx).
- `RELAY_BOARD_SIZE` = 16.0 × 7.0: M2's antenna relay board, sized round two U.FL-R-SMT-1 courtyards 10 mm apart with 1.2 mm to each edge, and mounted by tape. Its place in the case is set in `case.py` (dip-4dx, dip-s5l.6).
- `FUNCTION_BUTTON_FROM_CORNER` = 12.5: the midpoint of ERG-02's 10 to 15 mm. Rev B: 11.5, so MENU's pads clear the antenna keep-out.
- `MAGNET_DIAMETER` = 8.0: the largest MEC-18 candidate, so the keep-out errs large.
- `MAGNET_INSET` = 6.0: magnet centre from the fore-edge and from the end edge.
- `BOARD_TO_WALL` = 0.5: board edge to the inside of the wall.
- `BOARD_CORNER_RADIUS` = 1.0: board outline corners.
- `COVER_GLASS_TOL` = 0.1 mm in the legacy 0.7 mm board envelope only.
- `COVER_PRINT_REGISTRATION` = 0.1 mm for the old envelope mask. Both current cases use plain stock glass and opaque frames.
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
