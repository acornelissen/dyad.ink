# Rev B printed case

[Rev B boards](../hardware/rev-b/) · [Browse FDM files](../mechanical/rev-b/fdm/) · [Download FDM ZIP](https://dyad.ink/downloads/rev-b-fdm.zip) · [All guides](README.md)

**CAD trial, awaiting a print.** All three pieces of glass and all three displays load from inside. Each reading panel has a backer and four corner retainers. The cover LCD has a separate frame and four tabs. None of them need adhesive.

![Closed, half open, open and exploded views of the case](images/rev-b-fdm.png)

| Measurement | Trial geometry |
| --- | ---: |
| Half body, excluding barrel, wrap and buttons | 78.6 × 122 mm |
| Closed across the wrapped backs | 22.0 mm |
| Spine gap open | 5.47 mm |
| Inner glass | 117 × 65 × 0.30 mm |
| Outer glass | 75 × 50 × 0.30 mm |
| Closed clearance between reading glasses | 1.00 mm |
| Flex / free leatherette bridge | 20.5 / 24.8 mm |

The body occupies 9.9% less area than the 79.7 × 133.5 mm Rev A print. It exceeds the 77.6 × 119.3 mm target. The extra length leaves room around the glass and for mounting pillars outside the PCB. The wrapped stack is 4.5 mm above the thickness goal.

## Rebuild

From the repo root, run these in order.

```sh
mise exec -- bash scripts/revb-parts.sh
mise run case:revb
mise run case:revb-render
mise exec -- uv run --only-group mechanical python scripts/publish-cad.py --revb-only
```

The first command checks the saved component envelopes against both KiCad STEP exports. Use `--write` only after reviewing changes. The remaining commands check, export, render and publish the Rev B files to the local CAD folder. See `mechanical/exports/revb-fdm/` for the handed STEP and STL parts, three book assemblies, `one-piece.dxf`, the route coordinates in `layout.json`, the fastener sections in `fasteners.pdf` and four views. The wrap DXF is in millimetres, viewed from the adhesive side with Main on the left. Check orientation against the outer window before cutting.

To refresh the [Rev B page](https://dyad.ink/rev-b.html#case) and this guide after rendering, run the following on macOS. The site builder copies the full-size drawings directly from this guide.

```sh
out=mechanical/exports/revb-fdm
cp -f "$out/fasteners.png" docs/images/rev-b-fasteners.png
cp -f "$out/glass.png" docs/images/rev-b-glass.png
cp -f "$out/lcd.png" docs/images/rev-b-lcd.png
cp -f "$out/views/overview.png" docs/images/rev-b-fdm.png
for view in closed half-open open exploded; do
  sips -s format jpeg -s formatOptions 88 "$out/views/$view.png" --out "site/img/rev-b-$view.jpg"
done
mise exec -- python site/build.py
mise exec -- python scripts/test_site.py
```

## Fasteners and flatness

![Sections through a PCB boss, an outer case screw and an intermediate spine screw](images/rev-b-fasteners.png)

Each half uses three screws for the board and nine for the case. The one-piece wrap conceals those heads. Twelve more screws inside the reader secure the displays. **Use the new DXF** with three extra tabs per half covering the spine screws. Keep the tabs separate from the 24.8 mm free bridge.

| Location per half | Screw | Retainer and trial dimensions |
| --- | --- | --- |
| Three PCB holes | M2 × 6 pan head | M2 hex nut, 4 mm across flats, 1.6 mm tall. A 4.30 mm hexagonal pocket prevents free rotation. |
| Four reading corners per half, plus four LCD tabs on Main only | M1.6 × 3 countersunk thread-forming screw for plastic | 1.30 mm printed pilot. No insert. Length includes the head. |
| Four outer and two end posts | M2 × 5 pan head | M2 heat-set insert, 3.5 mm outside diameter, 4 mm long, 3.2 mm pilot |
| Three spine ears | M1.6 × 8 countersunk | M1.6 heat-set insert, 2.5 mm outside diameter, 3 mm long, 2.3 mm pilot |

These are fit envelopes. Measure the actual screws and inserts and trial the pilot sizes on a coupon first. The model allows 4 × 1.6 mm M2 heads and a 3 mm diameter, 90° countersunk M1.6 head. The STEP assemblies show the inserts at their installed outside diameter. The knurls intentionally overlap the printed pilot wall.

The nut seats on the PCB and has 0.60 mm of clearance above it. The screw end has 0.40 mm. Install heat-set inserts only at the separate case posts and ears.

The shell has a 0.80 mm high perimeter step with 0.25 mm lateral clearance, interrupted at the ports, flex and fasteners. Three carrier ears at 21.5, 59.5 and 89.5 mm from the bottom occupy gaps in the hinge web, outside the steel pins and flex. They reduce the longest interval along the spine from 116.6 to 38 mm. The backer floor is 0.60 mm thick with 0.20 mm free above the board. Up to 0.10 mm of backer movement can consume half that allowance before accounting for bow and print errors.

**Dry fit before fitting glass.** Check the unloaded carrier on a flat plate after installing the inserts. Assemble with a bare board or a flat 0.8 mm gauge, start all screws loosely, then seat the case in alternating steps. Check the seam and use a thin paper witness strip over the PCB to detect pinching. Stop if the board bows, the strip binds or a screw has to pull a lifted edge down. The section shows unloaded geometry. It cannot establish printed flatness or screw preload.

## Print and prepare

- Print the shell, carrier, backer, four corner retainers (`keepers`) and three buttons for each half. Main also needs the LCD frame (`A-mask`) and four `A-tabs`. Split grouped parts into objects. Keep track of which corner each retainer fits.
- Use PETG-CF, a 0.4 mm nozzle, PLA support interfaces and 900 mm³ purge both ways. Try 0.10 mm layers for the lips, tabs and countersinks. Print the carrier reading face down and the backer flat. Support the bores and overhangs. Remove all residue from the ledges. Check the 0.40 mm front rim and backer lips, the thin step above USB-C and the screw pilots on a trial print.
- Before fitting glass, install four M2 inserts in each carrier, one M2 in each of its two spine-side retainers and three M1.6 inserts in its spine ears. Check the seats are flush. Dry-fit the empty stack first.
- Warm the factory silicone on each loose [glass protector](buy-list.md#glass-covers) with a hot air gun away from the reader. Peel it off, let the glass cool and measure it. Check each piece sits flat without forcing it.

## Reading panels

![Section through the reading glass, screw and panel backer](images/rev-b-glass.png)

1. Check the printed slot before trying a real display. Slide a flat, smooth 1.90 mm gauge through both rails. Check for bow, support residue and rough edges under the lips. The 2.00 mm slot leaves just 0.10 mm spare at maximum panel thickness. Stop if the gauge binds.
2. Hold the backer with the rails facing up. Slide the panel under both lips, reading face up, plain end first. Leave the two tails trailing out of the open end. Check the panel reaches the far stop without force. Keep fingers off the active area.
3. Lay the carrier reading face down on a clean surface. Drop in the 117 × 65 mm glass. The rim overlaps the long edges by 2.50 mm with 0.20 mm nominal side clearance. Holding the panel by its edges, turn the loaded backer over with the open end slightly raised. Lower it onto the glass with the tails at the bottom.
4. Fit the two spine retainers with insert posts and the two outer retainers. The lower pair close the slot alongside the tails. The stepped outer one clears USB-C on Main. Check each shoulder captures a backer ear. Seat one M1.6 × 3 mm screw in each by hand. Stop when the plastic seats. Never pull a bowed part flat with the screws.

The glass rests on the two 0.40 mm printed lips. The gap to a nominal panel is 0.60 mm when it rests on the backer floor and 0.40 mm when it reaches the lips. Each glass corner and backer ear has 0.10 mm of play at its retainer. Check for rattle, binding and contact across the centre of the glass before fitting the board. To remove the panel, lift out the backer and slide the panel out by its edges. Keep the load off the ribbons.

## Cover LCD

![Section through the cover LCD, removable frame and screw tab](images/rev-b-lcd.png)

1. Place Main’s shell outside face down. Drop the 75 × 50 mm glass into the pocket. Fit the frame flat side down between the guides, with the tail opening towards USB-C.
2. Lower the LCD face down between the rails. Guide its ribbon out through the opening. Point all four tabs inwards over the LCD edges and seat them on the posts with M1.6 × 3 screws. Check the tips clear the LCD and the frame sits on the shell floor.
3. Check for movement and confirm the active area is visible. The model leaves 0.15 mm over the glass and 0.245 mm over the LCD. Test the actual ribbon fold and connector reach before closing the shell.

## Trial assembly

- Check the battery plug, PCM leads, U.FL exit and spare antenna wire. Use the top-edge recess for the 35.2 × 8.5 mm antenna. Fold the integral leatherette tab over it.
- Keep each reading assembly face down. Drop the three hex nuts into their pockets and place the board over them, component side up. Check the nut flats and holes line up. Connect the panel and light tails. Fit the controls and connect the cover LCD on Main before lowering the shell. Keep the nuts captive.
- Start the rear PCB screws by hand. Seat the nine case screws against the printed stops, then snug the three PCB screws independently. The board rests on the shell bosses at the fore-edge and the ledges at the spine. Remove the back in the same orientation so loose nuts stay in the pockets.
- Bond the two pairs of 5 × 2 mm closure magnets against the roofs of the outer pockets, checking polarity first. Half B takes a fifth 5 × 2 mm trigger magnet. A continuous fore-edge land sets the closed position. The 1.5 × 16.5 mm steel pins press into Main and run in the 1.7 mm bores on Half B.
- Seat the FH34D tabs before locking. Use tape up to 0.10 mm thick on the straight ends. Place each 0.80 mm strip between 1.80 and 2.60 mm inboard of the spine edge. Keep the first 1.80 mm free so the bend can roll. Leave the whole bridge unbonded. Check that the leatherette folds inward and the heads stay flush beneath the covering.

## USB-C fit

Use the matching Main shell and carrier. The 10.84 × 5.36 mm opening spans both prints. The assembly STEP includes a solid connector envelope for fit checks.

SHOU HAN drawing A0 shows a 3.86 mm nose and a 10.04 × 4.26 mm sealing ring. The 0.80 mm lead datum is at the rear. The drawing does not dimension the shoulder step to the nose. The model centres the ring on the nose and the fit check allows the centre to shift 0.30 mm towards the display. This is a design allowance, not a measured manufacturing tolerance.

Across that range the ring has 0.40 mm clearance to each print. The 14 × 7 mm plug gauge has 0.17 mm to the shell and 0.28 mm to the carrier. The nearest corner retainer clears the ring by 0.60 mm and the plug by 0.65 mm. The connector seats by its two side bumps in the board notch's reliefs, which puts its face 2.65 mm past the board edge. Dry-fit the actual connector and plug before wrapping. Check that the plug seats fully and the ring stays clear when the carrier screws are tight.

## What the checks establish

The [fit check](../mechanical/reference/check_revb.py) tests 351 Main and 80 Half B component boxes with 0.30 mm added around each outline and 0.15 mm below. It sweeps a 62.52 × 105.53 × 1.90 mm panel through the slot on both sides and checks the end stops, display stack, cell, plug envelope, carrier, screw paths, button travel, FPC fold spaces and access gauges. The USB gauge represents a 14 × 7 mm plug body. Each tweezer gauge is 2 × 1.4 mm. The antenna recess is 13.55 mm from the LCD. RF performance, solder fillets, assembled plug shapes and lead dressing still need hardware checks.

Across 1,801 positions the rigid halves stay on opposite sides of the hinge bisector outside the barrels. Seven poses also check the shell and carrier solids directly. The closed Hall field estimate is at least 7.19 mT across the assumed 1.2 mm sensing depth, against 4.8 mT maximum trip. Measure release, magnetic pull, frame flatness and glass separation on the print.

**The flex remains the limiting part.** The [sweep](../mechanical/reference/revb_route.py) checks a prescribed fold, with a 19 mm lateral envelope for the 16.5 mm cable and its 2.5 mm jog. Illustrations use a constant-width strip. The connector STEP has no internal stop. A 1.50 mm seat and a slot 0.50 mm below the PCB are assumptions. Verify both on a sample. Each shell has a 20.60 mm wide channel extending 1.70 mm inboard with a floor at Z = 4.50 mm.

The model holds a 2.10 mm bend radius from closed to flat in 0.1° steps. At equal insertion depths of 1.40, 1.50 and 1.60 mm, the wrap clears the flex by at least 0.86 mm. The flat loop sits 0.35 mm below the rim at nominal seating and only 0.26 mm below it at 1.40 mm. The bend stays at least 0.35 mm clear of the tape.

**Before bonding the wrap or ordering a batch**, cycle a printed sample through its full travel. Check for rubbing at the rim, tape lifting and a crease where the stiffener ends. The model prescribes the fold. It cannot predict how the real flex will settle or how long it will last.
