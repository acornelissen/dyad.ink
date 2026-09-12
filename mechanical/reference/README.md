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

- Panel FPC exit position and bend, from the GDEQ0426T82-FL01C mechanical drawing (page 4)
- Cover display FPC exit position
- Hinge cartridge part and bore
- Side-actuated switch part and bore
- Cell dimensions
