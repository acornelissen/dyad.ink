# Rev A rear-loading prototype

Run `mise run case:prototype`. Everything goes in `mechanical/exports/case-prototype/`. The normal `mise run case` build stays separate. Use the matching prototype parts together. The two STEP views show the book closed (0) and flat (180). The closed view includes the complete wrap. The open view shows the bonded face panels only because the free tab folds differently with each material. Both omit the flex, wiring and individual board components. The separate clearance tests use the component envelopes.

**Try the small sections first.** This is an unprinted study. The unknowns are rail drag and retention, shell lift under the magnets, magnetic centring, and which way the flex rolls. The body is 79.7 × 129.5 mm, 22 mm thick closed before the wrap and 23.2 mm with the sheet and tape. Including the hinge and buttons the closed STEP spans 85.68 × 130.25 mm. The 0.8 mm relief on B is local to three grip areas.

## Print and trial fit

- H2D, PETG-CF, hardened 0.4 mm nozzle, 0.2 mm layers. Use PLA only for support interfaces with 900 mm³ flushing in each direction. Keep purge out of the parts. The 3MFs contain geometry only.
- Start with the eight pieces under `fit-trials/`. They are sections of the actual parts. Use their exported orientation. Support the knuckles and rail returns, the projecting spine ledges on the backs, and the cover window ledge. Both reading rims now print flat on the bed. Check the first layers in the slicer. Clear the pin bores, rail grooves and recesses of support material.
- Pair each short back and shell. Slide its lower rail on from the bottom. The wide foot hooks under the back ledge and the small return engages the reading rim. The transverse holes should line up without levering. Fit the two samples together on one 1.5 × 16.5 mm steel pin. Check rotation before trying the cross locks.
- Use 1.5 mm wire offcuts for the four transverse locks, each 3 mm long. The 1.7 mm rail hole clears the wire and the 1.4 mm blind hole grips it. Test on scrap first. With the halves separated, press from the flat stop face until recessed 0.1 mm. A proud pin blocks opening flat. **Removal is unproven.** A tight blind pin may mean sacrificing the printed rail to get a grip on the wire. Leave out the locks during dry assembly.
- Use the two `edge` samples to test the concealed magnets. Fit one 5 × 2 mm disc from the rear of each sample with attracting faces opposite. Allow 0.1 mm for adhesive against the 0.4 mm printed skin. Keep the rims 1.2 mm apart with spacers. Offset them sideways and check that they centre and hold. The magnet faces are now 2.2 mm apart. This may reduce holding force. The hinge constrains movement and the magnets assist alignment. There is no mechanical interlock.
- Try an M2 insert in each sample before heating the full shells. Keep it flush with the back of the boss and check the reading face for distortion.

## Full prototype

1. Print one of each shell, back, carrier and rail at the directory root, plus four page buttons and two top buttons. Use either STL or 3MF. Support the A window ledge and the three eased grip recesses on B as needed. Print the carriers flat on their floors. Keep the rails labelled by half and end.
2. Fit three M2 × 4 mm heat-set inserts (3.5 mm OD) per reading shell from the rear. Bond the four closure magnets into the blind rear pockets before installing the carriers. Check both pairs attract across the reading rims. Fit the trigger stack, button plungers, antenna and cell per the [Rev A assembly guide](print-case-assembly.md). Check the empty shells and backs together before installing electronics.
3. Each carrier replaces the panel floor and glass pocket. Tape the panel at its border. Pass its tails through the carrier and board notch, then connect and retain the board against the carrier rear. Dry-align the board in the back lip before bonding. The prototype has no board-mark groove. Tape the 65 × 117 mm glass on the ledge, clear of the panel. The shell overlaps the glass. Seat the cassette from the rear. Keep the Sharp display on its measured rear foam pads. The 50 × 75 mm outer window relies on perimeter tape alone.
4. Support both assemblies flat and close together. Connect the 27 mm flex to J6 on A and J1 on B before closing the backs. Route it under the inner guards and through the spine gaps. Check all leads, antenna, display guides and plungers as the backs come straight down. Use three M2 × 5 mm pan heads per half from the outside. Nominal thread engagement is 2 mm. Stop if there is a gap or the carrier rocks.
5. Slide the lower rails on from the bottom and the upper rails from the top. Keep the flex clear. Trial-fit the barrels and check that the rims align and the magnets hold without lifting the shell. Fit the transverse locks before joining the knuckles permanently. Use the two original 1.5 × 16.5 mm steel hinge pins. The A knuckles grip the pins. B turns on them.
6. Check the cable through the whole turn before fitting leatherette. It must bow outwards. If it rises into either guard, binds, or pulls at a socket, stop. The guards are integral. Repeat the check with the wrap temporarily fitted, then follow the bonding instructions below.
7. Confirm the card releases with fine tweezers and test the intended USB-C cables. The shortened port still leaves some of the flush Rev A board edge visible. No rigid lip has been added.

## Full leatherette wrap

Cut `leatherette-wrap.dxf` at 1:1 from 0.5 mm leatherette. The pattern is 182.01 × 128.10 mm, seen from outside with the logo on the left and the display on the right. Dry-fit a paper template first. The old spine strip and the taller production wrap do not fit this revision.

- Align the back to the logo and gently conform the sheet to the grip slopes. Check the sheet reaches past the screw recesses without stretching or puckering. The CAD assumes a flexible sheet that follows the slopes.
- Use 0.1 mm removable transfer adhesive. Keep the last 10 mm along each button edge independently peelable. Avoid adhesive over screw heads and leave a small dry lifting corner. Trial peel and reseal on scrap first.
- Close the book, route the free 24.01 × 13.5 mm bridge over the flex and align the front to the window. Tape the faces only. Leave the bridge and rails free. Confirm the full turn before pressing down the adhesive.
- To service, peel back the button edge just beyond the three screws on each side. Replace lifted tape before resealing. Removing the spine locks may still require sacrificing a rail.

### Closer hinge fit

The alternative `fit-trials/leatherette-close-fit.dxf` reduces the free bridge from 24.01 to 23.50 mm, keeping the same 13.5 mm width, face panels and cutouts. Cut only one pattern. Use the shorter one only if the 27 mm cable already lies close to the spine when shut. The accompanying `close-fit.step` shows the intended closed shape.

This trial assumes two rounded cable exits with a flatter middle. The model needs 23.49 mm shut and peaks just under 23.50 mm in the first few degrees of opening. That leaves almost no allowance for placement or tape thickness. A cable with a continuous outward bow needs the original cut.

Temporarily tape the faces with the case closed. Leave the entire crossing unbonded. Let it fold inward naturally as the case opens. Check the first 10 degrees especially, then go slowly to flat and back. If the cover lifts, the cable moves in its sockets or the fold catches a guard, release the tape and use the longer bridge. The actual fold and cable tension need a bench check.
