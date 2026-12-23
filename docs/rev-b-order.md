# Rev B board review and JLCPCB quote

**Quote only.** Five readers need five assembled main boards, five assembled Half B boards and five working 30-way flexes. Quote the two rigid designs separately. The two flex lengths are alternatives for fit checks. Do not buy both in volume.

## Board changes

- The FH34D tab locks address cable walkout on Rev A. Changing stiffener thickness alone did not stop it. Check the [notched ends](figures/fh34d-flex-end.svg) and [contact map](schematic.md#37-hinge-connector-hingekicad_sch) before fitting. The actual retention force on 30 contacts is unmeasured.
- Main J6 and Half B J1 both take C24118878. The two lock contacts and two mounting pads connect to ground. The 30 signal positions retain the mirrored order. Main keeps the previous USB and power routing away from the connector. Its battery pour now reaches the shifted contact bank. Half B puts TP1 directly on VBAT and connects C10 to the 3V3 plane.
- Keep the 70.37 × 109.53 mm board envelopes. Main has about 0.52 mm from USB shell copper to the outer edge. Half B has about 0.54 mm from the hinge tab to the cell cutout. Moving those edges inward would use up the 0.5 mm design margin.
- Check the enclosure separately. At 119.33 mm overall, the 117.4 mm glass pocket leaves only 0.965 mm per end before fasteners. The 1.2 mm walls alone require 119.8 mm. Check the screw lands, the recessed USB plug overmould, tweezer access to the card, antenna lead and battery plug on a physical stack before freezing the case.

## Quote settings

Run [the release checks and export](../hardware/README.md#manufacturing) from a clean checkout. Use one commit for every upload. In the [JLCPCB quote](https://cart.jlcpcb.com/quote) use the Gerbers, BOM and placement file from the same board directory. Old packages with C324727 do not fit the tab-lock version.

| Item | Main | Half B |
| --- | --- | --- |
| Rigid PCB | 4 layers, 0.8 mm FR-4, ENIG | 4 layers, 0.8 mm FR-4, ENIG |
| Assembly | Front, 104 placements per board | Front, 33 placements per board |
| Hinge | J6, C24118878 | J1, C24118878 |
| Review | Confirm J1, C3020051 is selected and C38 is priced | Confirm the battery connector orientation and access to TP1 |

Use routed edges. Rev A scoring interfered with the overhanging switches. Ask for the panel drawing before production. Keep tabs and rails off the switches, port openings and USB bottom edge. Confirm the 0.4 mm pitch packages, the mid-mount USB shell joints and the USB notch copper before payment. KiCad reports 14 accepted edge findings at main J1. These still need shop review.

**Flex hold.** The 22.6 and 27 mm patterns have a 2.5 mm jog and 0.25 mm PI stiffeners on the back. Confirm the contact thickness against Hirose. Each pattern has eight accepted copper-edge findings. The closest finger is 0.12 mm from the lock notch. [JLCPCB specifies 0.30 mm](https://jlcpcb.com/capabilities/flex-pcb-capabilities/). Obtain written acceptance of the actual outline and copper, with no automatic trimming of the contact or change to the lock. Measure seating and free length on the Rev B stack. Rev A sweep results do not qualify these cables.

## Cost and acceptance

Compare the total in GBP including extended part fees, excess components, flex, delivery and tax. The 13 December estimate was £243.62 for main, £108.66 for Half B and £20 shipping before flex and C38. That was the previous layout. Check the current quote for C38 (C6048128) against pre-ordering it into parts stock. Confirm at least ten C24118878 plus assembly allowance. Keep the specified capacitors until effective capacitance under DC bias and body height are verified.

Before power, check the unpowered flex for continuity and isolation from the grounded locks while moving both ends. Pay particular attention to P1 contact 30 and P2 contact 1. Verify cycle life with the actual wrap and tape. Measure battery peak current during dual refresh with WiFi, charging temperature, display rail ripple and standby current on the Rev A reader (dip-lly.14). The connector contact count does not raise the charger's 1.5 A BAT-to-SYS limit.
