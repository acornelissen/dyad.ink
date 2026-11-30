# dyad.ink: Rev A (M1) Buy List

Rev A is the first hardware and doubles as the bench (spec §9, dip-2ji), so this list buys what the boards don't carry, plus the tools to bring them up. Prices are in GBP, including VAT, unless stated otherwise, read from each vendor's page on 2026-10-16 unless marked as an estimate or quote. Stock and prices move: recheck at checkout. The list assumes you already have a microSD card, USB cables, a multimeter, a soldering iron and fine wire.

Keep each import shipment under £135 so VAT is paid at checkout (spec §10).

---

## 1. NextPCB and JLC (boards, flex, case, covers)

| Item | Source | Qty | Cost |
|---|---|---|---|
| Main board, assembled | NextPCB PCBA, package from `mise run fab` in `hardware/main/production/nextpcb/` | 5 | USD 431.27 (2026-10-09 quote) |
| Half B board, assembled | NextPCB PCBA, package in `hardware/half-b/production/nextpcb/` | 5 | USD 186.31 (2026-10-09 quote) |
| Antenna relay board, assembled | NextPCB PCBA, package in `hardware/antenna-relay/production/nextpcb/`; quoted with the boards (dip-4dx), **dropped** (Albert, 2026-11-08: M2 keeps the Kyocera antenna on its own cable) | 0 | USD 260.90 for 5 (2026-10-09 quote) |
| Hinge flex | NextPCB flex, rolled-annealed copper, **hinge-flex-36 only** (Albert, 2026-10-09, on cost; dip-jky, dip-0qh) | 5 | USD 184.61 (2026-10-09 quote; 32 and 34 quoted at 164.61 and 184.61 and dropped) |
| Case | JLC3DP, MJF PA12 in black, as the MEC-09 rehearsal (dip-wvq, dip-s5l.7); **dropped** (Albert, 2026-11-19, dip-org: the FDM case stands in for it) | 0 | quote |
| Fitted covers | Clear PMMA, 0.7 mm, transparent polishing, machined by [JLCCNC](https://jlccnc.com/cnc-machining) (SUN-03) | 1 set | quote |

- Spec §10 budgets £550 to £1,000 across the JLC services. NextPCB's quote was USD 1,412.31 (2026-10-09), USD 802.19 with 32, 34 and the relay board dropped. **Ordered 2026-10-16:** main, half-b and hinge-flex-36, USD 810 including shipping, DFA passed, 14 working days. Main's first working Gerbers (2026-10-17) were not approved: C35 sat in the microSD card path (dip-aqb). The fixed package moves C35 and TP13 behind the socket; it changes F.Cu, B.Cu, mask, paste and silk near J2 and C35's CPL row, and the BOM is unchanged. **Resubmitted and its new working Gerbers approved** (dip-dw0, confirmed 2026-10-25).
- **NextPCB import VAT: budget about £135.** The order is over £135, so the courier collects VAT and a clearance fee before delivery: at HMRC's October 2026 rate (USD 1.3456 to the pound) the order is £602 and its VAT £120; duty should be 0% (HS 8534); DHL and UPS charge £11 or 2.5% of the tax, whichever is greater, plus VAT on that fee (£13.20). FedEx's UK fee couldn't be read.
- (Dropped, kept for the record.) Case in black MJF PA12, not resin: heat-set inserts crack brittle resin, and a translucent resin next to the panels breaks SUN-02. JLC3DP's minimum MJF wall is 2.0 mm ([design guideline](https://jlc3dp.com/help/article/3d-printing-design-guideline)), against MEC-07's 1.2 mm, so expect walls to be flagged at order.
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
| E-ink panel | [GDEQ0426T82-FL01C](https://buy-lcd.com/products/gdeq0426t82-fl01c), 4.26" 800×480, cool/warm frontlight | EPD only | 3 | USD 24.38 each (sale; list 28.68), 3% off for 3: USD 70.95, about £53 |
| Shipping | Economy Shipping, carrier not named, tracked on 17track | | | included in the USD 77.15 |

- Two panels for the build and one spare. 54 in stock. **Ordered 2026-10-21:** 3 panels, USD 77.15 including shipping, about £57.
- **EOL, last-time buy (dip-mw5):** Good Display marked the FL01C end of life on 2026-11-27. **Ordered 2026-11-27:** 10 more, USD 248.25 in total: 8 for the four remaining PCB sets, plus spares. The same VAT and courier fee apply on arrival.
- The store's title and spec table say GDEY0426T82-FL01C, but its URL and files say GDEQ. The drawing's title block reads GDEQ and GDEY is a different series (`docs/datasheets/README.md`), so check the order confirmation names GDEQ0426T82-FL01C.
- The store shows one price and doesn't confirm it per option, so check that USD 24.38 is the "EPD Only" price in the basket. The sale price is time-limited (about 14 days from 2026-10-16).
- buyepaper.com and buy-oled.com now redirect to buy-lcd.com.
- **VAT isn't charged at checkout,** so the courier collects 20% VAT on goods plus shipping, plus its fee (DHL and UPS: £11 plus VAT; Royal Mail, if economy arrives by post: £8). Budget about £25: £11.47 VAT on £57.34, plus £13.20 for the fee, so about £82 in total.
- Economy takes 10 to 30 working days worldwide ([store's shipping page](https://buy-lcd.com/pages/shipping-information)), so expect the panels between 4 Nov and 2 Dec 2026, possibly after the boards.
- Diode-test each panel's frontlight FPC before first power (dip-uiz).

---

## 3. DigiKey UK

Costs are DigiKey's prices **ex VAT**; add 20%.

| Item | Exact product | Qty | Cost (ex VAT) |
|---|---|---|---|
| Cover display | [LS032B7DD02](https://www.digikey.co.uk/en/products/detail/sharp-microelectronics/LS032B7DD02/23349498), DigiKey 425-LS032B7DD02-ND | 2 | £29.48 each, £58.96 |
| Cell | [Jauch LP305166JH+PCM](https://www.digikey.co.uk/en/products/detail/jauch-quartz/LP305166JH-PCM-2-WIRES-70MM/21725126), DigiKey 5386-LP305166JH+PCM+2WIRES70MM-ND | 2 | £8.53 each, £17.06 |
| Cell NTC | [Semitec 103JT-075](https://www.digikey.co.uk/en/products/detail/semitec-usa-corp/103JT-075/16578993), DigiKey 4316-103JT-075-ND, thin-film 10 kΩ, B 3435 K (VERIFY 22) | 3 | £1.00 each, £3.00 |
| Antenna (M1) | [Kyocera AVX W3P35X8W04-U150D3B0A](https://www.digikey.co.uk/en/products/detail/kyocera-avx/W3P35X8W04-U150D3B0A/14825432), 35.2 × 8.5 × 0.4 mm, 150 mm cable, U.FL, DigiKey 478-W3P35X8W04-U150D3B0A-ND | 2 | £2.49 each, £4.98 |
| Hall sensor spares | [DRV5032FBDBZR](https://www.digikey.co.uk/en/products/detail/texas-instruments/DRV5032FBDBZR/7173718) (296-47323-1-ND) and [DRV5032DUDBZR](https://www.digikey.co.uk/en/products/detail/texas-instruments/DRV5032DUDBZR/10434639) (296-DRV5032DUDBZRCT-ND), cut tape | 5 each | £0.218 each, £1.09 each line; **FB out of stock until 8 Mar 2027** |
| Dev kit (optional) | [ESP32-S3-DevKitC-1-N8R8](https://www.digikey.co.uk/en/products/detail/espressif-systems/ESP32-S3-DEVKITC-1-N8R8/15295894), DigiKey 1965-ESP32-S3-DEVKITC-1-N8R8-ND | 1 | £11.30 |

- **Ordered 2026-10-25:** 2 cover displays, 2 cells, 3 NTCs and 2 antennas; the second display and antenna are spares. The hall spares and the dev kit were not ordered. At list price the DigiKey-shipped lines come to £66.94 ex VAT, £80.33 with VAT, which clears free delivery.
- **Delivery:** free from £65, otherwise £22.
- **The cell is a Marketplace item:** Jauch Quartz UK ships it separately, by ground only (lithium), in about 10 days. It doesn't count towards the £65. Jauch's free shipping starts at £56.50 and its charge below that wasn't shown, so expect a separate shipping charge.
- LS032B7DD02: 375 in stock, manufacturer lead time 28 weeks, so don't wait on it.
- The second cell is a spare in case the re-termination goes wrong. Red goes to J4 pin 1, black to pin 3, the NTC to pin 2. The NTC's return and the black lead share one splice no more than 14 mm from the contact (`schematic.md` J4).
- Battery plug: Albert has clone SH 1.0 3-pin plugs (2026-10-22) and is buying pre-crimped leads for them (2026-10-30). What to look for: JST SH, 1.0 mm pitch, 3 circuits. The genuine parts are the SHR-03V-S housing and SSH-003T-P0.2-H contacts, which take AWG 32 to 28 with 0.4 to 0.8 mm insulation (JST SH datasheet, `docs/datasheets/jst_eSH.pdf`); JST's own pre-crimped lead is ASSHSSH28K51. Buy **AWG28**: the splice's voltage-drop figures in `schematic.md` J4 assume it, and thinner leads raise them. Generic "SH 1.0 3-pin pre-crimped" leads are fine; check that their contacts lock in the clone housing. Cut each lead short enough that the NTC return and black lead splice sits no more than 14 mm from the contact.
- Shunt test lead (VERIFY 21, dip-83m): on the spare cell, a second plug with a 0.1 Ω resistor of at least 0.5 W in series in the **red** lead (1.8 A peaks put 0.32 W in it), with a scope probe point at each end. Not in the black lead: it carries the NTC return, so a shunt there would shift the TS reading. The spare cell needs its own NTC (three were bought). Use it for the peak measurement only; the board runs from the plain lead.
- Antenna, M1 only: the printed case is transparent to RF, so the antenna sticks to the inside of a face near Half A's top edge, with no window. The case needs a flat 35 × 9 mm spot there, 10 mm clear of metal (MCU-03). The cable covers the 110 to 136 mm route from U1's U.FL. Peak gain is under 2.3 dBi (Kyocera AVX W3 datasheet, in a PC/ABS housing), inside the module's 2.33 dBi limit (dip-2m8). Molex 146153-0150 is 2.8 dBi, over it.
- Antenna, M2: the same Kyocera AVX W3P35X8W04-U150D3B0A as M1, stuck to the covering in the window (MEC-03), so no relay board or U.FL lead (Albert, 2026-11-08). Measure its peak gain in the case (dip-2m8).
- Hall spares are push-pull, so R34 stays unfitted: FB samples at 5 Hz, DU responds to a south pole only. FB's restock moved from 22 Oct 2026 to 8 Mar 2027; DU has 4,072 in stock. Keep the FA on the board.
- The dev kit is the bare reference for the MCU-02/03 RSSI check, and lets firmware start before the boards arrive. Choose the **N8R8**, not the **1U** version.

---

## 4. Farnell UK

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Power profiler | [Nordic NRF-PPK2](https://uk.farnell.com/nordic-semiconductor/nrf-ppk2/power-profiler-kit-ii/dp/3595499), order code 3595499 | 1 | £72.97 ex VAT, £87.56 with VAT |

- 377 in stock. Free standard delivery from £40, so the PPK2 ships free.
- Albert is ordering it (decided 2026-10-30). It is the standby measurement (POW-01, ≤75 µA): the oscilloscope (Fnirsi 2D15P) cannot resolve it, since 50 µA across 0.1 Ω is 5 µV and a shunt big enough to read browns the board out when it wakes. The scope across the shunt test lead (section 3) is a second check on the battery-path peaks (VERIFY 21).
- The spec measures standby across the R30 link (§4.10), but lifting R30 is hand soldering on the board, which Rev A rules out. Instead, use the PPK2 as a source meter at J4 in place of the cell: that measures the whole device from the battery side with no rework. Check its supply current limit against the 1.8 A peaks; for those, use its ammeter mode in series with the cell, or the scope.

---

## 5. Southco

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Hinge cartridges | Southco ST-5A-10S-33, [Southco UK shop](https://shop.southco.com/en_gb/hinges) (2026-11-08; the listing doesn't show stock) | 2 per device, plus spares for press trials | £8.71 each |

- One per end, two per device (MEC-04). Not for the CNC rebuild, which turns on a steel pin (Albert, 2026-11-29, dip-s5l.18), unless MEC-04 stands. Torque is 0.113 ±0.023 N·m per part, so no binning.
- Bonded into plain pockets with retaining compound (MEC-04), so a fitted hinge can't be reused. Buy a spare for the bench test, and keep the compound off the hinge's split.

---

## 6. Amazon UK

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Logic analyser | [DSLogic Plus](https://www.amazon.co.uk/DreamSourceLab-DSLogic-Plus-16-Channel-Adjustable/dp/B0GHZHC9S5), DreamSourceLab LOGICPLUS1 | 1 | £113.52, free delivery |
| Analyser header | [PATIKIL 1.27 mm single-row 40-pin straight header, 10 strips](https://www.amazon.co.uk/dp/B0CRT6WWX9), for J7; if it's gone, [The Lord of the Tools 10 × 40-pin](https://www.amazon.co.uk/dp/B0D2RDW6S5) at £8.59 | 1 pack | £6.69 |

- The DSLogic listing is sold and shipped by a third party (MISTAR-TECH), with no reviews, and delivers 31 Oct to 5 Nov. Its specs match the Plus.
- J7 is a 4-pad row on `SPI_SCLK`, `SPI_MOSI`, `LCD_SCS` and GND that JLCPCB doesn't fit. Solder a header there for bring-up.

---

## 7. Magnets

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Closure and hall trigger | [Magnet Store MS0149](https://magnetstore.co.uk/disc-magnets/5mm-x-2mm-neodymium-disc-magnet-black-nickel-plated-n52-0-59kg-pull/), 5×2 mm N52, 0.58 kg | 1 pack | from £6.93 |
| Closure | [Magnet Store MS0342](https://magnetstore.co.uk/disc-magnets/8mm-x-2mm-gold-plated-neodymium-disc-magnet-n52-1-1kg-pull/), 8×2 mm N52, 1.08 kg | 1 pack | from £7.50 |
| Closure | [First4Magnets F362](https://www.first4magnets.com/product/6mm-dia-x-2mm-thick-n42-neodymium-magnet-076kg-pull-20264), 6×2 mm N42, 0.76 kg | 20 | £5.85 |

- Magnet Store sells packs of 5 to 1,000 and shows only a "from" price, probably the 5-pack; pick the pack size in the basket. Delivery £1.99. First4Magnets delivery from £2.81.
- MEC-18 tests 5×2, 6×2 and 8×2 mm discs. No UK source found has 6×2 mm in N52, so that size is N42. First4Magnets has no N52 in any of these sizes.
- The hall trigger is a 5×2 mm N52 disc behind Half B's panel (`schematic.md` U8, decided 2026-09-30).
- **Albert already has 5×2 mm discs (2026-10-25),** enough for the Rev A print case's four closure magnets and the trigger (two stacked since dip-3jm.23, six discs in all), so MS0149 isn't needed for it. The 6 and 8 mm discs are only for the MEC-18 test.
- Rated pull is against a steel plate, so it doesn't predict pull between a pair through the case skin. The printed test still decides.

---

## 8. Case fasteners

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Heat-set inserts | [CNC Kitchen M2 Standard, M2×3](https://www.3djake.uk/cnc-kitchen/threaded-inserts-m2-standard), 3.6 mm OD, 3.2 mm hole | 100 | £11.05, delivery £8.90 |
| Screws | [Accu SSB-M2-4-A2](https://www.accu.co.uk/socket-button-screws/8081-SSB-M2-4-A2), ISO 7380-1 button head, M2×4, A2 stainless | 50 | £0.27 each at 50, £13.50; delivery not read |

- Accu's page doesn't say whether its prices include VAT.
- M2 throughout, as on the aluminium case (MEC-08). M1.6 inserts save no space: their outside diameter is about the same.
- Bosses at least 6.2 mm across, holes 3.2 mm and 0.5 mm deeper than the insert. No screw head fits in the 0.3 mm gap behind a panel, so screws sit outside the panel footprint.
- JLC3DP's own insert service is M3 to M5 only.

---

## 9. Cover test pieces (order with the case)

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| UV film | [Opalux SO-CLUV-iSR, clear UV control](https://www.stockfilms.co.uk/architectural-window-film/specialist-window-film-internal/clear-uv-control), from Stockfilms, via their [A4 sample request](https://shop.stockfilms.co.uk/pages/sample-request-form) | 1 | no price shown; quote on 020 8441 0449 |
| Comparison piece | Plexiglas UV100 (XT 0A570), gloss: [EasyFrame](https://www.easyframe.co.uk/Item/Clear-Plexi) cut to size in 3 mm, or [LION Picture Framing](https://www.lionpic.co.uk/p/42091/Plexiglas-UV100-Acrylic-Glass-2mm-1200mm-x-815mm-1-sheet) 2 mm sheet | 1 | LION £30.00 ex VAT (£36.00), delivery £12.50; EasyFrame prices only in its size calculator, delivery £7.20 |

- These are for the SUN-05 A/B test at M1.
- Stockfilms sells the film by the 1524 mm × 30 m roll on quote. The sample form asks for a company name and shows no charge.
- The film blocks 99.5 % from 300 to 380 nm with 86 % visible transmission and no tint ([datasheet](https://www.stockfilms.co.uk/sites/default/files/product-datasheets/SO-CLUV-iSR.pdf)).
- UV100 passes 0.3 % from 280 to 380 nm and 92 % visible, at 3 mm (Röhm datasheet). **Not the AR version:** it is etched and hazes across a gap (SUN-07). Both shops list a separate AR product, and neither page says "gloss", so check before ordering. At 2 to 3 mm it won't fit the cover step, so lay it over the panel for the test. LION sells to framers and may want a 10-sheet mixed order; ask on 0121 773 1230. EasyFrame's small cut piece will likely be cheaper.
- For M2, quote 0.7 mm AG-etched, UV-blocking, chemically strengthened glass from [Optical Filters](https://www.opticalfilters.co.uk/products/cover-glass-and-display-lens), etched on the outer face only, with a black border printed on the inner face of every piece: a frame on the panel covers that opens just inside the active area (SUN-01), and the shield border on the cover display window (MEC-23).

---

## 10. Additive-X (case covering, before M2)

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Leatherette | [Bambu Pebbled PU Leatherette, brown](https://www.additive-x.com/shop/bambu-lab-brown-pebbled-pu-leatherette-fabric.html), BAMB-YD003-P1, 5 × 300×300 mm, 0.5 mm | 1 pack | £12.89, next-day delivery £10.20 |

- 4 in stock on 2026-10-16.

---

## 11. AliExpress (tempered glass covers)

The plain tempered glass rectangles of MEC-23, both sizes as options on [one listing](https://www.aliexpress.com/item/1005012988087817.html) (Albert, 2026-11-27).

| Item | Option | Per device | Cost |
|---|---|---|---|
| Panel cover | 117 × 65 mm | 2 | £8.51 each |
| Cover display window | 75 × 50 mm | 1 | £7.23 each |

- **Stock, 2026-11-27:** 2 windows in hand and 6 panel covers on the way, against the four remaining PCB sets, which need 4 windows and 8 panel covers. Short 2 of each; with a spare each, buy 3 of each: £47.22.
- The thickness isn't measured: the model takes 0.3 mm (`PRINT_COVER_SHEET`, `PRINT_WINDOW_SHEET`). Measure one with calipers when it arrives. The window measured 75 × 50 mm, not the listing's 75 × 49 (Albert, 2026-11-19).

---

## 12. JLCCNC and JLC3DP (M2 metal case, one book)

Quoted with Albert on 2026-11-27 (dip-s5l.8): one book only, since four aren't affordable; the other books stay in printed cases. All 6061, quantity 1, ±0.10 mm, Standard appearance. The STEPs and thread drawings came from the first `cnc_case.py` and `cnc_drawing.py`, removed on 2026-11-29 so the CNC case can be rebuilt from the print case: the rebuild needs a fresh quote. The rebuild (2026-11-30, dip-s5l.19, `mise run cnc`) is per half a tray, bezel and inner frame, plus the front frame and a resin plunger sprue; no rings. Its screws are M1.6 countersunk (ISO 7046): ten × 5 for the bezels, twenty × 2 for the inner frames ([Westfield](https://www.westfieldfasteners.co.uk/A2_ScrewBolt_PoziCsk_M1.6.html), A2 Pozi, ISO 7046-2), four × 5 for the front frame.

| Part | Finish | $ | £ (at 0.75) |
|---|---|---|---|
| tray-a | Brushing + clear anodise, matte; threads | 65.45 | 49.09 |
| tray-b | Brushing + clear anodise, matte; threads | 62.78 | 47.09 |
| frame-a | None (hidden); threads | 21.23 | 15.92 |
| frame-b | None (hidden); threads | 21.23 | 15.92 |
| ring-a | Bead blasting + anodise | 25.21 | 18.91 |
| ring-b | Bead blasting + anodise | 24.97 | 18.73 |
| front-frame | Brushing + clear anodise | 16.41 | 12.31 |
| **Metal, one book** | | **237.28** | **≈ 177.97** |
| Caps: `cap-sprue`, JLC3DP Imagine Black resin, 5 off (30 caps) | None | | 4.82 |

- **Rate:** no dated rate for 2026-11-27 was found; recent quotes run 0.74 to 0.76 £ per $, so the metal is £176 to £180. JLC bills in dollars, so a card's foreign exchange fee applies.
- **Import VAT:** over £135, so it isn't charged at checkout. The courier collects 20% on goods plus shipping, and a fee of about £11 to £13: budget about £220 to £230 landed for the metal, plus JLC's shipping.
- **Caps in resin, not metal:** milled separately they quoted $118 for six, and $48 as one aluminium sprue. JLC3DP won't print a resin part under 5 × 5 × 5 mm, so the caps come on one sprue (`cap-sprue`); snip and sand each gate flush.
- **Before ordering:** threads set to Yes on both trays and both lower frames, with their thread PDFs attached; the rings' finish includes anodise, with "both faces, fine media" in the remarks so the 0.7 mm rings don't curl; the trays on Matte.

### Resin rehearsal of the CNC case (before the metal)

Albert, 2026-11-30 (dip-s5l.21): the three-part CNC case has never been made, so print its exact geometry in resin at JLC3DP before ordering it in aluminium (MEC-09). The parts are `mise run cnc`'s STLs, unchanged: `tray-a`, `tray-b`, `bezel-a`, `bezel-b`, `frame-a`, `frame-b`, `frame-front`, `plunger-sprue`. One of each in Imagine Black (Albert, 2026-11-30): JLC3DP's uploader takes every part in it, where 9600 refused `frame-front` (9600's minimum part is 2 × 2 × 10 mm, and the frames are 1.0 and 1.5 mm plates). It is brittle (6 to 9 % elongation), so tap gently and don't overtighten. Quote needed: upload the STLs.

It tests the fit of the boards, panels, glass and display in the pockets, the assembly order, the screws, the hinge's sweep and stops, and the flex's path once a 22.6 mm flex exists. Resin is held to ±0.2 mm where JLCCNC hold ±0.1, so a tight fit that binds in resin isn't proof the metal will; a part that misses by more than 0.3 is.

The geometry is the metal's, so it breaks JLC3DP's resin rules in places; expect these flagged at the quote, and accept them:

- **Under 0.8 mm:** each inner frame's 0.6 mm lap over the cover (handle the frames with care; it is what holds the glass), the bezel's 0.5 mm over each closure magnet and over USB-C, the tray's 0.56 mm over the microSD slot, and 0.5 mm from the end screws' countersinks to the joint's V.
- **Under 5 mm thick:** the frames are 1.0 mm plates, the front frame 1.5 and the bezels 2.0, as the resin print case's frames are. Check that JLC3DP's checker takes them.
- **Clearances under resin's 0.5 mm for moving parts:** knuckles 0.2 apart, the sweep 0.3, the plungers 0.15 in their bores. Sand or ream if they bind.

Hand finishing (holes print up to 0.3 mm small):

- **Tapped holes** (JLC3DP don't tap M1.6, 2026-11-30): every 1.25 mm hole, 34 in all. Drill each 1.25 or 1.3 mm (1.3 leaves about 80 % of the thread's depth, plenty in resin and less stress on it) and cut the thread with an M1.6 × 0.35 hand tap, turned by hand in a pin vice, backing it off every half turn; the resin is brittle. `tray-a`: five in the rim's top, 3.5 mm of thread, blind, and four in the outer face's front frame bosses, about 4 mm, blind. `tray-b`: five in the rim's top, 3.5 mm, blind. `bezel-a` and `bezel-b`: ten each, through the 2.0 mm bezel. The frames and the front frame have clearance holes only. Don't drive M1.6 machine screws into undrilled resin; it cracks.
- **Hinge:** drill Half A's press bores 1.5 mm and Half B's running bores 1.6 mm, and use 1.5 mm piano wire, as the print case does, for the two pins.
- **Front frame bosses:** drill 1.25 mm and tap M1.6.

---

## Totals

With VAT and delivery, in GBP, at HMRC's October 2026 rate where the price is in dollars.

| Group | Cost |
|---|---|
| NextPCB boards and flex (ordered) | £602 |
| NextPCB import VAT and courier fee | about £134 |
| JLC3DP case and JLCCNC PMMA covers | quote needed (upload the STEP from `case.py`) |
| Good Display panels and shipping (ordered) | £57 |
| Good Display import VAT and courier fee | about £25 |
| DigiKey, 2 displays, 3 NTCs, 2 antennas (ordered, list price, free delivery) | £80.33 |
| Jauch cells (DigiKey Marketplace, ordered) | £20.47 plus their shipping |
| Farnell PPK2 (to order) | £87.56 |
| Southco cartridges | £8.71 each |
| Amazon analyser and header | £120.21 |
| Magnets | about £25 |
| Inserts and screws | about £33 plus Accu's delivery |
| Cover test pieces | £48.50 (LION) plus the film quote |
| **Everything except the boards, case and covers** | **about £500**, plus the unread charges above |
| Plus leatherette | £23.09 |
| M2 metal case, one book (JLCCNC, quoted) | about £178 at 0.75 £/$, plus shipping, import VAT and fee (section 12) |
| M2 caps, resin (JLC3DP, quoted) | £4.82 for 30 |
| CNC case rehearsal in resin (JLC3DP) | quote needed (upload `mise run cnc`'s STLs, section 12) |

---

## Checklist

- [ ] JLCCNC asked about 0.7 mm PMMA
- [x] Hinge flex fab package ready (dip-jky)
- [x] NextPCB order placed: main, half-b, hinge flex 36 mm (32, 34 and antenna relay dropped)
- [ ] NextPCB courier's VAT and clearance fee paid (about £135)
- [ ] JLC3DP case and JLCCNC PMMA covers ordered
- [x] JLC3DP resin rehearsal of the CNC case ordered (section 12, 2026-11-30, Imagine Black, no finish, no threads)
- [ ] JLCCNC metal case ordered, one book (section 12)
- [ ] JLC3DP resin cap sprues ordered (section 12)
- [x] Good Display order placed
- [ ] Good Display courier's VAT and clearance fee paid
- [x] DigiKey order placed (and the Jauch cells from the Marketplace)
- [ ] PPK2 ordered (Farnell)
- [ ] Battery leads ordered: SH 1.0 3-pin pre-crimped, AWG28 (section 3)
- [x] Southco samples requested (dip-c3o)
- [ ] Amazon order placed
- [ ] Magnets ordered (Magnet Store, First4Magnets)
- [ ] Inserts and screws ordered
- [ ] UV film and comparison piece ordered
- [ ] Leatherette ordered (before M2)
