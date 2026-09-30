# Diptynch: Rev A (M1) Buy List

Rev A is the first hardware and doubles as the bench (spec §9, dip-2ji), so this list buys what the boards don't carry, plus the tools to bring them up. Prices are estimates in GBP, including VAT, unless stated otherwise. The list assumes you already have a microSD card, USB cables, a multimeter, a soldering iron and fine wire.

Keep each import shipment under £135 so VAT is paid at checkout (spec §10).

---

## 1. JLC (boards, flex, case)

| Item | Source | Qty | Cost |
|---|---|---|---|
| Main board, assembled | JLCPCB PCBA, package from `mise run fab` in `hardware/main/production/jlcpcb/` | at order | quote |
| Half B board, assembled | JLCPCB PCBA, package in `hardware/half-b/production/jlcpcb/` | at order | quote |
| Hinge flex | JLCPCB flex, hinge-flex-32, -34 and -36 (dip-jky) | 5 of each | quote |
| Case | JLC3DP, from the Fusion 360 model | 1 | quote |
| Fitted covers | Clear PMMA, machined by [JLCCNC](https://jlc3dp.com/) with the case parts (SUN-03) | 1 set | with case |

- Spec §10 budgets £550 to £1,000 across the JLC services.
- The flex package isn't ready: `forge board fab` plots the wrong layers for a single-layer flex (dip-jky).
- Order spare flexes in the first order (spec §11, hinge flex fatigue).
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
| Battery plug | JST SH 3-pin housing and crimp contacts to mate J4 (SM03B-SRSS-TB); **part numbers not chosen yet** | 1 set | ~£3 |
| Antenna | 2.4 GHz adhesive FPC antenna on U.FL, e.g. [Molex 146153](https://www.digikey.co.uk/en/products/result?keywords=146153) (MCU-02) | 1 | ~£3 |
| Dev kit (optional) | [ESP32-S3-DevKitC-1-N8R8](https://www.digikey.co.uk/en/products/result?keywords=ESP32-S3-DevKitC-1-N8R8) | 1 | £15–20 |

- Check LS032B7DD02 stock and price before ordering.
- The second cell is a spare in case the re-termination goes wrong. Red goes to J4 pin 1, black to pin 3, the NTC to pin 2, and the NTC's return joins the black lead at the crimp, not at the cell (`schematic.md` J4).
- Choose the antenna's cable length once the U.FL-to-window distance is set in CAD.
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
| Hinge cartridges | ST-4A-3S-33 samples, via the sample request on southco.com | 8 | free |

- Ask for the trade drawing too: torque tolerance and rotation range aren't in the catalogue (dip-c3o).

---

## 6. Amazon UK

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Logic analyser | [DSLogic Plus](https://www.amazon.co.uk/DreamSourceLab-DSLogic-Plus-16-Channel-Adjustable/dp/B0GHZHC9S5) | 1 | £100–130 |
| Analyser header | [1.27 mm single-row pin header](https://www.amazon.co.uk/s?k=1.27mm+single+row+pin+header), for J7 | 1 pack | ~£3 |
| Closure magnets | [N52 neodymium disc magnets](https://www.amazon.co.uk/s?k=N52+neodymium+disc+magnets+5x2+6x2+8x2), 5×2, 6×2 and 8×2 mm (or First4Magnets, UK) | 1 assortment | ~£8 |
| Light shield | [Black polyimide tape](https://www.amazon.co.uk/s?k=black+polyimide+tape) (SUN-01) | 1 roll | ~£6 |

- J7 is a 4-pad row on `SPI_SCLK`, `SPI_MOSI`, `LCD_SCS` and GND that JLCPCB doesn't fit. Solder a header there for bring-up.

---

## 7. Cover test pieces (order with the case)

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| UV film | Stick-on UV-blocking window film, A4 sheet | 1 | ~£8 |
| Comparison piece | [Acrylic Sheet Cut To Size](https://acrylicsheetcuttosize.co.uk/), UV-filtering acrylic, cut to the panel cover size | 1 | ~£10 |

- These are for the SUN-05 A/B test at M1.
- For M2, quote 0.7 mm AG-etched, UV-blocking, chemically strengthened glass from [Optical Filters](https://www.opticalfilters.co.uk/products/cover-glass-and-display-lens), etched on the outer face only, with the black border printed (MEC-23).

---

## 8. Additive-X (case covering, before M2)

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Leatherette | [Bambu Pebbled PU Leatherette, brown](https://www.additive-x.com/shop/bambu-lab-brown-pebbled-pu-leatherette-fabric.html), 5 × 300×300 mm | 1 pack | £15–20 |

- The link is built from their URL pattern for the other colours. If it doesn't load, switch colour from the [grey page](https://www.additive-x.com/shop/bambu-lab-gray-pebbled-pu-leatherette-fabric.html).

---

## Totals

| Group | Cost |
|---|---|
| JLC boards, flex, case and PMMA covers | £550–1,000 (spec §10) |
| Everything else, including Good Display import charges | £370–450 |
| Plus leatherette | £385–470 |
| Optional dev kit | +£15–20 |

---

## Checklist

- [ ] JST SH housing and crimp part numbers chosen
- [ ] Hinge flex fab package ready (dip-jky)
- [ ] JLCPCB order placed: main, half-b, hinge flex ×3 lengths
- [ ] JLC3DP case and JLCCNC PMMA covers ordered
- [ ] Good Display order placed
- [ ] FedEx VAT and clearance fee paid
- [ ] LS032B7DD02 stock checked; DigiKey order placed
- [ ] PPK2 ordered (Farnell)
- [ ] Southco samples and trade drawing requested (dip-c3o)
- [ ] Amazon order placed
- [ ] UV film and comparison piece ordered
- [ ] Leatherette ordered (before M2)
