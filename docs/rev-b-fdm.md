# Rev B printed case

**First CAD fit, awaiting a print.** The routed [Rev B boards](rev-b-order.md) fit a rear shell and display carrier on each side. Three loose button caps per side operate the switches. The two existing Rev A cases and their build commands are unchanged.

![Closed, half open, open and exploded views of the two-part case](images/rev-b-fdm.png)

| Measurement | Trial geometry |
| --- | ---: |
| Half body, excluding barrel, wrap and buttons | 78.6 × 122 mm |
| Closed across the wrapped backs | 22.0 mm |
| Spine gap open | 5.47 mm |
| Inner glass | 117 × 65 × 0.30 mm |
| Outer glass | 75 × 50 × 0.30 mm |
| Closed clearance between reading glasses | 0.80 mm |
| Flex / free leatherette bridge | 22.6 / 24.8 mm |

The body occupies 9.9% less area than the 79.7 × 133.5 mm Rev A print. It exceeds the 77.6 × 119.3 mm target. The extra length leaves room around the glass and for mounting pillars outside the PCB. The wrapped stack is 4.5 mm above the thickness goal.

## Rebuild

From the repo root, run these in order.

```sh
mise exec -- bash scripts/revb-parts.sh
mise run case:revb
mise run case:revb-render
```

The first command checks the saved component envelopes against both KiCad STEP exports. Use `--write` only after reviewing changes. The other two commands check and export the model, then render it. See `mechanical/exports/revb-fdm/` for the handed STEP and STL parts, three book assemblies, `one-piece.dxf`, the route coordinates in `layout.json` and four views. The DXF is in millimetres, viewed from the adhesive side with Main on the left. Check orientation against the outer window before cutting.

## Trial assembly

- Print in PETG-CF. Start with a 0.4 mm nozzle and 0.2 mm layers. Use PLA at the support interfaces and 900 mm³ purge both ways. The files use assembly coordinates. Split the three caps into objects and orient them individually. Support the carrier floor and the horizontal bores. Check slip fits and drill the running bores if required.
- Fit inserts into the carrier from behind before installing glass. The five outer posts per half take the existing 3.5 mm OD × 4 mm M2 inserts with M2 × 5 pan heads. The three PCB positions require **short** inserts. Trial envelope 3.5 mm OD × 2.5 mm, 3.2 mm pilot, 2.8 mm deep. Check an insert coupon and screw reach first. The space beside the panel is tight. Never press a 4 mm insert into the short pockets.
- The PCB screws share the carrier attachment. M2 × 8 countersunk screws pass from the back through the shell bosses and the three board holes into the short inserts. The opposite edge rests on ledges. Check head seating, pillar alignment and board flatness before tightening. The panel and light tails pass through the lower slots and connect before the sandwich is lowered into the shell.
- Keep the LCD face clear. Bond only its rear perimeter to measured spacers on clear areas of the board. The model reserves the LCD envelope and leaves 0.25 mm above the mask. Qualify spacer locations on the populated board. Check the battery plug, PCM leads, U.FL exit and spare antenna wire before closure. Use the top-edge recess for the 35.2 × 8.5 mm antenna. Fold the integral leatherette tab over it.
- Bond the two pairs of 5 × 2 mm closure magnets against the roofs of the outer pockets, checking polarity first. Half B takes a fifth 5 × 2 mm trigger magnet. A continuous fore-edge land sets the closed position. The 1.5 × 16.5 mm steel pins press into Main and run in the 1.7 mm bores on Half B.
- Use the [existing tempered glass](buy-list.md#glass-covers). Warm the silicone adhesive with a hot air gun before peeling it off. Measure each bare piece. The CAD allows 0.10 mm transfer tape on the ledges. Check edge adhesion and removal on scrap first. This trial relies on adhesive retention and has no separate glass frames.
- Seat the FH34D tabs before locking. Tape the cable to the lands, keeping the first 0.85 mm from each spine edge free. Leave the whole bridge unbonded. Check that the leatherette folds inward and the heads stay flush beneath the covering.

## What the checks establish

The [fit check](../mechanical/reference/check_revb.py) tests 347 Main and 80 Half B component boxes with 0.30 mm added around each outline and 0.15 mm below. It checks the display stack, cell, plug envelope, carrier, screw paths, button travel, FPC fold spaces and access gauges. The USB gauge represents a 14 × 7 mm plug body. Each tweezer gauge is 2 × 1.4 mm. The antenna recess is 13.55 mm from the LCD. RF performance, solder fillets, assembled plug shapes and lead dressing still need hardware checks.

Across 1,801 positions the rigid halves stay on opposite sides of the hinge bisector outside the barrels. Seven poses also check the shell and carrier solids directly. The closed Hall field estimate is at least 7.19 mT across the assumed 1.2 mm sensing depth, against 4.8 mT maximum trip. Measure release, magnetic pull, frame flatness and glass separation on the print.

**The flex remains the limiting part.** The [sweep](../mechanical/reference/revb_route.py) checks a prescribed fold, with a 19 mm lateral envelope for the 16.5 mm cable and its 2.5 mm jog. Illustrations use a constant-width strip. The connector STEP has no internal stop. A 1.50 mm seat and a slot 0.50 mm below the PCB are assumptions. Verify both on a sample. The nominal wrap clears the cable by 0.506 mm. Stiffener and flat-loop clearances of 0.085 and 0.080 mm are too small to count on after printing. The trial bend tightens from 2.10 to 1.65 mm as the book opens. It misses the repeated-flex target. Inspect witness marks and run a hinge coupon through its full travel before bonding the wrap or ordering a batch.
