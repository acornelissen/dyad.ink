# dyad.ink

<p align="center">
  <img src="docs/images/hero.png" alt="dyad.ink: wireframes of the reader open like a book, closed, and one half exploded" width="720">
</p>

A dual-panel e-ink reader: two 4.26" frontlit e-paper displays facing each other across a 180-degree hinge, a 3.16" memory LCD on the front cover, button navigation only. ESP32-S3 inside, USB-C, microSD, 1,200 mAh cell.

![A finished Rev A reader lying open, with a page of The Count of Monte Cristo on each panel](site/img/rev-a-open.jpg)

| ![Closed Rev A reader in tan leatherette, with the time and book cover on the cover display](site/img/rev-a-closed.jpg) | ![The same reader standing half open](site/img/rev-a-half-open.jpg) |
| --- | --- |
| Rev A in the printed case, closed | Half open |

Project site: [dyad.ink](https://dyad.ink). The same reader also runs on jailbroken Kindles: [dyad.ink for Kindle](https://kindle.dyad.ink).

Open hardware under [CERN-OHL-P-2.0](LICENSE). The firmware is a [separate repository](https://github.com/acornelissen/dyad.ink-firmware) (fork of [CrossPoint Reader](https://github.com/crosspoint-reader/crosspoint-reader), MIT).

## Start here

**Building your first reader?** Choose Rev A with the printed case. Start with the [parts list](docs/buy-list.md), follow the [assembly guide](docs/print-case-assembly.md), then [install the firmware over USB](https://install.dyad.ink/). From 0.3.0, use Settings → System → Check for updates over Wi-Fi.

| Revision | Board projects | Case files | Status |
| --- | --- | --- | --- |
| [Rev A](hardware/rev-a/) | [KiCad ZIP](https://dyad.ink/downloads/rev-a-boards.zip) | [Printed case](mechanical/rev-a/fdm/) · [H2D project](mechanical/rev-a/fdm/Dyad-Rev-A-H2D-PETG-CF-PLA.3mf) | Working reader, 24-contact cable |
| [Rev A aluminium](docs/cnc-release.md) | Same Rev A boards | [A-06 STEP and drawings](mechanical/rev-a/cnc/) | Hold machining pending physical checks and shop review |
| [Rev B](hardware/rev-b/) | [KiCad ZIP](https://dyad.ink/downloads/rev-b-boards.zip) | [Printed prototype](mechanical/rev-b/) | Unbuilt, 30-contact cable, needs firmware |

[All case downloads](mechanical/) · [Documentation index](docs/) · [Rev B board review](docs/rev-b-order.md) · [Rev B assembly](docs/rev-b-fdm.md)

## Find your way around

| Folder | What you can do |
| --- | --- |
| [docs](docs/) | Read the [specification](docs/spec.md), choose parts and assemble a reader |
| [hardware](hardware/) | Open the boards, inspect the [circuits](hardware/circuits/) or run [hardware checks](hardware/tests/) |
| [mechanical](mechanical/) | Download STEP, STL, 3MF and DXF files or edit the [parametric models](mechanical/reference/) |
| [scripts](scripts/) | Check a change or refresh published files |
| [site](site/) | Build the [Rev A](https://dyad.ink/) and [Rev B](https://dyad.ink/rev-b.html) pages |

## Rebuild from source

Requires [mise](https://mise.jdx.dev/), KiCad 10 and Python 3.13+.

```sh
mise install && mise run setup   # install tools and Python deps
mise run check                   # run every check, as CI does
mise run case                    # Rev A printed case
mise run cnc:order               # Rev A aluminium case and drawings
mise run case:revb               # Rev B printed prototype
```

See [hardware](hardware/) for the schematic capture workflow and [reference models](mechanical/reference/) for the parametric model.

## Licence

Hardware designs are licensed under [CERN-OHL-P-2.0](LICENSE).
