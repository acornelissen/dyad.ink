# Rev A • First article A-01

These checks are for the builder. The drawings specify the metal parts. The first set is a prototype and the assembled fit remains unverified.

## USB-C J1 under the panel

Use Half A's Rev A main board. The newer Rev B connector has different geometry. The Rev A board file at tag `rev-a.2` specifies 0.80 mm thickness and SHOU HAN C2906289. The [connector drawing, page 6](https://www.lcsc.com/datasheet/C2906289.pdf) gives a 1.0 mm shell leg and a general one-decimal tolerance of ±0.25 mm. The recommended PCB layout tolerance is separate.

| Quantity | mm | Basis |
| --- | ---: | --- |
| Bare leg beyond nominal board | 0.20 | 1.00 minus 0.80, fully seated |
| Bare leg projection range, nominal PCB | 0 to 0.45 | Leg tolerance only, negative projection clipped to zero |
| Example assembled height | 0.30 | Nominal projection plus an assumed 0.10 solder cap |
| Interference in that example | 0.20 | 0.30 joint minus 0.10 nominal tape gap |

The solder cap is a planning assumption, not a measured value or a guaranteed upper limit. The solder may form a fillet below the tip or stand above it. Seating, plating, board thickness and tape compression change the result. Even the nominal bare tip exceeds the available space by 0.10 mm.

1. With power and cell disconnected, inspect all four joints on the panel side. The rear pad centred at x 15.62, y 7.80 in the Half A local frame overlaps the panel. Its conservative envelope is x 15.02–16.22, y 6.60–9.00. The other relieved areas have 0.60 mm nominal depth. Check them too.
2. Measure the highest metal relative to the adjacent PCB surface with a depth gauge or calibrated microscope. Record the compressed tape gap separately. Require positive clearance, targeting at least 0.05 mm. With a measured 0.10 gap, the joint should stand no higher than 0.05 mm.
3. If proud, have the shell joint dressed and reworked flush while preserving barrel wetting and mechanical anchorage. Inspect for debris, damaged plating, loose shell and shorts. Recheck the USB connection and clearance before fitting glass. Do not force the panel down. Cutting tape away, adding insulation or applying resin cannot remove a metal high spot. Increasing the entire tape thickness consumes the panel's upper clearance.
4. Test the glass stack using a rigid dummy first. A deeper tray does not move the panel relative to the PCB.

## Hardware and receiving checks

- Use ten M1.6 × 5 countersunk screws for the bezels, twenty M1.6 × 2 for the inner frames and four [M1.6 × 4](https://www.westfieldfasteners.co.uk/Bolts-Screws-Metric/Machine-Screw-Pozi-Countersunk-M1.6x4-A2-Stainless.html) for the front frame. ISO 7046, 90°, nominal Ø3 head. Length includes head. Nominal thread engagement is 3.0, 1.0 and 2.5 mm respectively. Verify flush heads and no bottoming before installing electronics.
- Use two hardened 1.5 × 16 mm dowels. Confirm actual pin diameter and length before pressing. Select each pin against both finished A lands at its end. Aim for 0.002–0.006 mm diametral interference in A and at least 0.040 mm diametral clearance in B. A 1.505 pin in 1.500 and 1.550 bores gives 0.005 interference and 0.045 clearance. Nominal diameter alone does not guarantee a fit. Ask the shop for matched measurements if you lack pin gauges and a micrometer. Do not hammer a mismatched pin into the knuckles.
- Check all parts against their PDFs after anodising. Verify frame flatness, magnet pocket floors, cover seats, slot edges, matched buttons and the thread depths. Dry-build the shells before bonding anything. Check 0–180° motion, closing, corner lift, the actual cord and plug, microSD removal and Hall operation.
- The CNC wrap assumes a 22.6 mm Rev A cable. The similarly named Rev B cable is offset. Mark the cable ends and check for pull-out, pinching and continuity bare and with the wrap temporarily taped. Recheck antenna performance in metal.
