# dyad.ink: Dual-Panel E-Ink Reader

**Spec version:** 0.69 (draft)
**Date:** 11 December 2026
**Scope:** Version 1 prototype
**Repos:**
- `dyad.ink`: this spec, KiCad, and Fusion 360 mechanical CAD (.f3d archives plus STEP exports). Open hardware under CERN-OHL-P-2.0.
- `dyad.ink-firmware`: fork of CrossPoint Reader.

---

## 1. Overview

dyad.ink is a pocketable, book-style e-reader. Two 4.26" e-ink panels face each other across a friction hinge. A 3.16" memory LCD on the front cover shows the current book's cover and configurable status information.

- **Controls:** physical buttons only.
- **Case:** brushed aluminium, with recesses for leather.
- **Design language:** inspired by the Polaroid SX-70: a bright, finely brushed metal frame with inset brown leather panels, folding like a book.
- **MCU:** ESP32-S3.
- **Firmware:** fork of CrossPoint Reader.

### 1.1 Goals

- Read EPUBs as a two-page spread, with page-turn latency comparable to commercial readers.
- Show the book cover and user-chosen status information on the outside while closed, at negligible power.
- Stay readable in direct sunlight without the page fading.
- Read in the dark, with an adjustable cool/warm frontlight on both panels.
- Get weeks of normal reading from one charge.
- Load books from microSD, over WiFi, or over USB.
- Keep the firmware close enough to upstream CrossPoint that merging upstream releases stays cheap.

### 1.2 Non-goals (v1)

- Touch input.
- Bluetooth features.
- PDF, audio, and other non-reflowable formats.
- Water resistance.
- Radio certification or UKCA marking (personal prototype).

---

## 2. Key decisions

| Area | Decision | Rationale |
|---|---|---|
| Main panels | 2× Good Display GDEQ0426T82-FL01C, 800×480, SSD1677, SPI, integrated cool/warm frontlight | ~220 ppi, 4-level grey, fast partial refresh, same panel family as the Xteink X4 so the CrossPoint driver can be reused; frontlight bonded at the factory |
| Cover display | Sharp LS032B7DD02 memory LCD, 3.16", 336×536 | Portrait aspect suits book covers, ~200 ppi, 0.7 mm thick, µA-level static draw |
| MCU | ESP32-S3-WROOM-1U-N16R8 | 16 MB flash, 8 MB octal PSRAM, pre-certified module, U.FL antenna connector |
| Storage | microSD wired for SPI or SDMMC 1-bit; SPI first | Reuses CrossPoint's SdFat; SDMMC stays available on the same pins |
| Timekeeping | RV-3032 RTC; ULP-RISC-V drives the clock band | Main cores stay in deep sleep while the clock updates |
| Sunlight | The CrossPoint sunlight fix; the panel's own light bar shields its driver, and the aluminium inner frame hides the margins | See §4.8 |
| Hinge | 180°, friction hold at any angle | Tent or flat use |
| Battery | ~1,500 mAh 1S LiPo (Rev A: 1,200 mAh, PWR-01) | Balance between thickness and runtime |
| Wireless | WiFi only (CrossPoint as-is) | Web upload, OTA, KOReader sync |
| Finish | Brushed, clear anodised 6061; leather recesses | Raw brushed look that resists marking |
| Firmware | Fork of CrossPoint Reader (MIT) | Mature EPUB engine, HAL-based, ESP32-S3 support |
| Fabrication | JLCPCB (PCB and FPC), JLC3DP (fit checks), JLCCNC (case) | One ecosystem; shipments can be batched |

---

## 3. Physical

| ID | Requirement | Target |
|---|---|---|
| PHY-01 | Size per half | Rev B: 77.6 × 119.3 mm (Albert, 2026-12-11, dip-lly.5). From the Rev B size study on the CNC basis, per half: the spine takes 5.05 mm (hinge sweep, frame wall, cover pocket); the fore-edge 10.15, for a full wall round each closure magnet (MEC-17, MEC-18); top and bottom 7.0 each, the frame wall round the cover pocket inside a 4.4 mm end wall, kept so the inner frame's spine end takes a tapped M1.6 screw (decided 2026-11-08, MEC-08). Rev B turns J4 and moves the cell down, so the top no longer stands out for the cell and its plug. Rev A's print and CNC cases stay 78.8 × 129.9 mm: its boards and panels fit 75 × 118; the top stands out for Half B's measured cell and for its plug, which reaches 5 mm past half-b's cut-out edge once seated in J4 (decided 2026-11-03). Closed, the CNC case's spine (MEC-04, MEC-15) stands 4.25 mm proud of the spine edge: about 83.0 × 129.9 mm overall for Rev A (2026-11-30, dip-s5l.18), and about 81.9 × 119.3 for Rev B if its spine is unchanged |
| PHY-02 | Closed thickness | ≤17.5 mm. The body is 17.2 mm nominal and 17.4 mm with both panels at +0.1 mm, once MEC-19's inner-cover recess is counted. The CNC case is 17.2 mm at the fore-edge and 17.4 mm at the spine, where its hinge stands the rims 0.2 mm apart (MEC-19); its covers sit in fixed seats, so panel tolerance doesn't add. Its front frame round the cover window stands 1.5 mm proud of Half A's face, so the book is 18.7 mm over it at the fore-edge and 18.9 mm at the spine (accepted 2026-11-25; 18.9 follows the hinge raise chosen 2026-11-30). |
| PHY-03 | Mass | ≤250 g (goal). The CNC case is 165 g of aluminium; with panels, boards, cell and glass the book is estimated at about 290 g, not yet weighed (2026-11-30). |
| PHY-04 | Hinge | 180° range on a free pin hinge (MEC-04): the closure magnets hold it shut and its stops hold it open flat; it does not hold an angle between (decided 2026-11-29, when the constant-torque hinge was dropped) |
| PHY-05 | Hinge life | ≥10,000 open/close cycles without flex failure |
| PHY-06 | Operating temperature | 0 to 50 °C (panel limit) |

### 3.1 Layout

Opened like a book, **Half A** is on the left and **Half B** on the right. Closed, the outer face of Half A is the front cover.

**Half A**
- Main board, panel A.
- Cover display, centred across the outer face and set towards the top edge, so that about 30 mm of board is left below it (§3.3 layout rule) while its top edge stays at least 10 mm from the antenna window (MCU-03). Rev B's shorter half leaves 26.9 mm below it, to keep the 10 mm (Albert, 2026-12-12, dip-lly.22).
- USB-C, microSD and pinhole reset on the bottom edge. Rev B: the microSD on the fore edge, near the bottom; USB-C and reset on the bottom edge (Albert, 2026-12-12).
- L-PREV and L-NEXT on the outer edge; MENU on the top edge, near the outer corner (§3.2).
- Antenna window.

**Half B**
- Daughterboard, panel B, battery.
- R-PREV and R-NEXT on the outer edge; SELECT on the top edge, near the outer corner (§3.2).

**Hinge flex:** carries power, panel B logic, the battery and Half B's buttons.

### 3.2 Button ergonomics

Page buttons and function buttons are on different edges, so reaching for a page turn can't press MENU or SELECT by accident.

| ID | Requirement |
|---|---|
| ERG-01 | The page pairs (PREV above NEXT) sit on the two outer edges. MENU is on Half A's top edge and SELECT on Half B's top edge, following back-left, forward-right. |
| ERG-02 | Each page pair is centred about 60% of the way down its edge, where the fingers rest in a normal grip. MENU and SELECT sit 10 to 15 mm in from their outer top corners, reached by the index finger and clear of the spine and the antenna window. |
| ERG-03 | Square caps for MENU and SELECT, elongated caps for the page buttons, so they can be told apart by touch. Square since 2026-11-25: a round plunger turned in its bore, and its off-axis nose slid off the switch. |
| ERG-04 | Both page pairs behave identically, so either hand can turn pages. |
| ERG-05 | Validate positions and actuation force on the printed prototype before CNC. |

### 3.3 Stack per half (target)

| Layer | Half A (module area) | Half A (under cover display) | Half B |
|---|---|---|---|
| Inner cover | 0.7 mm | 0.7 mm | 0.7 mm |
| Panel with frontlight | 1.8 mm | 1.8 mm | 1.8 mm |
| Clearance | 0.3 mm | 0.3 mm | 0.3 mm |
| Electronics | 0.8 mm PCB + 3.2 mm module | 0.8 mm PCB + ≤1.0 mm parts | ~4 mm cell |
| Outer | 1.0 mm floor + 0.6 mm leather recess | 0.7 mm LCD + 0.3 mm tape + 0.7 mm cover | 1.0 mm floor + 0.6 mm recess |
| **Total** | **≈8.5 mm** | **≈6.3 mm** | **≈8.5 mm** |

On the M2 CNC case the clearance layer holds 0.1 mm of tape, the panel's back to the board. The 0.3 mm cover goes into the inner frame's seat from below, taped to its 0.6 mm lap, its back level with the thickest panel's front, so it lies 0.7 mm under the rim (decided 2026-11-30, MEC-05, MEC-19).

Layout rule: the ESP32-S3 module and any other tall parts sit outside the cover display's footprint. Under the display (47.0 × 76.0 mm, cable tail folded behind), only parts 1 mm or lower are allowed. Before schematic capture is finished, a rough KiCad placement confirms that the module, USB-C, microSD socket and inductors fit in the roughly 30 mm strip below the display.

---

## 4. Electrical

### 4.1 Block summary

```
USB-C ─► BQ25180 charger ─► SYS ─► TPS63802 buck-boost ─► 3V3 (always on)
               │                                        │
             LiPo ◄── MAX17048 fuel gauge               ├─ ESP32-S3 module
             (Half B)                                   ├─ RV-3032 RTC ──CLKOUT 1 Hz──► cover display EXTCOMIN
                                                        ├─ Panel A + boost circuit
                                                        ├─ Panel B + boost circuit (Half B, via hinge flex)
                                                        ├─ Cover display (LS032B7DD02)
                                                        ├─ Hall sensor
                                                        └─ TPS22917 ─► microSD (switched)
```

### 4.2 Displays

| ID | Requirement |
|---|---|
| DSP-01 | Each e-ink panel has its own SSD1677 booster circuit on the board in its half, following the Good Display reference design. |
| DSP-02 | The panels share SCLK, MOSI, DC and RST. Each has its own CS and BUSY. |
| DSP-03 | The panels are not load-switched. They use SSD1677 deep sleep, because the ULP drives the shared SPI lines during sleep and an unpowered panel on those lines risks being back-powered. Datasheet: 2 µA typical and 6 µA maximum per panel in deep sleep, so ≤12 µA for both. Panel RAM is not retained in deep sleep, so the first update after a wake is a fast refresh of the re-rendered page, and partial updates resume after that. |
| DSP-04 | Both panels are GDEQ0426T82-FL01C, with the frontlight bonded by Good Display (it isn't sold separately). Pockets, FPC routing and the frontlight's LED FPC follow the GDEQ0426T82-FL01C and FL0426-S01C drawings. Datasheet figures: outline 105.33 × 62.37 × 1.8 mm; active area 92.8 × 55.68 mm; 20.7 g; VCI 2.2 to 3.6 V (4.0 V absolute maximum); SPI write up to 20 MHz, read up to 2.5 MHz; typical 8 mA during an update; update times of 3.5 s full, 1.5 s fast and 0.42 s partial; 35% white reflectivity typical. |
| DSP-15 | 24-pin panel FPC, per datasheet §5: tie BS1 (pin 8) to VSS for 4-wire SPI with D/C#; take VDDIO (pin 15) and VCI (pin 16) from the same filtered 3V3; leave VPP (pin 19) for OTP programming only, as in the Good Display reference circuit; fit the booster MOSFET on GDR (pin 2) with its current-sense resistor on RESE (pin 3). The panel connector carries no frontlight pins; the LEDs are on a separate FPC. The host only writes to the panel, so no MISO line is needed. |
| DSP-16 | Booster per panel, per datasheet §8.2: L1 47 µH, saturation ≥0.20 A (the SSD1677 reference part, Sumida CDRH2D18/LDNP-470NC; the datasheet gives no RESE threshold), 3 × 3 mm shielded, from 3V3 with 4.7 µF input; Q1 N-MOSFET with VDS ≥30 V, Vgs(th) ≤1.5 V and Rds(on) ≤400 mΩ (Si1308EDL, or AO3400A as a JLCPCB basic part after checking gate charge), gate on GDR with a 1 MΩ pull-down; R2 2.2 Ω 1% source sense to RESE; D1 to D3 MBR0530 (≥30 V, ≥500 mA, VF ≤430 mV) forming PREVGH and PREVGL. |
| DSP-17 | Panel pin capacitors, per §8.2: 4.7 µF on VSH2 (5), VSH1 (20), VGH/PREVGH (21), VSL (22), VGL/PREVGL (23), C3 and C5; 1 µF on VCI/VDDIO (15, 16), VDD (18) and VCOM (24). X5R/X7R, 0603 or 0805. Use 50 V parts on the ±15 to ±20 V rails, even though the datasheet minimum is 25 V, to limit DC-bias capacitance loss. TSCL and TSDA (6, 7) are unused; the internal temperature sensor is used. |
| DSP-18 | The booster's 3V3 input and the panel's VCI/VDDIO are separate branches from the 3V3 rail, so booster switching noise stays out of the ferrite-filtered VCI supply (DSP-14). Both panels may refresh at once, so the 3V3 regulator must carry two booster peaks of up to 500 mA each alongside WiFi. |
| DSP-14 | The datasheet forbids ripple and noise on VCI. Feed each panel's VCI through a ferrite bead with 10 µF and 100 nF local decoupling, and measure ripple at the panel during WiFi bursts and refreshes on the bench. |
| DSP-05 | Cover display: LS032B7DD02, 336×536, 1-bit, 0.127 mm pitch (200 ppi), active area 42.672 × 68.072 mm, outline 47.02 × 76.00 × 0.705 mm. Operating temperature −20 to 70 °C. Reflectivity is 14% typical, so the cover display will look noticeably darker than the e-ink panels. Source: Sharp spec LD-2023X13. |
| DSP-06 | The cover display shares the SPI bus. Its EXTCOMIN is driven by the RTC's 1 Hz CLKOUT. |
| DSP-07 | The cover display's SCS and DISP pins, and the shared SCLK and MOSI, are on RTC GPIOs so the ULP can drive them. |
| DSP-08 | The cover display needs a 5 V supply (4.8 to 5.5 V on VDD and VDDA). Logic inputs run at 3 V, which the datasheet recommends. A low-Iq 5 V boost (TPS61099) feeds only the cover display. VDD must never be below VDDA, so tie both to the same 5 V rail. Decoupling: 1 µF on VDD, 1 µF on VDDA, and 560 pF on DISP. |
| DSP-09 | Cover display SPI clock is 1 MHz (datasheet maximum 2 MHz); re-clock the shared bus for each transaction. SCS is active high. The display's inputs must never float: SCLK, SI and SCS are held low whenever the display isn't being written, including in deep sleep (RTC GPIO hold). Add pull-downs on SCLK, MOSI, SCS and DISP so they stay low through reset and boot too. |
| DSP-10 | Tie EXTMODE to VDD (EXTCOMIN mode). EXTCOMIN must be a constant-period square wave between 1 and 10 Hz, so the RTC's 1 Hz CLKOUT is suitable. DISP stays low until the display has been initialised and CLKOUT has been set to 1 Hz and saved to the RV-3032's EEPROM. The RTC's factory default is 32.768 kHz (Micro Crystal app manual Rev 1.3 §3.20.3). |
| DSP-11 | Cover display FPC: 10 pins at 0.5 mm pitch. Use one of Sharp's recommended connectors (Hirose FH34SRJ-10S-0.5SH or FH28-10S-0.5SH, Molex 503480-1000, Panasonic AYF531035). Bend it only 0.8 to 6.0 mm from the glass edge, with an inner radius of at least 0.45 mm, never towards the front polariser, and at most 3 times. |
| DSP-12 | Never put adhesive or tape on the cover display's front polariser, and never apply constant pressure to its back. Keep a small air gap to the cover glass, with no optical lamination. Fix the module by the rear glass perimeter only. |
| DSP-13 | The outer edge of the cover display's FPC carries exposed plated leads. Line the pocket so the FPC can't touch the aluminium. |

### 4.3 MCU and RF

| ID | Requirement |
|---|---|
| MCU-01 | ESP32-S3-WROOM-1U-N16R8. |
| MCU-02 | 2.4 GHz adhesive antenna on a U.FL cable, with a peak gain of at most 2.33 dBi: the limit for reusing the WROOM-1U's test reports (Espressif datasheet v1.8 §10.2). M1: Kyocera AVX W3P35X8W04-U150D3B0A (35.2 × 8.5 mm, 150 mm cable, under 2.3 dBi in a plastic housing), stuck inside the printed case near Half A's top edge. M2: the same antenna, stuck to the covering in the window (MEC-03), on its own 150 mm cable with no relay board (decided 2026-11-08). Measure its peak gain in the case before release. |
| MCU-03 | No metal within 10 mm of the antenna face; the window is at least 25 × 8 mm. |
| MCU-04 | UART0 (GPIO43/44) on test pads. USB MSC takes the USB PHY away from USB-Serial-JTAG, so UART0 is the console while MSC is active. |
| MCU-05 | MENU is wired to GPIO0, keeping the strapping pin on Half A's board rather than across the hinge. Holding MENU while pressing the pinhole reset (EN) enters download mode. |

### 4.4 Power

| ID | Requirement |
|---|---|
| PWR-01 | 1S LiPo, ~1,500 mAh, with protection circuit and 10 kΩ NTC. Source from a UK supplier. **Rev A:** no UK-stocked cell had all of ≤4.0 mm, ~1,500 mAh, a protection circuit and an NTC, so Rev A uses the Jauch LP305166JH+PCM (1,200 mAh minimum, protection circuit, two leads) with a 10 kΩ NTC fitted to the pouch by hand and the leads re-terminated to a JST SH 3-pin plug. Its datasheet gives 51.5 × 66.0 × 3.3 mm maximum after cycling, but the delivered cell measures 67.34 mm long with its protection board (measured 2026-10-30, dip-3jm.8), so the case allows 51.5 × 67.34 × 3.3 mm until width and thickness are measured too. The Rev A half-b board was ordered round the datasheet length, so the Rev A print case sets the cell's end 0.5 mm into its top wall. |
| PWR-02 | BQ25180 linear charger with power path; charge current no higher than the cell's rating: about 500 mA for a ~1,500 mAh cell (decided 2026-12-02, dip-lly.15: the charger is linear and at 750 mA from 5 V would dissipate 0.6 to 1.5 W and sit in thermal foldback, ILIM resets to 500 mA, and the USB-C port has only Rd so it cannot tell a 1.5 A source from a 500 mA port; give U2 copper to spread its heat); 300 mA for the Rev A cell, half its 0.5 C limit, because the NTC's return shares J4's GND contact and at 600 mA that contact adds up to 24 mV to the TS reading (`schematic.md` VERIFY 22); NTC on the TS input. |
| PWR-03 | TPS63802 buck-boost, or an equivalent with ≤15 µA quiescent current, giving a 3V3 rail across the full 3.0 to 4.2 V cell range. |
| PWR-04 | MAX17048 fuel gauge. Its ALRT is wired-OR with the charger's INT onto PWR_INT. |
| PWR-05 | USB-C sink only: 5.1 kΩ pull-downs on CC1 and CC2, ESD protection on VBUS and D+/D−. |
| PWR-06 | Charge current crosses the hinge, so VBAT and GND use doubled conductors on the flex. |
| PWR-07 | The battery NTC has its own return conductor across the hinge, joined to GND only at the charger and at the battery connector. The charger reads the NTC in tens of millivolts at its hot threshold, and a return shared with charge current would make a hot cell read cooler. |

### 4.5 Storage

| ID | Requirement |
|---|---|
| STO-01 | Non-ejecting microSD socket, recessed flush with the case edge. Rev A wired its card-detect switch; Rev B leaves it unconnected, since its pull-up drew 33 µA in standby with a card in and firmware never read it (Albert, 2026-12-11, dip-lly.13). |
| STO-02 | CLK, CMD, D0 and D3 are all wired, so the card works in SPI mode (CMD = MOSI, D0 = MISO, D3 = CS) or SDMMC 1-bit mode. |
| STO-03 | Card VDD through a TPS22917 load switch (SD_EN), powered only while the card is in use. |
| STO-04 | TPD4E05U06 ESD protection on the card lines; 10 kΩ pull-ups on CMD and D0. |
| STO-05 | Card lines are set to high impedance whenever SD_EN is off. |

### 4.6 Inputs and sensors

| ID | Requirement |
|---|---|
| INP-01 | Six buttons: L-PREV, L-NEXT, R-PREV, R-NEXT, MENU and SELECT. Side-actuated SMD tactile switches under machined aluminium caps. |
| INP-02 | All buttons are active-low on RTC GPIOs, for ext1 (ANY_LOW) wake from deep sleep. They wake the board only while the lid is open: the S3's ext1 takes one level for every pin, and a closed lid is armed to wake when it opens, so keys pressed in a bag do nothing. |
| INP-03 | DRV5032 hall sensor in Half A, triggered by a dedicated small magnet in Half B. Half A has no magnet within 20 mm of the sensor, so its own closure magnets can't hold it permanently triggered. Choose the sensor's threshold variant on the printed prototype. |
| INP-04 | "Closed" is reported only when fully closed; no false triggers at intermediate hinge angles. |

### 4.7 Hinge flex

Single-layer FPC, 0.5 mm pitch, made by JLCPCB. It crosses the spine in an open gap between the knuckles (MEC-04), through slots in each half's spine wall, and stays visible (decided 2026-11-08, dip-1qi). A closed tube would cut it, because the other half's flex sweeps half a turn of the wall as the book opens. Opening 0 to 180° winds or unwinds half a turn of flex round the axis, so its slack and length are set on the printed prototype (MEC-09): 27 mm on the print with its frames, 22.6 mm on the CNC case.

| Signal | Conductors |
|---|---|
| 3V3, GND | 2+ |
| VBAT, GND (doubled) | 4 |
| NTC and its dedicated return (Kelvin to the charger's GND, PWR-07) | 2 |
| SCLK, MOSI, DC, RST | 4 |
| EPD_B_CS, EPD_B_BUSY | 2 |
| R-PREV, R-NEXT, SELECT | 3 |
| Frontlight cool and warm chains (out to panel B and back) | 4 |

### 4.8 Sunlight protection

**Background**
- Xteink X4 owners report page fading only in bright, direct sun, and shading part of the screen stops that part fading.
- The leading community theory is that the SSD1677 is a bare "gold bump" die with no resin packaging, which makes it sensitive to light.
- Light-induced leakage in bare driver dies is a known LCD failure mode. The usual fix is an opaque light-shielding tape over the driver.
- Good Display (2026-10-08) says the GDEQ0426T82-FL01C's driver IC is already covered by the frontlight's light bar and needs no tape, though their first reply that day recommended tape for direct sun. On a bonded panel the backplane ledge sits under the light guide's overhang, so tape can't reach the die anyway.
- The root cause isn't confirmed; leakage in the panel's own backplane may contribute. Either way it is a light-sensitivity problem, not the ink fading.
- Silicon also responds to visible light, so a UV filter alone is unlikely to fix it. The design therefore layers three mitigations and tests each one.

| ID | Requirement |
|---|---|
| SUN-01 | No added shielding over the panel's driver area and no tape on the die (decided 2026-10-08): Good Display says the light bar already covers the driver IC. Through clear glass the backplane ledge, the FPC, the frontlight LED strip and the light guide's edges would show, so on the CNC case the bare aluminium inner frame covers them on all four sides (decided 2026-11-08); the print case uses black vinyl (dip-3jm.26). The frame's opening lies inside the panel's active area (55.68 × 92.80, 3.34 from the left edge, 9.79 above the bottom edge, `mechanical/reference/README.md`) by the tolerance stack, so the grey band that runs inside the viewing area up to the active area never shows (decided 2026-11-24, from a photo of a bare panel); it covers a few pixels at each edge. The print case's frames and vinyl open the same way. |
| SUN-02 | No light paths to the panel edges or driver area. Each panel is fully enclosed by its aluminium half and the aluminium inner frame that holds it (decided 2026-11-08: the case has no plastic parts), with no translucent parts next to the panels. |
| SUN-03 | Covers filter UV, targeting <1% transmission below 380 nm with no visible tint. M1: clear PMMA machined by JLCCNC with the case parts, plus a stick-on UV-blocking window film, and one cut-to-size UV-filtering acrylic piece for the SUN-05 comparison. M2: plain tempered glass with no UV filter for now, judged in use on the print (decided 2026-11-08, MEC-23). |
| SUN-07 | Matte acrylic (Acrylite P99 class) must not be used. Its texture only resolves when the sheet lies against what it covers; across the 0.3 mm air gap plus the cover thickness it hazes the page. The panel's own bonded AG film is the matte surface for M1. |
| SUN-04 | Firmware keeps CrossPoint's "Sunlight Fading Fix" setting and tunes it for this panel (FW-15). |
| SUN-06 | Cover display: Sharp requires both the panel sides and the gate driver area outside the active area to be shielded from light, and says the liquid crystal degrades under UV even with the polariser. The aluminium ledge round its aperture shields everything outside the active area, and its pocket walls cover the panel edges. Its window has no UV filter for now, judged in use (decided 2026-11-08). |
| SUN-05 | A/B test in direct sun at M1: UV cover against plain cover, firmware fix on and off. Keep only what is needed. |

### 4.8a Frontlight

The frontlight drawing (dated 2025-09-25) shows two LED strings per panel, cool and warm, each of 5 LEDs in series at VF ≤15 V and IF ≤15 mA. They come out on a separate 6-pin FL FPC:

| Pin | Signal |
|---|---|
| 1 | LED C+ (cool anode) |
| 2 | LED C− (cool cathode) |
| 3, 4 | NC |
| 5 | LED W+ (warm anode) |
| 6 | LED W− (warm cathode) |

Stack: AG film over a 0.40 mm light guide plate, fully bonded. The panel with frontlight is 1.8 mm overall.

| ID | Requirement |
|---|---|
| FLT-01 | The cool strings of both panels are wired in series as one 10-LED chain (≤30 V), and the warm strings likewise. Series wiring guarantees both panels match. |
| FLT-02 | Two TPS61161 boost LED drivers (WSON-6, 2×2 mm), one per chain, each with 38 V open-LED protection and a 40 V switch. LED current is set by RSET at 200 mV / RSET; 14.0 Ω gives 14.3 mA, under the 15 mA string limit. Dimming uses PWM on CTRL at 5 to 100 kHz, which the driver converts to a DC current, so there's no flicker or audible noise. Shutdown current is under 1 µA when CTRL is held low for more than 2.5 ms. Inputs come from SYS. The LM3697 was rejected: its fixed I²C address (0x36) clashes with the MAX17048, and it only comes in a 0.4 mm-pitch WLCSP. |
| FLT-03 | Each chain crosses the hinge to panel B and back, so 4 flex conductors in total. |
| FLT-04 | Firmware mixes warmth rather than adding it: cool plus warm current stays at or below one string's maximum at any setting, so full warmth costs no more power than full cool. |
| FLT-05 | The frontlight is off whenever the lid is closed and during sleep. |
| FLT-06 | Dimming reaches a usable night-reading level, with no visible flicker or audible noise. |
| FLT-07 | The inner covers' printed frame (SUN-01) hides the LED edge of each light guide. Withdrawn 2026-10-08, restored 2026-11-02. |
| FLT-08 | The FL FPC connector (6 pins) is chosen from the FL0426-S01C drawing's pitch and contact side. |

### 4.9 Pin allocation (draft)

Verify against the WROOM-1U datasheet's strapping and reserved-pin tables at schematic capture. GPIO26 to 37 are used by the module's flash and PSRAM.

| GPIO | Signal | Notes |
|---|---|---|
| 0 | MENU | Strapping pin; 10 kΩ external pull-up; download mode |
| 1 | SELECT | RTC, via the hinge flex |
| 2 | L-PREV | RTC |
| 4 | L-NEXT | RTC |
| 5 | R-PREV | RTC, via the hinge flex |
| 6 | R-NEXT | RTC, via the hinge flex |
| 7 | LID | RTC, hall sensor |
| 8 | RTC_INT | RTC; minute interrupt wakes the ULP |
| 9 | SPI_SCLK | RTC; shared by both panels and the cover display |
| 10 | SPI_MOSI | RTC; shared |
| 11 | LCD_SCS | RTC; active high |
| 12 | LCD_DISP | RTC |
| 13 | EPD_A_CS | |
| 14 | EPD_B_CS | |
| 15 | EPD_DC | Shared by both panels |
| 16 | EPD_A_RST | Panel A only. Rev A shared it with panel B, so panel A's begin reset panel B mid-refresh (dip-7cg.38) |
| 17 | EPD_A_BUSY | |
| 18 | EPD_B_BUSY | |
| 21 | PWR_INT | RTC; charger INT and fuel gauge ALRT wired-OR; wakes on USB insertion |
| 38 | I2C_SDA | RTC, charger and fuel gauge |
| 39 | I2C_SCL | |
| 40 | SD_CLK | SPI3 |
| 41 | SD_CMD / MOSI | |
| 42 | SD_D0 / MISO | |
| 47 | SD_D3 / CS | |
| 48 | EPD_B_RST | Panel B, across the hinge. Rev A: SD_CD (STO-01) |
| 3 | SD_EN | 100 kΩ external pull-down |
| 43, 44 | UART0 TX / RX | Test pads |
| 19, 20 | USB D− / D+ | Native USB |
| 45 | FL_COOL_PWM | Cool chain CTRL (TPS61161); 100 kΩ pull-down holds the driver off and keeps the VDD_SPI strap at 3.3 V |
| 46 | FL_WARM_PWM | Warm chain CTRL (TPS61161); 100 kΩ pull-down holds the driver off and keeps the boot-mode strap at its default |

### 4.10 Board requirements

- Test points on every power rail, I²C and the RTC's CLKOUT. UART0, EN and IO0 reach a never-fitted 1.27 mm pogo pad row (J8) by the module, for logs and UART flashing.
- PPK2 measurements are taken at the battery connector. Rev A also had test points on the SPI buses and 0 Ω links in series with the 3V3 rail and each load; Rev B drops both (`schematic.md` §3.8, decided 2026-12-11, dip-3oz).
- JLCPCB assembly parts wherever possible. The panels, cover display, cell and buttons are fitted by hand.
- EDA is KiCad 10 with kicad-forge, the in-house KiCad toolkit. JLCPCB/LCSC symbols and footprints come from easyeda2kicad, and each is checked against its datasheet before layout review.

---

## 5. Mechanical

| ID | Requirement |
|---|---|
| MEC-01 | Halves in 6061-T6 from JLCCNC. Outer faces given a fine linear brush along the long axis (to echo the SX-70's brushed chrome), then clear anodised, which keeps the raw look while resisting marks and oxidation. Mask ground contact points. |
| MEC-02 | A 2D drawing with every CNC order, calling out threads and tolerances. Tighten tolerances only on the panel pockets, hinge bores and button bores. |
| MEC-03 | Antenna window: an opening through Half A's floor, inside the leather recess, with the antenna in it stuck to the covering's adhesive (decided 2026-11-08; the antenna worked stuck directly to a PETG-CF print, picking up weak networks). The covering is the only thing over it, so the case has no plastic parts. Position set in CAD. |
| MEC-04 | A pin hinge: three knuckles at each end of the spine, a hardened steel pin through each end, pressed into one half's knuckles and running in the other's, with the flex passing between the ends (decided 2026-11-29, dip-s5l.18, as the FDM print has turned on 1.5 mm piano wire since 2026-11-19). The barrel is as small as its pin allows, its axis as near the spine as the other half's knuckles allow, so nothing of the hinge turns inside the spine face: the boards drop straight into each half and the frames run out to the spine face (dip-3jm.40). Nothing holds the book at an angle (PHY-04): the closure magnets keep it shut (MEC-17), and the case sets the 0 and 180° stops (dip-ctw). Pin and bore sizes are set in CAD and called out on the MEC-02 drawing; the CNC case takes two 1.5 × 16 mm ISO 8734 dowels in a 3.95 mm barrel. The Southco ST-5A-10S-33 cartridges chosen on 2026-11-08 had more torque than the print's plastic could take (dip-3jm.37) and an untested bonded fit in aluminium; the pin hinge replaces them. |
| MEC-05 | Panels bonded into their pockets with thin VHB or 300LSE tape. The CNC case is the print's three parts per half, tray, bezel and inner frame (decided 2026-11-30, dip-s5l.19). Its bezel boxes the board in and is open under the panel, so the panel's back is taped to the board inside the bezel's pocket walls; the cover sits in a seat in the inner frame's underside, taped to its 0.6 mm lap. Covers bonded into recessed steps, flush with the face. |
| MEC-06 | E-ink FPC tails never bent tighter than their datasheet minimum radius. |
| MEC-07 | Minimum wall thickness 1.2 mm; thicker around the SD and USB-C cut-outs. Two exceptions on the CNC case, accepted 2026-11-30: the end walls' M1.6 threads keep 1.1 mm to the cavity, so their countersinks keep 0.5 mm to the joint inside PHY-01's length; and 1.1 mm of metal stands over the USB-C opening, which keeps its tuned size. |
| MEC-08 | Tapped M2 threads, or M1.6 where space forces it. No self-tapping screws into aluminium. The CNC case is M1.6 throughout: an M2 head doesn't fit inside PHY-01 with MEC-07 round its thread. Its bezels take M1.6 × 5 into the trays; its inner frames take M1.6 × 2 tapped through the 2.0 mm bezel, spine included, with 1.0 mm of thread, as they only hold the frame down; 2.5 mm isn't stocked (accepted 2026-11-30). |
| MEC-09 | Every mechanical revision fit-checked in print before CNC: FDM PETG on the H2D, then JLC3DP SLA resin (decided 2026-11-29; MJF PA12 dropped 2026-11-19, dip-org). |
| MEC-10 | Leather recesses on both outer faces. Half A's recess surrounds the cover display window; Half B's covers the whole back. |
| MEC-11 | Recess depth is 0.6 mm: 0.5 mm covering plus about 0.1 mm of thin transfer tape. The same depth takes the prototype PU leatherette and the final leather (MEC-14). Confirm against measured samples before the M2 CNC order. Leave a 2 to 3 mm brushed border around each recess and a floor of at least 1.0 mm, except local pockets under parts that reach past the 3.2 mm parts column (3.3) at their datasheet maximum, which may leave 0.8 mm: the module (3.2 ± 0.15) and the battery connector (3.15 ± 0.2) (decided 2026-10-20, dip-ayx). Under the antenna's U.FL plug on U1, which would leave only 0.2 mm, the floor opens right through and the covering hides it (decided 2026-11-08). Leave recess floors as-machined, not brushed, for adhesion. |
| MEC-12 | Without leather fitted, the recesses must read as deliberate machined panels. |
| MEC-14 | Covering. Prototype (M2 and M3): Bambu Lab Pebbled PU Leatherette in brown, 0.5 mm, blade-cut on the H2D with the StrongGrip mat. Final: real bookbinding goatskin from an established tannery, pared to an even 0.5 mm. The H2D blade's 0.5 mm limit makes real leather marginal, so cut it with the laser module or a knife and printed template. Never laser PU leatherette, because it gives off toxic fumes. Pieces fill the recess with no visible gap, with an aperture 0.3 to 0.5 mm clear of the cover display window. Seal real leather edges. The metal border around each recess protects the edges from lifting. |
| MEC-15 | The hinge knuckles are machined as part of each half and brushed along the spine with the case faces, forming one metal spine, open only across the flex span (4.7). The barrel turns wholly outside the spine face (MEC-04), and the pins show only their ends at the ends of the spine (decided 2026-11-29). |
| MEC-16 | Leather recess corner radii follow the case's outer corner radii, reduced by the border width, so the panels read as inset. |
| MEC-17 | Closure: two pairs of N52 neodymium disc magnets near the fore-edge corners, one magnet of each pair per half, with opposite poles facing. They sit in blind pockets machined from inside the rim, leaving a 0.3 to 0.5 mm aluminium skin, so they're invisible and pull through the metal. Bond them with epoxy. |
| MEC-18 | Size the magnets on the printed prototype for an opening force of about 3 to 5 N, with 5×2 mm discs. Beside the centred panel the band outside the panel pocket is 6.3 mm, which leaves room for 5 mm discs only: 6×2 and 8×2 do not fit (decided 2026-10-20, dip-hpb). If two pairs fall short, Rev B moves the panel towards the spine, widens the half, or adds a pair. Keep them at least 10 mm from the booster inductors and the LED driver's inductor. |
| MEC-19 | When closed, only the metal rims touch. Recess the inner covers about 0.2 mm below the rim so the covers never meet glass to glass. On the CNC case the covers are taped under the inner frame's 0.6 mm lap, 0.7 mm below the rim. Its hinge axis stands 0.1 mm above the rim, so closed the rims meet at the fore-edge, where the magnets pull, and stand 0.2 mm apart at the spine: machining or board error there can't prop the book open (decided 2026-11-30). |
| MEC-20 | Fore-edge grip: no raised lip (removed 2026-11-09). Along the fore-edge, where the fingers wrap round behind the device when it's held open, each outer face's edge is the 1.0 mm 45° chamfer its other edges carry (MEC-24). A wider 1.5 mm chamfer there ended awkwardly on the top and bottom edges (decided 2026-11-14). |
| MEC-21 | The leather recess on each outer face stops 2 mm in from the fore-edge, the border of its other sides (MEC-11): the 1.0 mm chamfer and a 1.0 mm brushed flat (decided 2026-11-14). |
| MEC-22 | The fore-edge chamfer must not reach the page buttons' bores, and the button bores stay centred on the body thickness. When open and flat on a table, the device rests on both outer faces, the chamfer leaving room to get a finger under the outer edges to lift it; the barrel (MEC-04) stays clear of the table. |
| MEC-13 | The cover display window is the same material and finish as the panel covers (MEC-23), bonded flush to the case with an air gap above the display (DSP-12). The aluminium ledge round the aperture hides and shields the display's inactive margin (SUN-06). On the CNC case an aluminium front frame, 1.5 mm proud of the face, laps the window as the print's front frame does (decided 2026-11-25). |
| MEC-23 | Covers: plain consumer tempered glass rectangles on the FDM and SLA prints and the CNC case, 117 × 65 mm over each panel and 75 × 50 mm for the cover display window (decided 2026-11-08: no affordable custom supplier for a hobbyist). Measured on arrival, 2026-11-19: the panel covers are as listed; the window is 75 × 50 mm, where its listing gave 75 × 49, and 0.4 mm thick with its silicone layer, 0.3 mm with it peeled off (2026-11-25). The panel covers' thickness is taken as 0.3 mm, not yet measured, and their corners are about R1. The CNC case seats the same glass (2026-11-25, dip-s5l.15); `mechanical/reference/model.py` still holds the 0.7 mm custom outlines only for the cover-glass exports. No etch, printed border or UV filter: the panel's own AG film is the matte surface (SUN-07), the aluminium frame covers the margins (SUN-01), and UV is judged in use (SUN-03). |
| MEC-24 | Edges: a 45° chamfer round each half's outer-face and rim perimeters, following the fore corners' radius, on the CNC case and the prints: 1.0 mm round the whole outer face, the fore-edge and the spine included, and 0.5 mm round the rim (decided 2026-11-14; until then 0.5 mm round both, with 1.5 mm along the fore-edge). The spine's rim edge is the hinge's. |

---

## 6. Firmware

### 6.1 Basis

- **Repo:** `dyad.ink-firmware`, based on `crosspoint-reader/crosspoint-reader` (MIT) and private until release, like this repo. A GitHub fork would be public, so it is a copy: `main` started from upstream `develop`, which stays the `upstream` remote for merges. Keep the licence notice.
- **Builds:** the PlatformIO environment `dyadink` for the device. Host tests are upstream's CMake and GoogleTest project in `test/`, run by `pio run -t unit-tests`.
- **SDK:** board profiles live in the FreeInk SDK, CrossPoint's `freeink-sdk` submodule. It points at a private copy of `Free-Ink/freeink-sdk`, which holds the board profile and the SDK changes, such as multi-panel display support.
- **Isolation:** device-specific code sits behind the HAL, in its own board directory.
- **Upstream:** merge on a fixed cadence (every release or weekly), and push generic improvements upstream.
- **Links:** the hardware repo is the source of truth for this spec; the firmware repo links to it.

### 6.2 Scope (MoSCoW)

**Must**
- **FW-01 Existing features:** everything CrossPoint already does works on this hardware. KOReader progress sync points at the self-hosted kosync server.
- **FW-02 Spread mode:** pagination stays single-page (480×800). A spread presenter renders page N on panel A and N+1 on panel B, turns advance by two, and both panels refresh in parallel.
- **FW-03 Menus:** menus and the library render on panel A; panel B shows context for the current selection.
- **FW-04 Cover display layouts,** chosen in settings:
  - Cover + clock band (default)
  - Cover only
  - Clock (large) with battery and progress
  - Book info: title, author, progress, time
  - Custom image from the SD card
- **FW-05 Configurable elements:** within a layout, each element can be turned on or off: clock, battery, charging indicator, progress. Clock format is 12 or 24 h.
- **FW-06 Cover rendering:** extract the cover from the EPUB, scale it to 336×536 (fit or fill), dither to 1-bit with error diffusion, and cache it per book in `.crosspoint`.
- **FW-07 ULP clock:**
  - The RV-3032's minute update interrupt (USEL = 1) wakes the ULP, which updates the time in RTC memory and rewrites only the clock band rows. INT pulses low for 15.6 ms, so the wake must catch the pulse or poll UF.
  - The clock band is a solid strip, so the ULP never composites the clock over the cover. The cover pet (FW-21) is the one exception, from rows the main core leaves it.
  - The glyph atlas lives in RTC slow memory.
  - For layouts without a clock, the ULP is not started, unless a cover pet (FW-21) is chosen. Once started, it keeps counting minutes until power-off, drawing nothing, when the cover moves to a layout without a clock (a settings change, or the rotating deck): about 0.03% duty, and no reload that would lose its minute count (decided 2026-11-28).
- **FW-08 Buttons and lid:** button map (§6.3), wake on lid open, sleep once the lid has been shut for 1 s, so a quick close and reopen leaves the board awake; keys do nothing in that second (decided 2026-12-06).
- **FW-09 Battery:** battery and charging status, and a low-battery warning. Clean shutdown includes the cover display's power-off sequence: clear the pixel memory, drive every input low, wait at least 30 µs, then remove 5 V.
- **FW-10 Storage:** microSD in SPI mode through the existing HalStorage.
- **FW-20 Frontlight:** brightness and warmth control (mixed per FLT-04), persisted across sleep, off when the lid closes. Set from the quick panel, with hold-SELECT to toggle it while reading.
- **FW-19 Cover refresh:** rewrite the full cover display frame at least hourly, on a scheduled main-core wake. The datasheet requires static images to be refreshed within 2 hours to avoid image sticking.

**Should**
- **FW-11 USB mass storage** via TinyUSB. The card is unmounted while the host has it, and the library is rescanned on eject.
- **FW-12 Single-page mode:** page on panel B, chapter information on panel A.
- **FW-13 Sleep screens** on both panels.
- **FW-14 NTP time sync** whenever WiFi is active.
- **FW-15 Sunlight fix:** tune CrossPoint's sunlight fading fix for the GDEQ0426T82 and expose it in settings.
- **FW-16 Layout preview:** set the cover display layout from the web UI, with a preview.

**Could**
- **FW-17** SDMMC 1-bit backend.
- **FW-18** Reading statistics layout.
- **FW-21 Cover pet** (added 2026-11-07, dip-q1f.23): an optional pet on the cover display, off by default. Three to choose from: Howard the duck (punctual, fussy), Bernard the cat (aloof, sleepy) and Benny the bookworm (greedy, bookish), each with its own hours and habits.
  - Each layout gives it a floor and its page is the background: the clock band with the cover behind it; the bottom edge when there is no band; the top of the hours in Clock (large); Book info's progress bar, as far as the reader has got.
  - Fed by reading: today's reading and the goal set its mood, and it sulks after days without. It never dies.
  - The ULP moves it each minute through deep sleep, drawing over the page's rows above the floor, which the main core keeps in RTC slow memory with the chosen pet's poses. The ULP reserve is 8160 bytes for them, the most it can have: the setting's own limit, 8176, overflows the RTC slow segment by 16 bytes.
  - Chosen on its own screen in Display settings, with each pet's trading card on panel B; the same card shows the reading done together once it is chosen.
  - While one is chosen, the Open book home shows it on a free ledge of panel A, somewhere new each visit, doing what it does on the cover; and the home's rows on panel B gain one with its name, which opens its card.

**Won't (v1):** touch, BLE, PDF, audio.

**Defaults:** 24-hour clock, the Cover + clock band layout, UK English hyphenation, and the frontlight off.

### 6.3 Button map

| Context | Button | Action |
|---|---|---|
| Reading | L-NEXT / R-NEXT | Next spread |
| Reading | L-PREV / R-PREV | Previous spread |
| Reading | Long-press NEXT or PREV | Next or previous chapter |
| Reading | MENU | Reader menu (panel A) |
| Reading | Hold SELECT | Frontlight on or off |
| Menus | PREV / NEXT | Up / down |
| Menus | SELECT | Confirm |
| Menus | MENU | Back |
| Any | Hold MENU + SELECT for 1.5 s | Quick panel: frontlight brightness and warmth, WiFi transfer, USB storage, cover display layout, sleep |
| Hung | Pinhole reset | Hardware reset |
| Recovery | Hold MENU + pinhole reset | Download mode |

### 6.4 HAL additions

Upstream already has `HalClock`, `HalFrontlight` and `HalPowerManager`, each for one device of its kind; `HalRtc`, `HalFrontlight` and `HalPower` below extend them rather than adding parallel classes. Each interface has a fake for host tests. New code receives upstream singletons through injected wrappers rather than calling them directly.

| Interface | Responsibility |
|---|---|
| HalDisplay (extended) | Display ID for panels A and B; parallel refresh |
| HalCoverDisplay | Writing lines and frames; handing the bus and pins to the ULP |
| HalRtc | Get and set time, minute interrupt, CLKOUT |
| HalPower | Fuel gauge, charger state, USB presence |
| HalLid | Open or closed state, wake source |
| HalFrontlight | Brightness and warmth, on and off |

### 6.5 Quality

- New code is written test-first. Domain logic runs in the host tests: spread presenter, cover dither and scaler, cover display layout engine, button mapper, power policy.
- Upstream modules get characterisation tests before they are modified, wherever their coverage is thin.
- CI runs the host tests and a `dyadink` build on every push.
- Trunk-based development with atomic conventional commits, in both repos.

---

## 7. Power targets

| ID | Metric | Target | Estimate |
|---|---|---|---|
| POW-01 | Standby current, clock running | ≤75 µA | 40 to 70 µA typical |
| POW-02 | Energy per spread turn | ≤60 mAs | ~50 mAs |
| POW-03 | Reading life at one spread per minute | ≥100 h | Several hundred hours |
| POW-04 | Charge time, 0 to 100% | ≤3.5 h (≤3 h until 2026-12-02, relaxed for PWR-02's 500 mA) | ~3.5 h for 1,500 mAh, ~3 h for 1,200 mAh |
| POW-05 | Reading life with the frontlight at about 20% | ≥40 h | ~55 h |
| POW-06 | Frontlight at maximum, both panels | ≤150 mA from the battery | Up to about 0.45 W of LED power plus driver losses |

Estimated standby contributions:

| Component | Estimate |
|---|---|
| ESP32-S3 deep sleep, including ULP minute wakes | 10 to 20 µA |
| Buck-boost quiescent | ~11 µA |
| Fuel gauge | ~4 µA |
| Charger (battery only) | A few µA |
| Cover display (hold mode) and 5 V boost | ~12 µA typical; up to ~120 µA worst case (30 µW typical, 330 µW maximum at 5 V) |
| Both panels in deep sleep | 4 µA typical, 12 µA maximum |
| RTC and hall sensor | ~2 µA |

Everything above is verified with a Nordic PPK2 at M1.

---

## 8. Verification

| Group | Method |
|---|---|
| FW domain logic | Host unit tests in CI |
| DSP, STO, INP | Rev A bring-up checklist |
| SUN-01 to 05 | Direct-sun A/B test at M1, with results logged in the hardware repo |
| POW | PPK2 measurements, logged in the hardware repo |
| MCU-02, 03 | RSSI at 5 m against a bare dev kit; pass if within 6 dB |
| PHY-04, 05 | Hinge cycle test on the printed prototype |
| MEC | Fit check on the printed case, then first-article inspection of the CNC parts |

---

## 9. Milestones

| Milestone | Content | Exit criteria |
|---|---|---|
| M1 Rev A | JLCPCB main board, daughterboard, hinge FPC, JLC3DP case | Bring-up passes; fork boots in spread mode; cover display shows a dithered cover with a live ULP clock; standby current measured; sunlight A/B test done; a full book read in the printed case |
| M2 Case | JLCCNC halves and inner frames (brushed, clear anodised), button caps, covers | Assembled; RF check passes; hinge holds at any angle |
| M3 Daily driver | Two weeks of real use; leather fitted | POW targets met; defects feed Rev B |

There is no separate bench milestone. Rev A is the first hardware and doubles as the bench, so it carries isolation links, test points and a logic analyser header that Rev B drops (`schematic.md` §3.8).

---

## 10. Key parts and cost

| Function | Part |
|---|---|
| MCU | ESP32-S3-WROOM-1U-N16R8 |
| Main panels | 2× GDEQ0426T82-FL01C |
| Frontlight drivers | 2× TPS61161DRVR (LCSC C324075) |
| Cover display | LS032B7DD02 |
| RTC | RV-3032-C7, the AEC-Q200 TA-QA grade (LCSC C5366550); the commercial TA-QC (C5127802) is the same part. The RV-3028-C7 has no JLCPCB stock (decided 2026-09-25) |
| Charger | BQ25180 |
| Regulator | TPS63802 |
| Cover display 5 V | TPS61099 |
| Cover display connector | Hirose FH34SRJ-10S-0.5SH |
| Fuel gauge | MAX17048 |
| SD load switch | TPS22917 |
| SD ESD | TPD4E05U06 |
| Hall sensor | DRV5032 |
| Antenna | 2.4 GHz adhesive antenna on U.FL, at most 2.33 dBi. M1 and M2: Kyocera AVX W3P35X8W04-U150D3B0A |
| Cell | 1S LiPo, ~1,500 mAh, with PCM and NTC (Rev A: Jauch LP305166JH+PCM, NTC hand-fitted) |
| Covers | M1: JLCCNC PMMA plus UV film. M2: plain consumer tempered glass, 117 × 65 and 75 × 50 mm (the window measured 2026-11-19; listed as 75 × 49) |

**Budget:** £550 to £1,000 through the JLC services, plus about £100 to £150 for a Rev B board. Confirm LS032B7DD02 pricing with DigiKey UK. Keep each import shipment under £135 so VAT is paid at checkout.

---

## 11. Risks and open questions

### Risks

| Risk | Mitigation |
|---|---|
| Sunlight fading persists | UV cover and firmware fix (§4.8), tested at M1 |
| Hinge flex fatigue | Service loop, cycle test at M1, spare FPCs in the first order |
| RF performance beside the aluminium tray, through the antenna window | U.FL antenna can be moved; RSSI check at M2 |
| Upstream CrossPoint divergence | Fixed merge cadence, HAL isolation, generic changes pushed upstream |
| Frontlight stack pushes past PHY-02 | The body is 17.2 mm nominal and 17.4 mm at worst-case panel tolerance, against 17.5 mm: 0.1 mm of margin. Hold every other layer to its budget; the reference model asserts it |
| Module height pushes past PHY-02 | Measure at M1; bare-chip design as the Rev B fallback |
| ULP and main cores contend for the SPI bus | Ownership changes only at sleep and wake transitions, covered by a test |
| Cover display draws toward its 330 µW maximum | Measure the actual module at M1; if needed, allow the clock band to be switched off to cut update energy |
| No bench build, so a Rev A fault is harder to isolate | Rev A bring-up provisions: each panel, the cover display and the SD card can be powered alone and measured through 0 Ω links; test points on the booster rails; a header on the ULP-driven lines |

### Open questions

1. Final leather supplier, chosen from samples after M3. Colour is a tan or brown goatskin in the spirit of the SX-70.
