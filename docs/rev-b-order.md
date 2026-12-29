# Rev B board review and JLCPCB quote

[Rev B boards](../hardware/rev-b/) · [Browse FDM files](../mechanical/rev-b/fdm/) · [Download FDM ZIP](https://dyad.ink/downloads/rev-b-fdm.zip) · [All guides](README.md)

**Both boards are routed and quoted. No order has been placed.** Order only from release `4bed1f6552d11738e24155ad364af7c46a7a21e5` ([revision 4bed1f655](https://github.com/acornelissen/dyad.ink/commit/4bed1f655)), or a later one named here. All four layouts passed the layout and fabrication checks with zero open connections. The order needs no remark, no attachment and no supplier approval: every setting is on the order form. Earlier packages are archived. Do not order them.

## Estimated cost

**£111.27 per set** for a batch of five, estimated on 23 December 2026. Each set covers two assembled boards and a hinge flex. The estimate includes delivery, 20% VAT including delivery, and an allowance for a clock backup capacitor that is no longer fitted. The estimate used the earlier 22.6 mm flex and boards without rails. Requote all three layouts before ordering. Final cable length, freight, taxes, component availability and review or fitting charges can change the price. No coupons are assumed. Displays, battery, antenna and enclosure are separate.

## Component sides

| Half B | Main |
| --- | --- |
| ![Half B with its cell cutout and hinge socket on the right](../site/img/rev-b-half-b.svg) | ![Main with its hinge socket on the left and USB-C at the bottom](../site/img/rev-b-main.svg) |

The two boards face each other at the hinge. The drawings show the pads, silkscreen and milled outlines. Open the [KiCad projects](../hardware/) to inspect the copper routing.

## Board changes

- The FH34D tab locks address cable walkout on Rev A. Changing stiffener thickness alone did not stop it. Check the [notched ends](figures/fh34d-flex-end.svg) and [contact map](schematic.md#37-hinge-connector-hingekicad_sch) before fitting. The actual retention force on 30 contacts is unmeasured.
- Main J6 and Half B J1 both take C24118878. The two lock contacts and two mounting pads connect to ground. The 30 signal positions retain the mirrored order. Main keeps the previous USB and power routing away from the connector. Its battery pour now reaches the shifted contact bank. Half B puts TP1 directly on VBAT and connects C10 to the 3V3 plane.
- Keep the 70.37 × 109.53 mm board envelopes. Main has 0.40 mm from USB shell copper to the outer edge. Half B has about 0.54 mm from the hinge tab to the cell cutout. JLCPCB needs 0.20 mm. Do not move those edges inward.
- The [Rev B FDM model](rev-b-fdm.md) uses a 78.6 × 122 mm body, independent PCB mounts and a stepped joint. The 119.33 mm design study left only 0.965 mm at each end of the glass pocket. Check the revised print with the USB-C plug, microSD card, antenna lead and battery plug before fitting the glass.

## Main board placement review

Use a fresh [fabrication package](../hardware/README.md#manufacturing). Check these two top-side placements in the supplier preview. Neither rotation changes.

| Part | CPL X, Y (mm) | Rotation | Origin check |
| --- | --- | --- | --- |
| J5, cover display connector | 56.8850, −110.7051 | 0° | All ten contacts and both anchors match. The correction is −0.0001 mm in Y. |
| U8, Hall sensor | 86.7350, −78.5350 | 0° | Centre the package between its two pad rows. Averaging all three pad positions biases the result towards the two-lead side. |

The [U8 measurement](../kforge.facts/rotations/C140921.toml) uses the package centre in TI drawing DBZ0003A and the EasyEDA body outline. Keep the centred origin when rechecking placement. For J1, check the [sealing ring and plug](rev-b-fdm.md#usb-c-fit) against the printed case.

## Quote settings

Run [the release checks and export](../hardware/README.md#manufacturing) from a clean checkout. Use one commit for every upload. In the [JLCPCB quote](https://cart.jlcpcb.com/quote) use the Gerbers, BOM and placement file from the same board directory. Old packages with C324727 do not fit the tab-lock version.

| Item | Main | Half B |
| --- | --- | --- |
| Rigid PCB | 4 layers, 0.8 mm FR-4, ENIG | 4 layers, 0.8 mm FR-4, ENIG |
| Size | 84.4 × 109.5 mm, with its rails | 84.4 × 109.5 mm, with its rails |
| Delivery format | Panel by Customer, 1 column, 1 row | Panel by Customer, 1 column, 1 row |
| Outline tolerance | ±0.2 mm (Regular) | ±0.2 mm (Regular) |
| Edge rails and fiducials, if the form asks | Added by the customer | Added by the customer |
| PCB remark | None | None |
| Assembly | Front, 104 placements per board | Front, 33 placements per board |
| Hinge | J6, C24118878 | J1, C24118878 |
| Review | Confirm J1, C3020051 is selected | Confirm the battery connector orientation and access to TP1 |

Leave everything else at its default. In the placement preview, check that both boards show their rails and that J1, the 0.4 mm pitch packages and the hinge connectors sit on their pads.

### Snap-off rails

Standard assembly needs 5 mm rails. JLCPCB does not say how it joins its own to a single board, and Rev A's scored edges hit the side switches. The release therefore draws them in ([`rails.py`](../scripts/rails.py)): one down each long side, over a 2 mm gap, on tabs with a row of 0.5 mm holes. The top and bottom edges stay open for the buttons and USB-C. Half B's right rail also fills its cell cutout.

Each tab is 5 mm wide with a row of 0.5 mm holes 0.3 mm apart, JLCPCB's [published minimum](https://jlcpcb.com/capabilities/pcb-capabilities) for a tab that snaps. The rails carry the 2 mm tooling holes and 1 mm fiducials its assembly line looks for.

The boards arrive with the rails on. Remove them before fitting any flex, card or battery:

1. Hold the board flat beside a tab, never by a part.
2. Bend the rail away with flat pliers, one tab at a time. If it does not give, cut between the holes with flush cutters.
3. On main, cut the lowest tab on the right with flush cutters instead of bending it. It is beside the microSD socket's joints.
4. On Half B, the right rail and the piece filling the cell cutout come away together. Cut the two tabs below J1 first, then the two on the narrow arm.
5. File every stub flush. The Rev B case leaves 0.28 to 0.48 mm beside them, and the tightest is on Half B's outer edge, opposite the cell cutout, about 30 mm up from the bottom.

The rails added $1.20 to JLCPCB's bare board price for each design on 29 December 2026.

### Main USB-C notch

J1 seats by two bumps on its shell, which drop into half-round reliefs in the sides of its notch. The maker's drawing (SHOU HAN A0, C3020051) needs reliefs smaller than [JLCPCB's 1.0 mm cutter](https://jlcpcb.com/capabilities/pcb-capabilities) and a tighter outline than its regular ±0.2 mm. The notch is opened up to suit the ordinary process instead:

| Feature | Maker | Here |
| --- | --- | --- |
| Notch | 10.20 × 4.95 mm | 10.40 × 4.95 mm |
| Side reliefs | 0.65 mm circles, 10.95 mm across | 1.10 mm circles, 11.30 mm across, each 0.08 mm away from the solder leg beside it |
| Inner corner reliefs | 0.50 mm circles | 1.10 mm circles |
| Room round each bump | 0.075 mm | 0.21 mm |
| Copper to the notch | Flush | 0.20 mm |

**What this costs.** The socket has up to 0.2 mm of play each side until it is soldered, so its pads locate it. At the full 0.2 mm its leads would nearly reach the next pad: on the first board, look for solder bridges along the row. Each signal lead covers 0.45 mm of its pad instead of 0.65 mm, and each shell leg about 0.33 mm². The case holds the socket against plug forces. Check the first board's shell joints before plugging anything in.

### Hinge flex settings

| Setting | Value |
| --- | --- |
| Layout | `hinge-flex-revb-20.5` |
| Layers and base | 1 layer, 25 µm PI |
| Copper | 0.5 oz, **rolled-annealed**, not electro-deposited |
| Finished thickness | 0.07 mm |
| Coverlay | Black, 12.5 µm PI with 15 µm adhesive |
| Finish | ENIG |
| Stiffener | Polyimide, 0.25 mm, both ends. If the form asks for a side, choose bottom |
| Outline tolerance | ±0.05 mm, under Advanced Options |
| Gold fingers | No |
| Confirm production file | Yes |
| PCB remark | None |

Upload `gerbers.zip` alone. Look at the production file before approving it: there must be one coverlay window at each end, across the full width and 1.60 mm back from the tip, with no coverlay between the fingers, and a stiffener at each end on the side **opposite** the exposed gold. A stiffener over the gold makes the flex useless. The stiffener Gerber carries the material, thickness and side as text below the outline, as JLCPCB asks.

JLCPCB [cuts back any gold finger](https://jlcpcb.com/capabilities/flex-pcb-capabilities/) closer than 0.20 mm to the edge. Hirose's drawing leaves 0.12 mm between the lock notches and fingers 1 and 30. Here the notches are 0.70 mm deep (Hirose: 0.73 ±0.05 mm), and those two fingers are 0.25 mm wide, trimmed on the outer side only (Hirose: 0.3 ±0.03 mm). That leaves 0.20 mm. The other 28 fingers are unchanged. The outer tracks clear the notches by more than 0.4 mm against the 0.30 mm rule.

**Fit check.** Measure seating and free length on the Rev B stack. The [Rev B sweep](rev-b-fdm.md#what-the-checks-establish) uses 20.5 mm. The model maintains the 2.10 mm bend target through the full sweep. Verify both insertion depths and cycle the hinge before ordering a batch. The 27 mm layout has no fit result for this case.

## Ordering the boards from NextPCB instead

JLCPCB remains the plan. This is the alternative for main and Half B if NextPCB sponsors them. Order the flex from JLCPCB either way: [NextPCB's thinnest](https://www.nextpcb.com/pcb-type/flexible-pcb) is 0.10 mm, and the Rev B case is designed for 0.07 mm.

`mise run fab:nextpcb` writes both packages from a clean commit, under `hardware/releases/production/rev-b/<commit>-nextpcb/`. Never mix files from the two suppliers' packages.

| | JLCPCB | NextPCB |
| --- | --- | --- |
| Vias | 0.45 mm, drilled 0.3 mm | 0.45 mm, drilled 0.25 mm |
| Parts list | LCSC numbers | Manufacturer and part number, `bom.xlsx` |
| Placement angles | Corrected for its part library | KiCad's own, `cpl.xlsx` |

NextPCB [asks for](https://www.nextpcb.com/pcb-capabilities) 0.0889 mm of copper round a via. A 0.3 mm drill leaves 0.075 mm and a 0.25 mm drill leaves 0.10 mm. Copper, outline, rails, parts and positions are the same in both.

Use the rigid board settings [above](#quote-settings), with 1 oz outer copper, tented vias and green solder mask. Ask NextPCB to confirm:

- **Parts.** It will buy J1 on main (SHOU HAN, LCSC C3020051) and J4 on Half B (Megastar, LCSC C7430446) from LCSC. DigiKey and Mouser do not list either. No substitutes without asking.
- **Hinge connector.** It will buy FH34D-30S-0.5SH(50). Mouser had 10,487 and DigiKey 4,662 on 29 December 2026. The ones pre-ordered at JLCPCB cannot be used here.
- **Rails.** It will use the rails in the Gerbers and add none. Ask for the panel drawing before production. Rev A's V-score ran along the edge where the side switches overhang.
- **USB-C.** It will solder J1's four shell legs, and its cutter fits the 1.10 mm reliefs in the notch.
- **DSBGA parts.** It will check the orientation of U2 and U11 on main, which cannot be seen once they are fitted.

## Cost and acceptance

The quote uses Standard top-side assembly and regular production time. Check the build time on both uploads. JLCPCB initially selected rush production for Half B and left main J1 at zero quantity. The revised quote includes five USB-C connectors and five FH34D connectors on each board design.

**The FH34D connectors were pre-ordered on 29 December 2026.** Wait until they show in your JLCPCB parts library, then pick them there for C24118878 in the BOM step on both boards. Five sets need ten. The public stock was down to 14. Every other part had at least 38 times the stock five sets need.

C38, the clock's backup capacitor, is not fitted, and is not in the BOM or placement file. JLCPCB cannot assemble it. Its two bare pads on main are expected. The clock needs setting again after the battery has been flat or unplugged.

Verify effective capacitance and body height before substituting any power capacitors.

Rev B drives panel B reset on GPIO48. Rev A shares GPIO16 between panels and uses GPIO48 for card detect. Use a Rev B firmware profile before powering the displays. The existing Rev A image and both Rev A cases are incompatible with this layout.

Before power, check the unpowered flex for continuity and isolation from the grounded locks while moving both ends. Pay particular attention to P1 contact 30 and P2 contact 1. Verify cycle life with the actual wrap and tape. Measure battery peak current during dual refresh with WiFi, charging temperature, display rail ripple and standby current on the Rev A reader (dip-lly.14). The connector contact count does not raise the charger's 1.5 A BAT-to-SYS limit.
