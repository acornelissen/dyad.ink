# Diptynch Rev A: Schematic Capture Spec

**Version:** 0.1 (draft)
**Derived from:** `spec.md` v0.28
**Target:** KiCad 10, captured with kicad-forge
**Test:** `hardware/tests/golden-netlist.yaml` (§8)

This document defines every part and connection that the Rev A schematics must contain. IC pins are named by datasheet pin name, not number; pin numbers come from the symbols. Items marked **VERIFY** must be checked against the datasheet while drawing the symbol or sheet.

---

## 1. Projects and sheets

There are three KiCad projects in `diptynch-hardware/hardware/`:

| Project | Board | Layers |
|---|---|---|
| `main` | Half A main board | 4 |
| `half-b` | Half B daughterboard | 2 |
| `hinge-flex` | Hinge FPC | 1 (FPC) |

`main` sheets:

| Sheet | Contents |
|---|---|
| `power.kicad_sch` | USB-C, VBUS protection, BQ25180, TPS63802, MAX17048 |
| `mcu.kicad_sch` | ESP32-S3-WROOM-1U, EN/reset, UART pads, USB data, strapping |
| `epd_panel.kicad_sch` | Panel connector, booster and decoupling. **Shared file**, also used by `half-b` |
| `frontlight.kicad_sch` | 2× TPS61161, panel A LED connector |
| `cover_display.kicad_sch` | TPS61099 5 V boost, LS032B7DD02 connector |
| `peripherals.kicad_sch` | RV-3028, microSD, DRV5032, buttons, I²C pull-ups |
| `hinge.kicad_sch` | Hinge connector |

`half-b` sheets: `epd_panel.kicad_sch` (shared), `half_b.kicad_sch` (LED connector, buttons, battery connector, hinge connector).

---

## 2. Net naming

| Net | Meaning |
|---|---|
| `VBUS` | USB 5 V, after the TVS |
| `VBAT` | Cell positive, through the protection circuit |
| `SYS` | BQ25180 regulated system output |
| `3V3` | TPS63802 output, always on |
| `3V3_EPD_A`, `3V3_EPD_B` | Ferrite-filtered panel VCI/VDDIO supplies |
| `5V_LCD` | TPS61099 output, feeding only the cover display |
| `SD_VDD` | TPS22917 output, feeding only the microSD card |
| `GND` | Single ground; power and signal ground joined at the TPS63802 PGND |

Signal nets use the names in spec §4.9 (for example `SPI_SCLK`, `EPD_A_CS`, `FL_COOL_PWM`).

---

## 3. `main` board

### 3.1 Power (`power.kicad_sch`)

| Ref | Part | Value / package | LCSC | Notes |
|---|---|---|---|---|
| J1 | USB-C receptacle, 16-pin, USB 2.0 | Mid-mount if the stack allows | VERIFY | Sink only |
| R1, R2 | Resistor | 5.1 kΩ 1% 0402 | | CC1, CC2 to GND |
| D6 | TVS | 5 V standoff, SOD-323 | VERIFY | VBUS to GND |
| U12 | USBLC6-2SC6 | SOT-23-6 | | D+/D− ESD |
| U2 | BQ25180YBGR | DSBGA-8 | VERIFY | I²C 0x6A |
| U3 | TPS63802DLAR | VSON-10 | VERIFY | 3V3 buck-boost |
| L2 | Inductor | 0.47 µH, ≥2.5 A sat, per TPS63802 datasheet | | |
| R3, R4 | FB divider | Set VOUT = 3.3 V per TPS63802 datasheet | | VERIFY values. Senses `3V3_SRC`, never `3V3` |
| R30 | Resistor | 0 Ω 0805 | | PPK2 link (spec §4.10): `3V3_SRC` to `3V3`. Lift it and wire the PPK2 across the pads to measure the whole rail. 0805 so wires solder easily; not under the cover display |
| U4 | MAX17048G+T10 | TDFN-8 2×2 | VERIFY | I²C 0x36 |
| C* | Decoupling | Per datasheets: BQ25180 IN/SYS/BAT, TPS63802 VIN/VOUT, MAX17048 VDD | | |

Connections:

| Net | Members |
|---|---|
| `VBUS` | J1.VBUS (all), D6 cathode, U12.VBUS, U2.IN |
| `USB_DP` | J1.DP1, J1.DP2, U12 channel, U1.IO20 |
| `USB_DN` | J1.DN1, J1.DN2, U12 channel, U1.IO19 |
| `SYS` | U2.SYS, U3.VIN, U9.VIN, U10.VIN, U11.VIN |
| `VBAT` | U2.BAT, U4.CELL, U4.VDD, J6 VBAT pins |
| `BAT_NTC` | U2.TS (VERIFY TS/MR pin naming), J6.NTC |
| `3V3_SRC` | U3.VOUT, U3 output capacitors, R3 (FB divider top), R30 |
| `3V3` | R30, all 3V3 loads |
| `I2C_SDA`, `I2C_SCL` | U2, U4, U5, U1.IO38 / U1.IO39 |
| `PWR_INT` | U2./INT, U4.ALRT, R pull-up 100 kΩ to 3V3, U1.IO21 |
| U4 | CTG and QSTRT to GND |
| U3 | EN to SYS (always on); MODE per datasheet (power-save mode enabled for light load) VERIFY |

### 3.2 MCU (`mcu.kicad_sch`)

| Ref | Part | Notes |
|---|---|---|
| U1 | ESP32-S3-WROOM-1U-N16R8 | U.FL antenna connector on the module |
| R5, C1 | 10 kΩ + 1 µF | EN RC delay |
| SW4 | Tactile switch, recessed | Pinhole reset: EN to GND |
| C2, C3 | 10 µF + 100 nF | 3V3 at the module |
| TP1, TP2 | Test pads | UART0 TX (IO43), RX (IO44) |
| TP3 | Test pad | EN |
| R6 | 10 kΩ | IO0 pull-up (MENU, strap) |
| R7, R8 | 100 kΩ | IO45, IO46 pull-downs (frontlight off, straps at default) |

GPIO assignment is spec §4.9, with IO45 = `FL_COOL_PWM` and IO46 = `FL_WARM_PWM`.

### 3.3 Panel (`epd_panel.kicad_sch`, shared)

Hierarchical pins: `3V3_BST` (booster supply), `3V3_EPD` (filtered VCI/VDDIO supply), `GND`, `SPI_SCLK`, `SPI_MOSI`, `EPD_DC`, `EPD_RST`, `EPD_CS`, `EPD_BUSY`.

| Ref | Part | Value | Notes |
|---|---|---|---|
| J3 | Hirose FH34SRJ-24S-0.5SH(50), LCSC C324726 | 24-pin, 0.5 mm, top and bottom contact | Panel connector. Pin 1 placement per VERIFY 8. On `half-b` this instance is J2 |
| L1 | Inductor | 47 µH, ≥500 mA, NR3015 class | From `3V3_BST` |
| Q1 | N-MOSFET | AO3400A (or Si1308EDL) | VERIFY gate charge. Rev A: one footprint that takes either (§3.8, VERIFY 15) |
| R9 | Resistor | 1 MΩ | Q1 gate pull-down |
| R10 | Resistor | 2.2 Ω 1% | Q1 source sense to RESE |
| D1, D2, D3 | MBR0530 | SOD-123 | |
| C | 4.7 µF 50 V 0805 X7R | ×7 | C2, C3, C5, C9, C10, C11 per reference, plus L1 input |
| C | 1 µF 25 V 0603 X7R | ×3 | VCI/VDDIO, VDD, VCOM |
| C | 10 µF + 100 nF | | `3V3_EPD` local |

Panel connector pin map (datasheet §5 and §8.2):

**Checked** against the GDEQ0426T82-FL01C specification, rev 1.0 dated 2025-10-05, §5 (pin table, p. 6) and §8.2 (reference circuit, p. 11):

- The pin map below, including BS1 low for 4-wire SPI. The reference circuit labels pins 6 and 7 TSCL/TSDA; the pin table calls them NC. Both agree they stay unconnected here.
- The booster topology and every diode orientation: D3 anode on the switch node, D2 from the junction to GND, D1 anode on PREVGL.
- Seven 4.7 µF and three 1 µF capacitors, rated 25 V or more. The reference numbers them C2 to C12, which is why they clash with `mcu.kicad_sch` (VERIFY 14).
- Q1 requirements (VDS ≥ 30 V, Vgs(th) ≤ 1.5 V, Rds(on) ≤ 400 mΩ) and the 0.5 mm connector pitch.
- VGH/VGL are ±20 V (19.5 to 20.5), VSH/VSL ±15 V: the 50 V capacitor choice stands.

Not settled by that document: AO3400A gate charge (VERIFY 10). The FPC contact side is now reduced to a pin 1 rule (VERIFY 8).

| Pin | Name | Connection |
|---|---|---|
| 1, 4, 6, 7 | NC | NC |
| 2 | GDR | Q1 gate |
| 3 | RESE | Q1 source / R10 |
| 5 | VSH2 | 4.7 µF to GND |
| 8 | BS1 | GND (4-wire SPI) |
| 9 | BUSY | `EPD_BUSY` |
| 10 | RES# | `EPD_RST` |
| 11 | D/C# | `EPD_DC` |
| 12 | CS# | `EPD_CS` |
| 13 | SCL | `SPI_SCLK` |
| 14 | SDA | `SPI_MOSI` |
| 15 | VDDIO | `3V3_EPD` |
| 16 | VCI | `3V3_EPD`, 1 µF |
| 17 | VSS | GND |
| 18 | VDD | 1 µF to GND |
| 19 | VPP | NC |
| 20 | VSH1 | 4.7 µF to GND |
| 21 | VGH | `PREVGH` (D3 cathode), 4.7 µF |
| 22 | VSL | 4.7 µF to GND |
| 23 | VGL | `PREVGL` (D1 anode), 4.7 µF |
| 24 | VCOM | 1 µF to GND |

Booster topology per datasheet §8.2: L1 from `3V3_BST` to the Q1 drain (`EPD_SW`); D3 from `EPD_SW` to `PREVGH`; C3 from `EPD_SW` to the D1/D2 junction (`EPD_CP`); D2 from `EPD_CP` to GND; D1 from `PREVGL` to `EPD_CP`.

**Net names inside this sheet must be instance-neutral.** The same file is instantiated in `main` as panel A and in `half-b` as panel B, so nothing local to it can be called `EPD_A_GDR`: that name would appear on both boards. `GDR`, `RESE`, `EPD_SW`, `EPD_CP`, `PREVGH` and `PREVGL` are sheet-local and show up in the netlist path-prefixed, as `/Panel A/PREVGH`. The A/B distinction is carried by the hierarchical pins (`EPD_CS`, `EPD_BUSY`) and by `3V3_EPD_A` / `3V3_EPD_B`, whose ferrite (FB1) sits on the parent sheet rather than in here, per DSP-18.

### 3.4 Frontlight (`frontlight.kicad_sch`)

| Ref | Part | Value | Notes |
|---|---|---|---|
| U9, U10 | TPS61161DRVR | WSON-6 | LCSC C324075; U9 = cool chain, U10 = warm chain |
| L3, L4 | Inductor | 22 µH, ≥0.7 A sat | Per TI 10-LED example |
| D4, D5 | Schottky | ≥40 V, ≥0.5 A, SOD-123 | VERIFY part |
| R11, R12 | RSET | 14.0 Ω 1% 0402 | 14.3 mA |
| C | VIN 1 µF; VOUT 1 µF 50 V; COMP per datasheet | | VERIFY COMP value |
| J4 | Hirose FH34SRJ-6S-0.5SH(50), LCSC C224194 | 6-pin, 0.5 mm, top and bottom contact (FLT-08, VERIFY 7) | Panel A LEDs |

Chain connections:

| Net | Members |
|---|---|
| `FL_COOL_OUT` | D4 cathode, U9 OVP sense per datasheet, J4.1 (LED C+ A) |
| `FL_COOL_MID` | J4.2 (LED C− A), J6.21 |
| `FL_COOL_RET` | J6.22, U9.FB, R11 to GND |
| `FL_WARM_OUT` | D5 cathode, J4.5 (LED W+ A) |
| `FL_WARM_MID` | J4.6 (LED W− A), J6.23 |
| `FL_WARM_RET` | J6.24, U10.FB, R12 to GND |
| `FL_COOL_PWM` | U1.IO45, U9.CTRL, R7 |
| `FL_WARM_PWM` | U1.IO46, U10.CTRL, R8 |

J4 pins 3 and 4 are NC.

### 3.5 Cover display (`cover_display.kicad_sch`)

| Ref | Part | Value | Notes |
|---|---|---|---|
| U11 | TPS61099 (adjustable) | 5.0 V out via FB divider | VERIFY a fixed-5 V variant; Iq ~1 µA |
| L5 | Inductor | Per TPS61099 datasheet | |
| J5 | FPC, 10-pin, 0.5 mm | Hirose FH34SRJ-10S-0.5SH(50), LCSC C324723 | Top and bottom contact. Pin 1 placement per VERIFY 6 |
| C | 1 µF VDD, 1 µF VDDA, 560 pF DISP | | Per LS032 spec |
| R13 to R16 | 100 kΩ pull-downs | SCLK, SI, SCS, DISP at J5 | DSP-09 |

| LS032 pin | Connection |
|---|---|
| SCLK | `SPI_SCLK` |
| SI | `SPI_MOSI` |
| SCS | `LCD_SCS` (U1.IO11) |
| EXTCOMIN | `RTC_CLKOUT` (U5.CLKOUT) |
| DISP | `LCD_DISP` (U1.IO12) |
| EXTMODE | `5V_LCD` |
| VDD, VDDA | `5V_LCD` |
| VSS, VSSA | GND |

Pin numbers come from the LS032B7DD02 spec sheet. **VERIFY** the pin order against the connector's contact side.

### 3.6 Peripherals (`peripherals.kicad_sch`)

| Ref | Part | Notes |
|---|---|---|
| U5 | RV-3028-C7 | I²C address VERIFY (believed 0x52); VBACKUP per datasheet (no backup cell) |
| R17 | 100 kΩ | RTC INT pull-up to 3V3 |
| U6 | TPS22917DBVR | 3V3 to `SD_VDD`; ON = `SD_EN` (U1.IO3); QOD per datasheet |
| J2 | microSD, push-pull, card detect | VERIFY part |
| U7 | TPD4E05U06 | CLK, CMD, D0, D3 |
| R18, R19 | 10 kΩ | CMD, D0 pull-ups to **`SD_VDD`**, not 3V3 (STO-05) |
| R20 | 100 kΩ | SD_EN pull-down (spec §4.9) |
| R21 | 100 kΩ | Card detect pull-up to 3V3 |
| U8 | DRV5032 (SOT-23) | Variant chosen on the printed prototype (INP-03) |
| R22, R23 | 4.7 kΩ | I²C pull-ups to 3V3 |
| SW1 | MENU | Top edge, round cap; to GND, IO0 (R6 pull-up) |
| SW2, SW3 | L-PREV, L-NEXT | Outer edge; to GND, 100 kΩ pull-ups |
| R24, R25 | 33 Ω | Series on SPI_SCLK and SPI_MOSI at U1 |

| Net | Members |
|---|---|
| `RTC_INT` | U5.INT, R17, U1.IO8 |
| `RTC_CLKOUT` | U5.CLKOUT, J5.EXTCOMIN |
| `LID` | U8.OUT, U1.IO7 |
| `SD_CLK`, `SD_CMD`, `SD_D0`, `SD_D3` | J2, U7, U1.IO40 / IO41 / IO42 / IO47 |
| `SD_CD` | J2.CD, R21, U1.IO48 |
| `BTN_MENU` | SW1, R6, U1.IO0 |
| `BTN_L_PREV` | SW2, U1.IO2 |
| `BTN_L_NEXT` | SW3, U1.IO4 |

### 3.7 Hinge connector (`hinge.kicad_sch`)

J6 is a Hirose FH34SRJ-24S-0.5SH(50) (LCSC C324726), the same part as the panel connector, with its twin (J1) on `half-b`. The flex maps pin 1 to pin 1; **VERIFY** when drawing the FPC. Because the connectors take contacts on either face, what matters is that each end's pin 1 lands on its connector's pin 1 after the flex is routed through the hinge.

**Flex ends** (`hinge-flex` project), per Hirose's recommended FPC dimensions for FH34SRJ:

- Total thickness **0.3 mm** at each connector end, made up by a polyimide stiffener on the side opposite the contacts. Choose the stiffener thickness from JLCPCB's FPC options to reach 0.3 mm over the base flex; check their current stackup at order time.
- Stiffener only at the two ends. The section through the hinge stays bare flex, because it flexes on every open and close (PHY-05, ≥10,000 cycles) and a stiffener there would move the bend onto its edge.
- Contact pads and coverlay opening per the Hirose drawing, not estimated.

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | GND | 13 | EPD_DC |
| 2 | VBAT | 14 | EPD_RST |
| 3 | VBAT | 15 | EPD_B_CS |
| 4 | VBAT | 16 | EPD_B_BUSY |
| 5 | GND | 17 | BTN_SELECT |
| 6 | BAT_NTC | 18 | BTN_R_PREV |
| 7 | 3V3 | 19 | BTN_R_NEXT |
| 8 | 3V3 | 20 | GND |
| 9 | GND | 21 | FL_COOL_MID |
| 10 | SPI_SCLK | 22 | FL_COOL_RET |
| 11 | GND | 23 | FL_WARM_MID |
| 12 | SPI_MOSI | 24 | FL_WARM_RET |

- **Current:** three VBAT pins carry the charge and system current.
- **Guarding:** SCLK is guarded by GND on both sides.
- **LED voltages:** the LED chain's highest voltage (~30 V) stays on the main board; the hinge only carries the chain midpoints (~15 V) and returns (~0.2 V).

---

### 3.8 Rev A bring-up provisions

Rev A is also the bench (spec §9), so each subsystem the bench would have proven can be powered on its own, measured and probed. **Rev A only.** Rev B drops these parts, replacing each link with copper.

**Net naming.** Where a link splits a rail, the load side keeps the spec's name and the side between the regulator and the link takes `_SRC`. Loads, pull-ups and load decoupling stay on the named rail. Each regulator's own output capacitor and feedback divider stay on the `_SRC` side, so lifting a link never leaves a regulator without its capacitor or opens its control loop. A divider sensing the far side of a lifted link would see 0 V and drive the output to its limit. The same rule applies to R30 on 3V3 (§3.1).

**Per-panel supply.** On the sheet that instantiates `epd_panel`: `power.kicad_sch` on `main` (A), `half_b.kicad_sch` on `half-b` (B).

| Ref | Part | From | To | Purpose |
|---|---|---|---|---|
| R26 | 0 Ω 0402 | `3V3` | `3V3_BST_A` / `_B` | Booster input. Lift to isolate or measure the booster |
| R27 | 0 Ω 0402 | `3V3` | `3V3_EPD_A_SRC` / `_B_SRC` | VCI branch, ahead of the ferrite |
| FB1 | Ferrite, 220 Ω @ 100 MHz, 0603 | `3V3_EPD_A_SRC` / `_B_SRC` | `3V3_EPD_A` / `_B` | DSP-14 filter. On the parent sheet, not inside `epd_panel` |

`3V3_BST_x` feeds the sheet's `3V3_BST` pin and `3V3_EPD_x` its `3V3_EPD` pin. The two branches now stay separate all the way back to the rail, which makes DSP-18 explicit.

**Inside `epd_panel.kicad_sch`** (shared, so both panels get them):

| Ref | Part | Net | Notes |
|---|---|---|---|
| TP4 | Test pad | `EPD_SW` | Booster switch node. Pulses to about 20 V: scope only, no clip leads |
| TP5 | Test pad | `PREVGH` | About +20 V |
| TP6 | Test pad | `PREVGL` | About −20 V |
| Q1 | Dual footprint | | Takes AO3400A (SOT-23) or Si1308EDL (SC-70), so an unproven MOSFET does not cost a respin. VERIFY 15 |

**`main` only:**

| Ref | Part | From | To | Purpose |
|---|---|---|---|---|
| R28 | 0 Ω 0402 | `5V_LCD_SRC` (U11 VOUT) | `5V_LCD` | Cover display supply |
| R29 | 0 Ω 0402 | `SD_VDD_SRC` (U6 VOUT) | `SD_VDD` | microSD supply |
| J7 | 4-pad row, 1.27 mm, not fitted by JLCPCB | pads: `SPI_SCLK`, `SPI_MOSI`, `LCD_SCS`, GND | | Logic analyser on the ULP-driven lines, fitted by hand for bring-up |

J7 has four pads rather than the two first proposed: clock and data can't be decoded without the chip select and a ground reference. It sits on the bus side of R24/R25, so it sees what the displays see.

**Placement.** Any link under the cover display footprint must be 0402, to stay within the 1 mm height limit (spec §3.3). Test pads are flat.

## 4. `half-b` board

| Ref | Part | Notes |
|---|---|---|
| J1 | Hirose FH34SRJ-24S-0.5SH(50), LCSC C324726 | Hinge, pinout as §3.7 |
| (sheet) | `epd_panel.kicad_sch` | Instance with `EPD_CS` = `EPD_B_CS`, `EPD_BUSY` = `EPD_B_BUSY` |
| J3 | Hirose FH34SRJ-6S-0.5SH(50), LCSC C224194 | Panel B LEDs, as J4 on main |
| J4 | JST SH 3-pin | Battery: VBAT, NTC, GND |
| SW1 | SELECT | Top edge, round cap; to GND, 100 kΩ pull-up to 3V3 |
| SW2, SW3 | R-PREV, R-NEXT | Outer edge; to GND, 100 kΩ pull-ups to 3V3 |
| C | 10 µF + 100 nF | 3V3 at the hinge connector |
| R26, R27, FB1 | Per-panel supply links and ferrite | Rev A provisions, §3.8 |

| Net | Members |
|---|---|
| `FL_COOL_MID` | J1.21, J3.1 (LED C+ B) |
| `FL_COOL_RET` | J1.22, J3.2 (LED C− B) |
| `FL_WARM_MID` | J1.23, J3.5 (LED W+ B) |
| `FL_WARM_RET` | J1.24, J3.6 (LED W− B) |

---

## 5. ERC and design rules

- **ERC is clean,** with power flags only where a net is genuinely driven from off-sheet or off-board.
- **No net is left floating on the LS032 inputs** (DSP-09).
- **The IO0, IO3, IO45 and IO46 strapping pins** each have their external resistor on the schematic.
- **Voltage-rated parts:** every net above 16 V (`PREVGH`, `PREVGL`, VSH/VSL, `FL_*_OUT`) uses 50 V-rated capacitors and is marked with a net class for layout clearance.

---

## 6. Open VERIFY list

1. The BQ25180 pin naming for TS/MR, and the recommended TS bias for a 10 kΩ NTC.
2. The TPS63802 feedback resistors for 3.3 V, and the MODE pin setting.
3. The TPS61099 variant (fixed 5 V or adjustable) and its inductor.
4. The TPS61161 COMP capacitor, and a Schottky part rated 40 V or more.
5. The RV-3028 I²C address, CLKOUT drive type, and VBACKUP handling with no backup cell.
6. The LS032 FPC pin order. The spec already names Hirose FH34SRJ-10S-0.5SH. Hirose FH34SRJ connectors have contacts on top **and** bottom (Hirose FH34 catalogue, Aug 2026), so the connector works whichever way the FPC arrives. Still open: pin 1 mapping from the fold, checked in layout against LD-2023X13.
7. **Resolved 2026-09-24:** 6 contacts at 0.5 mm pitch, pinout 1 C+, 2 C−, 3 NC, 4 NC, 5 W+, 6 W−, pin 1 nearest the panel's left edge in the front view. Source: drawing dated 2025-09-25, with the same pinout in Good Display's CV0426 frontlight test adapter schematic. Recommended connector: FH34SRJ-6S-0.5SH(50), which has contacts on both sides. Still check each panel's pinout with a diode test before first power (bead `dip-uiz`).
8. **Reduced 2026-09-24.** Hirose FH34SRJ connectors have contacts on top **and** bottom (Hirose FH34 catalogue, Aug 2026), so the connector works whichever way the FPC arrives. What still matters is **which connector pin receives FPC pin 1**: flipping the FPC mirrors the order. That is set by how the FPC folds and where the connector sits, so it becomes a layout check against the reference model rather than a part choice. The drawing shows the panel FPC's contacts on its front face and the stiffener on the back, with pin 1 on the left seen from the display face. If the FPC folds 180° behind the panel, pin 1 stays on the left as seen from the display side, so J3's pin 1 goes on that side. Confirm on the 3D model before layout sign-off, and with a continuity check on a real panel. Recommended connector: FH34SRJ-24S-0.5SH(50).
9. USB-C and microSD part numbers with JLCPCB stock.
10. The AO3400A's gate charge against the SSD1677 GDR drive.
11. That the BQ25180's `/INT` and the MAX17048's `ALRT` are both open-drain. `PWR_INT` wired-ORs them under one 100 kΩ pull-up (§3.1), which is only safe if neither can drive the net high.
12. The designators for the button pull-ups. §3.6 and §4 both say "100 kΩ pull-ups" without naming refs, so the golden netlist cannot assert them. Assign them when drawing the sheet and add them to the test in the same commit.
13. The tactile switch symbol's pin count. The golden netlist asserts `SW*:1` only; if the part is the usual 4-pin SMD tactile rather than a 2-pin symbol, the ground side needs its real pin numbers before it can be asserted.
14. The capacitor designators on the `epd_panel` sheet. §3.3 lists "C2, C3, C5, C9, C10, C11 per reference", which are the Good Display reference design's numbers, and C2/C3 are already taken by `mcu.kicad_sch` in the same project. Assign real refs when drawing the sheet, then assert the flying cap on `EPD_SW`/`EPD_CP` in the golden netlist.
15. That AO3400A (SOT-23) and Si1308EDL (SC-70) share a pin order, gate, source and drain, before drawing one Q1 footprint for both. If they don't, fit two footprints and populate one.
16. The current rating of the 0 Ω links. R26 carries booster peaks of up to 500 mA (DSP-18); R30 carries the whole 3V3 rail, WiFi bursts plus two booster peaks at once. Confirm each chosen part's jumper rating, or go up a size where the height limit allows.

---

## 7. Capture order

1. **Write the golden netlist first** (done, §8), and run it against an empty project to see it fail.
2. **Capture `epd_panel`,** because it's shared and can be checked against the Good Display reference circuit on the DESPI-C02.
3. **Capture `power`, then `mcu`.**
4. **Capture `peripherals`, `cover_display`, `frontlight`, then `hinge`.**
5. **Capture the `half-b` board.**
6. **Finish:** ERC clean, the golden netlist passes, then a rough placement check (spec §3.3).

---

## 8. Golden netlist test

`hardware/tests/golden-netlist.yaml` lists every required net and its member pins, per board. It's the executable version of this document.

It is checked by **SCH-GOLDEN**, a gate in kicad-forge. The gate exports the netlist itself, so nothing here shells out to `kicad-cli sch export netlist`. Run it through `scripts/check.sh`, or directly:

```sh
forge gate --stage sch --repo . --sch hardware/main/main.kicad_sch
```

What it asserts:

1. Every golden net exists and contains **at least** the listed members. A net with some of its members is reported **partial**, not failed, so a half-captured board can still go green. Nearly every net here spans sheets, so per-sheet capture would otherwise have nothing to turn green until the last sheet landed.
2. **No member sits on a net it isn't listed for.** This is the short and mis-wire check, and it fails during capture, not only at the end.
3. Pins in `no_connect` are genuinely unconnected.
4. `forge gate --stage fab` demands every net **complete**. That is the gate before ordering; capture-stage runs do not.

Members are `REF:PIN`, matched against the pin number first and then the pin name. Net names match exactly, or on the last path segment for nets local to a hierarchical sheet.
