# Rev B printed case

[Rev B boards](../hardware/rev-b/) · [Browse FDM files](../mechanical/rev-b/fdm/) · [Download FDM ZIP](https://dyad.ink/downloads/rev-b-fdm.zip) · [All guides](README.md)

**Independent PCB mounts, awaiting a print.** The routed [Rev B boards](rev-b-order.md) fit a rear shell and display carrier on each side. Three loose button caps per side operate the switches. The two existing Rev A cases and their build commands are unchanged.

![Closed, half open, open and exploded views of the two-part case](images/rev-b-fdm.png)

| Measurement | Trial geometry |
| --- | ---: |
| Half body, excluding barrel, wrap and buttons | 78.6 × 122 mm |
| Closed across the wrapped backs | 22.0 mm |
| Spine gap open | 5.47 mm |
| Inner glass | 117 × 65 × 0.30 mm |
| Outer glass | 75 × 50 × 0.30 mm |
| Closed clearance between reading glasses | 0.80 mm |
| Flex / free leatherette bridge | 20.5 / 24.8 mm |

The body occupies 9.9% less area than the 79.7 × 133.5 mm Rev A print. It exceeds the 77.6 × 119.3 mm target. The extra length leaves room around the glass and for mounting pillars outside the PCB. The wrapped stack is 4.5 mm above the thickness goal.

## Rebuild

From the repo root, run these in order.

```sh
mise exec -- bash scripts/revb-parts.sh
mise run case:revb
mise run case:revb-render
```

The first command checks the saved component envelopes against both KiCad STEP exports. Use `--write` only after reviewing changes. The other two commands check and export the model, then render it. See `mechanical/exports/revb-fdm/` for the handed STEP and STL parts, three book assemblies, `one-piece.dxf`, the route coordinates in `layout.json`, the fastener sections in `fasteners.pdf` and four views. The DXF is in millimetres, viewed from the adhesive side with Main on the left. Check orientation against the outer window before cutting.

To refresh the [Rev B page](https://dyad.ink/rev-b.html#case) and this guide after rendering, run the following on macOS. The site builder copies the full-size fastener drawing directly from this guide.

```sh
out=mechanical/exports/revb-fdm
cp -f "$out/fasteners.png" docs/images/rev-b-fasteners.png
cp -f "$out/views/overview.png" docs/images/rev-b-fdm.png
for view in closed half-open open exploded; do
  sips -s format jpeg -s formatOptions 88 "$out/views/$view.png" --out "site/img/rev-b-$view.jpg"
done
mise exec -- python site/build.py
mise exec -- python scripts/test_site.py
```

## Fasteners and flatness

![Sections through a PCB boss, an outer case screw and an intermediate spine screw](images/rev-b-fasteners.png)

Each half uses three screws for the board and nine for the case. All heads sit beneath the one-piece wrap. **Use the new DXF** with three extra tabs per half covering the spine screws. Keep the tabs separate from the 24.8 mm free bridge.

| Location per half | Screw | Retainer and trial dimensions |
| --- | --- | --- |
| Three PCB holes | M2 × 6 pan head | M2 hex nut, 4 mm across flats, 1.6 mm tall. A 4.30 mm hexagonal pocket prevents free rotation. |
| Four outer and two end posts | M2 × 5 pan head | M2 heat-set insert, 3.5 mm outside diameter, 4 mm long, 3.2 mm pilot |
| Three spine ears | M1.6 × 8 countersunk | M1.6 heat-set insert, 2.5 mm outside diameter, 3 mm long, 2.3 mm pilot |

These are fit envelopes. Measure the actual screws and inserts and trial the pilot sizes on a coupon first. The model allows 4 × 1.6 mm M2 heads and a 3 mm diameter, 90° countersunk M1.6 head. The STEP assemblies show the inserts at their installed outside diameter. The knurls intentionally overlap the printed pilot wall.

The nut seats on the PCB and has 0.60 mm of clearance above it. The screw end has 0.40 mm. The carrier now has 1.00 mm of material between the nut pocket and the glass ledge, up from 0.40 mm over the old insert pilot. Install heat-set inserts only at the separate case posts and ears.

The shell has a 0.80 mm high perimeter step with 0.25 mm lateral clearance, interrupted at the ports, flex and fasteners. Three carrier ears at 21.5, 59.5 and 89.5 mm from the bottom occupy gaps in the hinge web, outside the steel pins and flex. They reduce the longest interval along the spine from 116.6 to 38 mm. The central carrier floor remains 1.00 mm thick with 0.20 mm free above the board. That is the total nominal allowance for relative bow, board thickness and print errors.

**Dry fit before fitting glass.** Check the unloaded carrier on a flat plate after installing the inserts. Assemble with a bare board or a flat 0.8 mm gauge, start all screws loosely, then seat the case in alternating steps. Check the seam and use a thin paper witness strip over the PCB to detect pinching. Stop if the board bows, the strip binds or a screw has to pull a lifted edge down. The section shows unloaded geometry. It cannot establish printed flatness or screw preload.

## Trial assembly

- Print in PETG-CF. Start with a 0.4 mm nozzle and 0.2 mm layers. Use PLA at the support interfaces and 900 mm³ purge both ways. The files use assembly coordinates. Split the three caps into objects and orient them individually. Support the carrier floor and the horizontal bores. Check slip fits and drill the running bores if required.
- Fit the six M2 and three M1.6 case inserts from the rear of the carrier before fitting displays. Seat them flush. Check for raised plastic around each pilot.
- Lay the carrier reading face down on a clean support. Drop the three hex nuts into their pockets and place the board over them, with the component side facing up. Check the nut flats and the holes line up. Connect the panel and light tails through the lower slots. Fit the controls and lower the shell onto the assembly, keeping the nuts captive.
- Start the rear PCB screws by hand. Seat the nine case screws against the printed stops, then snug the three PCB screws independently. The board rests on the shell bosses at the fore-edge and the ledges at the spine. Remove the back in the same orientation so loose nuts stay in the pockets.
- Keep the LCD face clear. Bond only its rear perimeter to measured spacers on clear areas of the board. The model reserves the LCD envelope and leaves 0.25 mm above the mask. Qualify spacer locations on the populated board. Check the battery plug, PCM leads, U.FL exit and spare antenna wire before closure. Use the top-edge recess for the 35.2 × 8.5 mm antenna. Fold the integral leatherette tab over it.
- Bond the two pairs of 5 × 2 mm closure magnets against the roofs of the outer pockets, checking polarity first. Half B takes a fifth 5 × 2 mm trigger magnet. A continuous fore-edge land sets the closed position. The 1.5 × 16.5 mm steel pins press into Main and run in the 1.7 mm bores on Half B.
- Use the [existing tempered glass](buy-list.md#glass-covers). Warm the silicone adhesive with a hot air gun before peeling it off. Measure each bare piece. The CAD allows 0.10 mm transfer tape on the ledges. Check edge adhesion and removal on scrap first. This trial relies on adhesive retention and has no separate glass frames.
- Seat the FH34D tabs before locking. Use tape up to 0.10 mm thick on the straight ends. Place each 0.80 mm strip between 1.80 and 2.60 mm inboard of the spine edge. Keep the first 1.80 mm free so the bend can roll. Leave the whole bridge unbonded. Check that the leatherette folds inward and the heads stay flush beneath the covering.

## USB-C fit

Use the matching Main shell and carrier. The 10.84 × 5.36 mm opening spans both prints. The assembly STEP includes a solid connector envelope for fit checks.

SHOU HAN drawing A0 shows a 3.86 mm nose and a 10.04 × 4.26 mm sealing ring. The 0.80 mm lead datum is at the rear. The drawing does not dimension the shoulder step to the nose. The model centres the ring on the nose and the fit check allows the centre to shift 0.30 mm towards the display. This is a design allowance, not a measured manufacturing tolerance.

Across that range the ring has 0.40 mm clearance to each print. The 14 × 7 mm plug gauge has 0.17 mm to the shell and 0.20 mm to the carrier. Dry-fit the actual connector and plug before bonding. Check that the plug seats fully and the ring stays clear when the carrier screws are tight.

## What the checks establish

The [fit check](../mechanical/reference/check_revb.py) tests 349 Main and 80 Half B component boxes with 0.30 mm added around each outline and 0.15 mm below. It checks the display stack, cell, plug envelope, carrier, screw paths, button travel, FPC fold spaces and access gauges. The USB gauge represents a 14 × 7 mm plug body. Each tweezer gauge is 2 × 1.4 mm. The antenna recess is 13.55 mm from the LCD. RF performance, solder fillets, assembled plug shapes and lead dressing still need hardware checks.

Across 1,801 positions the rigid halves stay on opposite sides of the hinge bisector outside the barrels. Seven poses also check the shell and carrier solids directly. The closed Hall field estimate is at least 7.19 mT across the assumed 1.2 mm sensing depth, against 4.8 mT maximum trip. Measure release, magnetic pull, frame flatness and glass separation on the print.

**The flex remains the limiting part.** The [sweep](../mechanical/reference/revb_route.py) checks a prescribed fold, with a 19 mm lateral envelope for the 16.5 mm cable and its 2.5 mm jog. Illustrations use a constant-width strip. The connector STEP has no internal stop. A 1.50 mm seat and a slot 0.50 mm below the PCB are assumptions. Verify both on a sample. Each shell has a 20.60 mm wide channel extending 1.70 mm inboard with a floor at Z = 4.50 mm.

The model holds a 2.10 mm bend radius from closed to flat in 0.1° steps. At equal insertion depths of 1.40, 1.50 and 1.60 mm, the wrap clears the flex by at least 0.86 mm. The flat loop sits 0.25 mm below the rim at nominal seating and only 0.16 mm below it at 1.40 mm. The bend stays at least 0.35 mm clear of the tape.

**Before bonding the wrap or ordering a batch**, cycle a printed sample through its full travel. Check for rubbing at the rim, tape lifting and a crease where the stiffener ends. The model prescribes the fold. It cannot predict how the real flex will settle or how long it will last.
