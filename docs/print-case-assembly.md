# Rev A print case: assembly

How to print, prepare and assemble the Rev A FDM case (dip-3jm) round the Rev A boards. The design and its reasons are in `mechanical/reference/README.md`, Rev A print case. Every dimension here comes from `mechanical/reference/params.py`; if the two disagree, the code is right and this page is stale.

The default case uses PETG-CF on the H2D, printed frames screwed over the glass (dip-3jm.36), bare outer faces with one leatherette strip over the hinge flex, and the small pin hinge (dip-3jm.40). `mise run case` writes it.

**Choose one set of parts before printing.** The dimensions below exclude the hinge and buttons. Both sets use the same glass, boards, pins and magnets. The 3MF files contain geometry only.

| Build | Body | Bezel fastening |
|---|---|---|
| `mise run case` | 79.7 × 133.5 mm | Heat-set inserts for repeated assembly |
| `mise run case:compact` | 78.9 × 131.9 mm | Ten M2 × 5 mm pan-head self-tappers for plastic, five per tray |

For the compact case use all parts and cutting patterns from `mechanical/exports/case-compact/`, including the shorter plungers. Skip the inserts and their tools throughout this guide. Check a screw in a spare 1.6 mm pilot before assembly. Stop if the plastic splits or the thread strips. Drive the bezel screws by hand until snug. The drawings show the insert version.

Each half is three printed pieces: a **tray** (outer face, walls up to the board, the lip and ledges the board sits in, heat-set inserts, hinge knuckles), a **bezel** (sits on the tray's walls, holds the panel, its cover and the closure magnets, clamps the board, screws down) and an inner **frame** (screws over the bezel, the cover glass and the screw heads). Half A also has a **front frame** over its cover window. Half A carries the main board, the cover display, USB-C, microSD and the long middle knuckle. Half B carries half-b, the cell and the trigger magnet.

The boards have no holes, so they are clamped. Each sits in a lip at board height, on ledges along the tray walls, component side down, with 0.2 mm round its edges; nothing grips it. The bezel sits on the walls and its 1.0 mm floor presses the board down. The bezel, panel and board go in as one sandwich, the board taped to the bezel's floor, lowered straight into the tray: the hinge is a 5.0 mm barrel on 1.5 mm pins with its axis 2.73 mm outside the spine edge, nothing of it turns inside the spine face, and the bezel has no spine arc. Five M2 screws into heat-set inserts hold it: three along its fore-edge and one at the spine end of its top and of its bottom edge. The panel and the inner cover are taped into the bezel, and the inner frame, on ten M2 × 4 countersunk self-tapping screws, covers the bezel's screw heads, the panel's border and the glass's edge. The cover display is held from behind by foam pads on the board, face down just clear of a ledge in Half A's floor; nothing touches its face (DSP-12). The panel tails and the hinge flex are held only by their connectors.

This is the third design. The second (dip-3jm.17) fixed the first print's 0.3 mm bezel floor, which barely printed, its snaps, which let go, and its rattling boards. On the bench the second print had no room for the antenna's plug and cable (dip-3jm.19), its boards were hard to place and keep in place (dip-3jm.20), its bezels lifted at the spine end with screws only along the fore-edge (dip-3jm.21), and the cell's plug and leads had no room (dip-3jm.22). This one adds a channel and gutter for the antenna cable, tape and a guide groove that join each board to its bezel, and a screw at each spine end of the top and bottom walls, which stand out 5 mm further to take them. It leaves 5 mm for the cell's plug, with a recess and a clear path for its leads. Its outer fore corners are rounded. The case is 79.7 × 133.5 mm. The case figures are cut from the model by `mise run figures`.

![Sections through the case: one half's stack and what holds each layer, the panel tails folding under the board, the hinge flex in the closed book, and a button and a screw in detail](figures/case-stack.svg)

## 1. What you need

**H2D settings.** Use PETG-CF with a hardened 0.4 mm nozzle and 0.2 mm layers. Use PLA only for support interfaces. Set both PETG-CF to PLA and PLA to PETG-CF flushing volumes to 900 mm³. Keep purge material out of the parts and their infill.

**Printed** (from `mise run case`, in `mechanical/exports/case/`; each piece comes as an `.stl` and a `.3mf`, the same mesh):

| File | Orientation | Settings |
|---|---|---|
| `tray-a.stl`, `tray-b.stl` | Outer face down, as exported | PETG-CF with PLA support interfaces. They turn on 1.5 mm piano wire pins (Albert, 2026-11-19). Tree support from the plate under the outside of the hinge barrel, and on `tray-a`, painted support from the plate in the window pocket, under the display's ledge. Nothing else. The inserts go in after printing (section 2). `tray-b`'s debossed mark is two layers into the bed face: the third layer bridges the letters, so no support there |
| `bezel-a.stl`, `bezel-b.stl` | Floor down, as exported | 0.2 mm layers are fine: the floor is 1.0 mm, five layers. The closure magnet pockets and the screw counterbores open upwards. No support |
| `frame-a.stl`, `frame-b.stl` | Face down, as exported | The inner frames, 1.0 mm thick. Face down, so each countersink opens downwards. No support |
| `frame-guard-a.stl`, `frame-guard-b.stl` | Face down, as exported | Optional pair **in place of** the two inner frames. Use only if the cable rolls towards the outside. Check it in section 7 before fitting the frames |
| `frame-front.stl` | Face down, as exported | The frame over Half A's cover window, 1.5 mm proud of the face. No support |
| `button-page.stl`, `button-top.stl` | Standing on the cap, as exported | Four page plungers and two square ones for MENU and SELECT. The flange's underside is a 45 degree taper, so no support. A brim helps them stay put |
| `jig-1-strip.stl` to `jig-4-window-width.stl` | As exported, hook up | Scoring bars for the clear sheet (section 2). No support |
| `jig-5-display.stl` | As exported, face down, legs up | Places the cover display on its pads (section 6, step 7). No support |

**Covers:** the plain tempered glass rectangles of MEC-23, 117 × 65 mm over each panel and 75 × 50 mm for the cover display window (dip-3jm.32; Albert measured the set on 2026-11-19: the listing gave the window as 75 × 49). The covers are taken as 0.3 mm thick, silicone included. Peel the window's silicone off, as it picks up dust: it is 0.3 mm thick without. Each pocket takes its glass with room to spare round it: 65.4 × 117.4 mm for a cover, 50.5 × 75.5 mm for the window. A cover's pocket is 0.4 mm deep, where it sits perfectly flat (Albert, 2026-11-19), 0.1 mm below the rim. The window's is 0.4 mm deep, the next whole layer over its glass, so it sits 0.1 mm below Half A's face, never proud, on a shim of thin double-sided tape.

**Clear sheet,** in place of the glass: 0.6 mm picture-frame acrylic (12 × 8 inch sheets, sold online), cut to the same sizes. One sheet covers all three parts. Measure it with calipers: the inner covers' ledge is 0.4 mm deep, set for 0.3 mm tempered glass protectors (dip-3jm.32), which sit 0.1 mm below the rim, so a thicker sheet stands proud. 0.6 mm acrylic stands 0.2 mm proud and 0.7 mm 0.3. The window's pocket is 0.4 mm deep, so 0.6 mm acrylic stands 0.2 mm proud there. Polycarbonate fits but scratches easily: if that is what you have, put a gloss hard-coated screen protector film on its outer face before cutting (never matte, SUN-07).

- Inner covers, `inner-cover.dxf`, twice (65 × 117 mm). All three parts are rectangles, scored by hand along the printed scoring bars and snapped (section 2). Acrylic is past the H2D blade's 0.5 mm limit ([H2D tech specs](https://bambulab.com/en/h2d/tech-specs): 45° × 0.35 mm blade, 50 to 600 gf, 0.5 mm maximum, read 2026-10-25) and does not cut on a blue diode laser, which Bambu lists for dark acrylic only (0.5 mm PETG does cut on the blade). Keep the protective film on until the last step.
- Cover window, `cover-window.dxf`, once (50 × 75 mm, 1.5 mm wider than the display each side), from the same sheet.
- Don't use 1 mm sheet for the inner covers: it stands above the rim and the covers would press into each other when the book closes.
- One piece of 0.5 mm leatherette from `leatherette-wrap-spine.dxf`, 34.01 × 13.5 mm. Leave the outer faces bare and omit both printed rims. The full-face patterns and rims are optional alternatives in section 8.

**Bench parts:**

- Both Rev A boards, both panels (GDEQ0426T82-FL01C), the cover display (LS032B7DD02), the cell (Jauch LP305166JH+PCM) and its NTC (Semitec 103JT-075), a clone SH 1.0 3-pin housing and three contacts, the 27 mm hinge flex in black (JLCPCB; the 36 mm one creases and stands out of the spine, dip-3jm.23, and the 25 mm one is 1.2 mm short once the frames are on), the M1 antenna (Kyocera AVX W3P35X8W04-U150D3B0A).
- 1.5 mm piano wire for two pins, each 16.5 mm long, plus a spare.
- Six N52 discs: four 5 × 2 mm for closure, two 6 × 2 mm stacked to trigger the hall sensor.
- Ten M2 × 4 mm heat-set inserts, 3.5 mm OD, and ten M2 × 5 screws, socket or pan head, for the bezels: five of each per half.
- M2 × 4 mm countersunk self-tapping screws for the inner frames, ten per frame, and four M2 × 5 mm countersunk self-tappers for the front frame. They cut their own thread: no inserts.
- Adhesive transfer tape (adhesive only, no carrier) for the panels, the inner covers and the cover window.
- Double-sided foam tape for the cover display's four pads, about 3 mm in all, in one layer or stacked (section 6).
- Epoxy or CA for the magnets and pins only.
- Never put tape or glue on the cover display's face, and never let it hang by its FPC (Sharp LD-29205C handling precaution 12 and note 8-1-3, DSP-12).
- For the cell: AWG28 stranded wire, 1.5 mm heatshrink, Kapton tape.

- For the FDM USB-C edge mask, black electrically insulating PCB coating and a fine applicator. Keep the cured film at or below 0.05 mm.
- For the FDM card slot, fine flat tweezers that open to 11.4 mm. The model allows straight tips 0.6 mm wide by 0.7 mm high over the last 9 mm.

**Tools:** a heat-set insert tip for the soldering iron (or a clean conical tip), a driver to suit the M2 screws, a pin vice with 1.5 and 1.6 mm drills, a cut-off disc or hardened cutters for the wire, a fine file, tweezers, a thin blade, an acrylic scoring knife or a sturdy craft knife, calipers, a soldering iron, an SH 1.0 crimp tool, a multimeter.

## 2. Prepare the prints

1. **Check Half A's handedness** (dip-3jm.6). STLs exported before 28 October 2026 printed `tray-a` and `bezel-a` as mirror images; reprint them if yours are older. Lay `tray-a` inner face up with its bottom edge, the one with the USB-C and microSD openings, towards you: the knuckles must be on the right, and the USB-C opening near them. On `bezel-a`, floor down, the USB-C cut-out in its bottom edge must also be at the right-hand end. Half B's pieces and the jigs were never affected.
2. Remove the support under each barrel. Leave the 0.25 mm lead-ins at the entrances to the four press bores intact. Clean the pin bores at both ends of each tray. Check the 0.4 mm axial gaps between knuckles for strings or support residue.
3. **Pin bores.** Half A's knuckles (the two end knuckles and the ends of the middle knuckle) hold the pins tight; Half B's two knuckles turn on them.
   - Each of Half B's knuckles has a tight band, 2 mm long, in its middle, that gives the hinge a little friction. Wrap tape round the 1.6 mm drill 2 mm from its tip and run it into each end of each knuckle by hand, up to the tape, so the wire turns freely there.
   - Run the 1.5 mm drill through each knuckle. That sizes the band to the wire. Try the wire in Half B alone: it should turn with a light drag. Too stiff: run the 1.6 mm drill through the band as well, and the hinge turns free.
   - Try the wire in Half A's bores. It should press in firmly. If it will not go, open them with the 1.5 mm drill and plan to fix the pins with a drop of CA.
4. **Buttons.** Each button is a printed plunger in a bore through the wall. Clear any strings from the bores with the blade, and push each plunger in from inside the tray, cap first: the four elongated ones go in the fore-edges, the two square ones in the top edges. Each should slide freely and stop on its flange. They stay in from here on; the board holds them once it is in.
5. **Inserts.** Each tray has five holes in the top of the wall the bezel sits on: three in its fore-edge, and one at the spine end of the top and of the bottom wall. On Half A the bottom one stands just fore of the USB-C opening. Press an M2 × 4 insert into each with the iron at the insert maker's setting for PETG, straight down, until its top is flush with the wall's top face; don't push it below. Let them cool, then run a screw into each and out again, so the threads are known to work before there is a panel to break. The frames' screws need no inserts.
6. Check a panel with calipers against the drawing (62.37 × 105.33 × 1.8 mm), as the reference model README asks.
7. **Clear sheet.** Each scoring bar is as wide as the piece it cuts. Lay it on the sheet with the film still on, press its hook against a straight edge, and hold it flat with a spread hand. Run the knife along the bar's far edge from end to end, a light pass first, then five to ten more; keep the blade against the plastic without pressing into it. Snap over a table edge, scored side up. Hook on a factory edge wherever you can: a snapped edge can carry a small lip. Cut in this order:
   - `jig-1-strip`: across the short side of the sheet, giving a strip 117 mm wide and 203 mm long.
   - `jig-2-cover`: across the strip, from a factory end, twice: the two inner covers.
   - `jig-3-window-length`: across the offcut (about 73 × 117 mm), hooked on its factory end, giving 75 mm.
   - `jig-4-window-width`: across that piece, giving the 50 × 75 mm window. Neither of its long edges is a factory edge, so file any lip off the one you hook on.
   - Check each piece in its pocket before peeling the film.

   ![Using the scoring bars: the bar in section, the cut order, and the snap](figures/scoring-jig.svg)

### If it is the resin case (`mise run case:sla`)

The same steps, with these changes (dip-3jm.44; the reference model README's "SLA resin" section has the reasons):

- **No inserts.** Heat-set inserts crack resin. Drill each of the ten 1.6 mm pilots in the trays to 1.6, and each frame pilot too: resin holes print small. The bezel screws are M2 × 5 pan-head self-tappers for plastic; drive them snug, no more.
- **Buttons come on a sprue.** Cut each plunger off `button-sprue` at its gate with flush cutters and sand the nub flush with the flange's edge; it sits hidden in the wall. Four elongated, two square, as above.
- **Pin bores.** Expect to open Half B's with the 1.6 mm drill and Half A's with the 1.5, then fix the pins with a drop of CA if they go in loose.
- The glass pockets are 0.1 mm a side larger, so a cover can sit slightly off centre: centre it by eye before the frame goes on.

## 3. Join the trays

1. Cut two pins 16.5 mm long and file the ends square.
2. Lay the trays open flat, inner faces up, and mesh the knuckles: at each end, Half A's outer knuckle, Half B's knuckle, then Half A's middle knuckle.
3. Push a pin in from each end face until it is flush. It runs through Half B's knuckle into a blind hole in Half A's middle knuckle.
4. Swing the hinge from closed to flat. The rims meet at 0 degrees and the stop feet under the barrel meet at 180, either side of the gap the flex loops into. Nothing should bind on the way. The pins give the hinge no friction: the closure magnets hold the book shut, and nothing holds it part open.

![The knuckles along the spine, and one end cut along the axis showing the pin through Half A's end knuckle and Half B's knuckle into a blind hole in Half A's middle knuckle](figures/hinge-pins.svg)

## 4. Magnets

Polarity first: snap two discs together and mark the faces that touch. Those faces must point **towards the rim**, one disc in each half, so the halves attract. Do the same for the second pair.

1. **Closure magnets**, two 5 × 2 mm per bezel. The pockets are in the bezel's fore-edge corners, open at the rim side. Put a small drop of epoxy or CA in the pocket and drop the disc in, marked face up. Press it down with a flat plastic card laid across the rim, not a steel rule, which the disc will grab, and hold until the glue grips, so the disc ends flush with the rim. Keep glue off its top face. From here on, keep the two bezels apart: their corners snap together.
2. **Trigger magnet**, Half B only. It sits in the round boss on Half B's floor, near the fore-edge, a little above halfway up (local x 68, y 70 of 118). It faces the hall sensor U8 across the closed book. It is two 6 × 2 mm discs stacked: the raised hinge (dip-3jm.23) and the frames open the closed gap, and two 6 × 2 give 1.61 times U8's trip field where two 5 × 2 would give 1.14. U8 (DRV5032FA) is omnipolar, so either face can point up. Fix the pair so its top is flush with the boss.

Let the CA and epoxy from sections 3 and 4 cure and air out for a day before the cover display goes in: Sharp warns that fumes from curing adhesives can corrode or discolour it (LD-29205C set-design precautions 11 and 14).

![Both halves open flat, inner faces up, bezels in: the closure magnets in the bezels' fore-edge corners, the five screws in each half, the button plungers, U8 and the trigger magnet opposite it, the antenna cable's path on Half A, and the barrel; and the closure magnets' polarity in a closed corner](figures/case-plan.svg)

## 5. Re-terminate the cell

The Jauch cell comes with two bare leads and no NTC. Its plug goes into half-b's J4: **pin 1 VBAT, pin 2 NTC, pin 3 GND** (`schematic.md` J4, VERIFY 22). Do this before the cell goes near a board. There is a spare cell and two spare NTCs if a joint goes wrong.

| J4 pin | Tail (AWG28) | Joined to |
|---|---|---|
| 1 | One tail | Red cell lead |
| 2 | One tail | One NTC leg (either: it isn't polarised) |
| 3 | One tail, **14 mm or shorter** | Black cell lead and the other NTC leg, in one splice |

![The SH housing's three tails: pin 1 to the red lead, pin 2 to one NTC leg, and a short pin 3 tail to the splice with the black lead and the other NTC leg at the plug; the NTC under Kapton on the pouch; and the meter checks](figures/cell-wiring.svg)

1. **Find pin 1 on the housing.** The housing is keyed, so the order the contacts go in sets the polarity, and swapping pins 1 and 3 puts the cell on VBAT backwards. Hold the empty housing up to J4 on half-b, mated the way it will plug in, and mark the cavity over pad 1. The clone has no datasheet: don't go by marks on the housing.
2. **Crimp three AWG28 tails**, one wire per contact; don't crimp two wires into one SH contact. Pull-test each crimp. AWG28 is what the voltage-drop figures in `schematic.md` assume.
   - Pins 1 and 2: long enough to reach their joints once the cell is dry-fitted in Half B's tray beside half-b.
   - Pin 3: no longer than 14 mm, so the splice sits within 14 mm of the contact.
3. **Dry-fit** the cell in the tray and half-b on its ledges, and cut the cell leads and NTC legs so the joints land with a little slack.
4. **Solder one lead at a time**, and heatshrink each joint before you cut the next, so red and black are never bare together. Keep the iron off the pouch and the protection board, and be quick.
   - Red lead to the pin 1 tail.
   - One NTC leg to the pin 2 tail.
   - Black lead and the other NTC leg together to the end of the pin 3 tail. This splice must be at the plug, never at the cell: joined at the cell, the 70 mm lead carries charge current and adds about 9 mV to the 185 mV warm threshold, so a hot cell reads cooler (PWR-07).
5. **Push the contacts into the housing**, pin 1 into the cavity you marked, until each one latches.
6. **Fit the NTC.** Lay it flat on the face of the pouch that will be on top once the cell is taped to the tray floor, on the pouch itself rather than the protection board, and hold it down with Kapton. It is 0.5 mm thick and there is 0.7 mm above the cell, so nothing else goes over it. Don't press on the pouch.
7. **Check with a meter** before it goes near a board:
   - Pin 1 to pin 3: the cell voltage, 3.0 to 4.2 V, with pin 1 positive.
   - Pin 2 to pin 3: about 10 kΩ at room temperature, on the resistance range.
   - Pin 1 to pin 2: no short.

At bring-up, measure the drop from the splice to J4's pad while charging (VERIFY 22): the contact figures are JST's, and only the measurement confirms them for the clone.

### Rev B: the 4-pin plug

Rev B's J4 is a 4-pin ZX-SH1.0-4PWT, and the NTC has its own return (PWR-07, dip-lly.6): **pin 1 VBAT, pin 2 BAT_NTC, pin 3 BAT_NTC_RET, pin 4 GND** (`schematic.md` J4, VERIFY 25). Pin 3 is no longer ground: a Rev A plug wired to Rev B's pins would put the black lead on the NTC's return. Nothing on the board protects against a reversed cell, so check with the meter before every first plug-in.

| J4 pin | Tail (AWG28) | Joined to |
|---|---|---|
| 1 | One tail | Red cell lead |
| 2 | One tail | One NTC leg (either: it isn't polarised) |
| 3 | One tail | The other NTC leg, on its own: **not** spliced to the black lead |
| 4 | One tail | Black cell lead |

The steps are as above, with four tails and no splice:

1. **Find pin 1 on the housing** against the **+** on half-b's silkscreen beside J4's pad 1, mated the way it will plug in.
2. **Crimp four tails**, one wire per contact, and pull-test each.
3. **Solder one lead at a time**, heatshrinking each joint before the next: red to pin 1, black to pin 4, one NTC leg to pin 2 and the other to pin 3. The NTC's return joins ground only on main, at U2 (NT1), so no charge current crosses the reading.
4. **Check with a meter** before it goes near a board:
   - Pin 1 to pin 4: the cell voltage, 3.0 to 4.2 V, with pin 1 positive.
   - Pin 2 to pin 3: about 10 kΩ at room temperature.
   - Pins 2 and 3 to pin 4: open. Either one reading low means the NTC is joined to the black lead.
   - Pin 1 to pin 2: no short.

## 6. Build each half's sandwich

**Half A, before fitting the board.** On the unpowered board, dry-fit J1 in the USB-C pocket and check the plug seats. Remove the board. Mask the connector and apply the black insulating finish only to the two exposed 0.8 mm PCB edges beside J1, about 1.85 mm outwards from each side of the notch. Keep it off the shell, contacts, solder joints and board faces. Follow the coating maker's cure instructions, then recheck cable seating. The finish hides the board edge and leaves the printed opening unchanged.

Each half goes in as one sandwich: bezel, panel and board, plugged together upside down on the bench, then lowered into the tray (section 7). The FPCs plug into connectors on the board's component side, which faces the floor once installed, so they have to be plugged before the board goes in.

For each half:

1. Peel the panel's protective film by its pull tabs.
2. Lay the bezel floor down, the way it printed. Put two or three strips of transfer tape on the floor inside the panel pocket, along where the panel's border lands, never under the active area. Lay the panel in the pocket face up, FPC edge towards the bezel's bottom edge, and press it down on the tape.
3. Turn the bezel over on to a soft cloth, rim down. Its floor's underside, now facing up, is flat, with a 1 mm groove tracing the board's outline 0.2 mm outside it. Put strips of the panels' transfer tape on the floor inside the groove, along the board's fore, top and bottom margins, outside the panel pocket and clear of the cut for the FPCs. Lay the board on the floor, panel side down, component side up, its edges just inside the groove, and press it down on the tape. The panel FPC and the frontlight tail pass through the cut in the bezel floor and the notch in the board's bottom edge. Bezel, panel and board are now one piece (dip-3jm.20).
4. Fold each tail 180 degrees over the board edge, no tighter than 1 mm inside radius (MEC-06; figure at the top, B), and lay it flat to its connector: main J3 (panel) and J4 (frontlight); half-b J2 (panel) and J3 (frontlight). Lock each FH34SRJ actuator.

![The sandwich in three steps: panel taped into the bezel face up; turned over on a cloth with the board on and the tail folded into J3; then, cut across, lowered into the tray](figures/sandwich.svg)

**Half A only:**

5. **Measure the pad height.** In Half A's empty tray, lay a steel rule across the tray over the display pocket, from the lip on the spine side to the lip on the fore side; the lip stands level with the clamped board's back face. With the calipers' depth rod, measure from the top of the rule down to the ledge round the aperture, and take off the rule's thickness: nominally 4.6 mm. Take off 0.8 mm for the clamped board, 0.7 mm for the display and 0.1 to 0.3 mm of clearance. That is the pad height, nominally 2.8 to 3.0 mm, so 3 mm double-sided foam tape in one layer is the most that fits: if yours measures over the height you worked out, use thinner tape or stack thinner layers. The display then sits just clear of its ledge, and the pads never squeeze its back (Sharp LD-29205C, set-design precaution 5).
6. **Stick four pads to the board**, each about 2 × 5 mm, cut from double-sided foam tape (adhesive on both faces) and checked with calipers without squeezing. The pads hold the display by its rear glass, the only place DSP-12 allows: with adhesive on the board side only, the display is loose and rides on its FPC whenever the sandwich is handled, which has cost two displays (Albert, 2026-11-25). The figure below shows where, with the board component side up as it lies on the cloth: on bare board behind the display's rear glass edge, so they hold only its perimeter (DSP-12), each with its outer edge on the line where a glass edge lands.
   - Two near the corners away from the FPC, on the long edges, ending 0.5 mm below the glass's top edge.
   - Two on the long edges, centred 30 mm above the glass's FPC edge.
   - The glass lands 28.3 mm from the board's bottom edge (the one with the notches), 10.3 mm from its top edge and 12.3 mm from each side.
   - The figure is full size: print it at 100 % and check the 50 mm bar, cut out the board outline and the four pad rectangles, lay it on the board and stick each pad through its window. Check that no part sits under a pad, and leave the top liners on.

   ![Main board component side up at full size: the display's glass outline, the four pads inside its long edges, the FPC fold over J5, and the distances to the board edges](figures/display-pads.svg)

7. **Plug the cover display's FPC into J5 and place it with `jig-5-display`.** Lay the jig on the board, face up, its legs down past the board's fore, top and spine edges on to the bezel floor, and slide it until its legs touch those three edges. J5 and the pads show through its window. Support the display flat on the cloth or in your hand and plug its FPC into J5 through the window; never let it hang from the FPC. Peel the pads' liners, then fold the display over face up into the window, on to the pads: the window holds it 0.2 mm off its glass all round, where the guides in Half A's floor expect it, so they never push it as the sandwich goes in. Bend the FPC only 0.8 to 6 mm from the glass edge, never towards the front polariser, and no more than three times in its life (DSP-11): this fold is its bend, so plug it once and leave it. Press each pad lightly through a clean cloth, on the glass edge only, then lift the jig straight off. To take the display off later, never prise the glass: cut through the pads' foam with dental floss or fishing line.
8. **Antenna** (dip-3jm.19). The figure in section 4 shows the cable's path, dashed.
   - Stick the antenna in its locating pocket on Half A's tray floor, inside the top edge, with the edge its cable leaves facing the top wall. Turn it end for end so the cable leaves in the half of the antenna nearer the spine: the 150 mm cable only reaches from there.
   - Lay the cable from the antenna's edge into the gutter behind it, towards the spine, then into the bay at the top spine corner, and down the channel along the spine side of the floor. Halfway down, at the gap in the spine wall where the hinge flex goes, the channel steps towards the spine wall and runs on past U1's place to the plug's pocket. Keep it down in the channel all the way: the board sits over it. The channel is a groove 0.7 mm deep, a little over half the cable, and only goes deeper for the last few millimetres into the plug's pocket, where the cable passes under U1's can (dip-3jm.38).
   - Lay any spare cable in the gutter behind the antenna, in easy loops; don't kink it. Leave about 10 mm free at the U1 end, so the plug reaches the board while the sandwich is held over the tray.
   - Plug the cable into U1's U.FL on the sandwich, pressing it straight down until it clicks. The free length folds into the plug's pocket as the sandwich goes in (section 7).

**Half B only:**

5. Tape the cell to Half B's tray floor in the top corner by the spine, square to the spine wall, its far end in the shallow pocket in the top wall. The delivered cell is 67.34 mm long, 1.34 mm over its datasheet (dip-3jm.8), so there is only 0.3 mm at the far end. At its protection-board end 5 mm stays clear for the plug, which reaches past the board's cut-out edge once seated in J4 (dip-3jm.22). The floor there is let down into a recess, level with the pocket under J4, and no ledge stands under the board's cut edge from J4 to the corner or under its edge along the cell for the first 2.5 mm: lay the leads from the protection board's fore end round the corner and along the cut edge to J4, down in the recess. Its lead plugs in as the sandwich goes in (section 7).

## 7. Hinge flex and install

**If it is the clamp case** (`mise run case:clamp`, dip-3jm.46), stick on each half's foam before the flex goes in. Each tray's slot in the spine wall has a printed floor level with the flex's underside, and the foam presses the flex on to it, so the flex can't work out of its connector.

- With the sandwich on the cloth, board side up (section 6, step 3), cut a strip of 2 mm foam tape about 4 × 14 mm. Don't try to cut it 1.5 mm wide: a strip that narrow curls and stretches as it comes off the liner.
- Peel it and lay it on the bezel's underside, centred on the hinge connector (J6 on Half A, J1 on Half B), with one long edge pressed against the board's edge, which acts as a fence. The rest overhangs the bezel's spine edge.
- Trim it flush with the bezel's spine edge: run a sharp blade down along the plastic edge, cutting outwards, away from the board. What stays runs from the board's edge to the bezel's, about 1.7 mm, beside the board and never on it: the board covers the flex from its edge inwards.

![Half A cut across the flex: the foam on the bezel's underside beside the board's edge, pressing the flex on to the clamp floor in the slot; the sandwich on the cloth, showing the foam strip centred on J6; and the strip laid wide against the board's edge and trimmed flush with the bezel's spine edge](figures/flex-clamp.svg)

1. Thread one end of the hinge flex through **Half A's spine notch** (open to the rim, as Half B's is) from the barrel side, plug it into J6 on Half A's sandwich, and lock the actuator.
2. Nothing goes on the ledge round the display aperture. Nothing holds a plunger out until the board is in, and one that has slid in catches its switch as the sandwich goes in, so tilt the book until the tray's top fore corner is lowest and check its three caps have dropped fully out. Do the same for Half B. With the book open flat, hold Half A's sandwich bezel up over its tray, square to it, and lower it straight in. The board drops into the lip on to the ledges, and the display, on its pads, drops face down between the low guides round its floor pocket, whose sloped tops slide it into place, just clear of the ledge. Keep it square as it goes down; don't push it in sideways.
3. Press the bezel down until it sits on the tray's walls all round, with the board on its ledges. Nothing grips the board's edge, so it needs no force; hold the bezel down until the screws are in.
4. Look through the aperture from outside: the display should sit square in its pocket. If it doesn't, it was more than about 1 mm out on its pads or rode up on a guide: lift the sandwich out and move it.
5. Drive the five M2 × 5 screws through the bezel into the inserts: the three along the fore-edge, then the two at the spine end. Snug them up and stop: the bezel comes down on to its walls with the board on its ledges, and more torque only crushes the plastic under the heads, which sit below the rim.
6. Lay the flex across the gap in the barrel and drop the free end into **Half B's spine notch** (open to the rim). Hold Half B's sandwich over its tray as in step 2, plug the flex into J1 and the cell's lead into J4, and lower it. Press it home as in step 3. Check the plug and its tails lie in the gap in front of the cell, then screw the bezel down with its five screws.
7. Close and open the book slowly a few times, watching the flex in the barrel gap: it should roll round the axis, never kink or pull on a connector. The figure at the top, C, shows its path when closed.

**Optional inside guards (dip-3jm.50).** First watch the 27 mm flex without the inner frames. It must bow towards the leatherette throughout the turn. If it rises towards the screens, use the standard inner frames. Never force the bow over or crease the cable. Check that the half-millimetre rounds at the slot exits are smooth and free of strings.

Fit the two guarded frames with the usual frame screws. The short lips meet across a 1.1 mm seam when open flat. Centre them between the knuckle ends. Turn the hinge slowly through its range before attaching the wrap, then again with the wrap temporarily held in place. Stop if either lip touches the other, the cable rubs or pulls, or the cover springs open. Fit the standard frames if needed. The guard reduces exposure but leaves small gaps for movement. Use the one-piece leatherette strip outside with either pair.

## 8. Outside

1. **Cover window.** The display is already held by its pads; the window only covers the aperture. Blow dust off the display's face through the aperture with an air blower; if it still needs cleaning, wipe it lightly with IPA (Sharp LD-29205C handling precaution 11). Put thin double-sided tape, about 0.1 mm, on the pocket's floor round the aperture, never on the display, and press the window into its pocket in Half A's face. It sits about 0.1 mm below the face, never proud; the tape takes up the rest, so it can't rattle. Then lay `frame-front` over it, its opening on the display, and drive its four M2 × 5 countersunk screws through it and the face into the bosses inside the tray. Snug, no more: they cut their own thread. The frame laps the glass's edge and holds it.
2. **Inner covers and inner frames.** Last of the inside work, to keep dust off the panels. Clean each panel's face, peel the cover's film, put transfer tape on the bezel's 1 mm step round the pocket (not on the panel), and press the cover in. It sits flush with the rim. Lay the inner frame on the bezel, the closure magnets coming up through its holes, and drive its ten M2 × 4 countersunk screws: one near each of the four corners (Half A's bottom spine one 11.5 mm up the spine, above the USB-C opening), one midway along the top strip and one along the bottom, two along the fore-edge between the bezel screws, and two along the spine at y 30 and 85. Start with the corners. The frame's spine edge stands 0.2 mm in from the spine face, so the other half's knuckles pass it closing. Snug, no more. The frame covers the bezel's screw heads, the panel's border and the glass's edge.
3. **Spine strip.** Cut `leatherette-wrap-spine.dxf` at 1:1. Mark 5 mm from each short end on the underside. Apply thin transfer tape to those two ends only. Centre the strip between the knuckles with the book shut, leaving 0.3 mm at either end of the gap. Align the marks with the two spine edges and leave the middle 24.01 mm free over the flex. Temporarily secure both ends and check the full opening motion before bonding. The strip must roll freely without pulling the cable or holding the book open.

### Optional full-face coverings

Use these instead of the spine strip only if covering the faces.

1. **Leatherette** (dip-3jm.36). `leatherette-front.dxf` goes on Half A's outer face and `leatherette-back.dxf` on Half B's, each drawn as seen from outside, one piece each. Each lies on the face's flat, 1.3 mm inside the flat's edges, where its bevel starts, leaving a bare 1.0 mm strip round it for the rim. The front's opening goes round the front frame, which stands 1.0 mm proud of it; the back's window leaves the debossed mark bare.
2. **Rims** (2026-11-30). Glue `rim-a` round Half A's face and `rim-b` round Half B's, lip side down: the body on the bare strip, its outer edge on the flat's edge where the bevel starts, and the lip over the leatherette's edge. Glue the body only, with a thin line of gel superglue on the bare strip; keep glue off the leatherette and the lip. The rim stands 1.0 mm proud of the face, 0.5 mm of the leatherette.
   - **Wrap instead** (2026-12-05). Cut `leatherette-wrap.dxf` in place of the two pieces: back on the left, front on the right, seen from outside, joined by a tab across the flex span. Lay the back, close the book, run the tab round the spine and lay the front, so the tab runs round the spine, not across it. Tape the faces only, never the tab between them. Use `rim-a-wrap` and `rim-b-wrap`, open where the tab crosses each spine edge.

### Using the FDM microSD slot

J2 is push-pull. Slide the card in straight and use the closed tips to seat it gently. To remove it, grip the two short exposed sides of the card through the ends of the slot, about 2 mm in from its trailing edge. Pull straight out. The flared centre notch lets a tip find the tail. Avoid levering against the board or forcing a tip between the card and the PCB. The resin case retains the original narrower T-slot.

## 9. Taking it apart

Open the book flat. Take the four screws out of the front frame, then lift it. On a half, take the ten screws out of the inner frame first, then the five out of the bezel, and lift the sandwich straight out of the tray. It comes out with the closure magnets in it. The board is taped to the bezel, so it comes out with it. Unplug the FPCs, and on Half A the antenna, and on Half B the cell, before lifting it clear.

## 10. What to check on this print

Record findings on dip-3jm.1, and on the bead named. dip-3jm.19, .20 and .21 are the rework this print tests.

- **Buttons** (ERG-05): positions, feel and force of all six; that a thumb finds the page pair by its dish (dip-3jm.31); that MENU and SELECT feel different from the page buttons (ERG-03); that each plunger slides without sticking and doesn't rattle; that every press clicks before the cap is flush (dip-3jm.16).
- **Fore-edge** (MEC-20): that the 1.0 mm chamfer gives the fingers enough to hold; that the book lies flat on its faces and can be lifted off a table (MEC-22).
- **Closure** (dip-hpb): opening force with 5 × 2 discs, against 3 to 5 N (MEC-18). That the bezels' fore corners stay down as the book opens against the magnets' pull.
- **Seating** (dip-3jm.20): that the tape holds each board to its bezel while the sandwich is handled and lowered in, and lines it up with the lip; that each board drops into its lip without forcing, now the crush ribs are gone (too tight, and they pushed the boards off position: Albert, 2026-11-13); that the sandwich still drops in without forcing; that the boards don't move or rattle once the screws are in. Shake it.
- **Spine** (dip-3jm.21): that each bezel now stays down along the spine and at the spine end of the top and bottom edges.
- **Frames** (dip-3jm.36): that the screws bite and hold, with no lift at the fore corners; that the spine strip, held by two screws along the spine, doesn't bulge or keep the book from closing; that each frame hides the panel's border and the screw heads.
- **Inserts**: that all five went in straight and flush and hold the screws after a few removals.
- **Antenna cable** (dip-3jm.19): that the plug clicks on to U1 and sits in its pocket; that the cable stays down in its groove, now only 0.7 mm deep (dip-3jm.38), as the sandwich goes in, with no kink at the plug or the antenna; how much spare lies in the gutter; whether the 10 mm left at the U1 end is enough to plug it in.
- **Bottom edge** (dip-3jm.27): that a USB-C plug seats through its pocket in the straight bottom wall.
- **Lid sensor** (INP-03): U8 trips only when fully closed (INP-04). The frames, the thicker bezels and the raised hinge open the closed gap past the schematic's 7.5 to 8.3, which leaves about 1.61 times the trip field with two 6 × 2 discs: check it trips every time.
- **Closure** (dip-3jm.48). Dry-fit the empty shells, then check again with the frames screwed down and finally with the flex fitted. Close slowly through the last 10°. Check for lifted spine corners and rubbing at each knuckle. If the fore-edge springs open only with the flex fitted, check its routing and length before changing the hinge.
- **Hinge** (dip-3jm.40): that the small pin hinge turns freely, and that nothing of it stands past the spine face beyond the barrels.
- **Hinge flex** (dip-1qi): how exposed it looks in the barrel gap, and how it behaves over a few hundred openings, now it is the 27 mm flex.
- **Print** (dip-3jm.9, dip-3jm.11): no support trapped under the knuckles; the support in the window pocket comes away clean and leaves a flat seat and a whole ledge under the display, now 0.5 mm thick; the window sits just below the face.
- **Cell leads** (dip-3jm.10): the leads and NTC leads lie flat past the ledge.
- **USB-C** (dip-ul1): that your cables seat in the 12.55 × 6.7 mm opening, sized for USB-IF's largest overmould; 11 × 5 was too small. Its ends are full round since 2026-11-25, to show less of the board: note any cable whose overmould has squarer corners and won't go in.
- **microSD** (dip-3jm.27). Check the printed bridge for sag and strings. Confirm the card seats, the tips grip both sides and the card comes out without scraping the PCB.
- **J4** (dip-3jm.22): that the battery plug and its tails fit the 5 mm between the cut-out edge and the cell, and the leads lie in the recess and along the cut edge without lifting the board.
- **Antenna** (MCU-02): RSSI against the dev kit.
- **Cover display** (dip-3jm.7): that it lands inside its guides without being pushed, that it doesn't rattle when the book is shaken, that the whole active area shows through the aperture, and that no uneven patches appear over the pads.
- **Fit**: anything that rubs, rattles or needed force. Note it with the part and the place.

Safety: N52 discs pinch hard and snap together from a distance; keep them, and the bezels once they carry them, apart and away from cards and the cell. Don't puncture or crush the cell, and keep its pouch free to swell (0.3 mm at its far end, 0.7 mm above it).
