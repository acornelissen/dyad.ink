# Diptynch: Rev A (M1) Buy List

Rev A is the first hardware and doubles as the bench (spec §9, dip-2ji), so this list buys what the boards don't carry, plus the tools to bring them up. Prices are estimates in GBP, including VAT, unless stated otherwise. The list assumes you already have a microSD card, USB cables, a multimeter, a soldering iron and fine wire.

Keep each import shipment under £135 so VAT is paid at checkout (spec §10).

---

## 1. NextPCB and JLC (boards, flex, case, covers)

| Item | Source | Qty | Cost |
|---|---|---|---|
| Main board, assembled | NextPCB PCBA, package from `mise run fab` in `hardware/main/production/nextpcb/` | 5 | USD 431.27 (2026-10-09 quote) |
| Half B board, assembled | NextPCB PCBA, package in `hardware/half-b/production/nextpcb/` | 5 | USD 186.31 (2026-10-09 quote) |
| Antenna relay board, assembled | NextPCB PCBA, package in `hardware/antenna-relay/production/nextpcb/`; M2's, quoted with the boards (dip-4dx), **deferred to M2** (Albert, 2026-10-09, on cost) | 0 | USD 260.90 for 5 (2026-10-09 quote) |
| Hinge flex | NextPCB flex, rolled-annealed copper, **hinge-flex-36 only** (Albert, 2026-10-09, on cost; dip-jky, dip-0qh) | 5 | USD 184.61 (2026-10-09 quote; 32 and 34 quoted at 164.61 and 184.61 and dropped) |
| Case | JLC3DP, MJF PA12 in black, from the Fusion 360 model | 1 | quote |
| Fitted covers | Clear PMMA, 0.7 mm, transparent polishing, machined by [JLCCNC](https://jlccnc.com/cnc-machining) (SUN-03) | 1 set | quote |

- Spec §10 budgets £550 to £1,000 across the JLC services. NextPCB's quote was USD 1,412.31 (2026-10-09), USD 802.19 with 32, 34 and the relay board dropped. **Ordered 2026-10-16:** main, half-b and hinge-flex-36, USD 810 including shipping, DFA passed, 14 working days.
- **NextPCB import VAT: budget about £140.** The order is over £135, so the courier collects VAT and a clearance fee before delivery: 20% of about £605 (goods plus shipping) is about £121, duty should be 0% (HS 8534), and the courier's fee is about £12 to £25 with its own VAT.
- Case in black MJF PA12, not resin: heat-set inserts crack brittle resin, and a translucent resin next to the panels breaks SUN-02. JLC3DP's minimum MJF wall is 2.0 mm ([design guideline](https://jlc3dp.com/help/article/3d-printing-design-guideline)), against MEC-07's 1.2 mm, so expect walls to be flagged at order.
- Covers: every stack assumes 0.7 mm and PHY-02 has 0.1 mm to spare. Ask JLCCNC whether they will machine and polish 0.7 mm PMMA; their guidance keeps acrylic walls above 1.5 to 2 mm. If they refuse, use 1.0 mm for M1 only and accept the 0.3 mm per half PHY-02 overrun on the printed prototype. Not "blue-tinted vapor polishing": it tints (SUN-03).
- Flex: upload `hardware/hinge-flex/production/nextpcb-flex-{32,34,36}/gerbers.zip` from `mise run fab` (36 only for Rev A). NextPCB's flex quote form, as read on 2026-10-06 (dip-0qh):

  | Field | Value |
  |---|---|
  | Material Type, FPC Layer Count | Flexible Boards, 1 |
  | Different Designs, Quantity | 1 (36 mm), 5 |
  | Board Type | Single piece |
  | Trace Width/Spacing | 6/6 mil (the flex uses 0.25/0.25 mm) |
  | Surface Finish, ENIG Gold Thickness | ENIG, 2 µ" (Hirose plates 0.2 µm) |
  | FPC Thickness | 0.1 mm |
  | Covering Type, colour | Coverlay (1-side), yellow |
  | **Material** | **Adhesiveless RA** (rolled-annealed copper, for the hinge's bending) |
  | PI Thickness, Copper Weight | 25 µm, 1 oz |
  | Forming Method | Laser Forming |
  | Stiffener Type, thickness | PI Stiffener (not Gold Finger Stiffener), **0.25 mm** (`schematic.md` 3.7) |
  | Electrical Test | 100% FPT |
  | Working Gerber | Require Approval (Manual only), to see their stackup first |
  | If Data Conflicts | Ask for Confirmation |
  | Special Requests | "Single-sided flex for Hirose FH34SRJ (0.5 mm pitch), dynamic bend over 10k cycles. Rolled-annealed copper required. PI stiffener on the side opposite the contacts at both ends, per *-Stiffener.gbr. Target 0.30 ±0.03 mm total over the contacts with the coverlay opened. Please confirm the coverlay and stiffener-adhesive thicknesses and the ENIG nickel thickness." |

- Order spare flexes in the first order (spec §11, hinge flex fatigue).
- Half B's J4 is the Megastar ZX-SH1.0-3PWT (C7430445), an SH 1.0 clone of the JST SM03B-SRSS-TB, which LCSC and DigiKey had none of on 2026-10-06 (decided 2026-10-06, superseding dip-l67). It stands up to 0.15 mm taller than the room under the board beside the cell (`schematic.md` 4), and its drawing doesn't name the SHR-03V-S plug as its mate: check both on the first board.
- **Do not order matte or non-glare acrylic** (SUN-07): across the air gap it hazes the page.

---

## 2. Good Display (ships from China)

| Item | Exact product | Option | Qty | Cost |
|---|---|---|---|---|
| E-ink panel | [GDEQ0426T82-FL01C](https://buyepaper.com/products/gdeq0426t82-fl01c), 4.26" 800×480, cool/warm frontlight | EPD only | 3 | $75 |
| Shipping | FedEx | | | at checkout |

- Two panels for the build and one spare.
- **VAT isn't charged at checkout,** so FedEx will collect VAT plus a clearance fee before delivery. Budget about £100 in total.
- Diode-test each panel's frontlight FPC before first power (dip-uiz).

---

## 3. DigiKey UK

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Cover display | [LS032B7DD02](https://www.digikey.co.uk/en/products/result?keywords=LS032B7DD02) | 1 | £25–45 |
| Cell | [Jauch LP305166JH+PCM](https://www.digikey.co.uk/en/products/result?keywords=5386-LP305166JH%2BPCM%2B2WIRES70MM-ND), DigiKey 5386-LP305166JH+PCM+2WIRES70MM-ND | 2 | ~£17 |
| Cell NTC | [Semitec 103JT-075](https://www.digikey.co.uk/en/products/result?keywords=103JT-075), DigiKey 4316-103JT-075-ND, thin-film 10 kΩ, B 3435 K (VERIFY 22) | 3 | ~£3 |
| Battery plug housing | [JST SHR-03V-S](https://www.digikey.co.uk/en/products/result?keywords=455-1393-ND), DigiKey 455-1393-ND | 10 | ~£1 |
| Battery plug leads | [JST ASSHSSH28K51](https://www.digikey.co.uk/en/products/result?keywords=455-3075-ND), pre-crimped SSH-003T-P0.2-H both ends, AWG28, 51 mm, DigiKey 455-3075-ND | 5 | ~£2 |
| Antenna (M1) | [Kyocera AVX W3P35X8W04-U150D3B0A](https://www.digikey.co.uk/en/products/result?keywords=W3P35X8W04-U150D3B0A), 35.2 × 8.5 × 0.4 mm, 150 mm cable, U.FL, DigiKey 478-W3P35X8W04-U150D3B0A-ND | 1 | ~£2.50 |
| Hall sensor spares | [DRV5032FBDBZR](https://www.digikey.co.uk/en/products/detail/texas-instruments/DRV5032FBDBZR/7173718) and [DRV5032DUDBZR](https://www.digikey.co.uk/en/products/detail/texas-instruments/DRV5032DUDBZR/10434639) | 5 each | ~£3 |
| Dev kit (optional) | [ESP32-S3-DevKitC-1-N8R8](https://www.digikey.co.uk/en/products/result?keywords=ESP32-S3-DevKitC-1-N8R8) | 1 | £15–20 |

- Check LS032B7DD02 stock and price before ordering.
- The second cell is a spare in case the re-termination goes wrong. Cut each pre-crimped lead in half. Red goes to J4 pin 1, black to pin 3, the NTC to pin 2. The NTC's return and the black lead share one splice no more than 14 mm from the contact (`schematic.md` J4). The leads are all black, so mark VBAT and NTC before inserting them.
- No crimp tool: the pre-crimped leads avoid one.
- Antenna, M1 only: the printed case is transparent to RF, so the antenna sticks to the inside of a face near Half A's top edge, with no window. The case needs a flat 35 × 9 mm spot there, 10 mm clear of metal (MCU-03). The cable covers the 110 to 136 mm route from U1's U.FL. Peak gain is under 2.3 dBi (Kyocera AVX W3 datasheet, in a PC/ABS housing), inside the module's 2.33 dBi limit (dip-2m8). Molex 146153-0150 is 2.8 dBi, over it.
- Antenna, M2: the 9 mm radiator won't fit the 8.6 mm half body, and no stock 7 mm-wide part has a cable long enough. M2 adds the `antenna-relay` board (`docs/schematic.md` 3.10): two Hirose U.FL-R-SMT-1(10) receptacles (C88373) joined by a 50 Ω coplanar trace, 16 × 7 mm, in the same package run as main (`mise run fab`, `hardware/antenna-relay/production/`). A U.FL-to-U.FL lead, TE 2118651-1 (140 mm, 1.13 mm coax), runs from U1 to the board; TE's page listed it as unavailable on 2026-10-06, so check DigiKey before ordering. Budget 1 dB of added loss. No stock 7 mm-wide antenna is confirmed under the 2.33 dBi limit, so measure the chosen one's peak gain in the case (dip-2m8).
- Hall spares are push-pull, so R34 stays unfitted: FB samples at 5 Hz, DU responds to a south pole only. FB is out of stock until 22 October 2026. Keep the FA on the board.
- The dev kit is the bare reference for the MCU-02/03 RSSI check, and lets firmware start before the boards arrive. Choose the **N8R8**, not the **1U** version.

---

## 4. Farnell UK

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Power profiler | [Nordic NRF-PPK2](https://uk.farnell.com/nordic-semiconductor/nrf-ppk2/power-profiler-kit-ii/dp/3595499), order code 3595499 | 1 | £90–100 |

- Farnell warns of lead times, so order this with the boards.
- It measures standby current across the R30 link (spec §4.10) and the battery-path peaks (VERIFY 21).

---

## 5. Southco

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Hinge cartridges | ST-4A-3S-33 (in stock; the 8S was not), via the sample request or shop on southco.com | 20 | free or a few pounds |

- Two per end, four per device (MEC-04). The rest go on press-fit trials in printed PA12 and on binning rejects: torque is 0.3 ±0.2 in-lbf per part.
- A pressed-in cartridge is single-use (Southco, 2026-10-06), so every press-fit trial spends one. Measure each before pressing it in.
- Bin them: fit only cartridges at 0.025 N·m (0.22 in-lbf) or more, four per device (MEC-04). A quick jig: clamp the housing, fix a 50 mm arm to the shaft, hang 51 g at its end, and keep those that hold the arm level. 20 allows for rejects across the printed and aluminium prototypes.
- Answered 2026-10-06: 360° rotation, the 3S's cycle and radial-load data apply to the 8S, torque within ±20% over 20,000 cycles. Not tested in printed parts (dip-c3o).

---

## 6. Amazon UK

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Logic analyser | [DSLogic Plus](https://www.amazon.co.uk/DreamSourceLab-DSLogic-Plus-16-Channel-Adjustable/dp/B0GHZHC9S5) | 1 | £100–130 |
| Analyser header | [1.27 mm single-row pin header](https://www.amazon.co.uk/s?k=1.27mm+single+row+pin+header), for J7 | 1 pack | ~£3 |

- J7 is a 4-pad row on `SPI_SCLK`, `SPI_MOSI`, `LCD_SCS` and GND that JLCPCB doesn't fit. Solder a header there for bring-up.

---

## 7. Magnets

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Closure and hall trigger | [Magnet Store MS0149](https://magnetstore.co.uk/disc-magnets/5mm-x-2mm-neodymium-disc-magnet-black-nickel-plated-n52-0-59kg-pull/), 5×2 mm N52, 0.58 kg | 1 pack | ~£9 |
| Closure | [Magnet Store MS0342](https://magnetstore.co.uk/disc-magnets/8mm-x-2mm-gold-plated-neodymium-disc-magnet-n52-1-1kg-pull/), 8×2 mm N52, 1.08 kg | 1 pack | ~£10 |
| Closure | [First4Magnets F362](https://www.first4magnets.com/product/6mm-dia-x-2mm-thick-n42-neodymium-magnet-076kg-pull-20264), 6×2 mm N42, 0.76 kg | 20 | ~£6 |

- MEC-18 tests 5×2, 6×2 and 8×2 mm discs. No UK source found has 6×2 mm in N52, so that size is N42. First4Magnets has no N52 in any of these sizes.
- The hall trigger is a 5×2 mm N52 disc behind Half B's panel (`schematic.md` U8, decided 2026-09-30).
- Rated pull is against a steel plate, so it doesn't predict pull between a pair through the case skin. The printed test still decides.

---

## 8. Case fasteners

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Heat-set inserts | [CNC Kitchen M2 Standard, M2×3](https://www.3djake.uk/cnc-kitchen/threaded-inserts-m2-standard), 3.6 mm OD, 3.2 mm hole | 100 | ~£11 |
| Screws | ISO 7380 button head, M2×4, A2 stainless, e.g. from [Accu](https://accu.co.uk/socket-button-screws) | 50 | ~£5 |

- M2 throughout, as on the aluminium case (MEC-08). M1.6 inserts save no space: their outside diameter is about the same.
- Bosses at least 6.2 mm across, holes 3.2 mm and 0.5 mm deeper than the insert. No screw head fits in the 0.3 mm gap behind a panel, so screws sit outside the panel footprint.
- JLC3DP's own insert service is M3 to M5 only.

---

## 9. Cover test pieces (order with the case)

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| UV film | [Opalux SO-CLUV-iSR, clear UV control](https://www.stockfilms.co.uk/architectural-window-film/specialist-window-film-internal/clear-uv-control), from Stockfilms, via their A4 sample request | 1 | ~£5 |
| Comparison piece | Plexiglas UV100 (XT 0A570), gloss: [EasyFrame](https://www.easyframe.co.uk/Item/Clear-Plexi) cut to size in 3 mm, or [LION Picture Framing](https://www.lionpic.co.uk/p/42091/Plexiglas-UV100-Acrylic-Glass-2mm-1200mm-x-815mm-1-sheet) 2 mm sheet | 1 | £15–36 |

- These are for the SUN-05 A/B test at M1.
- The film blocks 99.5 % from 300 to 380 nm with 86 % visible transmission and no tint ([datasheet](https://www.stockfilms.co.uk/sites/default/files/product-datasheets/SO-CLUV-iSR.pdf)).
- UV100 passes 0.3 % from 280 to 380 nm and 92 % visible, at 3 mm (Röhm datasheet). **Not the AR version:** it is etched and hazes across a gap (SUN-07). At 2 to 3 mm it won't fit the cover step, so lay it over the panel for the test. LION may only sell to trade; check before ordering.
- For M2, quote 0.7 mm AG-etched, UV-blocking, chemically strengthened glass from [Optical Filters](https://www.opticalfilters.co.uk/products/cover-glass-and-display-lens), etched on the outer face only, with the black border printed on the cover display window only (MEC-23).

---

## 10. Additive-X (case covering, before M2)

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Leatherette | [Bambu Pebbled PU Leatherette, brown](https://www.additive-x.com/shop/bambu-lab-brown-pebbled-pu-leatherette-fabric.html), 5 × 300×300 mm | 1 pack | £15–20 |

- The link is built from their URL pattern for the other colours. If it doesn't load, switch colour from the [grey page](https://www.additive-x.com/shop/bambu-lab-gray-pebbled-pu-leatherette-fabric.html).

---

## Totals

| Group | Cost |
|---|---|
| JLC boards, flex, case and PMMA covers | £550–1,000 (spec §10) |
| Everything else, including Good Display import charges | £410–510 |
| Plus leatherette | £425–530 |
| Optional dev kit | +£15–20 |

---

## Checklist

- [ ] JLCCNC asked about 0.7 mm PMMA
- [x] Hinge flex fab package ready (dip-jky)
- [x] NextPCB order placed: main, half-b, hinge flex 36 mm (32, 34 and antenna relay dropped)
- [ ] NextPCB courier's VAT and clearance fee paid (about £140)
- [ ] JLC3DP case and JLCCNC PMMA covers ordered
- [ ] Good Display order placed
- [ ] FedEx VAT and clearance fee paid
- [ ] LS032B7DD02 stock checked; DigiKey order placed
- [ ] PPK2 ordered (Farnell)
- [x] Southco samples requested (dip-c3o)
- [ ] Amazon order placed
- [ ] Magnets ordered (Magnet Store, First4Magnets)
- [ ] Inserts and screws ordered
- [ ] UV film and comparison piece ordered
- [ ] Leatherette ordered (before M2)
