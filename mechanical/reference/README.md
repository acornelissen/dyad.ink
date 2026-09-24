# Reference model

A parametric model of the Diptynch envelope, written in build123d. It is not the case design: Fusion 360 is where the case is modelled. This model exists so that KiCad and Fusion work from the same numbers, and so those numbers are asserted by tests.

## Outputs

| File | Consumer |
|---|---|
| `mechanical/exports/envelope.step` | Import into Fusion as a reference body |
| `mechanical/exports/board-main.dxf` | KiCad board outline, Half A, with keep-out under the cover display |
| `mechanical/exports/board-half-b.dxf` | KiCad board outline, Half B |
| `mechanical/exports/envelope.stl` | Print on the H2D for a proportions check |

## Practice

Every dimension that the spec constrains is asserted in `tests/`. Write the assertion first, watch it fail, then change the model. Parameters that are not yet confirmed are marked `PLACEHOLDER` in `params.py` and listed below.

## Placeholders

- Cover display FPC exit position
- Hinge cartridge part and bore
- Side-actuated switch part and bore
- Cell dimensions

## Panel geometry (confirmed)

Source: Good Display drawing GDEQ0426T82-FL01C, dated 2025-09-25, from a high-resolution export supplied by Albert on 2026-09-24. It is the same drawing as page 5 of specification rev 1.0.

Each dimension was matched to its feature by measuring the image against the panel outline (4.39 px/mm). Every printed value agreed with the measurement to within 0.12 mm, so the numbers come from the drawing and the measurement only confirms which feature each one labels.

**Datum:** front view, display face towards the viewer, FPC edge at the bottom. x is measured from the left edge of the EPD glass, y downwards from its bottom edge.

| Feature | Value | Notes |
|---|---|---|
| EPD outline | 62.37 ±0.15 × 105.33 ±0.2 | |
| Light guide outline | 61.40 ±0.15 × 104.10 ±0.2 | 0.47 in from the right edge, 0.10 from the top |
| AG film outline | 61.00 ±0.15 × 99.68 ±0.2 | 0.42 in from the right edge, 0.35 from the top |
| Thickness | 1.8 ±0.1 | AG 0.285, LGP 0.40, OCA 0.175, EPD 0.93 |
| Frontlight FPC tail | x 10.00 to 13.50, 24.35 long | Width 3.50 ±0.1. 6 contacts at 0.50 pitch, 0.30 wide, 2.50 from pin 1 to pin 6. Pin 1 nearest the left edge |
| Panel FPC, wide section | x 17.83 to 41.34 | 41.34 is 62.37 − 21.03 from the back view. The 4.34 gap to the frontlight tail cross-checks it |
| Panel FPC, connector end | x 24.85 to 37.35, 24.00 long | Width 12.50. Pin 1 on the left, pin 24 on the right. Contacts drawn on the front face; stiffener hatched on the back |
| Bending area | Marked on the panel FPC immediately below the glass edge | |

**Still unknown:**
- The minimum FPC bend radius (MEC-06). The drawing doesn't give it; ask Good Display.
- FPC thickness at the contacts. Hirose FH34SRJ needs 0.3 mm with a stiffener. That is standard for 0.5 mm pitch, but it is not stated.
- Whether a real panel matches the drawing. Check one with calipers when the panels arrive.
