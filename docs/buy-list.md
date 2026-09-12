# Diptynch: M0 Bench Buy List

Prices are estimates in GBP, including VAT, unless stated otherwise. The list assumes you already have a microSD card, USB cables, a multimeter and a resistor assortment.

---

## 1. Good Display (ships from China)

| Item | Exact product | Option | Qty | Cost |
|---|---|---|---|---|
| E-ink panel | [GDEQ0426T82-FL01C](https://buyepaper.com/products/gdeq0426t82-fl01c), 4.26" 800×480, cool/warm frontlight | EPD only | 3 | $75 |
| Adapter | [DESPI-C02](https://buyepaper.com/products/development-kit-connection-adapter-board-for-eaper-display-demo-kit), the plain 24-pin version, no suffix | | 2 | $12 |
| Shipping | FedEx | | | incl. |
| **Order total** | | | | **$107 (≈£80)** |

- **VAT isn't charged at checkout,** so FedEx will collect about £16 VAT plus a clearance fee before delivery. Budget £100–110 in total.
- When the adapters arrive, **set their DIP switch to 3 Ω.**

---

## 2. Farnell UK

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Power profiler | [Nordic NRF-PPK2](https://uk.farnell.com/nordic-semiconductor/nrf-ppk2/power-profiler-kit-ii/dp/3595499), order code 3595499 | 1 | £90–100 |

- Farnell warns of lead times, so order this at the same time as the panels.

---

## 3. Mouser UK

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Dev kit | [ESP32-S3-DevKitC-1-N8R8](https://www.mouser.co.uk/ProductDetail/Espressif-Systems/ESP32-S3-DevKitC-1-N8R8?qs=7D1LtPJG0i2PiuUUKucutQ%3D%3D) | 1 | £15–20 |
| Hall sensor (optional) | [DRV5032](https://www.mouser.co.uk/c/?q=DRV5032), SOT-23, omnipolar variant | 2 | ~£2 |

- Choose the **N8R8**, not the **1U** version with an external antenna connector.

---

## 4. DigiKey UK

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Cover display | [LS032B7DD02](https://www.digikey.co.uk/en/products/result?keywords=LS032B7DD02) | 1 | £25–45 |

- Check stock before ordering. If this order is small, buy the dev kit here too, so one order clears the free-delivery threshold.

---

## 5. The Pi Hut

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| RTC | [Pimoroni RV3028 breakout](https://thepihut.com/products/rv3028-real-time-clock-rtc-breakout) | 1 | ~£14 |
| Fuel gauge | [Adafruit MAX17048 (5580)](https://thepihut.com/products/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor-stemma-jst-ph-qt-qwiic) | 1 | ~£6 |
| microSD | [Adafruit microSD SPI/SDIO, 3 V only (4682)](https://thepihut.com/products/adafruit-micro-sd-spi-or-sdio-card-breakout-board-3v-only) | 1 | ~£4 |
| Buttons | [6×6 mm through-hole tactile switches](https://thepihut.com/collections/buttons-switches), 20-pack | 1 | ~£3 |
| Jumpers | [Jumper Bumper Pack (120 pcs)](https://thepihut.com/products/thepihuts-jumper-bumper-pack-120pcs-dupont-wire) | 1 | ~£5 |
| Battery lead | [JST PH 2-pin cable](https://thepihut.com/search?q=jst+ph+2-pin), bare or header ends | 1 | ~£2 |
| SOT-23 adapters (optional) | [SMT breakout boards](https://thepihut.com/collections/smt-breakouts-test-sockets) | 2 | ~£3 |

- The JST lead connects the PPK2, standing in for the battery, to the fuel gauge's battery port.
- The RTC breakout doesn't bring out CLKOUT, so EXTCOMIN comes from the ULP at M0.

---

## 6. Amazon UK

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| FPC adapters | [0.5 mm FPC-to-DIP boards](https://www.amazon.co.uk/sourcing-map-Converter-Couple-Adapter/dp/B07RS3KWZ3): a **10-pin** variant (LS032) and a **6-pin** variant (LED tail) | 1 of each | £6–10 |
| Boost modules | [MT3608](https://www.amazon.co.uk/s?k=MT3608+boost+converter), pack of 5 | 1 pack | ~£6 |
| Perfboard | [Double-sided FR4, plated-through, 2.54 mm](https://www.amazon.co.uk/s?k=double+sided+prototype+pcb+board+kit+fr4), pack including 10×15 cm | 1 pack | £8–12 |
| Header sockets | [2.54 mm single-row female headers](https://www.amazon.co.uk/s?k=2.54mm+female+header+single+row), 40-pin strips | 1 pack | ~£3 |
| Logic analyser (optional) | [DSLogic Plus](https://www.amazon.co.uk/DreamSourceLab-DSLogic-Plus-16-Channel-Adjustable/dp/B0GHZHC9S5) | 1 | £100–130 |
| Closure magnets | [N52 neodymium disc magnets](https://www.amazon.co.uk/s?k=N52+neodymium+disc+magnets+5x2+6x2+8x2), 5×2, 6×2 and 8×2 mm (or First4Magnets, UK) | 1 assortment | ~£8 |
| Light shield (optional) | [Black polyimide tape](https://www.amazon.co.uk/s?k=black+polyimide+tape) | 1 roll | ~£6 |

- Make sure the FPC adapter listing includes a soldered connector.
- Check the LED cable's pitch on the FL01C drawing before ordering the 6-pin adapter.

---

## 7. Covers (order with the printed case, before M2)

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Fitted covers | Clear PMMA, machined by [JLCCNC](https://jlc3dp.com/) with the case parts | 1 set | with case |
| UV film | Stick-on UV-blocking window film, A4 sheet | 1 | ~£8 |
| Comparison piece | [Acrylic Sheet Cut To Size](https://acrylicsheetcuttosize.co.uk/), UV-filtering acrylic, cut to the panel cover size | 1 | ~£10 |

- **Do not buy matte or non-glare acrylic** (SUN-07): across the air gap it hazes the page.
- For M2, quote 0.7 mm AG-etched, UV-blocking, chemically strengthened glass from [Optical Filters](https://www.opticalfilters.co.uk/products/cover-glass-and-display-lens), etched on the outer face only, with the black border printed.

---

## 8. Additive-X (case prototype, order before M2)

| Item | Exact product | Qty | Cost |
|---|---|---|---|
| Leatherette | [Bambu Pebbled PU Leatherette, brown](https://www.additive-x.com/shop/bambu-lab-brown-pebbled-pu-leatherette-fabric.html), 5 × 300×300 mm | 1 pack | £15–20 |

- The link is built from their URL pattern for the other colours. If it doesn't load, switch colour from the [grey page](https://www.additive-x.com/shop/bambu-lab-gray-pebbled-pu-leatherette-fabric.html).

---

## Totals

| Group | Cost |
|---|---|
| Core bench parts, including Good Display import charges | £290–340 |
| Plus leatherette | £305–360 |
| Optional extras | +£110–140 |

---

## Checklist

- [ ] Good Display order placed ($107)
- [ ] FedEx VAT and clearance fee paid
- [ ] PPK2 ordered (Farnell)
- [ ] Dev kit ordered (Mouser or DigiKey)
- [ ] LS032B7DD02 stock checked and ordered (DigiKey)
- [ ] The Pi Hut order placed
- [ ] LED cable pitch confirmed, then Amazon order placed
- [ ] Covers: PMMA quoted with the case; UV film and comparison piece ordered
- [ ] Closure magnets ordered (before the printed case)
- [ ] Leatherette ordered (before M2)
- [ ] DESPI-C02 DIP switches set to 3 Ω on arrival

## Bench safety

- Test one 5-LED string at a time, at about 16 V on the MT3608. Start with a 470 Ω series resistor (under 5 mA), and never exceed 15 mA.
- The full 10-LED chain needs about 30 V. That's beyond the MT3608, so it waits for the Rev A driver.
- Build the LED test on the small perfboard, away from the 3.3 V rig.
