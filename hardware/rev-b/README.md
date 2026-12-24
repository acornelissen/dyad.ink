# Rev B boards

[Download both KiCad projects and libraries](https://dyad.ink/downloads/rev-b-boards.zip) · [Case files](../../mechanical/rev-b/) · [Board review](../../docs/rev-b-order.md) · [Case fit](../../docs/rev-b-fdm.md)

Both boards are routed and quoted. They still need a first build and matching firmware. Extract the whole ZIP and open either project in KiCad 10. Keep the adjacent library folder in place.

| Board | Project | Layout | Component side |
| --- | --- | --- | --- |
| Main, cover display and USB-C | [main.kicad_pro](../main/main.kicad_pro) | [PCB](../main/main.kicad_pcb) | [View](../../site/img/rev-b-main.svg) |
| Half B, battery and second display | [half-b.kicad_pro](../half-b/half-b.kicad_pro) | [PCB](../half-b/half-b.kicad_pcb) | [View](../../site/img/rev-b-half-b.svg) |

The FH34D connectors take a **30-contact** cable. The separate [22.6 mm trial layout](../hinge-flex/hinge-flex-revb-22.6.kicad_pcb) needs a bend test. Rev A cables do not fit.

To change the schematics, start with the [circuits](../circuits/) and follow the [capture workflow](../).

[All hardware](../) · [Rev A boards](../rev-a/)
