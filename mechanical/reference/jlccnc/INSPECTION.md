# Rev A • First article A-06

**Hold machining pending physical checks and shop acceptance.** Measure both display stacks. The minimum combined panel and glass seat depth is 2.34 mm. A 2.40 mm bonded stack could be compressed by 0.06 mm. Include both tapes, measurement uncertainty and local flatness. Agree positive finished clearance on both halves with the shop before authorising production. Check the separate outer window too.

These checks apply to the A-06 release. Keep earlier parts separate. Confirm that the shop accepts the enclosed microSD roof and finished hinge fits in writing. The drawings specify the metal parts. The first set is a prototype and the assembled fit remains unverified.

## USB-C J1 under the panel

Use Half A's Rev A main board. The newer Rev B connector has different geometry. The Rev A board file at tag `rev-a.2` specifies 0.80 mm thickness and SHOU HAN C2906289. The [connector drawing, page 6](https://www.lcsc.com/datasheet/C2906289.pdf) gives a 1.0 mm shell leg and a general one-decimal tolerance of ±0.25 mm. The recommended PCB layout tolerance is separate.

| Quantity | mm | Basis |
| --- | ---: | --- |
| Bare leg beyond nominal board | 0.20 | 1.00 minus 0.80, fully seated |
| Bare leg projection range, nominal PCB | 0 to 0.45 | Leg tolerance only, negative projection clipped to zero |
| Example assembled height | 0.30 | Nominal projection plus an assumed 0.10 solder cap |
| Nominal gap to panel | 0.90 | 0.80 machined ledge plus 0.10 tape |
| Clearance in that example | 0.60 | 0.90 gap minus 0.30 joint |

The solder cap is a planning assumption, not a measured value or a guaranteed upper limit. The solder may form a fillet below the tip or stand above it. Seating, plating, board thickness and tape compression change the result. A high leg at 0.45 plus a 0.10 cap would exceed the 0.50 design envelope.

1. With power and cell disconnected, inspect all four joints on the panel side. The rear pad centred at x 15.62, y 7.80 in the Half A local frame overlaps the panel. Its conservative envelope is x 15.02–16.22, y 6.60–9.00. Two underside slots clear all four joints. Check both at 0.90 mm depth (+0.05/0) and confirm breakthrough at the ledge. The spine-side slot opens into the panel corner relief and leaves 1.00 mm of local support.
2. Measure the highest metal relative to the adjacent PCB. Use 0.50 mm as the maximum design height. Verify the finished reliefs, local board flatness and compressed adhesive thickness. Require at least 0.05 mm actual clearance under both metal and panel. Stop if either check fails.
3. Dry-fit with a rigid dummy. Tape the panel only along the 2 mm ledge on A, clear of slots, folds and joints. On B tape the panel to the board. Use 0.10 mm tape on both. Check the cover seats without panel pressure. No board rework is planned.

## Hardware and receiving checks

Use ISO 7046 countersunk M1.6 screws, 90° with nominal Ø3 heads. Length includes the head. Dimensions below are in mm. Verify flush seating and no bottoming before installing electronics.

| Through part | Quantity × screw length | Nominal engagement | Usable thread minimum | Blind depth maximum including tool point |
| --- | ---: | ---: | ---: | ---: |
| Bezel A into tray A | 5 × 6 | 3.20 | 3.70 | 4.50 |
| Bezel B into tray B | 5 × 5 | 3.00 | 3.50 | 4.30 |
| Inner frames into bezels | 20 × 3 | 1.30 | Full stock, 2.80 A and 2.00 B | Through |
| Front frame into tray A | 4 × [4](https://www.westfieldfasteners.co.uk/Bolts-Screws-Metric/Machine-Screw-Pozi-Countersunk-M1.6x4-A2-Stainless.html) | 2.50 | 3.00 | 4.40 |

- Inspect the 0.565 mm nominal microSD roof against the agreed finished limit. Keep the tray A top edge square. Verify the Ø1.20 mm reset bore, Ø1.35 mm countersink and access with the actual tool.
- Use two hardened 1.5 × 16 mm dowels. Confirm actual pin diameter and length before pressing. Select each pin against both finished A lands at its end. Aim for 0.002–0.006 mm diametral interference in A and at least 0.040 mm diametral clearance in B. A 1.505 pin in 1.500 and 1.550 bores gives 0.005 interference and 0.045 clearance. Nominal diameter alone does not guarantee a fit. Ask the shop for matched measurements if you lack pin gauges and a micrometer. Do not hammer a mismatched pin into the knuckles.
- Check all parts against their PDFs after anodising. Verify frame flatness, magnet pocket floors, cover seats, slot edges, matched buttons and the thread depths. Dry-build the shells before bonding anything. Check 0–180° motion, closing, corner lift, the actual cord and plug, microSD removal and Hall operation.
- Fit a 22.10 mm Rev A trial cable with 1.50 mm nominal insertion per end and a 0.60 mm jog. Leave 1.50 mm free inside each spine and keep the stiffeners flat. Mark both socket exits. Cycle bare, then with the 22.85 mm bridge unbonded and folding inward. Flat, the model leaves 0.0608 mm below the rim and about 0.067 mm to the wrap. The 0.07 mm cable holds R2.10 through 150° and tightens to R1.789 flat. Manufacturing variation could consume both gaps. Check for movement, pinching, drag, wear and intermittent continuity before accepting the assembly. Recheck antenna performance in metal.
- The fore rims close at 20.4 mm body thickness, the spine at about 20.6. Allow 22.1 over the window. Open flat, the rear faces differ in height by 1.20 mm. Check rocking on a table, the flat stops and the panel tails at the new seat height. Check closure force with four Ø5 × 2 mm N52 discs behind the 0.80 mm skins. Check opposing polarity before bonding.
- Fit one Ø5 × 3 mm N52 wake magnet in B. The nominal U8 gap of 10.43 mm exceeds the original 8.3 mm upper target. Test sleep and wake repeatedly with the actual magnet before bonding.
