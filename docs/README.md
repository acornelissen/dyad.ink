# dyad.ink documentation

[Rev A boards](../hardware/rev-a/) · [Rev A cases](../mechanical/rev-a/) · [Rev B boards](../hardware/rev-b/) · [Rev B case](../mechanical/rev-b/)

**Building a reader?** Start with the [Rev A parts list](buy-list.md) and [printed case assembly guide](print-case-assembly.md) for the working reader. The routed Rev B boards have their own case, cable and firmware requirements.

## Choose a Rev A case

| Case | Hinge gap | 24-contact flex | Build status |
| --- | ---: | ---: | --- |
| [PETG-CF print](print-case-assembly.md) | 5.47 mm | 25 mm | The field hinge works. Give the taped cable and wrap a [fit check](print-case-assembly.md#10-what-to-check-on-this-print). |
| [Aluminium A-06](cnc-release.md) | 4.55 mm | 22.1 mm | [Hold machining](cnc-release.md#before-machining) until the physical checks pass and the shop accepts the microSD roof and hinge fits. |

Both use the same [tempered glass](buy-list.md#glass-covers). Use the flex length and one-piece leatherette pattern for your case.

- **Print and assemble** · [H2D settings and hardware](print-case-assembly.md#1-what-you-need) · [Hinge cable](print-case-assembly.md#7-hinge-flex-and-install) · [Disassembly](print-case-assembly.md#9-taking-it-apart)
- **Review the CNC parts** · [JLCCNC order instructions](../mechanical/reference/jlccnc/ORDER.md) · [First article inspection and USB-C solder clearance](../mechanical/reference/jlccnc/INSPECTION.md)
- **See how the parts fit** · [Assembly drawings](figures/) · [Printed hinge movement](images/fdm-hinge.png) · [CNC hinge movement](images/cnc-hinge.png)

## Rev B prototype

- [Boards and ordering](rev-b-order.md) · PCB drawings, 30-way connector and supplier checks
- [Printed case](rev-b-fdm.md) · [Four views](images/rev-b-fdm.png) · [Reading glass](images/rev-b-glass.png) · [Cover LCD](images/rev-b-lcd.png) · [Fastener sections](images/rev-b-fasteners.png) · [Hardware and flatness checks](rev-b-fdm.md#fasteners-and-flatness)
- [Rebuild the CAD](rev-b-fdm.md#rebuild) · Generate the 78.6 × 122 mm shells and carriers, the new one-piece wrap with screw tabs and the 20.5 mm cable study. Physical fit and cable life remain unverified.

## Engineering reference

| Document | What it covers |
| --- | --- |
| [Product specification](spec.md) | Design decisions, [power targets](spec.md#7-power-targets), [verification](spec.md#8-verification) and open questions |
| [Rev B schematic specification](schematic.md) | Components, pin assignments and connections across the two boards and 30-contact hinge flex |
| [Rev B board review and quote](rev-b-order.md) | Board drawings, five-set cost estimate, JLCPCB settings and outstanding fit checks |
| [Datasheet index](datasheets/README.md) | Vendor document revisions and the design decisions they support. Vendor PDFs are kept locally. |
| [KiCad projects](../hardware/README.md) | Generate schematics, check layouts and prepare Rev B manufacturing files |
| [Mechanical model](../mechanical/reference/README.md) | Generate case parts, drawings and patterns, and check [Rev A flex lengths](../mechanical/reference/README.md#rev-a-hinge-flex-lengths) |
| [Firmware](https://github.com/acornelissen/dyad.ink-firmware) | Reader features, build instructions and [Rev A USB installer](https://install.dyad.ink/) and [Wi-Fi or microSD updates](https://github.com/acornelissen/dyad.ink-firmware#updates) |

[Hardware repository](../README.md) · [Project website](https://dyad.ink/)
