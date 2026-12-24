# Rev A boards

[Download both KiCad projects and libraries](https://dyad.ink/downloads/rev-a-boards.zip) · [Case files](../../mechanical/rev-a/) · [Parts](../../docs/buy-list.md) · [Assembly](../../docs/print-case-assembly.md)

This is the reader built and tested in hardware. The board sources are frozen at [rev-a.2](https://github.com/acornelissen/dyad.ink/tree/rev-a.2/hardware). Use the current case files above with these boards.

| Board | Open in KiCad 10 | Browse source |
| --- | --- | --- |
| Main, cover display and USB-C | `hardware/main/main.kicad_pro` | [Main board](https://github.com/acornelissen/dyad.ink/tree/rev-a.2/hardware/main) |
| Half B, battery and second display | `hardware/half-b/half-b.kicad_pro` | [Half B](https://github.com/acornelissen/dyad.ink/tree/rev-a.2/hardware/half-b) |

Extract the entire ZIP so both projects can find the adjacent library. The old project name `diptynch` in the library is intentional.

Choose the **24-contact** cable separately. The printed case uses the [25 mm layout](../hinge-flex/hinge-flex-25.kicad_pcb). The aluminium case uses a [20.5 mm outline](../../mechanical/exports/hinge-flex-20.5.dxf) for fit review only. [Check the cable travel](../../mechanical/reference/README.md#rev-a-hinge-flex-lengths) before ordering.

[All hardware](../) · [Rev B boards](../rev-b/)
