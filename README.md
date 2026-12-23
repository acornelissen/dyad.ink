# dyad.ink

<p align="center">
  <img src="docs/images/hero.png" alt="dyad.ink: wireframes of the reader open like a book, closed, and one half exploded" width="720">
</p>

A dual-panel e-ink reader: two 4.26" frontlit e-paper displays facing each other across a 180-degree hinge, a 3.16" memory LCD on the front cover, button navigation only. ESP32-S3 inside, USB-C, microSD, 1,200 mAh cell.

Project site: [dyad.ink](https://dyad.ink). The same reader also runs on jailbroken Kindles: [dyad.ink for Kindle](https://kindle.dyad.ink).

Open hardware under [CERN-OHL-P-2.0](LICENSE). The firmware is a [separate repository](https://github.com/acornelissen/dyad.ink-firmware) (fork of [CrossPoint Reader](https://github.com/crosspoint-reader/crosspoint-reader), MIT).

## Status

**Rev A boards are assembled.** The [PETG-CF case](docs/print-case-assembly.md) retains the field build’s 5.47 mm hinge gap. Check the taped cable and wrap through repeated openings. The [6061-T6 CNC case](docs/cnc-release.md) uses a 4.55 mm gap. A-05 awaits a fit rehearsal and supplier review.

Both use [AliExpress tempered glass](docs/buy-list.md) and a one-piece leatherette wrap. Each has its own flex length and wrap pattern.

[See the FDM hinge through its travel](docs/images/fdm-hinge.png) · [See the CNC hinge through its travel](docs/images/cnc-hinge.png)

**Rev B boards are routed and quoted.** The [board review](docs/rev-b-order.md) covers the 30-way tab-lock connector, revised power connections and JLCPCB checks. The estimated electronics cost is **£111.27 per set** at five sets, including estimated delivery and VAT. Displays, battery, case and any extra review or fitting fees cost more. No order has been placed. Rev B needs its own firmware build.

**Rev B case** · The [two-part PETG-CF prototype](docs/rev-b-fdm.md) measures 78.6 × 122 mm per half. Three screws hold each board to its shell. Nine others secure the display carrier. The CAD checks pass, but the first print still needs flatness and hinge tests.

[Four case views](https://dyad.ink/rev-b.html#case) · [Fastener cross-sections](docs/images/rev-b-fasteners.png) · [Build the model](docs/rev-b-fdm.md#rebuild)

## Repository layout

[Documentation index](docs/README.md) · Parts, assembly, CNC review and engineering references.

| Path | What |
|---|---|
| `docs/spec.md` | Product and engineering specification |
| `docs/schematic.md` | Rev B schematic capture spec |
| `docs/buy-list.md` | Bench parts list with sources and prices |
| `docs/print-case-assembly.md` | Rev A printed case assembly guide |
| `docs/rev-b-fdm.md` | Rev B case hardware, drawings and dry fit |
| `hardware/` | KiCad 10 projects: main board, half-b, hinge flex, retired antenna relay |
| `hardware/circuits/` | SKiDL circuits that generate the schematics |
| `hardware/tests/` | Golden netlist and hardware checks |
| `mechanical/reference/` | Parametric reference model (build123d): envelope, board outlines, Rev A and B prints, Rev A CNC case |
| `site/` | Project website for [Rev A](https://dyad.ink/) and [Rev B](https://dyad.ink/rev-b.html) |

Schematics are generated from SKiDL circuits, not drawn by hand. The parametric model produces the board outlines that KiCad and the case designs work from.

## Building

Requires [mise](https://mise.jdx.dev/), KiCad 10 and Python 3.13+.

```sh
mise install && mise run setup   # install tools and Python deps
mise run check                   # run every check, as CI does
mise run case                    # write the print case STLs
```

See `hardware/README.md` for the schematic capture workflow and `mechanical/reference/README.md` for the parametric model.

## Licence

Hardware designs are licensed under [CERN-OHL-P-2.0](LICENSE).
