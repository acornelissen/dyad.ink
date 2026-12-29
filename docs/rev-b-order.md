# Rev B board review and JLCPCB quote

[Rev B boards](../hardware/rev-b/) · [Browse FDM files](../mechanical/rev-b/fdm/) · [Download FDM ZIP](https://dyad.ink/downloads/rev-b-fdm.zip) · [All guides](README.md)

**Both boards are routed and quoted. No order has been placed.** Order only from release `cbadb143cae0852f100b084a928d755a5e93848f` ([revision cbadb143c](https://github.com/acornelissen/dyad.ink/commit/cbadb143c)), or a later one named here. All four layouts passed the layout and fabrication checks with documented exceptions and zero open connections. Earlier packages are archived: main's USB-C connector does not fit their notch. The reliefs in the [USB-C notch](#main-usb-c-notch) and the flex edge still need supplier approval.

## Estimated cost

**£111.27 per set** for a batch of five, estimated on 23 December 2026. Each set covers two assembled boards and a hinge flex. The estimate includes a pre-order allowance for the RTC backup capacitor, delivery and 20% VAT including delivery. The estimate used the earlier 22.6 mm flex and boards without the notch reliefs or high precision outline. Requote all three layouts before ordering. Final cable length, freight, taxes, component availability and review or fitting charges can change the price. No coupons are assumed. Displays, battery, antenna and enclosure are separate.

## Component sides

| Half B | Main |
| --- | --- |
| ![Half B with its cell cutout and hinge socket on the right](../site/img/rev-b-half-b.svg) | ![Main with its hinge socket on the left and USB-C at the bottom](../site/img/rev-b-main.svg) |

The two boards face each other at the hinge. The drawings show the pads, silkscreen and milled outlines. Open the [KiCad projects](../hardware/) to inspect the copper routing.

## Board changes

- The FH34D tab locks address cable walkout on Rev A. Changing stiffener thickness alone did not stop it. Check the [notched ends](figures/fh34d-flex-end.svg) and [contact map](schematic.md#37-hinge-connector-hingekicad_sch) before fitting. The actual retention force on 30 contacts is unmeasured.
- Main J6 and Half B J1 both take C24118878. The two lock contacts and two mounting pads connect to ground. The 30 signal positions retain the mirrored order. Main keeps the previous USB and power routing away from the connector. Its battery pour now reaches the shifted contact bank. Half B puts TP1 directly on VBAT and connects C10 to the 3V3 plane.
- Keep the 70.37 × 109.53 mm board envelopes. Main has about 0.52 mm from USB shell copper to the outer edge. Half B has about 0.54 mm from the hinge tab to the cell cutout. Moving those edges inward would use up the 0.5 mm design margin.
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
| Outline | Routed, high precision ±0.1 mm, for J1's notch | Routed, regular ±0.2 mm |
| Assembly | Front, 104 placements per board | Front, 33 placements per board |
| Hinge | J6, C24118878 | J1, C24118878 |
| Review | Confirm J1, C3020051 is selected and C38 is priced | Confirm the battery connector orientation and access to TP1 |

Use routed edges. Rev A scoring interfered with the overhanging switches. Ask for the panel drawing before production. Keep tabs and rails off the switches, port openings and USB bottom edge. Confirm the 0.4 mm pitch packages, the mid-mount USB shell joints and the USB notch copper before payment. KiCad reports 14 accepted edge findings at main J1. These still need shop review.

### Main USB-C notch

J1 seats by two bumps on its shell, which drop into half-round reliefs in the sides of its notch. Without the reliefs it stands off its pads. Packages from before 29 December 2026 do not have them. The outline follows the maker's drawing (SHOU HAN A0, C3020051):

| Feature | Size | Position |
| --- | --- | --- |
| Notch | 10.20 × 4.95 mm | Open at the bottom edge |
| Two side reliefs | 0.65 mm half-rounds, 10.95 mm across the pair | Centred 1.80 mm from the board edge |
| Two inner corner reliefs | 0.50 mm circles | Centred on the notch's end wall, tangent to its sides |

[JLCPCB lists](https://jlcpcb.com/capabilities/pcb-capabilities) 1.0 mm as its narrowest non-plated slot and 0.50 mm as its smallest non-plated hole, so a cutter cannot make the reliefs but a drill can. Put this in the order remark and wait for a written answer:

> Main board, USB-C notch at the bottom edge: please keep all four small reliefs in the outline. Drill them as non-plated holes before routing the notch (two 0.65 mm at the sides, two 0.50 mm at the inner corners) and use a 1.0 mm cutter for the notch. Do not remove, enlarge or fill them. The finished notch must be 10.20 mm wide and no narrower than 10.15 mm. Please confirm how you will cut it.

High precision routing asks for three 1.5 mm tooling holes on different corners. Main's three mounting holes run down one side, so ask whether the panel rails supply them. If you can, buy one C3020051 and try it in a cut notch first.

### Hinge flex settings

| Setting | Value |
| --- | --- |
| Layout | `hinge-flex-revb-20.5` |
| Layers and base | 1 layer, 25 µm PI |
| Copper | 0.5 oz, **rolled-annealed**, not electro-deposited |
| Finished thickness | 0.07 mm |
| Coverlay | Black, 12.5 µm PI with 15 µm adhesive |
| Finish | ENIG |
| Stiffener | 0.25 mm PI on the back at both ends, 0.3 ±0.03 mm total at the contacts |
| Outline tolerance | ±0.05 mm |

Ask for **one coverlay window at each end**, across the full width and 1.60 mm back from the tip, as the F.Mask layer draws it. Check the production file for it before approving: no coverlay may stay between the fingers.

For the 20.5 mm cable, send the [dimensioned notch drawing](../hardware/hinge-flex/hinge-flex-revb-20.5-notch-clearance.pdf) and `gerbers.zip` from the same `hinge-flex-revb-20.5/jlcpcb-flex/` release directory. Keep the PDF separate from the Gerber upload.

**Flex hold.** The 20.5 and 27 mm patterns have a 2.5 mm jog and 0.25 mm PI stiffeners on the back. Confirm the contact thickness against Hirose. The outer traces end at the backs of the fingers, giving the tracks at least 0.42 mm of clearance against the 0.30 mm rule. Each layout still has four local DRC exceptions for the fingers themselves. The minimum copper clearance remains 0.12 mm because the former track overlap was inside the pads.

[JLCPCB lists](https://jlcpcb.com/capabilities/flex-pcb-capabilities/) 0.30 mm for copper to edges or slots and 0.20 mm for gold fingers to the board edge. Ask which rule applies to these notches. Request ±0.05 mm outline tolerance and written acceptance of the 0.12 mm gap. Reject automatic trimming of fingers 1 and 30 or changes to the locks.

**Fit check.** Measure seating and free length on the Rev B stack. The [Rev B sweep](rev-b-fdm.md#what-the-checks-establish) uses 20.5 mm. The model maintains the 2.10 mm bend target through the full sweep. Verify both insertion depths and cycle the hinge before ordering a batch. The 27 mm layout has no fit result for this case.

## Cost and acceptance

The quote uses Standard top-side assembly and regular production time. Check the build time on both uploads. JLCPCB initially selected rush production for Half B and left main J1 at zero quantity. The revised quote includes five USB-C connectors and five FH34D connectors on each board design.

**C38 and the FH34D connectors were pre-ordered on 29 December 2026.** C38 is the Seiko CPH3225A, through JLCPCB's global sourcing, quoted at 8 to 18 business days. Wait until both show in the parts library, then match them there in the BOM step. The BOM lists C38 as C6048128, so the sourced part may need matching by hand. Do not add C6048128 from the pre-order page as well: one assembly order cannot mix the two sources. Verify C38's polarity, and recheck the placement and price. Five sets need five C38 and ten FH34D, plus any assembly allowance. Verify effective capacitance and body height before substituting any power capacitors.

Rev B drives panel B reset on GPIO48. Rev A shares GPIO16 between panels and uses GPIO48 for card detect. Use a Rev B firmware profile before powering the displays. The existing Rev A image and both Rev A cases are incompatible with this layout.

Before power, check the unpowered flex for continuity and isolation from the grounded locks while moving both ends. Pay particular attention to P1 contact 30 and P2 contact 1. Verify cycle life with the actual wrap and tape. Measure battery peak current during dual refresh with WiFi, charging temperature, display rail ripple and standby current on the Rev A reader (dip-lly.14). The connector contact count does not raise the charger's 1.5 A BAT-to-SYS limit.
