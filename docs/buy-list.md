# Rev A buy list

Everything you need to build one dyad.ink Rev A in its FDM-printed case. Prices are in GBP including VAT, read in October/November 2026. Stock and prices move: recheck at checkout.

You will also need: a microSD card, USB-C cable, a multimeter, a soldering iron and fine wire, a 3D printer (0.4 mm nozzle, PETG or PLA), 1.5 mm drill bit, and M1.6 and M2 taps.

---

## Boards and flex

Order the assembled boards and the hinge flex from NextPCB. The production packages are in `hardware/*/production/nextpcb/`.

| Item | Source | Qty per device |
|---|---|---|
| Main board, assembled | NextPCB PCBA, `hardware/main/production/nextpcb/` | 1 |
| Half B board, assembled | NextPCB PCBA, `hardware/half-b/production/nextpcb/` | 1 |
| Hinge flex, 36 mm | NextPCB flex, `hardware/hinge-flex/production/nextpcb-flex-36/` | 1 |

The flex must be **rolled-annealed copper** (not electrodeposited) for the hinge's repeated bending. Single-sided, 0.1 mm, adhesiveless RA, coverlay on one side, PI stiffener 0.25 mm at both ends, ENIG. See the [flex order form notes](#flex-order-notes) below for the full field list.

NextPCB's minimum order is 5 boards. Order spare flexes: they are a wear item (spec 11).

**Import duty (UK):** boards are HS 8534, 0% duty. If the shipment exceeds 135, the courier collects 20% VAT plus a clearance fee (about 13) before delivery.

---

## Displays

| Item | Source | Qty | Notes |
|---|---|---|---|
| E-ink panel | [Good Display GDEQ0426T82-FL01C](https://buy-lcd.com/products/gdeq0426t82-fl01c) | 2 | 4.26", 800x480, cool/warm frontlight. Marked EOL Nov 2026; check stock. |
| Cover display | [Sharp LS032B7DD02](https://www.digikey.co.uk/en/products/detail/sharp-microelectronics/LS032B7DD02/23349498) (DigiKey) | 1 | Memory LCD, 336x536, 200 ppi, 1-bit |

- Diode-test each panel's frontlight FPC before first power.
- Good Display ships from China; economy takes 10 to 30 working days.
- The store URL says GDEQ, not GDEY: check the order confirmation names GDEQ0426T82-FL01C.

---

## Battery and sensors

| Item | Source | Qty | Notes |
|---|---|---|---|
| Cell | [Jauch LP305166JH+PCM](https://www.digikey.co.uk/en/products/detail/jauch-quartz/LP305166JH-PCM-2-WIRES-70MM/21725126) (DigiKey Marketplace) | 1 | 1200 mAh, with protection circuit. Ships separately by ground. |
| Cell NTC | [Semitec 103JT-075](https://www.digikey.co.uk/en/products/detail/semitec-usa-corp/103JT-075/16578993) (DigiKey) | 1 | Thin-film 10 k, B 3435 K |
| Antenna | [Kyocera AVX W3P35X8W04-U150D3B0A](https://www.digikey.co.uk/en/products/detail/kyocera-avx/W3P35X8W04-U150D3B0A/14825432) (DigiKey) | 1 | 35 x 8.5 mm patch, 150 mm U.FL cable |

- **Battery wiring:** red to J4 pin 1, black to pin 3, NTC to pin 2. The NTC return and black lead share one splice no more than 14 mm from the contact (see `schematic.md` J4). Use AWG 28 leads.
- **Battery plug:** JST SH, 1.0 mm pitch, 3-pin. The board carries a Megastar ZX-SH1.0-3PWT clone; generic SH 1.0 pre-crimped leads work. Buy or crimp an SHR-03V-S housing with SSH-003T-P0.2-H contacts, or use a compatible clone.
- **Antenna placement:** the printed case is RF-transparent. Stick the antenna to the inside of a face near Half A's top edge, 10 mm clear of metal (MCU-03). The cable covers 110 to 136 mm to U1's U.FL.

---

## Glass covers

| Item | Source | Per device | Notes |
|---|---|---|---|
| Panel cover, tempered glass | [AliExpress](https://www.aliexpress.com/item/1005012988087817.html), 117 x 65 mm option | 2 | Nominal 0.3 mm; measure on arrival |
| Cover display window, tempered glass | Same listing, 75 x 50 mm option | 1 | May arrive as 75 x 50, not 75 x 49 as listed |

- **Do not use matte or non-glare glass** (SUN-07): across the air gap it hazes the page.

---

## FDM case

Print the case from the STLs this repo generates. Run `mise run case` to build them into `mechanical/exports/case/`.

**Material:** PETG or PETG-CF on a 0.4 mm nozzle. PLA works for a first fit check but creeps over time.

### Printed parts (per device)

| Part | Qty | Notes |
|---|---|---|
| tray-a, tray-b | 1 each | The main shells |
| bezel-a, bezel-b | 1 each | Hold the panels and board |
| frame-a, frame-b | 1 each | Inner frames over the glass covers |
| frame-front | 1 | Front frame over the cover display window |
| frame-guard-a, frame-guard-b | 1 each | Guard strips |
| rim-a, rim-b | 1 each | Outer rims |
| button-page | 4 | Page turn buttons (2 per side) |
| button-top | 2 | MENU and SELECT |

Assembly: `docs/print-case-assembly.md`.

### Case hardware

| Item | Source | Qty | Notes |
|---|---|---|---|
| Heat-set inserts, M2 x 3 | [CNC Kitchen M2 Standard](https://www.3djake.uk/cnc-kitchen/threaded-inserts-m2-standard), 3.6 mm OD | ~20 per device | 3.2 mm holes, 0.5 mm deeper than the insert |
| Screws, M2 x 4 | [Accu SSB-M2-4-A2](https://www.accu.co.uk/socket-button-screws/8081-SSB-M2-4-A2), ISO 7380-1 button head, A2 | ~10 per device | Snug, no more |
| Hinge pins | 1.5 mm piano wire or hardened steel dowel pins, 16 mm long | 2 | Cut from wire; file the ends |
| Magnets, 5 x 2 mm | N52 neodymium disc, e.g. [Magnet Store MS0149](https://magnetstore.co.uk/disc-magnets/5mm-x-2mm-neodymium-disc-magnet-black-nickel-plated-n52-0-59kg-pull/) | 6 | 4 for closure (2 per half), 2 stacked as the hall trigger behind Half B's panel |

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

When ordering the hinge flex from NextPCB, use these field values:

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
