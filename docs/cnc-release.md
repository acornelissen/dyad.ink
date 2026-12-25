# First aluminium case

[Rev A boards](../hardware/rev-a/) · [Browse CNC files](../mechanical/rev-a/cnc/) · [Download CNC ZIP](https://dyad.ink/downloads/rev-a-cnc.zip) · [All guides](README.md)

**Hold machining.** Six of the seven A-05 parts have [thin sections](#wall-thickness-review) below the 0.80 mm target. The worst opposing cuts leave only 0.10 mm.

**A-05 restores the narrow hinge (dip-03y).** Half A carries a 0.50 mm panel ledge to clear untrimmed J1 joints. Keep the original glass and PCBs. This prototype exceeds PHY-02 by 0.4 mm at the spine. Its 8.73 mm Hall gap exceeds the 8.3 mm target. Check wake and sleep even though the calculated field passes. Flat on a table, A stands 0.50 mm deeper than B. Check rocking and tail reach before bonding.

[Order instructions](../mechanical/reference/jlccnc/ORDER.md) and [joint estimate](../mechanical/reference/jlccnc/INSPECTION.md). The shop has not accepted the exceptions or released the parts for machining. Albert selected the Rev A three-part CNC design for the first aluminium book (dip-s5l). Each half has a tray, bezel and inner frame. The front window has its own frame. Check the ordered resin set before cutting a new version.

![A-05 closed, half open and flat with hinge sections](images/cnc-hinge.png)

## Wall thickness review

Run `mise run cnc:walls -- mechanical/rev-a/cnc/01-metal` for the published set or `mise run cnc:walls -- mechanical/exports/cnc` after rebuilding. The check projects parallel planar faces onto one another. It exits with a review flag for any overlap below 0.80 mm. Inspect the section before accepting a result. A centroid can lie outside a ring or a concave patch. Curves, cutting access, tool runout and distortion need separate review.

[JLCCNC’s metal wall guidance](https://jlccnc.com/help/article/cnc-machining-design-guideline) recommends 0.80 mm and gives 0.50 mm as the absolute minimum. The figures below are nominal dimensions in mm from the published A-05 STEP files. They exclude machining tolerances and finishing.

| Part | What remains after cutting from both sides |
| --- | --- |
| Tray A | 0.10 between USB-C and the wrap recess over 17.55 mm². The flare meets the outer chamfer at a knife edge. The microSD roof is 0.565 before the seam bevel. The display seat leaves 0.60, its flex pocket 0.55 and four blind holes 0.50 each. |
| Tray B | 0.50 under the cell leads over 126.33 mm². |
| Bezel A | Two 0.10 strips between the PCB groove and J1 reliefs. The groove also leaves 0.60 under the magnets. Panel ledge 0.50, USB-C roof 0.70 before the flare. |
| Bezel B | The PCB groove reduces both nominal 0.50 magnet floors to 0.10 over 5.17 and 2.60 mm². |
| Both bezels | The groove leaves 0.50 at the spine. End countersinks have 0.50 to the seam bevel. Check the ends of cuts around the panel tails. |
| Frames A and B | Each has two 0.40 magnet skins and a 0.60 glass lip before the window chamfer. Each 0.70 deep countersink leaves only 0.30 of straight bore. |
| Front frame | No flagged planar overlaps. The 1.50 stock leaves 0.80 of straight bore under the countersinks. |

Review the hinge bores, thread depths and free-state flatness with the shop even if the wall check passes. Increasing the inner frames or the panel ledge moves the hinge relative to the boards. Repeat the cable sweep, Hall and closure checks before releasing a revision.

## Glass preparation

Use the [three AliExpress protectors](buy-list.md) specified in [MEC-23](spec.md#5-mechanical). Before installation, warm each loose piece with a hot air gun away from the reader and battery. Peel off the softened factory silicone adhesive. Let the glass cool, measure it and dry-fit it in the frame. The bare window measured 0.30 mm. Confirm both panel covers against the 0.30 mm model allowance.

## Before machining

Run `mise run cnc:stack -- 2.30 2.40` with the two example numbers replaced by your upper bounds in mm for A and B. Include the panel, bare glass, both tape layers and measurement uncertainty. Measure the largest local thickness without clamping. The example must fail on B.

The lower limits provide 1.97 + 0.37 = 2.34 mm. A 1.90 mm panel, 0.30 mm glass and two 0.10 mm tapes total 2.40 mm. That allows 0.06 mm interference even before flatness. A positive result still needs confirmation of local clearance after machining and anodising. Check the outer window separately.

## Case revisions

| Design | What carries the load | What still needs proof |
| --- | --- | --- |
| Rev A CNC, 78.8 × 129.9 mm | Tray knuckles and steel dowels. Five screws seat each bezel and ten hold each inner frame. | Check the spine corners, cable and panel clearance on the actual stack. Body 17.7 mm at the fore-edge, 17.9 at the spine, about 19.4 over the window frame. |
| Rev B FDM prototype, 78.6 × 122 mm | The [printed design](rev-b-fdm.md) uses separate board clamps, a two-part body and a 20.5 mm 30-way flex. The 77.6 × 119.3 mm size remains a target. | Test the print and cable before considering a Rev B CNC case. The Rev A machining pack fits Rev A only. |

Record the final CAD commit on dip-s5l before releasing drawings. Keep the 65 × 117 mm covers and 50 × 75 mm window. Measure the actual sheets, tape and covering. Keep the [spec](spec.md) as the authority for finish, thickness and exceptions.

## Evidence to collect

| Bead | Check | Release condition |
| --- | --- | --- |
| dip-s5l.20 | Measure all four J1 joints relative to the PCB and dry-fit the A ledge. | No joint bears on glass. Allow 0.50 mm maximum joint height in the nominal 0.60 gap. Verify at least 0.05 actual clearance. |
| dip-s5l.22 | Identify the resin revision and photograph any warp before reaming or tapping. Dry-fit the boards, seated plugs, cell, display, antenna lead, buttons and glass. Try real USB-C plugs and extract the card with tweezers. | Record fit before and after hand finishing. Investigate any bind and correct misses above 0.3 mm. Check that the carrier or board cannot rock and no screw stands proud. |
| dip-s5l.23 | Measure all four spine corners with the case open and closed. Check contact marks throughout rotation, closure under magnets and the flat stop. | No lift, rubbing or spring-back. If moving a screw, update both mating parts and check the countersink, remaining wall, PCB and J1. Repeat the affected fit checks. |
| dip-s5l.25 | Mark both cable ends at the sockets. Photograph closed, at 57°, 90°, 110° and flat. Cycle both directions with the intended covering and record cycle count, displacement and continuity. | No pull-out, pinch, abrasion or intermittent connection. Record the actual cable drawing, free length and connector type. |
| dip-s5l.26 | Review the revision and drawing pack below against the rehearsed parts. | Obtain a fresh quote for the same geometry and resolve machining exceptions before ordering. |

### Cable choice

The [Rev A connector section](../mechanical/reference/README.md#rev-a-hinge-flex-lengths) gives 1.50 mm nominal insertion per end. Both A-05 pins sit 2.273 mm outside the spine, 81.073 mm from the fore edge. Use the matching trays together. The flat gap is 4.55 mm and the barrel projects 4.248 mm closed.

Keep the 20.50 mm cable and 0.60 mm jog. Leave 1.50 mm free inside each slot, keeping 2.95 mm flat at each end. With that full release, the shortest R2.10 path peaks at 18.484 mm near 57°. The harder part is storing the extra length when flat. In the full-length trial the cable lifts off 0.12 to 1.25 mm inside each half. It holds R2.10 through 110° and tightens to R1.53 flat.

`tests/test_cnc_route.py` checks the section every 0.1° through 180° and at the closed stop. The 0.07 mm cable clears the 0.50 mm wrap by just 0.065 mm and the rim by 0.070 mm when flat. The 13.1 mm cable envelope also clears the solids at seven sample positions. These nominal gaps can disappear with manufacturing variation. The model prescribes the fold and cannot predict twist, springback, drag or fatigue.

The 20.5 and 27 mm 30-way layouts in `hardware/hinge-flex` are for Rev B. The current Rev B model has a 2.5 mm jog. For Rev A, measure the socket exits and insertion depth on the rehearsal before releasing flex artwork. Do not transfer the print's 25 mm length or wrap bridge without checking the complete sweep. Keep the CNC antenna aperture and contact masking clear.

### One-piece wrap trial

The CNC wrap supersedes the two separate skins. Use the [CNC pattern and fitting instructions](../mechanical/reference/README.md#m2-cnc-case). Check the trays against the revision with the 14.1 mm opening and the local break through each 2 mm border. The earlier resin set cannot validate these features.

For dip-s5l.25, mark the seated ends and check continuity first bare, then with the outer faces temporarily taped. Leave the 20.15 mm bridge loose. Guide it into one inward fold. The modeled wrap radius reaches 0.40 mm flat. Check for permanent creases and trapped edges. Try opening on a table. Light contact is acceptable only if the wrap moves freely without pulling the cable or leaving wear marks. Verify repeated cycling before approving the cut or ordering metal.

## Rev A drawing review

Run `mise run cnc:order` and match the outputs to the [model notes](../mechanical/reference/README.md#m2-cnc-case). Record the commit and file hashes. Supply one STEP and matching drawing per metal part. The closed assembly, leatherette DXF and resin plunger sprue are separate references or jobs.

| Receiving part | M1.6 × 0.35 tapped holes | Mating part and screw | Nominal engagement |
| --- | --- | --- | --- |
| Each tray, from inside | 5 blind, 3.5 mm thread depth | Bezel, M1.6 × 5 | 2.5 mm A, 3.0 mm B |
| Tray A, from outside | 4 blind, 3.0 mm usable in 4.0 mm | Front frame, M1.6 × 4 | 2.5 mm |
| Each bezel | 10 through | Inner frame, M1.6 × 2 | 1.0 mm |

- Reconcile 34 taps and 34 countersinks across seven metal parts. Verify usable full threads, drill tip and tap runout on the four outside bosses. The outside bosses now have 1.5 mm beyond nominal screw reach. The inside tray taps have just 0.5 mm below the specified full thread. Confirm flush heads on the 1 mm frames.
- Agree finished limits for panel seats, button bores and coaxial hinge bores. The 1.50/1.55 mm CAD sizes have A-05 finished limits of 1.498–1.503 and 1.550–1.570 respectively. Check actual 1.5 × 16 mm dowels and agree a fit after anodising. Ask how the shop will hold the thin frames flat and protect the 0.6 mm glass laps.
- Identify the accepted thin regions around USB-C and end threads. Review the microSD roof, magnet skins and cutter radii. Specify long-axis brush, clear anodise and masked ground contacts per MEC-01. Confirm the measured covering stack against the 0.6 mm recess.
- Rehearse revised geometry under MEC-09. Keep drawings, inspection dimensions, quote and approved exceptions together. On the first metal set, inspect before assembly, then check hinge motion, continuity, Hall sensing and antenna RSSI against the same board outside the case.
