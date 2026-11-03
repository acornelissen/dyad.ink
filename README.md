# dyad.ink

A dual-panel e-ink reader: two 4.26" frontlit e-paper panels facing each other across a friction hinge, a 3.16" memory LCD on the front cover, button navigation only, in a brushed aluminium case with inset leather panels.

Open hardware. The firmware lives in a separate repository.

| | |
|---|---|
| Spec | [docs/spec.md](docs/spec.md) |
| Schematic capture | [docs/schematic.md](docs/schematic.md) |
| Bench buy list | [docs/buy-list.md](docs/buy-list.md) |
| Firmware | `dyad.ink-firmware` (fork of CrossPoint Reader, MIT) |
| Licence | CERN-OHL-P-2.0 |

## Layout

| Path | Contents |
|---|---|
| `docs/` | Specification and design documents. The spec is the source of truth. |
| `hardware/main/` | KiCad project: Half A main board (4 layer) |
| `hardware/half-b/` | KiCad project: Half B daughterboard (2 layer) |
| `hardware/hinge-flex/` | KiCad project: hinge FPC (1 layer) |
| `hardware/lib/` | Shared symbols and footprints |
| `hardware/tests/` | Golden netlist and other hardware tests |
| `mechanical/reference/` | Parametric reference model (build123d) |
| `mechanical/exports/` | Generated STEP, DXF and STL, checked in for review |
| `scripts/` | Build and check entry points |

Fusion 360 is the authoring tool for the case itself. The reference model generates the envelope and board outlines that Fusion and KiCad both work from.

## Working practice

- Trunk-based development on `main`.
- Atomic conventional commits.
- Hardware changes are test-first: add the net to `hardware/tests/golden-netlist.yaml`, watch it fail, then capture the schematic.
- Mechanical changes are test-first: assert the dimension in `mechanical/reference/tests/`, then model it.
- Every generated symbol and footprint is checked against its datasheet before layout review.

## Checks

```
scripts/check.sh
```

Runs the netlist export and check for each KiCad project, then the mechanical model tests. The same script runs in CI.

## Status

Rev A schematic capture. There is no separate bench build: Rev A is the first hardware and doubles as the bench (spec §9). Parts from the original bench buy list are still useful for firmware work.
