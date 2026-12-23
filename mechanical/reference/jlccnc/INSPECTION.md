# Rev A • First article A-04

**Hold machining until both display stacks are measured.** The minimum combined panel and glass seat depth is 2.34 mm. A 2.40 mm bonded stack could be compressed by 0.06 mm. Include both tapes, measurement uncertainty and local flatness. Agree positive finished clearance on both halves with the shop before authorising production. Check the separate outer window too.

These checks are for the builder. The drawings specify the metal parts. The first set is a prototype and the assembled fit remains unverified.

## USB-C J1 under the panel

Use Half A's Rev A main board. The newer Rev B connector has different geometry. The Rev A board file at tag `rev-a.2` specifies 0.80 mm thickness and SHOU HAN C2906289. The [connector drawing, page 6](https://www.lcsc.com/datasheet/C2906289.pdf) gives a 1.0 mm shell leg and a general one-decimal tolerance of ±0.25 mm. The recommended PCB layout tolerance is separate.

| Quantity | mm | Basis |
| --- | ---: | --- |
| Bare leg beyond nominal board | 0.20 | 1.00 minus 0.80, fully seated |
| Bare leg projection range, nominal PCB | 0 to 0.45 | Leg tolerance only, negative projection clipped to zero |
| Example assembled height | 0.30 | Nominal projection plus an assumed 0.10 solder cap |
| Nominal gap to panel | 0.60 | 0.50 machined ledge plus 0.10 tape |
| Clearance in that example | 0.30 | 0.60 gap minus 0.30 joint |

The solder cap is a planning assumption, not a measured value or a guaranteed upper limit. The solder may form a fillet below the tip or stand above it. Seating, plating, board thickness and tape compression change the result. A high leg at 0.45 plus a 0.10 cap would exceed the 0.50 design envelope.

1. With power and cell disconnected, inspect all four joints on the panel side. The rear pad centred at x 15.62, y 7.80 in the Half A local frame overlaps the panel. Its conservative envelope is x 15.02–16.22, y 6.60–9.00. The other relieved areas have 0.60 mm nominal depth. Check them too.
2. Measure the highest metal relative to the adjacent PCB. Use 0.50 mm as the maximum design height. Verify the finished reliefs, local board flatness and compressed adhesive thickness. Require at least 0.05 mm actual clearance under both metal and panel. Stop if either check fails.
3. Dry-fit with a rigid dummy. Tape the panel only along the 2 mm ledge on A, clear of slots, folds and joints. On B tape the panel to the board. Use 0.10 mm tape on both. Check the cover seats without panel pressure. No board rework is planned.

## Hardware and receiving checks

- Use ten M1.6 × 5 countersunk screws for the bezels, twenty M1.6 × 2 for the inner frames and four [M1.6 × 4](https://www.westfieldfasteners.co.uk/Bolts-Screws-Metric/Machine-Screw-Pozi-Countersunk-M1.6x4-A2-Stainless.html) for the front frame. ISO 7046, 90°, nominal Ø3 head. Length includes head. Nominal thread engagement is 2.5 (A) or 3.0 (B), 1.0 and 2.5 mm respectively. Verify flush heads and no bottoming before installing electronics.
- Use two hardened 1.5 × 16 mm dowels. Confirm actual pin diameter and length before pressing. Select each pin against both finished A lands at its end. Aim for 0.002–0.006 mm diametral interference in A and at least 0.040 mm diametral clearance in B. A 1.505 pin in 1.500 and 1.550 bores gives 0.005 interference and 0.045 clearance. Nominal diameter alone does not guarantee a fit. Ask the shop for matched measurements if you lack pin gauges and a micrometer. Do not hammer a mismatched pin into the knuckles.
- Check all parts against their PDFs after anodising. Verify frame flatness, magnet pocket floors, cover seats, slot edges, matched buttons and the thread depths. Dry-build the shells before bonding anything. Check 0–180° motion, closing, corner lift, the actual cord and plug, microSD removal and Hall operation.
- Trial a 20.5 mm tip-to-tip Rev A cable with the 20.5 mm free wrap bridge. Leave the bridge unbonded. Guide the leatherette into one rounded inward fold. Check for tension around 82° where the 20.5 mm cable has 0.60 mm nominal reserve. Allow the flex to lift off up to 1.50 mm inside the spine. Keep the stiffeners flat. The R2.10 trial assumes 0.07 mm flex with a 0.60 mm lateral jog and nominal 1.50 mm insertion per end. The crown clears the rim by 0.415 mm flat. Cycle a sample before relying on it. Mark the cable ends and check for pull-out, pinching and continuity bare and with the wrap temporarily taped. Recheck antenna performance in metal.
- The fore rims close at 17.7 mm body thickness, the spine at about 17.9. Allow 19.4 over the window. Open flat, the rear faces differ in height by 0.50 mm. Check rocking on a table, the flat stops and the panel tails at the new seat height. The nominal U8 gap of 8.73 mm exceeds the original 8.3 mm upper target. Test sleep and wake repeatedly with the actual magnet before bonding.
