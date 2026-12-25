# First aluminium case

[Rev A boards](../hardware/rev-a/) · [Browse CNC files](../mechanical/rev-a/cnc/) · [Download CNC ZIP](https://dyad.ink/downloads/rev-a-cnc.zip) · [All guides](README.md)

**A-06 is the current Rev A CNC release. Hold machining.** Measure both display stacks, rehearse the assembly and obtain written acceptance of the 0.565 mm microSD roof and finished hinge fits. The shop has yet to approve these parts.

Use the seven matching [STEP files and drawings](../mechanical/rev-a/cnc/01-metal/). Each half has a tray, bezel and inner frame. A seventh frame holds the outer window. Keep the original Rev A boards and glass. A-06 replaces A-05, whose opposing cuts left 0.10 mm under USB-C and both B closure magnets. Keep the revisions separate.

[Order instructions](../mechanical/reference/jlccnc/ORDER.md) · [Receiving checks and J1 clearance](../mechanical/reference/jlccnc/INSPECTION.md) · [Cable choice](#cable-choice)

![A-06 closed, half open and flat with hinge sections](images/cnc-hinge.png)

## Wall thickness review

[JLCCNC’s metal wall guidance](https://jlccnc.com/help/article/cnc-machining-design-guideline) recommends 0.80 mm and gives 0.50 mm as the absolute minimum. All dimensions below are nominal, in mm. Confirm finished limits after anodising.

| Part | What to check on A-06 |
| --- | --- |
| Tray A | The enclosed microSD roof is 0.565 across a 9.72 × 4.40 area. Keep the tray top edge square. The USB-C mouth, reset roof and four front screw bosses retain 0.80. Check the Ø1.20 reset bore and Ø1.35 countersink. |
| Tray B | The cell lead recess leaves a 0.80 floor. Verify the Ø5 × 3 wake magnet in its blind pocket. |
| Bezel A | The 0.80 panel ledge opens around two 0.90 deep J1 slots. The spine slot clears the corner relief and retains 1.00 of support. Magnet floors are 1.60. |
| Bezel B | The PCB groove stops short of both magnet pockets, leaving 0.80 floors. Both bezels keep 0.80 between the end countersinks and the seam. |
| Frames A and B | Each 1.70 frame has a 1.30 glass lip, two 0.80 magnet skins and 1.00 of straight bore below the countersinks. |
| Front frame | The 1.50 stock leaves 0.80 of straight bore below the countersinks. |

Run `mise run cnc:walls -- --a06 mechanical/rev-a/cnc/01-metal` on the release, or substitute `mechanical/exports/cnc` after rebuilding. The check projects opposing planar faces onto one another. The A-06 check expects exactly one exception, the enclosed card roof. Omit `--a06` to flag every section below 0.80 mm. Review curves, cutting access, edge transitions, tool runout and distortion separately.

## Glass preparation

Use the [three AliExpress protectors](buy-list.md) specified in [MEC-23](spec.md#5-mechanical). Before installation, warm each loose piece with a hot air gun away from the reader and battery. Peel off the softened factory silicone adhesive. Let the glass cool, measure it and dry-fit it in the frame. The bare window measured 0.30 mm. Confirm both panel covers against the 0.30 mm model allowance.

## Before machining

- Obtain a written finished limit for the microSD roof. Applying the general ±0.10 mm tolerance to 0.565 mm could leave 0.465 mm, below the supplier’s minimum. Require at least 0.50 mm and an intact roof. Confirm the [hinge and thread limits](#rev-a-drawing-review) too.
- Rehearse the A-06 geometry. The earlier resin set predates the changes to the floors, hinge heights and cable. Check [J1 clearance](../mechanical/reference/jlccnc/INSPECTION.md#usb-c-j1-under-the-panel), panel tail reach, the wrap and the fitted cable before bonding.
- Check closure force with four opposed Ø5 × 2 mm N52 discs behind the 0.80 mm skins. The Ø5 × 3 mm N52 wake magnet faces U8 across 10.43 mm, beyond the original 8.3 mm target. The axial model estimates 7.63 mT against a 4.8 mT trip threshold. Verify sleep and wake repeatedly on hardware.

Run `mise run cnc:stack -- 2.30 2.40` with the two example numbers replaced by your upper bounds in mm for A and B. Include the panel, bare glass, both tape layers and measurement uncertainty. Measure the largest local thickness without clamping. The example must fail on B.

The lower limits provide 1.97 + 0.37 = 2.34 mm. A 1.90 mm panel, 0.30 mm glass and two 0.10 mm tapes total 2.40 mm. That allows 0.06 mm interference even before flatness. A positive result still needs confirmation of local clearance after machining and anodising. Check the outer window separately.

## Case revisions

| Design | What carries the load | What still needs proof |
| --- | --- | --- |
| Rev A CNC, 78.8 × 129.9 mm | Tray knuckles and steel dowels. Five screws seat each bezel and ten hold each inner frame. | Check the spine corners, cable and panel clearance on the actual stack. Body 20.4 mm at the fore-edge, 20.6 at the spine and about 22.1 over the window frame. This exceeds PHY-02. A stands 1.20 mm deeper than B when open. Check rocking on a table. |
| Rev B FDM prototype, 78.6 × 122 mm | The [printed design](rev-b-fdm.md) uses separate board clamps, rear-loaded glass and a 20.5 mm 30-way flex. The 77.6 × 119.3 mm size remains a target. | Test the print and cable before considering a Rev B CNC case. The Rev A machining pack fits Rev A only. |

Record the A-06 CAD commit with the shop review on dip-s5l. Keep the 65 × 117 mm covers and 50 × 75 mm window. Measure the actual sheets, tape and covering. Keep the [spec](spec.md) as the authority for finish, thickness and exceptions.

## Evidence to collect

| Bead | Check | Release condition |
| --- | --- | --- |
| dip-s5l.20 | Measure all four J1 joints relative to the PCB and dry-fit the A ledge. | No joint bears on glass. Allow 0.50 mm maximum joint height in the nominal 0.90 gap. Verify at least 0.05 actual clearance. |
| dip-s5l.22 | Identify the resin revision and photograph any warp before reaming or tapping. Dry-fit the boards, seated plugs, cell, display, antenna lead, buttons and glass. Try real USB-C plugs and extract the card with tweezers. | Record fit before and after hand finishing. Investigate any bind and correct misses above 0.3 mm. Check that the carrier or board cannot rock and no screw stands proud. |
| dip-s5l.23 | Measure all four spine corners with the case open and closed. Check contact marks throughout rotation, closure under magnets and the flat stop. | No lift, rubbing or spring-back. If moving a screw, update both mating parts and check the countersink, remaining wall, PCB and J1. Repeat the affected fit checks. |
| dip-s5l.25 | Mark both cable ends at the sockets. Photograph closed, at 57°, 90°, 150° and flat. Cycle both directions with the intended covering and record cycle count, displacement and continuity. | No pull-out, pinch, abrasion or intermittent connection. Record the actual cable drawing, free length and connector type. |
| dip-s5l.26 | Review the revision and drawing pack below against the rehearsed parts. | Obtain a fresh quote for the same geometry and resolve machining exceptions before ordering. |

### Cable choice

The [Rev A connector section](../mechanical/reference/README.md#rev-a-hinge-flex-lengths) gives 1.50 mm nominal insertion per end. Both A-06 pins sit 2.273 mm outside the spine, 81.073 mm from the fore edge. Use the matching trays together. The flat gap is 4.55 mm and the barrel projects 4.248 mm closed.

Use the [22.10 mm Rev A trial outline](../mechanical/exports/hinge-flex-22.1.dxf) for the 24-contact cable with a 0.60 mm jog. This DXF describes the outline only. Leave 1.50 mm free inside each slot, keeping 2.95 mm flat at each end. The modeled cable holds R2.10 through 150° and tightens to R1.789 flat, below the repeated-bend target.

[The route test](../mechanical/reference/tests/test_cnc_route.py) checks the section every 0.1° through 180° and at the closed stop. The 0.07 mm cable clears the 0.50 mm wrap by about 0.067 mm and the rim by 0.0608 mm when flat. Manufacturing variation could consume both gaps. The model prescribes the fold and cannot predict twist, springback, drag or fatigue.

The 20.5 and 27 mm 30-way layouts in `hardware/hinge-flex` are for Rev B. The current Rev B model has a 2.5 mm jog. For Rev A, measure the socket exits and insertion depth on the rehearsal before releasing flex artwork. Do not transfer the print's 25 mm length or wrap bridge without checking the complete sweep. Keep the CNC antenna aperture and contact masking clear.

### One-piece wrap trial

The CNC wrap supersedes the two separate skins. Use the [CNC pattern and fitting instructions](../mechanical/reference/README.md#m2-cnc-case). Check the trays against the revision with the 14.1 mm opening and the local break through each 2 mm border. The earlier resin set cannot validate these features.

For dip-s5l.25, mark the seated ends and check continuity first bare, then with the outer faces temporarily taped. Leave the 22.85 mm bridge loose. Guide it into one inward fold. The modeled wrap radius reaches 0.40 mm flat. Check for permanent creases and trapped edges. Try opening on a table. Light contact is acceptable only if the wrap moves freely without pulling the cable or leaving wear marks. Verify repeated cycling before approving the cut or ordering metal.

## Rev A drawing review

Run `mise run cnc:order` and match the outputs to the [model notes](../mechanical/reference/README.md#m2-cnc-case). Record the commit and file hashes. Supply one STEP and matching drawing per metal part. The closed assembly, leatherette DXF and resin plunger sprue are separate references or jobs.

| Receiving part | M1.6 × 0.35 tapped holes | Mating part and screw | Nominal engagement |
| --- | --- | --- | --- |
| Tray A, from inside | 5 blind, 3.70 mm usable in 4.50 mm | Bezel A, M1.6 × 6 | 3.20 mm |
| Tray B, from inside | 5 blind, 3.50 mm usable in 4.30 mm | Bezel B, M1.6 × 5 | 3.00 mm |
| Tray A, from outside | 4 blind, 3.00 mm usable in 4.40 mm | Front frame, M1.6 × 4 | 2.50 mm |
| Each bezel | 10 through | Inner frame, M1.6 × 3 | 1.30 mm |

- Reconcile 34 taps and 34 countersinks across seven metal parts. Total blind depths include the tool point. Allow 0.80 mm for tool runout in the inside taps. Check that heads sit flush and no screw bottoms out.
- Agree finished limits for panel seats, split button profiles and hinge bores. The 1.50/1.55 mm CAD bores have finished limits of 1.498–1.503 and 1.550–1.570 mm respectively. Confirm the Ø0.010 mm common-axis zone and match the actual Ø1.5 × 16 mm dowels after anodising.
- Confirm 0.10 mm free-state flatness on the frames and bezels. Specify long-axis brushing and clear anodising on visible surfaces. Leave recesses unbrushed. Agree any bare contact area before finishing. Measure the covering stack against the 0.60 mm recess.
- Keep drawings, inspection dimensions, quote and approved exceptions together. Inspect the first metal set before assembly, then check hinge motion, continuity, Hall sensing and antenna RSSI against the same board outside the case.
