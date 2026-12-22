# First aluminium case

**A-01 is ready for JLCCNC engineering review (dip-s5l.8).** [Order instructions](../mechanical/reference/jlccnc/ORDER.md) and [joint estimate](../mechanical/reference/jlccnc/INSPECTION.md). The shop has not accepted the exceptions or released the parts for machining. Albert selected the Rev A three-part CNC design for the first aluminium book (dip-s5l). Each half has a tray, bezel and inner frame. The front window has its own frame. Check the [ordered resin set](buy-list.md#12-jlccnc-and-jlc3dp-m2-metal-case-one-book) before cutting a new version. The [rear-loading print](rear-loading-prototype.md) can answer questions about handling and service access now. It has a different load path.

## Selected design and separate studies

| Design | What carries the load | What still needs proof |
| --- | --- | --- |
| Rev A CNC, 78.8 × 129.9 mm | Tray knuckles and steel dowels. Five screws seat each bezel and ten hold each inner frame. | Check the spine corners, cable and panel clearance on the actual stack. Body 17.2 mm at the fore-edge, 17.4 at the spine, up to 18.9 over the window frame. |
| Rev A rear-loading print, 79.7 × 129.5 mm | Two sliding rails per half capture frame and back. Three rear screws per half. | Body 22 mm before wrapping. Reaching the 17.5 mm body limit would take at least 4.5 mm out of the stack. Prove rail retention, removal, cutter access and a thinner stack before considering this route in metal. |
| Rev B, 77.6 × 119.3 mm target | Board retention and connector positions are changing (dip-lly.1, .8, .11, .25). | Freeze board outlines, mounting, connector exits, cell and seated J4. Rebuild the case and repeat the fit checks. The Rev A STEP set cannot qualify Rev B. |

Record the final CAD commit on dip-s5l before releasing drawings. Keep the 65 × 117 mm covers and 50 × 75 mm window. Measure the actual sheets, tape and covering. Keep the [spec](spec.md) as the authority for finish, thickness and exceptions.

## Evidence to collect

| Bead | Check | Release condition |
| --- | --- | --- |
| dip-s5l.20 | Measure both J1 upper joints above the board under the panel. Compare with the compressed tape. | No joint bears on glass. The current 0.10 mm placeholder consumes the entire nominal tape gap. Resolve contact before seating the panel. |
| dip-s5l.22 | Identify the resin revision and photograph any warp before reaming or tapping. Dry-fit the boards, seated plugs, cell, display, antenna lead, buttons and glass. Try real USB-C plugs and extract the card with tweezers. | Record fit before and after hand finishing. Investigate any bind and correct misses above 0.3 mm. Check that the carrier or board cannot rock and no screw stands proud. |
| dip-s5l.23 | Measure all four spine corners with the case open and closed. Check contact marks throughout rotation, closure under magnets and the flat stop. | No lift, rubbing or spring-back. If moving a screw, update both mating parts and check the countersink, remaining wall, PCB and J1. Repeat the affected fit checks. |
| dip-s5l.25 | Mark both cable ends at the sockets. Photograph closed, part open around 50°, 90° and flat. Cycle both directions with the intended covering and record cycle count, displacement and continuity. | No pull-out, pinch, abrasion or intermittent connection. Record the actual cable drawing, free length and connector type. |
| dip-s5l.26 | Review the revision and drawing pack below against the rehearsed parts. | Obtain a fresh quote for the same geometry and resolve machining exceptions before ordering. |

For the **print now on the H2D**, note rail sliding effort, frame lift against the back with magnets engaged, and whether the hook or foot shows wear after removal. Leave out the permanent cross-pins for the dry fit. Observe the cable separately from the inward fold of the leatherette. Record these results on dip-3jm.50 and the prototype bead dip-3jm.53. A sliding fit with 0.35 mm clearance at the hook and foot does not establish clamping force in metal.

### Cable choice

Rev A CNC's nominal shortest path peaks at 21.59 mm near 49° and falls to 16.05 mm flat (`cnc_case.flex_path`, sampled every degree). The 22.6 mm target leaves 1.01 mm at the peak and 6.55 mm flat. The peak has only 0.01 mm above the model's 1 mm slack allowance. This calculation cannot predict walkout. The printed case already showed a mismatch between predicted and observed slack (dip-3jm.39).

The tracked 22.6 mm board in `hardware/hinge-flex` is for Rev B with a 1.5 mm jog. For Rev A, measure the socket exits and insertion depth on the rehearsal before choosing a straight flex length. Do not transfer the print's 27 mm length, guards or wrap bridge without checking the complete sweep. Keep the CNC antenna aperture and contact masking clear.

### One-piece wrap trial

The CNC wrap supersedes the two separate skins. Use the [CNC pattern and fitting instructions](../mechanical/reference/README.md#m2-cnc-case). Check the trays against the revision with the 14.1 mm opening and the local break through each 2 mm border. The earlier resin set cannot validate these features.

For dip-s5l.25, check cable retention first without the wrap, then with it taped in place. The 20 mm trial bridge assumes a 22.6 mm cable with 11.1 mm between exits. Watch the first few degrees for tension. Open slowly through 90° to 180° and watch for a crease, chafing, socket movement or a trapped edge. Try it on a table too. The illustrated flat fold stands about 1.48 mm above the rear face and leaves only about 0.1 mm between sheet and cable in the centre section. Those numbers describe one possible fold. Measure the actual assembly before approving the cut length or ordering metal.

## Rev A drawing review

Run `mise run cnc` and match the outputs to the [model notes](../mechanical/reference/README.md#m2-cnc-case). Record the commit and file hashes. Supply one STEP and matching drawing per metal part. The closed assembly, leatherette DXF and resin plunger sprue are separate references or jobs.

| Receiving part | M1.6 × 0.35 tapped holes | Mating part and screw | Nominal engagement |
| --- | --- | --- | --- |
| Each tray, from inside | 5 blind, 3.5 mm thread depth | Bezel, M1.6 × 5 | 3.0 mm |
| Tray A, from outside | 4 blind, 3.0 mm usable in 4.0 mm | Front frame, M1.6 × 4 | 2.5 mm |
| Each bezel | 10 through | Inner frame, M1.6 × 2 | 1.0 mm |

- Reconcile 34 taps and 34 countersinks across seven metal parts. Verify usable full threads, drill tip and tap runout on the four outside bosses. The outside bosses now have 1.5 mm beyond nominal screw reach. The inside tray taps have just 0.5 mm below the specified full thread. Confirm flush heads on the 1 mm frames.
- Agree finished limits for panel seats, button bores and coaxial hinge bores. The 1.50/1.55 mm CAD sizes have A-01 finished limits of 1.498–1.503 and 1.550–1.570 respectively. Check actual 1.5 × 16 mm dowels and agree a fit after anodising. Ask how the shop will hold the thin frames flat and protect the 0.6 mm glass laps.
- Identify the accepted thin regions around USB-C and end threads. Review the microSD roof, magnet skins and cutter radii. Specify long-axis brush, clear anodise and masked ground contacts per MEC-01. Confirm the measured covering stack against the 0.6 mm recess.
- Rehearse revised geometry under MEC-09. Keep drawings, inspection dimensions, quote and approved exceptions together. On the first metal set, inspect before assembly, then check hinge motion, continuity, Hall sensing and antenna RSSI against the same board outside the case.
