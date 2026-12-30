# Rev A buy list

[Rev A boards](../hardware/rev-a/) · [Browse FDM files](../mechanical/rev-a/fdm/) · [Download FDM ZIP](https://dyad.ink/downloads/rev-a-fdm.zip) · [All guides](README.md)

Everything you need to build one dyad.ink Rev A in its FDM-printed case. Prices are in GBP including VAT, read in October/November 2026. Stock and prices move: recheck at checkout.

For Rev B, use the [separate fastener list](rev-b-fdm.md#fasteners-and-flatness) and [board review](rev-b-order.md). The glass sizes carry over. Add twelve M1.6 × 3 mm countersunk screws for plastic. The cable, screws and wrap pattern differ.

You will also need: a microSD card, USB-C cable, a multimeter, a soldering iron and fine wire, a printer with a hardened 0.4 mm nozzle, 1.5 mm and 1.6 mm drill bits, a pin vice and an M2 heat-set insert tip.

---

## Boards and flex

The original Rev A NextPCB packages are local order records, excluded from Git. For a repeat order use the verified files from that order. If unavailable, rebuild from `rev-a.2` in a separate checkout and review the Gerbers, BOM and placements before quoting. The current `mise run fab` targets Rev B only. See the [Rev B board estimate](rev-b-order.md) for the 30-way tab-lock design. Keep the Rev A cable and three-pin battery harness with the Rev A boards.

| Item | Source | Qty per device |
|---|---|---|
| Main board, assembled | NextPCB PCBA, `hardware/main/production/nextpcb/` | 1 |
| Half B board, assembled | NextPCB PCBA, `hardware/half-b/production/nextpcb/` | 1 |
| FDM hinge flex, 25 mm tip to tip | Rev A, 24 contacts. Confirm the [25 mm KiCad layout](../hardware/hinge-flex/hinge-flex-25.kicad_pcb) is released before ordering. | 1 |

Use **rolled-annealed copper** for the hinge’s repeated bending. The [FDM routing study](../mechanical/reference/README.md#rev-a-hinge-flex-lengths) assumes a 0.07 mm body. Verify the stack and contact thickness before ordering. The [earlier order notes](#flex-order-notes) describe a 0.1 mm build.

NextPCB's minimum order is 5 boards. Order spare flexes: they are a wear item (spec 11).

**Import duty (UK):** boards are HS 8534, 0% duty. If the shipment exceeds 135, the courier collects 20% VAT plus a clearance fee (about 13) before delivery.

---

## Displays

| Item | Source | Qty | Notes |
|---|---|---|---|
| E-ink panel | [Good Display GDEQ0426T82-FL01C](https://buy-lcd.com/products/gdeq0426t82-fl01c) | 2 | 4.26", 800x480, cool/warm frontlight. Marked EOL Nov 2026; if out of stock, buy the [GDEY0426T82-FL01C](https://www.good-display.com/product/880.html). |
| Cover display | [Sharp LS032B7DD02](https://www.digikey.co.uk/en/products/detail/sharp-microelectronics/LS032B7DD02/23349498) (DigiKey) | 1 | Memory LCD, 336x536, 200 ppi, 1-bit |

- Diode-test each panel's frontlight FPC before first power.
- Good Display ships from China; economy takes 10 to 30 working days.
- The GDEY0426T82-FL01C is Good Display's current part. Its datasheet and drawing match the GDEQ's (compared 2026-12-30), but it is untested here. Use the same type for both panels in a device until one has been tested beside a GDEQ.
- Check the order confirmation names the type you meant to buy, and that it ends in FL01C: FT01C adds touch and is 1.98 mm thick, not 1.8 mm.

---

## Battery and sensors

| Item | Source | Qty | Notes |
|---|---|---|---|
| Cell | [Jauch LP305166JH+PCM](https://www.digikey.co.uk/en/products/detail/jauch-quartz/LP305166JH-PCM-2-WIRES-70MM/21725126) (DigiKey Marketplace) | 1 | 1200 mAh, with protection circuit. Ships separately by ground. |
| Cell NTC | [Semitec 103JT-075](https://www.digikey.co.uk/en/products/detail/semitec-usa-corp/103JT-075/16578993) (DigiKey) | 1 | Thin-film 10 k, B 3435 K |
| Antenna | [Kyocera AVX W3P35X8W04-U150D3B0A](https://www.digikey.co.uk/en/products/detail/kyocera-avx/W3P35X8W04-U150D3B0A/14825432) (DigiKey) | 1 | 35 x 8.5 mm patch, 150 mm U.FL cable |

- **Battery wiring:** red to J4 pin 1, black to pin 3, NTC to pin 2. The NTC return and black lead share one splice no more than 14 mm from the contact (see `schematic.md` J4). Use AWG 28 leads.
- **Battery plug:** JST SH, 1.0 mm pitch, 3-pin. The board carries a Megastar ZX-SH1.0-3PWT clone; generic SH 1.0 pre-crimped leads work. Buy or crimp an SHR-03V-S housing with SSH-003T-P0.2-H contacts, or use a compatible clone.
- **Antenna placement:** the printed case is RF-transparent. Fit the antenna in Half A’s top pocket, with its 150 mm cable leaving near the spine. Follow the [assembly guide](print-case-assembly.md) for the route to U1.

---

## Glass covers

| Item | Source | Per device | Notes |
|---|---|---|---|
| Panel cover, tempered glass | [AliExpress](https://www.aliexpress.com/item/1005012988087817.html), 117 × 65 mm option | 2 | Allow 0.30 mm in the model. Measure the bare glass after stripping. |
| Cover display window, tempered glass | Same listing, 75 × 49 mm option | 1 | Measured 75 × 50 mm, 0.40 mm with silicone and 0.30 mm bare. Verify your piece. |

- **Hot air gun.** Warm each loose protector away from the reader and cell so the silicone adhesive peels off without damaging the glass. Let all three pieces cool before measuring and fitting.
- **Do not use matte or non-glare glass** (SUN-07): across the air gap it hazes the page.

---

## FDM case

Print the case from the STLs this repo generates. Run `mise run case` to build them into `mechanical/exports/case/`.

**H2D materials.** Use PETG-CF with PLA support interfaces, a hardened 0.4 mm nozzle and 0.2 mm layers. Set 900 mm³ flushing volume in each direction between PETG-CF and PLA.

### Printed parts (per device)

| Part | Qty | Notes |
|---|---|---|
| tray-a, tray-b | 1 each | The main shells |
| bezel-a, bezel-b | 1 each | Hold the panels and board |
| frame-a, frame-b | 1 each | Inner frames over the glass covers |
| frame-front | 1 | Front frame over the cover display window |
| rim-a-wrap, rim-b-wrap | 1 each | Rims open across the hinge bridge |
| button-page | 4 | Page turn buttons (2 per side) |
| button-top | 2 | MENU and SELECT |
| jig-5-display | 1 | Positions the cover display on its four rear pads |

Use the [assembly guide](print-case-assembly.md) for the 5.47 mm FDM hinge with the taped 25 mm flex and original one-piece wrap. Check the fold and cable life with the actual tape and wrap.

### Case hardware

| Item | Source | Qty | Notes |
|---|---|---|---|
| Heat-set inserts, M2 × 4 | 3.5 mm OD | 10 | Five per tray, 3.2 mm holes |
| M2 × 5 screws | Socket or pan head | 10 | Bezels |
| M2 countersunk self-tappers | 4 mm long for inner frames and the bottom of the front, 5 mm for the front's sides | 21 short, 4 long | No frame inserts |
| Hinge pins | 1.5 mm piano wire | 2 | Cut to 16.5 mm and file ends square |
| Closure magnets | N52 discs, 5 × 2 mm | 4 | Two per half |
| Hall trigger magnets | N52 discs, 6 × 2 mm | 2 | Stack in Half B |
| Hinge flex retention | Strong adhesive tape | 2 strips | Leave 0.85 mm free inboard of each spine face |
| Outer wrap | 0.5 mm leatherette | 1 | Cut from `leatherette-wrap.dxf` |
| Display pads | Double-sided foam tape | 4 | About 2 × 5 mm each. Measure the stack before choosing pad thickness. |
| Transfer tape | Thin adhesive film | As needed | Panels, boards and leatherette faces |
| Window tape | About 0.10 mm double-sided tape | As needed | Around the aperture on the printed ledge |
| Adhesives | Epoxy or CA, gel CA | As needed | Magnets, loose retaining pins if needed, and rim bodies |

---

## Optional: bench and bring-up tools

These are not part of the build, but useful for development and verification.

| Item | Source | Notes |
|---|---|---|
| Power profiler | [Nordic NRF-PPK2](https://uk.farnell.com/nordic-semiconductor/nrf-ppk2/power-profiler-kit-ii/dp/3595499) (Farnell) | For standby current measurement (POW-01). The scope can't resolve 50 uA across 0.1 ohm. |
| Logic analyser | [DSLogic Plus](https://www.amazon.co.uk/DreamSourceLab-DSLogic-Plus-16-Channel-Adjustable/dp/B0GHZHC9S5) (Amazon) | For SPI and I2C debugging |
| Analyser header | 1.27 mm single-row 40-pin straight header | Solder to J7 (4-pad row: SPI_SCLK, SPI_MOSI, LCD_SCS, GND) |
| Dev kit | [ESP32-S3-DevKitC-1-N8R8](https://www.digikey.co.uk/en/products/detail/espressif-systems/ESP32-S3-DEVKITC-1-N8R8/15295894) (DigiKey) | For firmware development before the boards arrive. Use the N8R8, not the 1U. |
| Hall sensor spares | DRV5032FBDBZR and DRV5032DUDBZR (DigiKey) | FB samples at 5 Hz, DU responds to south only. Push-pull, so R34 stays unfitted. |

---

## Appendix

### Flex order notes

These historical NextPCB settings predate the current FDM hinge. Do not submit them for the 25 mm trial cable.

| Field | Value |
|---|---|
| Material Type | Flexible Boards, 1 layer |
| Quantity | 5 (minimum) |
| Trace Width/Spacing | 6/6 mil |
| Surface Finish | ENIG, 2 u" |
| FPC Thickness | 0.1 mm |
| Covering | Coverlay (1-side), yellow |
| **Material** | **Adhesiveless RA** (rolled-annealed copper) |
| PI Thickness, Copper Weight | 25 um, 1 oz |
| Forming Method | Laser Forming |
| Stiffener | PI, 0.25 mm, on the side opposite the contacts at both ends |
| Electrical Test | 100% FPT |
| Working Gerber | Require Approval (Manual only) |
| Special Requests | "Single-sided flex for Hirose FH34SRJ (0.5 mm pitch), dynamic bend over 10k cycles. Rolled-annealed copper required. PI stiffener per *-Stiffener.gbr. Target 0.30 +/-0.03 mm total over the contacts with the coverlay opened. Please confirm the coverlay and stiffener-adhesive thicknesses and the ENIG nickel thickness." |

### UK import VAT

For shipments over 135, the courier collects 20% VAT on goods plus shipping, plus a clearance fee:
- DHL and UPS: 11 or 2.5% of the tax (whichever is greater), plus VAT on the fee
- Royal Mail: 8 plus VAT

Keep separate orders under 135 where possible so VAT is paid at checkout instead.
