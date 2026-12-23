# First aluminium case

**A-04 supersedes A-03 for the wider CNC hinge (dip-03y).** Half A carries a 0.50 mm panel ledge to clear untrimmed J1 joints. Keep the original glass and PCBs. This prototype exceeds PHY-02 by 0.4 mm at the spine. Its 8.73 mm Hall gap exceeds the 8.3 mm target. Check wake and sleep even though the calculated field passes. Flat on a table, A stands 0.50 mm deeper than B. Check rocking and tail reach before bonding.

[Order instructions](../mechanical/reference/jlccnc/ORDER.md) and [joint estimate](../mechanical/reference/jlccnc/INSPECTION.md). The shop has not accepted the exceptions or released the parts for machining. Albert selected the Rev A three-part CNC design for the first aluminium book (dip-s5l). Each half has a tray, bezel and inner frame. The front window has its own frame. Check the ordered resin set before cutting a new version.

![A-04 closed, half open and flat with hinge sections](images/cnc-hinge.png)

## Glass preparation

Use the [three AliExpress protectors](buy-list.md) specified in [MEC-23](spec.md#5-mechanical). Before installation, warm each loose piece with a hot air gun away from the reader and battery. Peel off the softened factory silicone adhesive. Let the glass cool, measure it and dry-fit it in the frame. The bare window measured 0.30 mm. Confirm both panel covers against the 0.30 mm model allowance.

## Before machining

Run `mise run cnc:stack -- 2.30 2.40` with the two example numbers replaced by your upper bounds in mm for A and B. Include the panel, bare glass, both tape layers and measurement uncertainty. Measure the largest local thickness without clamping. The example must fail on B.

The lower limits provide 1.97 + 0.37 = 2.34 mm. A 1.90 mm panel, 0.30 mm glass and two 0.10 mm tapes total 2.40 mm. That allows 0.06 mm interference even before flatness. A positive result still needs confirmation of local clearance after machining and anodising. Check the outer window separately.

## Case revisions

| Design | What carries the load | What still needs proof |
| --- | --- | --- |
| Rev A CNC, 78.8 × 129.9 mm | Tray knuckles and steel dowels. Five screws seat each bezel and ten hold each inner frame. | Check the spine corners, cable and panel clearance on the actual stack. Body 17.7 mm at the fore-edge, 17.9 at the spine, about 19.4 over the window frame. |
| Rev B, 77.6 × 119.3 mm target | Board retention and connector positions are changing (dip-lly.1, .8, .11, .25). | Freeze board outlines, mounting, connector exits, cell and seated J4. Rebuild the case and repeat the fit checks. The Rev A STEP set cannot qualify Rev B. |

Record the final CAD commit on dip-s5l before releasing drawings. Keep the 65 × 117 mm covers and 50 × 75 mm window. Measure the actual sheets, tape and covering. Keep the [spec](spec.md) as the authority for finish, thickness and exceptions.

## Evidence to collect

| Bead | Check | Release condition |
| --- | --- | --- |
| dip-s5l.20 | Measure all four J1 joints relative to the PCB and dry-fit the A ledge. | No joint bears on glass. Allow 0.50 mm maximum joint height in the nominal 0.60 gap. Verify at least 0.05 actual clearance. |
| dip-s5l.22 | Identify the resin revision and photograph any warp before reaming or tapping. Dry-fit the boards, seated plugs, cell, display, antenna lead, buttons and glass. Try real USB-C plugs and extract the card with tweezers. | Record fit before and after hand finishing. Investigate any bind and correct misses above 0.3 mm. Check that the carrier or board cannot rock and no screw stands proud. |
| dip-s5l.23 | Measure all four spine corners with the case open and closed. Check contact marks throughout rotation, closure under magnets and the flat stop. | No lift, rubbing or spring-back. If moving a screw, update both mating parts and check the countersink, remaining wall, PCB and J1. Repeat the affected fit checks. |
| dip-s5l.25 | Mark both cable ends at the sockets. Photograph closed, part open around 82°, 90° and flat. Cycle both directions with the intended covering and record cycle count, displacement and continuity. | No pull-out, pinch, abrasion or intermittent connection. Record the actual cable drawing, free length and connector type. |
| dip-s5l.26 | Review the revision and drawing pack below against the rehearsed parts. | Obtain a fresh quote for the same geometry and resolve machining exceptions before ordering. |

### Cable choice

The [Rev A connector section](../mechanical/reference/README.md#rev-a-hinge-flex-lengths) gives 1.50 mm nominal insertion per end. A-04 moves the axis to 3.500 mm outside each spine, 82.300 mm from the fore edge. Use the matching trays together. The open gap is 7.00 mm and the barrel projects 5.475 mm closed.

Keep the 20.50 mm cable. With the bend free to start 1.50 mm inside the slot, 2.95 mm stays flat at each end. The shortest R2.10 path at that limit peaks at 19.898 mm near 82.21°, leaving 0.602 mm nominal reserve, down from 1.017 mm in A-03. Clamping to the spine edge would lose that reserve. The modeled full-length fold lifts off 0.12 to 1.25 mm inside each half. The curved section can travel further if pulled. Keep the original 0.60 mm lateral jog.

`tests/test_cnc_route.py` checks the trial section at 0.1° intervals from 0° to 180°, plus −0.1° and the closed stop. The 0.07 mm cable stays at least 0.428 mm from the 0.50 mm wrap. The crown clears the rim by 0.415 mm flat. Both values are nominal. The 13.1 mm wide cable envelope also clears both boards and the metal solids at closure, 45°, 82.21°, 90°, 150° and 180°. These are prescribed planar folds. They cannot predict springback, natural fold direction, twist, creep or fatigue.

The tracked 22.6 mm board in `hardware/hinge-flex` is for Rev B. The current Rev B model has a 2.5 mm jog. For Rev A, measure the socket exits and insertion depth on the rehearsal before releasing flex artwork. Do not transfer the print's 25 mm length or wrap bridge without checking the complete sweep. Keep the CNC antenna aperture and contact masking clear.

### One-piece wrap trial

The CNC wrap supersedes the two separate skins. Use the [CNC pattern and fitting instructions](../mechanical/reference/README.md#m2-cnc-case). Check the trays against the revision with the 14.1 mm opening and the local break through each 2 mm border. The earlier resin set cannot validate these features.

For dip-s5l.25, check cable retention first without the wrap, then with it taped in place. Leave the 20.5 mm bridge loose. Guide it into one rounded inward fold. The simulated wrap bend radius reaches 0.80 mm flat. Check the material takes that fold without a permanent crease. Watch for tension near 82° in both directions. Open slowly through 90° to 180° and watch for a crease, chafing, socket movement or a trapped edge. Try it on a table too. Check the fold points inward and clears the flex without rubbing. Measure the actual assembly before approving the cut length or ordering metal.

## Rev A drawing review

Run `mise run cnc:order` and match the outputs to the [model notes](../mechanical/reference/README.md#m2-cnc-case). Record the commit and file hashes. Supply one STEP and matching drawing per metal part. The closed assembly, leatherette DXF and resin plunger sprue are separate references or jobs.

| Receiving part | M1.6 × 0.35 tapped holes | Mating part and screw | Nominal engagement |
| --- | --- | --- | --- |
| Each tray, from inside | 5 blind, 3.5 mm thread depth | Bezel, M1.6 × 5 | 2.5 mm A, 3.0 mm B |
| Tray A, from outside | 4 blind, 3.0 mm usable in 4.0 mm | Front frame, M1.6 × 4 | 2.5 mm |
| Each bezel | 10 through | Inner frame, M1.6 × 2 | 1.0 mm |

- Reconcile 34 taps and 34 countersinks across seven metal parts. Verify usable full threads, drill tip and tap runout on the four outside bosses. The outside bosses now have 1.5 mm beyond nominal screw reach. The inside tray taps have just 0.5 mm below the specified full thread. Confirm flush heads on the 1 mm frames.
- Agree finished limits for panel seats, button bores and coaxial hinge bores. The 1.50/1.55 mm CAD sizes have A-04 finished limits of 1.498–1.503 and 1.550–1.570 respectively. Check actual 1.5 × 16 mm dowels and agree a fit after anodising. Ask how the shop will hold the thin frames flat and protect the 0.6 mm glass laps.
- Identify the accepted thin regions around USB-C and end threads. Review the microSD roof, magnet skins and cutter radii. Specify long-axis brush, clear anodise and masked ground contacts per MEC-01. Confirm the measured covering stack against the 0.6 mm recess.
- Rehearse revised geometry under MEC-09. Keep drawings, inspection dimensions, quote and approved exceptions together. On the first metal set, inspect before assembly, then check hinge motion, continuity, Hall sensing and antenna RSSI against the same board outside the case.
