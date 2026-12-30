# dyad.ink Rev B: Schematic Capture Spec

**Version:** 0.2 (Rev B, routed and quoted)
**Product requirements:** [spec.md](spec.md)
**Target:** KiCad 10, captured with kicad-forge
**Test:** `hardware/tests/golden-netlist.yaml` (§8)

This document defines Rev B’s parts and connections. The [board review](rev-b-order.md) covers routing, fabrication exceptions and physical checks. Use the `rev-a.2` tag for the assembled Rev A hardware. Section 0 lists changes between revisions. IC pin names follow the datasheet and pin numbers come from the symbols. VERIFY entries record evidence and outstanding checks.

---

## 0. Rev B changes

| Change | Where | Bead |
|---|---|---|
| Hinge connector to 30 ways with the pin map in §3.7; the tab-lock FH34D-30S-0.5SH(50) in place of the FH34SRJ-30S | §3.7, §4 | dip-lly.7, dip-lly.25 |
| Panel B gets its own reset: `EPD_B_RST` on IO48 crosses the hinge in place of the shared `EPD_RST`, which becomes `EPD_A_RST` and stays on `main` | §3.3, §3.6, §3.7 | dip-7cg.38, dip-lly.13 |
| Card detect dropped: R21 and `SD_CD` go, J2's CD pads stay unconnected | §3.6 | dip-lly.13 |
| Battery connector J4 to 4 pins, Megastar ZX-SH1.0-4PWT: the NTC gets its own contact, tied to GND at U2 only; half-b's NT1 goes | §4 | dip-lly.6, dip-clc |
| USB-C J1 to SHOU HAN TYPE-C 16PFS 2JCB0.8-H7.45, with a 2.65 mm projection that needs a relieved case wall | §3.1 | dip-lly.8 |
| No RTC backup, as on Rev A: R32 stays. The land for a supercap, C38, is there but not fitted | §3.6 | dip-60s |
| R16 (DISP pull-down) to 470 kΩ | §3.5 | dip-lly.10 |
| Bring-up provisions go: R26 to R30 become copper, TP4 and J7 go, Q1 takes one footprint. TP5 and TP6 stay for debugging (Albert, 2026-12-30). A never-fitted pogo pad row J8 (GND, 3V3, TXD0, RXD0, EN, IO0) replaces TP1 to TP3 | §3.2, §3.8 | dip-3oz |
| Vias 0.45/0.3 mm everywhere, fiducials, an edge keep-out and the plane layers declared (layout, not schematic) | §5 | dip-lly.16 |

Not changed by Rev B: the 300 mA charge limit is lifted only by firmware once the NTC has its own contact (spec PWR-02, about 500 mA, dip-lly.15); the battery path's copper is sized last, from Rev A's measurements (dip-lly.14, dip-clc).

---

## 1. Projects and sheets

There are four KiCad projects in `dyad.ink/hardware/`:

| Project | Board | Layers |
|---|---|---|
| `main` | Half A main board | 4 |
| `half-b` | Half B daughterboard | 4 |
| `hinge-flex` | Hinge FPC | 1 (FPC) |
| `antenna-relay` | M2 antenna relay, two U.FL (§3.10) | 2 |

`main` sheets:

| Sheet | Contents |
|---|---|
| `power.kicad_sch` | USB-C, VBUS protection, BQ25180, TPS63802, MAX17048 |
| `mcu.kicad_sch` | ESP32-S3-WROOM-1U, EN/reset, UART pads, USB data, strapping |
| `epd_panel.kicad_sch` | Panel connector, booster and decoupling. Generated from `hardware/circuits/epd_panel.py`, which both boards call |
| `frontlight.kicad_sch` | 2× TPS61161, panel A LED connector |
| `cover_display.kicad_sch` | TPS61099 5 V boost, LS032B7DD02 connector |
| `peripherals.kicad_sch` | RV-3032, microSD, DRV5032, buttons, I²C pull-ups |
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
| J1 | SHOU HAN TYPE-C 16PFS 2JCB0.8-H7.45 | 16-pin USB 2.0, mid-mount for a 0.8 mm board | C3020051 | **Rev B** (Albert, 2026-12-11, dip-lly.8): its face stands 2.65 mm past the board edge. The [Rev B shell](rev-b-fdm.md) recesses the socket 3.05 mm from the bottom edge and relieves the opening for the plug overmould. Verify seating on hardware. Same family as Rev A's C2906289 (TYPE-C 16P CB0.8 073); pin names, the board notch and the face's reach are VERIFY 26. *Rev A:* Sink only. 2.36 mm above the PCB, inside the 3.2 mm budget (top-mount parts are 3.26 mm). Needs a 9.24 mm notch in the board edge; 4 plated shell slots, tied to GND; SBU1/SBU2 unconnected. Decided 2026-09-25 |
| R1, R2 | Resistor | 5.1 kΩ 1% 0402 | C25905 | CC1, CC2 to GND |
| D6 | MCC ESD5V0D3-TP | 5 V standoff, SOD-323 | C668924 | VBUS to GND. VBR 6.2 V min, so it stays off below the BQ25180's 5.5 to 5.9 V OVP; clamps 9.8 V at 5 A, 15.5 V at 15 A, under IN's 25 V abs max. Decided 2026-09-25 |
| U12 | USBLC6-2SC6 | SOT-23-6 | C7519 | D+/D− ESD. Pins 1 and 6 are I/O1, 3 and 4 are I/O2, paired flow-through (ST pinout); each data line passes both pins of its pair. UMW C2687116 is a pin-compatible second source |
| U2 | BQ25180YBGR | DSBGA-8 | C3682423 | I²C 0x6A (confirmed, TI SLUSE99C §8.4). Balls: A1 /INT, A2 IN, B1 SCL, B2 SYS, C1 SDA, C2 BAT, D1 TS/MR, D2 GND, matching the easyeda symbol. **Firmware:** never set SYS_REG_CTRL to pass-through (0b111): SYS would follow VIN up to the 5.9 V OVP limit, past U3's 5.5 V recommended VIN. The fixed settings stop at 4.9 V; the reset default is 4.5 V |
| U3 | TPS63802DLAR | VSON-10 | C2845237 | 3V3 buck-boost. Pins (TI SLVSEU9D Table 7-1): 1 EN, 2 MODE, 3 AGND, 4 FB, 5 PG, 6 VOUT, 7 L2, 8 GND, 9 L1, 10 VIN; no exposed pad. 10 µF in (C7), 22 µF out (C8; ≥7 µF effective above 2.3 V) |
| L2 | Murata DFE201612E-R47M | 0.47 µH, 5.5 A saturation, 2.0 × 1.6 × 1.2 mm | C668312 | Between U3.L1 and U3.L2. Listed in TI Table 10-2. Eq. 2 at 1.5 A load (two panel boosters and WiFi, DSP-18) from 3.0 V gives about 2.0 A peak, 2.45 A with TI's 20 % margin |
| R3, R4 | FB divider | R3 511 kΩ (`3V3` to FB), R4 91 kΩ (FB to GND), 1 % 0402: 3.308 V nominal, TI Table 10-5. VFB 500 mV; R4 must stay under 100 kΩ | C64042, C4147 | **Rev B:** R30 is copper, so `3V3_SRC` and `3V3` are one net and the divider senses `3V3` |
| U4 | MAX17048G+T10 | TDFN-8 2×2 | C2682616 | I²C 0x36 (confirmed, Maxim 19-6171 Rev 7). Pins: 1 CTG, 2 CELL, 3 VDD, 4 GND, 5 ALRT, 6 QSTRT, 7 SCL, 8 SDA, 9 EP to GND. 0.1 µF on VDD (C9) |
| NT1 | Net tie | 2-pin, 0.5 mm SMD pad | | `BAT_NTC_RET` to GND at U2's GND ball (PWR-07, §3.9) |
| TP7 to TP10, TP14 to TP16 | Test pads | | | `VBUS`, `VBAT`, `SYS`, `3V3`, GND, `I2C_SDA`, `I2C_SCL` (§3.9) |
| R33 | Resistor | 10 kΩ 0402 | | `PWR_INT` pull-up to 3V3. TI allows 1 to 20 kΩ on /INT, so the earlier 100 kΩ was out of range. Costs 330 µA only while ALRT is latched low, until firmware clears it |
| C4 to C9 | Decoupling | C4 4.7 µF 16 V 0603 X5R (U2 IN, ≥1 µF after DC bias, TI Table 9-2); C5 10 µF 25 V (U2 SYS); C6 4.7 µF 16 V 0603 X5R (U2 BAT); C7 10 µF 25 V (U3 VIN); C8 22 µF 25 V 0805 (U3 VOUT); C9 100 nF (U4 VDD) | C19666, C596327, C19666, C596327, C45783, C307331 | Effective capacitance under DC bias checked, VERIFY 19 |

Connections:

| Net | Members |
|---|---|
| `VBUS` | J1.VBUS (all), D6 cathode, U12.VBUS, U2.IN |
| `USB_DP` | J1.DP1, J1.DP2, U12 channel, U1.IO20 |
| `USB_DN` | J1.DN1, J1.DN2, U12 channel, U1.IO19 |
| `SYS` | U2.SYS, U3.VIN, U9.VIN, U10.VIN, U11.VIN |
| `VBAT` | U2.BAT, U4.CELL, U4.VDD, J6 VBAT pins (five, §3.7) |
| `BAT_NTC` | U2.TS/MR (ball D1), J6.NTC. No bias network: an internal 38 µA source biases the pin and the NTC goes straight to GND. TS/MR is also the BQ25180's pushbutton input, so a shorted NTC line held below 90 mV for 5 to 20 s puts the charger into ship mode. See the NTC ground note below |
| `3V3` | U3.VOUT, U3 output capacitors, R3 (FB divider top), all 3V3 loads. **Rev B:** R30 and `3V3_SRC` are gone (§3.8) |
| `I2C_SDA`, `I2C_SCL` | U2, U4, U5, U1.IO38 / U1.IO39 |
| `PWR_INT` | U2./INT, U4.ALRT, R33, U1.IO21. Both outputs are open-drain, so the wired-OR is safe. The BQ25180's /INT is a 128 µs low pulse, not a level; the MAX17048's ALRT is latched |
| U4 | CTG and QSTRT to GND |
| U3 | EN to SYS (always on; neither EN nor MODE may float). MODE to GND for automatic PFM/PWM power save. PG unconnected |

**NTC ground.** TI requires the NTC's ground to be Kelvin-connected to the BQ25180's GND (§9.2.2.2), because the charger reads a few hundred millivolts across it: 0.185 V is the 45 °C warm threshold and 0.115 V the 60 °C hot one. Here the NTC sits in the pack in Half B, and its return shares the hinge GND conductors that carry charge current. At 750 mA, tens of milliohms of flex and connector put tens of millivolts on the reading. That offset makes a hot cell read cooler, so charging could continue past 60 °C. **Resolved (PWR-07):** the NTC gets its own return across the hinge (§3.7).

### 3.2 MCU (`mcu.kicad_sch`)

| Ref | Part | Notes |
|---|---|---|
| U1 | ESP32-S3-WROOM-1U-N16R8 | U.FL antenna connector on the module |
| R5, C1 | 10 kΩ + 1 µF | EN RC delay |
| SW4 | Panasonic EVQP7J01P, LCSC C2828254 | Pinhole reset: EN to GND. Side-actuated, 1.35 mm tall, 1.6 N, pressed through the bottom edge; the knob stands 0.65 mm proud of the body. Pins 1/1' and 2/2' are joined inside, and all four are wired. Decided 2026-09-25 |
| C2, C3 | 10 µF + 100 nF | 3V3 at the module |
| J8 | 6-pad row, 1.27 mm, plated holes, never fitted | **Rev B** (dip-3oz): GND, 3V3, `UART0_TX` (TXD0), `UART0_RX` (RXD0), EN, `BTN_MENU` (IO0), in that order, beside the module and clear of the cover display. The silkscreen names each pad (GND, 3V3, TX, RX, EN, IO0; TX is the board's output). A pogo clip gives logs and UART flashing when USB-Serial-JTAG goes silent (dip-2hi.10, dip-7cg.74) and in mass-storage mode (MCU-04); the IDF console is already UART0. Replaces Rev A's TP1 to TP3 |
| R6 | 10 kΩ | IO0 pull-up (MENU, strap) |
| R7, R8 | 100 kΩ | IO45, IO46 pull-downs (frontlight off, straps at default) |

GPIO assignment is spec §4.9, with IO45 = `FL_COOL_PWM` and IO46 = `FL_WARM_PWM`.

Checked against Espressif's WROOM-1/1U datasheet Table 3-1 on 2026-09-25 (LCSC C3013946, easyeda2kicad symbol and footprint):

- The module names UART0's pins `TXD0` (pin 37) and `RXD0` (pin 36), not IO43/IO44; the nets are `UART0_TX` and `UART0_RX`.
- IO35 to IO37 (pins 28 to 30) belong to the N16R8's octal PSRAM and stay unconnected.
- GND is pins 1, 40 and the EPAD (41), so the golden netlist lists them by number.
- `GND` and `3V3` each carry a PWR_FLAG: 3V3 reaches its loads through the R30 link, so no power output drives it.
- R24/R25 (§3.6) are captured here, beside the module.

### 3.3 Panel (`epd_panel.kicad_sch`, shared)

Hierarchical pins: `3V3_BST` (booster supply), `3V3_EPD` (filtered VCI/VDDIO supply), `GND`, `SPI_SCLK`, `SPI_MOSI`, `EPD_DC`, `EPD_RST`, `EPD_CS`, `EPD_BUSY`. **Rev B:** `EPD_RST` joins `EPD_A_RST` on `main` and `EPD_B_RST` on `half-b`, as `EPD_CS` and `EPD_BUSY` already do, so each panel resets on its own (dip-7cg.38: with a shared RST, panel A's begin reset panel B mid-refresh, and panel B could not leave deep sleep on its own).

| Ref | Part | Value | Notes |
|---|---|---|---|
| J3 | Hirose FH34SRJ-24S-0.5SH(50), LCSC C324726 | 24-pin, 0.5 mm, top and bottom contact | Panel connector. Pin 1 placement per VERIFY 8. On `half-b` this instance is J2 |
| L1 | Sunlord SWPA3015S470MT (C83435) | 47 µH ±20 %, 0.35 A saturation, 1.625 Ω max, 3.0 × 3.0 × 1.5 mm | From `3V3_BST` |
| Q1 | N-MOSFET | Si1308EDL-T1-GE3, LCSC C469327 | Good Display's reference part, decided for Rev A 2026-09-24. **Rev B:** a plain SC-70 land (KiCad `Package_TO_SOT_SMD:SOT-323_SC-70`); Rev A's dual SOT-23/SC-70 land goes (§3.8) |
| R9 | Resistor | 1 MΩ | Q1 gate pull-down |
| R10 | Resistor | 2.2 Ω 1% | Q1 source sense to RESE |
| D1, D2, D3 | MBR0530 | SOD-123 | |
| C | 4.7 µF 50 V 0805 X7R | ×7 | C2, C3, C5, C9, C10, C11 per reference, plus L1 input |
| C | 1 µF 25 V 0603 X7R | ×3 | VCI/VDDIO, VDD, VCOM |
| C | 10 µF + 100 nF | | `3V3_EPD` local |

Panel connector pin map (datasheet §5 and §8.2):

**Checked** against the GDEQ0426T82-FL01C specification, rev 1.0 dated 2025-10-05, §5 (pin table, p. 6) and §8.2 (reference circuit, p. 11):

- The pin map below, including BS1 low for 4-wire SPI. The reference circuit labels pins 6 and 7 TSCL/TSDA; the pin table calls them NC. Both agree they stay unconnected here, and Good Display confirmed pins 6 and 7 can be left unconnected (2026-10-08).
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
| 10 | RES# | `EPD_RST` (sheet pin; `EPD_A_RST` or `EPD_B_RST`); **Rev B:** R37 100 kΩ (C25741) to the sheet's VCI branch holds it high while the MCU's pin floats: panel B's is IO48, which has no RTC hold through deep sleep (review 2026-12-14) |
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
| U9, U10 | TPS61161DRVR | WSON-6 | LCSC C324075; U9 = cool chain, U10 = warm chain. Pins (TI SLVS791E): 1 FB, 2 COMP, 3 GND, 4 SW, 5 CTRL, 6 VIN, thermal pad GND. OVP 37 to 39 V, sensed on SW; there is no OVP pin |
| L3, L4 | Sunlord SWPA5020S220MT, C96915 | 22 µH, 1.15 A sat, 5 × 5 × 2.0 mm | Saturates above the TPS61161's 0.84 A maximum switch limit; TI's example part (VLCF5020T, 0.75 A) does not. Strip only, not under the cover display |
| D4, D5 | MBR0540 | 40 V, 0.5 A, SOD-123, LCSC C77337 | One of TI's two named diodes for this part. Its 40 V rating sits just above OVP's 39 V maximum; that is TI's own pairing |
| R11, R12 | RSET | 14.0 Ω 1% 0402, C423238 | 14.3 mA |
| C22 to C27 | Per chain (C22 to C24 cool, C25 to C27 warm): VIN 4.7 µF 16 V 0603, Samsung CL10A475KO8NNNC, C19666 (**Rev B**, review 2026-12-14: the 1 µF 25 V C106858 kept about 0.9 µF at 4.2 V, under TI SLVS791E §6.3's 1 µF minimum; this one keeps 2.35 µF at 5 V, VERIFY 19); VOUT 1 µF 50 V 0805 X7R, Samsung CL21B105KBFNNNE, C28323 (TI's example part is GRM21BR71H105K; DC bias at 30 V takes it toward the 0.47 µF minimum); COMP 220 nF 16 V X7R 0402, C16772 | | |
| J4 | Hirose FH34SRJ-6S-0.5SH(50), LCSC C224194 | 6-pin, 0.5 mm, top and bottom contact (FLT-08, VERIFY 7) | Panel A LEDs |

Chain connections:

| Net | Members |
|---|---|
| `FL_COOL_SW` | U9.SW, L3, D4 anode |
| `FL_COOL_OUT` | D4 cathode, U9 output capacitor, J4.1 (LED C+ A) |
| `FL_COOL_MID` | J4.2 (LED C− A), J6.28 |
| `FL_COOL_RET` | J6.27, U9.FB, R11 to GND |
| `FL_WARM_SW` | U10.SW, L4, D5 anode |
| `FL_WARM_OUT` | D5 cathode, U10 output capacitor, J4.5 (LED W+ A) |
| `FL_WARM_MID` | J4.6 (LED W− A), J6.29 |
| `FL_WARM_RET` | J6.30, U10.FB, R12 to GND |
| `FL_COOL_PWM` | U1.IO45, U9.CTRL, R7 |
| `FL_WARM_PWM` | U1.IO46, U10.CTRL, R8 |

J6 pins are Rev B's (§3.7); Rev A's were 21 to 24.

J4 pins 3 and 4 are NC.

### 3.5 Cover display (`cover_display.kicad_sch`)

| Ref | Part | Value | Notes |
|---|---|---|---|
| U11 | TPS610997YFFR, DSBGA-6, LCSC C2072359 | Fixed 5.0 V | Decided 2026-09-24. FB to GND, as the fixed version requires. EN to SYS: no GPIO is free to switch it (§4.9 is full), so FW-09's "remove 5 V" step is the BQ25180 entering ship mode, which drops SYS. That also meets TI's rule that EN stays low for ≥400 µs on any off-on cycle. Iq 0.4 µA typ into VIN plus 0.6 µA into VOUT |
| L5 | TDK VLS201610CX-2R2M-1, C2041554 | 2.2 µH, 1.31 A sat, 2.0 × 1.6 × 1.0 mm | Covers the TPS610997's 1.25 A maximum current limit. TI lists the family for VOUT above 3 V. |
| C28 | U11 input | 10 µF 25 V | SYS to GND |
| C29, C30 | Murata GRM188R60J106ME84J, C3836354 | Two 10 µF 6.3 V 0603 in parallel | **Rev B** U11 output to GND. The 0.8 mm bodies fit the 1.0 mm space under the display (spec §3.3). Rev A's 0805 bodies stood 1.25 mm high. Check capacitance at 5 V (VERIFY 19). |
| J5 | FPC, 10-pin, 0.5 mm | Hirose FH34SRJ-10S-0.5SH(50), LCSC C324723 | Top and bottom contact. Pin 1 placement per VERIFY 6 |
| C31, C32, C33 | 1 µF VDD, 1 µF VDDA, 560 pF DISP (C107029) | | Confirmed, LD-29205C Figure 10-1: 560 pF is Sharp's recommended minimum. DISP rise time is VERIFY 20 |
| R13 to R16 | 100 kΩ pull-downs; **Rev B:** R16 470 kΩ, UNI-ROYAL 0402WGF4703TCE, LCSC C25790 (the 100 kΩ's family; 1.0M in stock 2026-12-11) | SCLK, SI, SCS, DISP at J5 | DSP-09. **Rev B:** R16 to 470 kΩ (decided 2026-12-02, VERIFY 23). Firmware holds DISP high through deep sleep while the cover shows an image, so R16 draws 3.3 V / 100 kΩ = 33 µA all through standby, about 45 % of POW-01's 75 µA; 470 kΩ draws 7 µA (firmware review, 2026-11-05, dip-7cg.59) |

| LS032 pin | Connection |
|---|---|
| SCLK | `SPI_SCLK` |
| SI | `SPI_MOSI` |
| SCS | `LCD_SCS` (U1.IO11) |
| EXTCOMIN | `LCD_EXTCOMIN`: U5.CLKOUT through U13, a Nexperia 74LVC1G17GM Schmitt buffer from 3V3 (C548294, SOT886, 0.5 mm tall), with C39 100 nF at its VCC and R38 (0 Ω, unfitted) round it (**Rev B**, VERIFY 5) |
| DISP | `LCD_DISP` (U1.IO12) |
| EXTMODE | `5V_LCD` |
| VDD, VDDA | `5V_LCD` |
| VSS, VSSA | GND |

FPC pin order, from Sharp LD-29205C Table 4-1, with the same table in LD-27Z55A: 1 SCLK, 2 SI, 3 SCS, 4 EXTCOMIN, 5 DISP, 6 VDDA, 7 VDD, 8 EXTMODE, 9 VSS, 10 VSSA. LD-29205C's Table 4-2 numbers some pins differently and looks like an error in that table; use Table 4-1. The spec cites LD-2023X13 (Sharp, 1 November 2023), on DigiKey's LS032B7DD02 page: its Table 4-1 gives the same order, EXTCOMIN is an input with no pull that must not float, and VIL is VSS to VSS + 0.15 V (Table 6-1-1). RV-3032 CLKOUT is push-pull with VOL ≤ 0.1 VDD at 1 mA (app manual Rev 1.3, §7.2), so into a CMOS input it sits far below that; scope it at bring-up. The golden netlist assumes FPC pin *n* lands on J5 pin *n*; if the fold mirrors it (VERIFY 6), every J5 entry mirrors too.

Logic levels: VIH 2.7 V minimum, VIL at most VSS + 0.15 V, for SCLK, SI, SCS, DISP and EXTCOMIN. EXTCOMIN needs 1 to 10 Hz with edges of 50 ns or less. The RV-3032's CLKOUT guarantees VOL only to 0.1 VDD (0.33 V) at 1 mA, and its edges are 60 ns typical, 100 ns maximum into 15 pF (app manual Rev 1.3 §7.2), against Sharp's 50 ns. Into this CMOS input VOL will sit far lower, but neither figure is guaranteed, so measure both at bring-up (VERIFY 5).

### 3.6 Peripherals (`peripherals.kicad_sch`)

| Ref | Part | Notes |
|---|---|---|
| U5 | RV-3032-C7, LCSC C5366550 (TA-QA; Rev A C5127802, TA-QC, VERIFY 28) | Replaces the RV-3028-C7, which JLCPCB does not stock (decided 2026-09-25). I²C 0x51 (app manual Rev 1.3 §6). CLKOUT push-pull, factory default 32.768 kHz enabled (§3.20.3). INT open-drain. Firmware sets 1 Hz with EEPROM Clkout 2 (C3h) OS = 0, FD = 11, written as one EEPROM byte with EECMD = 21h under EERD = 1 (§4.6.5), only when it differs. *Changed 2026-10-29:* EECMD = 11h (§4.6.3) would also copy back the factory TREF and the password bytes. 100 nF (C37) at VDD (§8.1) |
| R31 | 10 kΩ | U5 EVI to GND. EVI must not float, nor be tied to VBACKUP (app manual §2.2) |
| R32 | 10 kΩ, C25744 | U5 VBACKUP to GND, under pin 1. There is no backup source, and the pin must not float (app manual Rev 1.3 §4.2.1, §8.1). As on Rev A. **Decided 2026-12-29** (Albert, dip-60s): the clock stops when the cell is flat or unplugged and must be set again. Firmware leaves the switchover and the trickle charger off (BSM = 00, TCM = 00, the defaults) |
| C38 | Not fitted. Land for a Seiko CPH3225A supercap, 11 mF, 3.3 V, 3.2 × 2.5 × 0.9 mm | JLCPCB cancelled its pre-order on 2026-12-29 because it cannot assemble the part; no other fits the 1.0 mm under the cover display (dip-60s). To fit one by hand, take R32 off first, or it drains the supercap in minutes, and set BSM = 01, TCM = 01, TCR 12 kΩ (§4.2, §4.3; VERIFY 27). It would then hold about 32 h typical, 7 h at 750 nA, leakage ignored. BSM must be 00 or 11 for any EEPROM access, so drop it, write, restore |
| R17 | 100 kΩ | RTC INT pull-up to 3V3 |
| U6 | TPS22917DBVR, LCSC C2681320 | 3V3 to `SD_VDD_SRC`; ON = `SD_EN` (U1.IO3). QOD on VOUT for the internal 150 Ω discharge; CT open for the fastest turn-on (TI SLVSDW8B). C34 1 µF at VIN |
| J2 | Molex 104031-0811, LCSC C585350 | Push-pull, 1.42 mm (decided 2026-09-25). Card-detect switch normally open (pads 11 `CD`, 12 `CD_COM`); **Rev B:** both unconnected, since R21's pull-up drew 33 µA in standby with a card in and firmware never read it (dip-lly.13). Shell pads 9, 10, 13, 14 to GND; DAT1, DAT2 unconnected. C35 1 µF at VDD. The card stands 4 mm proud of the socket. It enters over the tail row about 0.62 mm above the board (Molex SD-104031-001), so nothing may sit in front of the socket: J2's footprint carries an 11.2 mm "card path" rule area that refuses footprints, and C35 and TP13 sit behind the socket on SD_VDD (moved 2026-10-17, dip-aqb, after C35 was found in the path) |
| U7 | TPD4E05U06DQAR, LCSC C138714 | CLK, CMD, D0, D3 on channels 1, 2, 4, 5; NC pads 6, 7, 9, 10 for straight-through routing |
| R18, R19 | 10 kΩ | CMD, D0 pull-ups to **`SD_VDD`**, not 3V3 (STO-05) |
| R20 | 100 kΩ | SD_EN pull-down (spec §4.9) |
| U8 | DRV5032FA (SOT-23), LCSC C140921 | Omnipolar 4.8 mT, 20 Hz, push-pull; the variant is chosen on the printed prototype (INP-03), and every SOT-23 variant shares the pinout. C36 100 nF at VCC. R34 10 kΩ pull-up on `LID`, not fitted, for an open-drain variant. An open-drain variant (FC, AJ, ZE) holds `LID` low whenever the lid is shut, so a fitted R34 must be 1 MΩ or more: 10 kΩ would draw 330 µA. Push-pull spares for the prototype: FB (5 Hz) and DU (unipolar, south pole only). For Rev A CNC A-06 use a Ø5 × 3 mm N52 wake magnet. Its estimated field at the 10.43 mm gap is 7.63 mT. Verify sleep and wake on the assembly. Original trigger magnet (decided 2026-09-30): a 5×2 mm N52 disc behind Half B's panel, since U8 sits inside the panel outline. At the 7.5 to 8.3 mm closed gap it gives 10 to 13 mT on axis, 2.2 to 2.8 × BOP max, and 1.2 to 1.4 mT 10 mm further open, below BOP min (DRV5032 datasheet SLVSDC7H, Eq. 2, Br 1.43 T) |
| R22, R23 | 4.7 kΩ, C25900 | I²C pull-ups to 3V3 |
| SW1 | MENU, Panasonic EVQP7A01P (C79167) | Top edge, round cap; to GND, IO0 (R6 pull-up). All six buttons use this part (decided 2026-09-25) |
| SW2, SW3 | L-PREV, L-NEXT, EVQP7A01P | Outer edge; to GND, 100 kΩ pull-ups R35, R36 |
| R24, R25 | 33 Ω | Series on SPI_SCLK and SPI_MOSI at U1 |

| Net | Members |
|---|---|
| `RTC_INT` | U5.INT, R17, U1.IO8 |
| `RTC_CLKOUT` | U5.CLKOUT, U13.A, R38.1, TP17 (**Rev B**: a probe point for VERIFY 5) |
| `LCD_EXTCOMIN` | U13.Y, R38.2, J5.EXTCOMIN |
| `LID` | U8.OUT, U1.IO7 |
| `SD_CLK`, `SD_CMD`, `SD_D0`, `SD_D3` | J2, U7, U1.IO40 / IO41 / IO42 / IO47 |
| `EPD_B_RST` | U1.IO48, J6 (§3.7). **Rev B:** IO48 was `SD_CD` |
| `EPD_A_RST` | U1.IO16, J3.RES# |
| `BTN_MENU` | SW1, R6, U1.IO0 |
| `BTN_L_PREV` | SW2, U1.IO2 |
| `BTN_L_NEXT` | SW3, U1.IO4 |

### 3.7 Hinge connector (`hinge.kicad_sch`)

**Rev B** (dip-lly.7, dip-lly.17, dip-lly.25). Fit Hirose FH34D-30S-0.5SH(50), LCSC C24118878, at J6 on `main` and J1 on `half-b`. The 18.0 mm body has two locks that catch the notches in the cable. The tab lock replaces the FH34SRJ-30S after cable walkout persisted with different stiffeners (dip-3jm.39). Ground the lock contacts 31 (+x) and 32 (−x) and mounting tabs 33 (−x) and 34 (+x). Check the lock clearance and warm frontlight return before power-up (VERIFY 30).

**Rev A** used FH34SRJ-24S-0.5SH(50), C324726. Its connector, cable and pin map are specific to that build.

**Flex ends** (`hinge-flex` project). Use the Hirose drawing for the fitted connector.

- Total thickness **0.3 mm** at each connector end, made up by a polyimide stiffener on the side opposite the contacts. Choose the stiffener thickness from JLCPCB's FPC options to reach 0.3 mm over the base flex; check their current stackup at order time.
- Stiffener only at the two ends. The section through the hinge stays bare flex, because it flexes on every open and close (PHY-05, ≥10,000 cycles) and a stiffener there would move the bend onto its edge.
- Contact pads and coverlay opening per the Hirose drawing, not estimated.
- **Rev B ends.** One coverlay window at each end, across the full width and 1.60 mm back from the tip (Hirose: 1.5 ±0.3), drawn on F.Mask in the finger footprint; no coverlay stays between the fingers (dip-lly.29). P1 mates with J6 and P2 with J1. Use `FPC_Fingers_30P_P0.50_FH34D` and the [notched outline](figures/fh34d-flex-end.svg) (Hirose FH34 catalogue p10). Width G is 16.5 ±0.05 mm. The first contact centre is 1.0 ±0.07 mm from the side. Each notch runs from 0.65 to 1.17 mm behind the tip, 0.73 ±0.05 mm deep with R0.1 corners, cut 0.70 here (`HINGE_FLEX_NOTCH`). Fingers 1 and 30 are 0.25 mm wide, trimmed on the outer flank, so they stand 0.20 mm from the notch. See VERIFY 30. P1 finger 26 and P2 finger 5 are spare with no conductor between them.
- **Rev A ends.** `FPC_Fingers_24P_P0.50_FH34SRJ` (Hirose FH34 catalogue pp8–9), width G 12.5 ±0.05 mm, contacts 0.3 mm at 0.5 mm pitch with the first centre 0.5 mm from each side, R0.2 tip corners, coverlay opening 1.5 ±0.3 mm from the tip, stiffener 2.5 ±0.3 mm. Copper starts 0.3 mm from the tip (NextPCB recommended 0.5 mm on 2026-10-09).
- **Rev A flex stack.** The earlier NextPCB 0.10 mm build needs R3.0 mm at 30 × thickness. The current case routing assumes 0.07 mm, with a target of R2.10 mm at the same ratio. The trial paths reach R1.80 in the print and R1.53 in aluminium when flat. Verify the actual stack and cycle life (PHY-05). **The print case's 25 mm flex goes to JLCPCB** (Albert, 2026-11-05, dip-3jm.23), for black coverlay: single layer, 25 µm PI, 0.5 oz (18 µm), PI 12.5 µm / AD 15 µm black coverlay, ENIG, 0.07 mm finished, rolled-annealed copper where the form allows it (JLCPCB's order form offered it on one layer on 2026-11-05, against the greyed-out option of 2026-10-06). At 0.5 oz each 0.25 mm VBAT conductor carries about 0.35 A of the 1.05 A continuous for about a 4 °C rise (IPC-2221), and the flex drops about 0.1 V at a 2 A peak, VBAT and GND together, which the buck-boost U3 rides through; the thinner copper and coverlay bend more kindly than 1 oz. kforge checks every hinge flex against `jlcpcb-flex` from then on; the Rev A 36 mm NextPCB package stays under `production/nextpcb-flex-36`. The 27 mm order in `production/jlcpcb-flex-27` is historical.
- **Thickness at the contacts** (dip-jky). The coverlay is cut away over the contacts, so they stand on the finish less the coverlay, plus the stiffener. **Stiffener decided 2026-10-06 (Albert): 0.25 mm PI**, an option on NextPCB's form (0.05 to 0.25 mm). NextPCB's coverlay is 12.5 µm PI and 25 µm adhesive, which leaves 0.0625 mm under the contacts, plus 3 to 5 µm of ENIG nickel if the 0.1 mm excludes it. With the 0.25 mm stiffener that is 0.3125 to 0.318 if its adhesive is included, 0.325 to 0.330 if 12.5 µm of adhesive is added: inside Hirose's 0.3 ±0.03 (FH34 catalogue p4, p8; Hirose's own single-sided build is 0.298, p14), the second case at its upper edge. NextPCB commit to 0.30 ±0.03 over the contacts and choose the stiffener and adhesive to land there (NextPCB, 2026-10-09). The order keeps "Working Gerber: Require Approval", and the first articles come back with photos before the full run: ask for a measured thickness over the contacts then. (On JLCPCB's 0.11 mm build, sized 2026-10-06, a 0.20 stiffener gave 0.263, below 0.27, which is why 0.20 was ruled out.) **On JLCPCB, order the 0.25 mm PI stiffener**: on the 0.07 mm build the contacts stand on 0.07 less the 0.0275 mm coverlay, about 0.043, so 0.29 with the stiffener's adhesive included, about 0.305 if 12.5 µm is added, both inside 0.3 ±0.03. JLCPCB's capabilities page (0.225) and PI calculator (0.25) disagree for 0.3 mm and neither says whether the figure includes adhesive: ask on the order, and measure over the contacts when they arrive.
- **Rev A lengths.** Use 25 mm tip to tip for the 5.47 mm FDM hinge and 22.10 mm for the 4.55 mm CNC A-06 hinge. Both route between the knuckles under the one-piece wrap. The 36 mm cable creased in the earlier print. The old bore calculations do not apply. Check [connector seating, bend clearance and artwork status](../mechanical/reference/README.md#rev-a-hinge-flex-lengths) before ordering. Rev B has its own pin map and jog.
- **Rev B lengths.** The [printed prototype](rev-b-fdm.md) uses the 20.5 mm layout, a 5.47 mm spine gap and a 24.8 mm free bridge. The 1.50 mm insertion depth per end is an assumption. Check the physical sockets and cable before selecting a production length. The 27 mm drawing remains available.

**Rev B pin map** (J6, `main`; J1 on `half-b` carries pin 31 − *n*):

| Pin | Net | Pin | Net | Pin | Net |
|---|---|---|---|---|---|
| 1 | GND | 11 | 3V3 | 21 | BTN_SELECT |
| 2 | VBAT | 12 | 3V3 | 22 | BTN_R_PREV |
| 3 | VBAT | 13 | GND | 23 | BTN_R_NEXT |
| 4 | VBAT | 14 | SPI_SCLK | 24 | GND |
| 5 | VBAT | 15 | GND | 25 | GND |
| 6 | VBAT | 16 | SPI_MOSI | 26 | spare, NC |
| 7 | GND | 17 | EPD_DC | 27 | FL_COOL_RET |
| 8 | BAT_NTC_RET | 18 | EPD_B_RST | 28 | FL_COOL_MID |
| 9 | BAT_NTC | 19 | EPD_B_CS | 29 | FL_WARM_MID |
| 10 | 3V3 | 20 | EPD_B_BUSY | 30 | FL_WARM_RET |

- **Rules it follows** (Rev B audit 2026-11-11, accepted 2026-12-11): five VBAT, six GND, three 3V3, BAT_NTC, BAT_NTC_RET, the 13 signal and frontlight lines, one spare. GND, not the NTC return, beside VBAT (pins 1 and 7). SCLK between GND on both sides, as Rev A. The frontlight lines run RET, MID, MID, RET at the edge, with the spare between them and GND: on Rev A, FL_COOL_MID (about 15 V, 37 to 39 V on an open chain) sat beside GND, and a bridge from a RET to GND bypasses the FB sense, so the TPS61161 runs to its 0.56 to 0.84 A switch limit into a 15 mA string.
- **Current.** Five VBAT contacts at 0.35 A each give 1.75 A assuming equal sharing (Hirose catalogue, note 1). Six GND contacts provide the return. The BQ25180 BAT-to-SYS limit is 1.5 A (SLUSE99C §7.4). Check the complete battery path under load (VERIFY 21). The third 3V3 contact serves panel B's booster. On Rev A that path included about 0.11 Ω of copper and up to 0.14 Ω of contacts against booster A's 0.05 Ω (dip-7t5).
- **NTC return (PWR-07, Rev B):** pin 8, beside the NTC on pin 9. It joins GND at one end only, NT1 at U2's GND ball on `main`; `half-b` carries it from J4's own NTC-return contact with no tie (dip-clc). So it carries no return current, and the TS reading excludes the hinge's ground drop.

**Rev A pin map** (24-way, as built; `rev-a.2`):

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | GND | 13 | EPD_DC |
| 2 | VBAT | 14 | EPD_RST |
| 3 | VBAT | 15 | EPD_B_CS |
| 4 | VBAT | 16 | EPD_B_BUSY |
| 5 | BAT_NTC_RET | 17 | BTN_SELECT |
| 6 | BAT_NTC | 18 | BTN_R_PREV |
| 7 | 3V3 | 19 | BTN_R_NEXT |
| 8 | 3V3 | 20 | GND |
| 9 | GND | 21 | FL_COOL_MID |
| 10 | SPI_SCLK | 22 | FL_COOL_RET |
| 11 | GND | 23 | FL_WARM_MID |
| 12 | SPI_MOSI | 24 | FL_WARM_RET |

Rev A notes:

- **Current:** three VBAT pins carry the charge and system current; four GND pins (1, 9, 11, 20) return it.
- **NTC return (PWR-07):** pin 5, beside the NTC on pin 6, is the NTC's return. It joins GND through a net tie at each end: NT1 at U2's GND on `main`, and NT1 at the battery connector's GND on `half-b`. *Corrected 2026-10-10 (pre-order review):* with a tie at each end, pin 5 is a fifth GND conductor in parallel with pins 1, 9, 11 and 20, so it carries its share of the return current, and the TS reading includes the ground drop across the hinge. At 300 mA that adds roughly 4 to 16 mV, 0.6 to 2.5 °C of extra lateness at the warm and hot thresholds, on top of VERIFY 22. Rev B's own NTC contact must be tied to GND at one end only.
- **Guarding:** SCLK is guarded by GND on both sides.
- **LED voltages:** the LED chain's highest voltage (~30 V) stays on the main board; the hinge only carries the chain midpoints (~15 V) and returns (~0.2 V).
- **Flex pin order.** Both connectors face the spine. Main J6 is rotated 270° and half-b J1 90° (dip-a2w). A single copper layer carries the signals in order, so J1 mirrors J6 (`hinge.py`, `mirrored=True`). The golden netlist checks the mapping.
- **Rev B layout** (dip-lly.11, dip-lly.25). J6 pin *n* reaches J1 pin 31 − *n*. J6 at DXF y = 36.9 mm and J1 at 34.4 mm give a 2.5 mm jog. The FH34D tab is 8.75 mm from the origin and the courtyard extends 9.25 mm. These positions keep J1's tab 0.5 mm from the cut-out and J6 clear of the module.
- **Rev A layout.** J6 pin *n* reaches J1 pin 25 − *n*. J6 at y = 42.0 mm and J1 at 41.4 mm give a 0.6 mm jog. Pads 25 and 26 are mounting tabs.
- **Fitting the flex (2026-10-10):** the gold contacts face away from each board and the stiffeners towards it; only that way round does the outline's 0.6 mm jog meet both connectors. Either end may go to either board: the strip is symmetric about its centre, so turned end for end it joins the same pins. The flex carries no silkscreen; the stiffener is the mark.

---

### 3.8 Rev A bring-up provisions

Rev A is also the bench (spec §9), so each subsystem the bench would have proven can be powered on its own, measured and probed. **Rev A only.** Rev B drops these parts, replacing each link with copper.

**Rev B** (Albert, 2026-12-11, dip-3oz): R26 to R30 become copper, so `3V3_SRC`, `3V3_BST_A`/`_B`, `5V_LCD_SRC` and `SD_VDD_SRC` join the rails they fed (`3V3`, `3V3`, `5V_LCD`, `SD_VDD`), and `3V3_EPD_A_SRC`/`_B_SRC` become `3V3` at FB1's input. FB1 stays: it is DSP-14's filter, not a provision, and the booster and VCI branches still leave the rail separately (DSP-18). TP4 and J7 go. TP5 and TP6 stay for debugging (Albert, 2026-12-30): dip-7t5 closed with a damaged panel as the cause. Q1 takes the SC-70 land only. U6's QOD stays on U6's VOUT, now `SD_VDD`. The tables below are Rev A's.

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
| J7 | 4-pad row, 1.27 mm, plated holes, never fitted | pads: `SPI_SCLK`, `SPI_MOSI`, `LCD_SCS`, GND | | Logic analyser on the ULP-driven lines. Probed without solder at bring-up: a 1.27 mm header or pogo pins held in the holes, or micro hook clips. It sits under the cover display, where nothing over 1 mm may stand (spec §3.3), and the boards take no hand soldering (decided 2026-10-17) |

J7 has four pads rather than the two first proposed: clock and data can't be decoded without the chip select and a ground reference. It sits on the bus side of R24/R25, so it sees what the displays see.

**Placement.** Any link under the cover display footprint must be 0402, to stay within the 1 mm height limit (spec §3.3). Test pads are flat.

### 3.9 Test points (spec §4.10)

Power rails and I²C, decided 2026-09-24. The shared SPI bus is reachable on J7 for Rev A, and UART0 is on TP1 and TP2. **Rev B:** J7 goes, and UART0, EN and IO0 are on J8 (§3.2).

| Ref | Net | Ref | Net |
|---|---|---|---|
| TP7 | `VBUS` | TP12 | `5V_LCD` |
| TP8 | `VBAT` | TP13 | `SD_VDD` |
| TP9 | `SYS` | TP14 | GND |
| TP10 | `3V3` | TP15 | `I2C_SDA` |
| TP11 | `3V3_EPD_A` | TP16 | `I2C_SCL` |

**Net tie at the charger:** NT1 joins `BAT_NTC_RET` to GND directly at U2's GND ball (PWR-07), so the NTC reading excludes every drop in the board and the flex.

### 3.10 Antenna relay board (`antenna-relay` project, M2)

**Dropped for M2 (Albert, 2026-11-08):** the Kyocera antenna now sticks to the covering in the window on its own 150 mm cable (MCU-02, MEC-03). The project stays as the fallback if that fails its RF check. As designed for a 7 mm-wide antenna, whose cable couldn't reach U1's U.FL: a stock U.FL lead runs from U1 to J1 on this board, and the antenna plugs into J2. The board is mounted by tape; Fusion places it (outline `mechanical/exports/board-antenna-relay.dxf`, 16 × 7 mm, a placeholder).

| Ref | Part | Notes |
|---|---|---|
| J1, J2 | Hirose U.FL-R-SMT-1(10), LCSC C88373 | KiCad `Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical`, which matches Hirose's land (U.FL catalogue 2025-08, p12): SIG 1.0 × 1.05, two GND pads 1.05 × 2.2, no copper between the GND pads. Hirose numbers no pins: pad 1 is SIG and pad 2 both GND pads, by KiCad's `Conn_Coaxial` (1 In, 2 Ext). Rated for 30 matings (2011 catalogue p2) |

| Net | Members |
|---|---|
| `RF` | J1.1, J2.1 |
| `GND` | J1.2, J2.2 |

- **Trace:** 50 Ω grounded coplanar waveguide on a 2-layer 0.8 mm board, both layers poured GND and stitched along the trace. Width 0.95 mm, gap 0.25 mm: 45.7 to 52.0 Ω over 0.63 to 0.83 mm dielectric and Dk 4.2 to 4.8 (Qucs `cpwline` quasi-static model with a bottom ground plane, as KiCad's PCB Calculator). Neither NextPCB nor JLCPCB controls impedance on 2-layer boards. NextPCB's standard 0.8 mm board is 0.665 mm dielectric, Dk 4.4 (NextPCB, 2026-10-09): 49.7 Ω by the zero-thickness conformal-mapping formula, which reads about 1.5 Ω above `cpwline` at the range's ends, so about 48 Ω. No change. Over about 7 mm of trace, against a 74 mm guided wavelength, the spread is negligible.
- **Lead:** TE 2118651-1, U.FL to U.FL, 140 mm, 1.13 mm coax (TE drawing 2118651). TE's product page listed it as unavailable on 2026-10-06; check DigiKey before ordering.
- **Added loss at 2.45 GHz:** about 0.7 to 0.95 dB, budget 1.0 dB. Cable 0.14 m × 3.1 dB/m (Hirose φ1.13 curve, catalogue 2025-08 p7) = 0.43 dB; two extra mated pairs, 0.15 to 0.39 dB (mismatch at most 0.075 dB each from VSWR 1.3, plus an unpublished dissipative part estimated from Linx CSI-UFFR assembly data); 10 mm of trace about 0.1 dB, assuming tan δ 0.02. Cross-check: the Linx 1.13 mm U.FL assembly interpolates to 0.67 dB at 140 mm. Hirose publishes no insertion loss for a mated pair. A 1 dB loss lowers radiated power and sensitivity alike; it doesn't change the antenna's peak gain against the 2.33 dBi limit (dip-2m8), which is measured in the case.

## 4. `half-b` board

| Ref | Part | Notes |
|---|---|---|
| J1 | Hirose FH34D-30S-0.5SH(50), LCSC C24118878 | Hinge, pinout as §3.7, mirrored (pin 31 − *n*). **Rev B**, tab lock (dip-lly.25); first the FH34SRJ-30S C324727; Rev A's was the 24-way C324726 |
| (sheet) | `epd_panel.kicad_sch` | Instance with `EPD_CS` = `EPD_B_CS`, `EPD_BUSY` = `EPD_B_BUSY`, **Rev B:** `EPD_RST` = `EPD_B_RST` |
| J3 | Hirose FH34SRJ-6S-0.5SH(50), LCSC C224194 | Panel B LEDs, as J4 on main |
| J4 | **Rev B:** Megastar ZX-SH1.0-4PWT, LCSC C7430446 | **Rev B** (Albert, 2026-11-07 and 2026-12-11, dip-lly.6, dip-lly.2): battery, 1 VBAT, 2 `BAT_NTC`, 3 `BAT_NTC_RET`, 4 GND; mounting pads to GND. Turned 90° into a notch in the cut edge, so the plug mates parallel to the cell's PCM end inside the outline. The NTC stays on the pouch, fitted by hand, on its own lead to pin 3: not a pack's built-in NTC, not a board NTC (2026-12-02). Its return joins GND only at U2 (NT1 on `main`), so no charge current crosses the reading and the 300 mA limit can rise (PWR-02, dip-lly.15). One VBAT contact at 1 A against the ~2 A system peak, as Rev A: a known limit (VERIFY 21). Pin order on the land, the mounting pad numbers and the mating housing (Megastar ZX-SH1.0-4PJK, C7462664) are VERIFY 25. *Rev A:* Megastar ZX-SH1.0-3PWT, LCSC C7430445. Battery: 1 VBAT, 2 NTC, 3 GND; side entry. Mounting pads 4, 5 to GND. SH 1.0 clone in place of the JST SM03B-SRSS-TB (C160403), which was out of stock at LCSC and DigiKey (decided 2026-10-06, superseding dip-l67). Megastar drawing v2.0: 20 mΩ contacts, as the JST; land 0.5 × 1.7 signal pads and 1.2 × 2.5 mount pads, rows 3.40 apart (JST 3.875). It stands 3.15 ±0.2 mm against the JST's 2.9 mm, in the 3.2 mm under the board beside the cell: 0.05 mm clear at nominal, up to 0.15 mm proud at the top of its tolerance, so the case floor under J4 needs a 0.2 mm pocket or a check on the printed prototype. Megastar's drawing doesn't name the JST SHR-03V-S as its mate; check the plug's fit and retention on the first board. Rated 1 A per contact (VERIFY 21). Rev A cell (Jauch LP305166JH+PCM, spec PWR-01) has two leads and no NTC: red to pin 1, black to pin 3, and a hand-fitted 10 kΩ NTC on the pouch between pin 2 and pin 3. Join the NTC's return to the black lead at the crimp, not at the cell: joined at the cell, 70 mm of AWG28 carrying 600 mA adds about 9 mV to the 185 mV warm threshold (PWR-07). Plug (decided 2026-09-30, amended 2026-10-22 and 2026-10-30): a clone SH 1.0 3-pin housing Albert already has, with bought pre-crimped AWG28 leads soldered to the cell leads, in place of the SHR-03V-S with JST's pre-crimped ASSHSSH28K51 leads (buy list section 3); the NTC return and the black lead share one splice no more than 14 mm from the contact, under 2 mV at 600 mA (JST SH datasheet, Oct 2024). The clone has no datasheet, so the contact figures here are JST's. The mated pin 3 contact itself is 20 mΩ max, 40 mΩ after environmental tests (JST), and sits between the splice and NT1, so charge current puts up to 12 to 24 mV on the TS reading at 600 mA. Rev A charges at 300 mA to halve that (spec PWR-02, VERIFY 22) |
| NT1 | Net tie, 2-pin | *Rev A only:* joined `BAT_NTC_RET` to GND at J4's GND pin (PWR-07). **Rev B:** removed; the return is tied at U2 only (§3.7) |
| SW1 | SELECT, EVQP7A01P (C79167) | Top edge, round cap; to GND, 100 kΩ pull-up R1 to 3V3 |
| SW2, SW3 | R-PREV, R-NEXT, EVQP7A01P | Outer edge; to GND, 100 kΩ pull-ups R2, R3 to 3V3 |
| C1, C2 | 10 µF + 100 nF | 3V3 at the hinge connector |
| TP1, TP2, TP3, TP7 | Test pads | `VBAT`, `3V3`, `3V3_EPD_B`, GND (spec §4.10). TP5 and TP6 are the panel's; **Rev B** drops TP4 |
| FB1 | Ferrite | `3V3` to `3V3_EPD_B` (DSP-14). **Rev B:** R26 and R27 become copper (§3.8) |

| Net | Members |
|---|---|
| `FL_COOL_MID` | J1.3, J3.1 (LED C+ B) |
| `FL_COOL_RET` | J1.4, J3.2 (LED C− B) |
| `FL_WARM_MID` | J1.2, J3.5 (LED W+ B) |
| `FL_WARM_RET` | J1.1, J3.6 (LED W− B) |

J1 pins are Rev B's (31 − *n* of J6's, §3.7). *Corrected 2026-12-11:* Rev A's table gave J6's pin numbers here (J1.21 to J1.24); the golden netlist had the mirrored ones (J1.4 to J1.1).

---

## 5. ERC and design rules

- **ERC is clean,** with power flags only where a net is genuinely driven from off-sheet or off-board.
- **No net is left floating on the LS032 inputs** (DSP-09).
- **The IO0, IO3, IO45 and IO46 strapping pins** each have their external resistor on the schematic.
- **Voltage-rated parts:** every net above 16 V (`PREVGH`, `PREVGL`, VSH/VSL, `FL_*_OUT`) uses 50 V-rated capacitors and is marked with a net class for layout clearance.
- **Rev B layout** (dip-lly.16): vias 0.45 mm pad, 0.3 mm drill everywhere, so no house's small-via test charge applies (JLCPCB's 4-wire Kelvin test, decided 2026-12-11); three fiducials per board; `kforge.toml` declares the panel edge keep-out and the plane layers (In1 GND, In2 3V3); both boards declare the stackup the house builds; the battery path (VBAT, SYS, 3V3) gets its own net class and is routed last, from Rev A's measurements (dip-clc, dip-lly.14). **Why** (found 2026-12-11): Rev A put VBAT in the Power class with GND and the switch nodes, whose 0.25 mm minimum the router took. On `rev-a.2`, main runs about 18 mm of VBAT from J6 to U2 at 0.25 mm on B.Cu, and half-b runs 9.8 mm at 0.30 and 4.8 mm at 0.35 from J1 towards J4: about 60 mΩ of trace (1 oz outer assumed), 0.12 V at 2 A, and `kforge ampacity check` from J6 gives 0.63 A at a 10 °C rise against the 2 A peak (VERIFY 21). Rev B's floor for VBAT and SYS is 0.8 mm on 1 oz outer copper (IPC-2221, 2 A at 10 °C), about twice that on 0.5 oz inner layers, or a pour; the dip-lly.14 measurements can only widen it. Check each with `kforge ampacity check` before fab.

---

## 6. Open VERIFY list

1. **Resolved 2026-09-24:** one pin, TS/MR (ball D1), with an internal bias, so the NTC goes straight to GND (§3.1). Its thresholds fit a 10 kΩ NTC, but TI names no B value, so confirm the pack's NTC curve. The ground question is split out as VERIFY 17.
2. **Resolved 2026-09-24:** R3 511 kΩ and R4 91 kΩ; MODE to GND for power save (§3.1).
3. **Resolved 2026-09-24:** TPS610997YFFR, fixed 5 V, FB to GND, EN to SYS (§3.5).
4. **Resolved 2026-09-24:** COMP 220 nF; MBR0540, C77337 (§3.4).
5. **Resolved 2026-09-25 (RV-3032-C7):** 0x51; CLKOUT push-pull; VBACKUP and EVI each 10 kΩ to GND (R31, R32) (§3.6). **Rev B:** the same; C38, a supercap, is not fitted (VERIFY 27). **Open:** CLKOUT's 60 ns typical edge against the 50 ns EXTCOMIN limit, and whether temperature-compensation pulses disturb the 1 Hz period DSP-10 needs constant. Measure at bring-up. Footprint pad centres are ±0.60 mm per app manual §9.1, not easyeda's ±0.66 (dip-2zy.6). **Rev B (2026-12-14):** CLKOUT reaches EXTCOMIN through U13, a 74LVC1G17GM Schmitt buffer (Nexperia data sheet Rev. 16, Table 3: SOT886 1 n.c., 2 A, 3 GND, 4 Y, 5 n.c., 6 VCC; 3 ns edges at 3.3 V), with R38 (0 Ω, unfitted) to bypass it; TP17 on `RTC_CLKOUT` for the scope. Its EasyEDA land (pads 0.25 × 0.55 at 0.5 pitch, rows ±0.38) covers the outline's terminals (Fig. 12: b 0.20, L 0.30, rows ±0.35) with a toe outside the body; **Resolved 2026-12-14 (VERIFY 29):** the land is now Nexperia's SOT886 reflow footprint (package information 2022-06-01, Fig. 2, sot886_fr): lands 0.30 × 0.40 at 0.5 pitch, columns 0.60 apart, resist 0.40 × 0.50, paste 0.25 × 0.35 for a 0.1 mm stencil; EasyEDA's longer pads are gone and the rotation was re-measured.
6. The LS032 FPC pin order: order now known from Sharp LD-29205C Table 4-1 (§3.5). The spec already names Hirose FH34SRJ-10S-0.5SH. Hirose FH34SRJ connectors have contacts on top **and** bottom (Hirose FH34 catalogue, Aug 2026), so the connector works whichever way the FPC arrives. **Pin 1 resolved 2026-10-06:** Sharp LD-29205C Figure 14-1 puts the stiffener on the display-face side of the tail, so the contacts are on its back, and Detail A (rear view) has contact 1 on the left; seen from the display face, which is main's board view (from the outer face), contact 1 is on the right. The tail folds back under the display about its bottom edge, which keeps each contact's x, and J5's pad 1 is at x 39.75, the right-hand end, with its retention tabs (the FPC entry, Hirose FH34 p6) towards the display edge. Pin n meets pin n. **Placement resolved 2026-10-06** (dip-d9r): the tail runs 13.63 ±0.5 mm past the glass, its last 4.5 mm stiffened, and DSP-11 lets it bend only 0.8 to 6.0 mm from the glass edge. J5 now sits where the shortest tail still bends 0.8 mm out, origin (37.5, 38.4) (`model.cover_display_connector`, held to `place.toml` by `test_cover_display_fpc.py`); the longest bends 1.3 mm out. The loop and the run back to J5 are a parts keep-out on main (`KEEPOUT_LCD_FPC`, User.7), and C11, C12, C14 and C20 moved out of it.
7. **Resolved 2026-09-24:** 6 contacts at 0.5 mm pitch, pinout 1 C+, 2 C−, 3 NC, 4 NC, 5 W+, 6 W−, pin 1 nearest the panel's left edge in the front view. Source: drawing dated 2025-09-25, with the same pinout in Good Display's CV0426 frontlight test adapter schematic. Recommended connector: FH34SRJ-6S-0.5SH(50), which has contacts on both sides. Still check each panel's pinout with a diode test before first power (bead `dip-uiz`). **Pin 1 checked 2026-09-27** as in VERIFY 8: pad 1 of `main` J4 and `half-b` J3 is on FPC pin 1's side, and both are centred on the tail to 0.07 mm. Their y has the same problem as the panel connectors: the tail is 24.35 mm long (dip-a2w). **Good Display, 2026-10-08:** the pinout holds for all FL01C production, though other panel sizes differ; the FPC revision is the number printed on the FPC, so record it at the diode test. This FPC's contacts are on its back, with a stiffener, 0.3 mm thick at the contacts. Neither changes pin 1: the FH34SRJ contacts both faces, and the contact keeps its x through the fold.
8. **Reduced 2026-09-24.** Hirose FH34SRJ connectors have contacts on top **and** bottom (Hirose FH34 catalogue, Aug 2026), so the connector works whichever way the FPC arrives. What still matters is **which connector pin receives FPC pin 1**: flipping the FPC mirrors the order. That is set by how the FPC folds and where the connector sits, so it becomes a layout check against the reference model rather than a part choice. The drawing shows the panel FPC's contacts on its front face and the stiffener on the back, with pin 1 on the left seen from the display face. If the FPC folds 180° behind the panel, pin 1 stays on the left as seen from the display side, so J3's pin 1 goes on that side. Confirm on the 3D model before layout sign-off, and with a continuity check on a real panel. Recommended connector: FH34SRJ-24S-0.5SH(50). **Pin 1 checked 2026-09-27** against the reference model and the FH34SRJ drawing (Hirose FH34 catalogue p6: contact 1 on the right in the top view, leads at the back, FPC entering at the front). The fold is about an axis along the glass edge, so each contact keeps its x. In the board view (component side, seen from the outer face) FPC pin 1 is on the right on both boards, and so are J3 pad 1 on `main` and J2 pad 1 on `half-b`, with the opening towards the fold. Pin 1 is correct. **Good Display confirmed 2026-10-08:** contacts on the front, stiffener on the back, 0.3 mm thick at the contacts, stiffener included, which is the FH34SRJ's FPC thickness. **Placement was not** (dip-a2w, fixed 2026-09-28 in c1cd544 with a board notch and both connectors moved to where the tails end): the tail's centre sat at board-view x 37.585 mm, but both connectors are centred at 39.0, 1.4 mm off; the tail ends 24.00 mm below the glass (drawing), so after a 180° fold it reaches about y 21 to 27 mm in the board view, but both connectors sit at y 9; and nothing lets the FPC through the PCB at the fold (C20, FB1 and tracks sit in `KEEPOUT_FPC_FOLD`).
9. **Resolved 2026-09-25:** USB-C J1 is C2906289 (§3.1), microSD J2 is C585350 (§3.6). Meter-check that J2's card-detect pads are isolated from the shell at bring-up.
10. The AO3400A's gate charge against the SSD1677 GDR drive. AO3400A Qg is 6 to 7 nC at 4.5 V, against Si1308EDL's 1.4 to 2.1 nC, the reference part. The GDR drive strength has been asked of Good Display. Si1308EDL is stocked at JLCPCB (C469327). **Resolved for Rev A 2026-09-24 by fitting Si1308EDL**; AO3400A stays a footprint option pending Good Display's answer. **Good Display, 2026-10-08,** gave no drive strength and pointed to the Si1308EDL's parameters, so the AO3400A is still unchecked. They gave GDR output high as 0.8 V, which is below the Si1308EDL's 1.5 V maximum Vgs(th) (Vishay 63399) and could not run their own reference booster; it is probably VOL or a mistranslation, and is not recorded as a value. **Closed 2026-10-08:** asked again (dip-7re), Good Display has no more data and says to choose the MOSFET for a turn-on voltage of 0.6 to 1.5 V, which is the Si1308EDL's Vgs(th) range. The Si1308EDL stays. With no GDR drive figure, the AO3400A's 6 to 7 nC cannot be checked on paper: fit one only as a bring-up experiment, scoping the GDR edge and L1's current across R10.
11. **Resolved 2026-09-24:** both are open-drain, so the wired-OR is safe. The pull-up is now 10 kΩ (R33), inside TI's range. **Open for firmware:** /INT is a 128 µs pulse, so confirm ESP32-S3 ext1 wake catches it at bring-up.
12. **Resolved at capture:** R6, R35 and R36 on `main`, R1 to R3 on `half-b`, all asserted in the golden netlist. The designators for the button pull-ups. §3.6 and §4 both say "100 kΩ pull-ups" without naming refs, so the golden netlist cannot assert them. Assign them when drawing the sheet and add them to the test in the same commit.
13. **Resolved at capture:** both pads on each side are wired and asserted (`SW*:1`, `SW*:1'`, `SW*:2`, `SW*:2'`). The tactile switch symbol's pin count. The golden netlist asserts `SW*:1` only; if the part is the usual 4-pin SMD tactile rather than a 2-pin symbol, the ground side needs its real pin numbers before it can be asserted.
14. **Resolved 2026-09-24:** C10 to C21, the same on both boards: C10 booster input, C11 VSH2, C12 VSH1, C13 PREVGH, C14 VSL, C15 PREVGL, C16 flying cap, C17 VCI/VDDIO, C18 VDD, C19 VCOM, C20 10 µF and C21 100 nF local.
15. **Resolved 2026-09-24:** both are pin 1 G, 2 S, 3 D, so nothing swaps (AOS Rev 3.1, Vishay 63399 Rev C). **Land done 2026-10-03:** `dyadink:SOT-23_SOT-323_Dual` on both boards. Copper and mask are the union of KiCad 10's SOT-23 and SOT-323_SC-70 lands (pads 1, 2: 1.475 × 0.825 mm at (−0.9375, ∓0.8375); pad 3: 1.475 × 0.6 mm at (0.9375, 0)); paste is the SC-70 land only, for the Si1308EDL JLCPCB fits. An AO3400A is hand-soldered on the same land. Until then Q1 was a plain SC-70 land, despite §3.8.
16. **Resolved 2026-09-24:** jumpers are rated 1 A at 0402 and 0603 and 2 A at 0805 (Yageo RC_L V.14, UNI-ROYAL V.7). R26 to R29 in 0402 (C17168) and R30 in 0805 (C17477) are both inside their ratings.
17. **Resolved 2026-09-24:** hinge pin 5 becomes `BAT_NTC_RET`, joined to GND by a net tie at each end (PWR-07, §3.7).
18. **L1's current rating.** *Resolved 2026-09-26.* The SSD1677 specification (Rev 1.0, Nov 2018) never states the RESE threshold: §6.3 and the pin table only call RESE the booster's current-sense input. Its own reference circuit (Table 13-1, p45) uses a 47 µH Sumida CDRH2D18/LDNP-470NC, which saturates at 0.20 A (0.15 A at 100 °C) with a 0.48 A temperature-rise current (Sumida CDRH2D18/LD datasheet); DSP-16's 500 mA matched the temperature-rise figure, not saturation. L1 is the Sunlord SWPA3015S470MT: 47 µH ±20 %, 0.35 A saturation, 0.35 A heat rating, 1.625 Ω max, 3.0 × 3.0 × 1.5 mm, land 0.8 × 2.7 pads with a 1.5 mm gap (Sunlord SWPA catalogue p186-190, revised 2022-05-15). DSP-16 is amended to saturation ≥0.20 A. Scope L1's current across R10 at bring-up to confirm the real peak.

19. **Capacitance under DC bias.** *Original checks, 2026-09-26*, at 25 °C, from each maker's DC-bias data (nominal value, before tolerance). C4 needs ≥1 µF at 5 V: the first choice, Samsung CL10A225KA8NNNC, kept 1.03 µF (−53.4 %) and 0.88 µF at the 5.9 V OVP limit, so C4 and C6 are now Samsung CL10A475KO8NNNC (4.7 µF 16 V 0603 X5R, C19666, basic): 2.35 µF at 5.0 V, 2.03 µF at 5.87 V, 2.76 µF at 4.2 V (Samsung product page DC-bias data). C6 needs ≥1 µF at 4.2 V; the Yageo CC0603KRX7R8BB105 it replaces read about 0.90 µF. C5/C7 (Yageo CC0603MRX5R8BB106) keep about 5.7 µF at 4.5 V, read off Yageo's spec-sheet plot, which Yageo labels simulated; about 4.6 µF after −20 % tolerance. C8 (Samsung CL21A226MAQNNNE) keeps 14.9 µF at 3.3 V. **Rev A C29, C30 (TPS610997 VOUT), 2026-10-03:** TI SLVSD88M §6.3 asks 10 µF effective minimum, 20 µF nominal; the two Yageo 0603 10 µF parts kept about 9 to 11 µF at 5 V, so Rev A used two CL21A226MAQNNNE (22 µF 0805, C45783, basic, already C8). Two of them meet 10 µF after −20 % tolerance if each keeps at least 6.3 µF at 5.0 V. *Resolved 2026-10-03:* Samsung's product-page DC-bias curve (CL21A226MAQNNN, ΔC, 25 °C, 0.5 Vrms, 120 Hz) reads about −50 % at 5.0 V, so about 11 µF each, 22 µF for the pair, 17.6 µF after tolerance. The same curve reads −32 % at 3.3 V, which agrees with C8's 14.9 µF above. The curve is in the interactive tool only; the reference spec (`docs/datasheets/samsung_CL21A226MAQNNNE_spec.pdf`, issued 2024-05-09) has no per-part DC-bias data.

    **Rev B C29 and C30, bench check left.** The fitted pair totals 20 µF nominal, which is the minimum TI SLVSD88M §8.2.2.5 asks for ("20μF (nominal value)", with derating considered). TI's 5 V example uses the same two: 2 × 10 µF, GRM188R60J106ME84D (J is the other reel). *Curve read 2026-12-29:* Murata's characteristic sheet for both reels, read off its typical DC-bias plot, gives about −47 % at 5 V: 5.3 µF each, 10.6 µF for the pair, about 8.5 µF after −20 % tolerance. §6.3's table gives a 10 µF minimum without saying whether it is nominal or effective; read as effective, the pair meets it before tolerance and not at worst case. The pair stays: it is TI's own circuit, and it feeds only the cover display. The 22 µF alternative (Samsung CL10A226MQ8NRNC, C59461) is 1.00 mm at its tallest, all of the 1.0 mm under the display. Check ripple at TP12 with the display running. The Samsung results above apply only to Rev A.

20. **DISP rise time.** LD-29205C limits trDISP to 50 ns and says to adjust the 560 pF so it isn't exceeded. The ESP32-S3's IO12 drive into 560 pF may come close. Set maximum drive strength in firmware and scope the edge at bring-up.

21. **Battery-path current, open** (dip-lly.14). Hirose rates the contacts at 0.5 A each, derated to 70% with all contacts loaded. Rev A has three VBAT contacts (1.05 A combined). Rev B has five (1.75 A combined) and a single VBAT contact at Megastar J4. Confirm J4 and the mating harness rating separately. DSP-18 estimates about 1.8 A from a 3.0 V cell with two booster peaks and WiFi, before frontlight load. That exceeds the BQ25180's 1.5 A BAT-to-SYS limit. Measure peak and sustained current on Rev A during concurrent refresh and WiFi with the frontlights on, then repeat on Rev B. Record cell voltage, the drop between J4 and U2, panel supply dips and charger faults. If necessary stagger the refreshes and remeasure before accepting the power path. See the test lead in buy list §3 (dip-83m).

22. **Rev A cell NTC and charge limits.** The hand-fitted NTC must follow the curve the BQ25180's TS thresholds assume: its 38 µA source puts 0.185 V (45 °C warm) and 0.115 V (60 °C hot) across about 4.9 kΩ and 3.0 kΩ, which is a 10 kΩ NTC with B ≈ 3435 K. *NTC resolved 2026-09-30:* Semitec 103JT-075 (DigiKey UK 4316-103JT-075-ND), a thin-film JT thermistor: 10 kΩ ±1 % at 25 °C, B25/85 3435 K ±1 %, 0.5 mm maximum thickness, 75 mm tin-plated leads, -50 to +90 °C (Semitec JT datasheet, p7). Its table gives 3.011 kΩ at 60 °C, so the hot threshold (3.03 kΩ) trips at about 59.8 °C. The table steps 10 °C: 5.811 kΩ at 40 °C and 4.147 kΩ at 50 °C interpolate to 4.91 kΩ at 45 °C, so the warm threshold (4.87 kΩ) trips at about 45.2 °C. The 75 mm leads reach the crimp alongside the cell's 70 mm leads, and 0.5 mm on the pouch fits the 0.7 mm between the 3.3 mm cell and its 4.0 mm stack allowance. The Jauch cell charges only from +10 °C to +45 °C at up to 0.5 C (600 mA). *Charge current decided 2026-09-30:* 300 mA. The NTC return shares J4 pin 3 with the charge current, and that contact (20 mΩ max, 40 mΩ aged) adds 12 to 24 mV at 600 mA, which at about 6.3 mV/°C near 45 °C makes the warm threshold trip 2 to 4 °C late. At 300 mA the error is 6 to 12 mV, 1 to 2 °C. Measure the splice-to-J4-pad drop at bring-up: the plug is a clone with no datasheet (J4, amended 2026-10-22), so the 20 and 40 mΩ figures are JST's and only the measurement confirms them. Rev B gives the NTC its own contact. The TS cold threshold does not enforce +10 °C, so firmware must set ICHG to 300 mA and stop charging below +10 °C from the NTC reading (dip-8r2).

23. **DISP pull-down for Rev B (R16, dip-7cg.59).** R16 at 1 MΩ must still hold DISP at or below the LS032's VIL (VSS + 0.15 V) through reset and boot, when the ESP32-S3's pin floats. The leakage into the node sets that: the LS032's DISP input current (LD-29205C, not yet read for it) plus the ESP32-S3's GPIO leakage while unpowered or in reset (datasheet, not yet read for it). At 1 MΩ, 0.15 µA of total leakage reaches 0.15 V. Read both figures, and if they leave margin, fit 1 MΩ; otherwise choose the largest value that does. DISP's rise is driven by the GPIO, so R16 does not change VERIFY 20. **Half resolved 2026-11-11:** the ESP32-S3's input current is 50 nA maximum either way at 3.3 V, 25 °C (WROOM-1/1U datasheet v1.8, Table 6-3), which puts 50 mV across 1 MΩ. Sharp gives no input current for DISP: LD-29205C Table 6-1 has only VIH and VIL. So 1 MΩ holds if the LS032's DISP input leaks under 100 nA at 25 °C, which no datasheet here confirms; 470 kΩ (7 µA) allows about 270 nA. **Resolved 2026-12-02 (Albert): 470 kΩ**, so DISP holds low without resting on a leakage figure no datasheet gives. **Part 2026-12-11:** UNI-ROYAL 0402WGF4703TCE, C25790.

24. **Superseded Rev B hinge study (see VERIFY 30), FH34SRJ-30S-0.5SH(50), C324727.** From its easyeda2kicad symbol and footprint, checked against the Hirose FH34 catalogue (`docs/datasheets/FH34_CAT.pdf`): the mounting tabs' pin numbers (31 and 32 by analogy with the 24-way's 25 and 26, unconfirmed), contact 1's end, and that the land matches the 24-way's pitch and pad. For the flex: width G and the finger land for 30 positions from the catalogue's recommended FPC dimensions, as Rev A's `FPC_Fingers_24P_P0.50_FH34SRJ` (G 12.5). **Resolved 2026-12-11** (FH34 catalogue 2026-08-01, p7 to p9, 30-position rows): EasyEDA's land already matches Hirose's recommended pattern, unlike the 24-way's: contacts 0.3 × 0.8 at 0.5 pitch over B 14.5 (pad 1 at +7.25, the same end as the 24-way's pad 1, so Rev A's placement and finger order carry over); tabs 0.4 × 0.8 at ±8.25, between E 16.1 and F 16.9, numbered 31 (−x) and 32 (+x) as the 24-way's 25 and 26, both to GND. Recorded as a land fact. EasyEDA's courtyard cut through half of each tab and stopped 0.5 mm short of the body's back; redrawn as a rectangle round the body (17.0 × 3.8) and the pads plus 0.25. The 3D model is rescaled to the catalogue's 1.0 mm height, as the 24-way's. The flex: G 15.5 ±0.05 (p9), so `FPC_Fingers_30P_P0.50_FH34SRJ` is Rev A's land with 30 fingers. CPL rotation 0, measured against EasyEDA (kforge facts verify-rotation).
25. **Rev B battery connector, Megastar ZX-SH1.0-4PWT, C7430446.** The mating housing is ZX-SH1.0-4PJK (C7462664). **Resolved 2026-12-11** (Megastar ZX-SH1.0-NPWT drawing v2.0 and ZX-SH1.0-NPJK housing drawing rev A, both from LCSC, in `docs/datasheets`): EasyEDA's land matches the drawing's 4-pin row (A 3.00): signal pads 0.50 × 1.70 at 1.00 pitch, mount pads 1.20 × 2.50 at ±2.60 (inner edge 0.50 past the end pad's centre), rows 3.40 apart; recorded as a land fact. Mounting pads are 5 (+x) and 6 (−x), both to GND. Height 3.15 ±0.2 mm and 1.0 A, 20 mΩ per contact, as the 3-pin. Neither drawing numbers the contacts (the housing marks one end cavity with a triangle), so pin 1 is EasyEDA's pad 1, at the same end as Rev A's 3-pin, and the plug is wired to the board as Rev A's is: hold the empty housing to J4, mark the cavity over pad 1, and wire VBAT there (`docs/print-case-assembly.md`, "Find pin 1 on the housing"). Mark pad 1 with a + on the silkscreen at layout. CPL rotation 0, measured against EasyEDA.
26. **Rev B USB-C, SHOU HAN TYPE-C 16PFS 2JCB0.8-H7.45, C3020051.** **Resolved 2026-12-11** (SHOU HAN drawing A0, 2021-10-27, in `docs/datasheets`): the pin table matches Rev A's names (GND A1/B12 and B1/A12, VBUS A4/B9 and B4/A9, CC1 A5, CC2 B5, DP1 A6, DP2 B6, DN1 A7, DN2 B7, SBU1 A8, SBU2 B8). EasyEDA's symbol numbers them B12A1 and A9B4 and has two shell pins (EH, 13 and 14); renumbered to Rev A's A1B12, B4A9 and one shell pin 0, SHIELD, over both shell pads, so the golden netlist's J1 entries hold unchanged. Recommended layout: a notch 10.20 wide and 4.95 deep (EasyEDA drew 10.00, narrower than the 10.04 nose, and its own outline is removed: the outline comes from the model); signal pads 1.00 long from the notch's inner edge into the board (EasyEDA's 1.15 trimmed), at ±0.25 to ±1.75 (0.30 wide) and ±2.40, ±3.20 (0.60 wide); shell pads 1.20 × 1.40 at ±5.70, one 0.40 to 1.80 from the board edge and the other 1.80 to 3.20, each with a corner cut for the notch's relief (EasyEDA's shapes, kept). The Rev B model's notch becomes 10.20 × 4.95 (`USB_NOTCH_WIDTH`, `USB_NOTCH_DEPTH`; Rev A's 9.24 × 6.70) with the Rev B outline. **Corrected 2026-12-29** (dip-lly.27): that notch left out four reliefs the same layout draws, and without them the connector cannot seat. The shell has a round-ended bump on each side, 10.80 across the pair and 0.50 long, reaching 0.40 below the lead plane, inside the board. Each side of the notch is therefore opened to 10.95 across by a 0.65 half-round centred 1.80 from the board edge. Each inner corner has a 0.50 circle on the notch's end wall, tangent to its side (drawn but not dimensioned; read off the PDF's vectors, which match the printed dimensions within 0.001). The bumps are 3.00 from the shell's rear and the reliefs 3.15 from the notch's end, so the seated part stands 0.15 off the end wall and its face **2.65** past the board edge, not the 2.50 first recorded; EasyEDA's outline agrees (2.66). **Opened up 2026-12-29** (Albert) so JLCPCB's ordinary process makes it with no instruction: notch 10.40 × 4.95, side reliefs 1.10 circles to 11.30 across, each centred 0.08 away from the solder leg beside it, which leaves 0.2 round each bump, inner corners 1.10 circles, and the pads 0.20 back from the notch ([order guide](rev-b-order.md#main-usb-c-notch)). The [fit model](../hardware/lib/usb_c_c3020051_model.py) uses the 3.86 mm nose and 4.26 mm ring from the side view. Check the [shoulder offset and plug clearance](rev-b-fdm.md#usb-c-fit) on hardware. CPL rotation 0, measured against EasyEDA; its origin is set from the shell pads and lead ends (+0.0085 mm in Y), because trimmed signal pads skew the measured one. It was 0.07 mm out before 2026-12-29.
27. **Rev B RTC supercap, Seiko CPH3225A.** Not stated in the data read so far: leakage current and capacitance tolerance (the hold-up time rests on both); the VBACKUP absolute maximum (the RV-3032's table has no VBACKUP row; operating 1.3 to 5.5 V); the footprint, from Seiko's recommended land, built with kforge (no easyeda part: not at LCSC). Reflow 260 °C maximum, two passes. Stock: DigiKey had 0, 10k due 2026-12-14, 18-week lead (2026-11-07): check before ordering, and which house can buy and place it. **Resolved 2026-12-11** (Seiko spec STDE-B-CPH3225A1AG-0019-1, 2018-04-24, with drawing 3048 CPH1 rev 1; RV-3032-C7 app manual Rev 1.3 §3.20, §7.1): **Leakage** is not specified; Seiko's reference curve (not guaranteed) falls from 2 µA at the start of a 3.3 V charge to about 0.1 µA after a day and near 0 after three. **Capacity** is given in µAh, not as a capacitance tolerance: 4.0 µAh nominal from 3.3 to 2.0 V at 5 µA, 3.5 µAh minimum at 24 °C, 2.1 µAh at −20 and 60 °C. Charged to about 3.05 V (VDD less the 0.25 V Schottky) and run to 1.3 V, that is about 5.4 µAh nominal, 4.7 at 24 °C minimum, 2.8 at the temperature ends; hold-up about 32 h at the RTC's 165 nA typical, 13 h at 24 °C with minimum capacity, 260 nA and 0.1 µA of leakage, and 3 h at the temperature ends with the 750 nA IDD stand-in. **VBACKUP maximum:** the RV-3032 has no VBACKUP row (VDD 6.0 V maximum, inputs VDD + 0.3 V). In DSM (BSM = 01), TCM = 01 charges from VDD through the Schottky, so VBACKUP stays near 3.05 V, under the cap's 3.3 V; the 3.0 and 4.5 V charge pumps run only in LSM (BSM = 10), so firmware must never set LSM with TCM = 11 (4.5 V). **Footprint** `CPH3225A_Seiko`: Seiko's land, 1.4 × 1.4 pads at ±1.1, recorded as a land fact; pad 1 is positive, under the top face's +; the metal top is the negative terminal, so nothing conductive may touch it. A box model at the drawing's 3.2 × 2.5 × 0.9. **Sourcing:** not at LCSC, so it has no LCSC number: FAB-ROT and SRC-LIVE refuse it until the fab house is chosen (dip-lly.18) and it is sourced by MPN. **2026-12-13:** JLCPCB's parts library lists it as C6048128 (Extended, SMT), so C38 carries that number; FAB-ROT measures it at 0 against EasyEDA's footprint, pads matched by number (check pad 1 is + in JLCPCB's preview). SRC-LIVE still refuses it: not in JLCPCB's assembly catalogue, so no stock to place from. **2026-12-29:** JLCPCB cancelled the pre-order as unable to be assembled. C38 is not fitted, R32 is back (§3.6), and none of this applies unless one is fitted by hand.
28. **Second sources for two Rev A parts JLCPCB had none of on 2026-12-11.** The 4.7 µF 50 V 0805 X7R (C5159426, TDK C2012X7R1H475KT0A0E, seven per panel): candidates TDK CGA4J1X7R1H475KT0Y0N (C694229), HRE CGA0805X7R475K500MT (C6119944), CCTC TCC0805X7R475K500FT (C20416422); check each one's DC-bias curve at 20 V as VERIFY 19 did. The RV-3032-C7 (C5127802, TA-QC): C5366550 is the TA-QA variant, in stock; confirm with Micro Crystal's ordering code what QA changes before treating it as the same part. **Resolved 2026-12-11.** 4.7 µF: TDK CGA4J1X7R1H475KT0Y0N (C694229, 8,299 in stock). TDK's product center names CGA4J1X7R1H475K125AC as the automotive (AEC-Q200) version of C2012X7R1H475K125AC; both are 2.0 × 1.25 × 1.25 mm, and their DC-bias curves (25 °C, TDK's characteristic graphs, read off the plot) are the same: about 2.6 µF at 15 V, 2.0 µF at 20 V, 1.4 µF at 25 V, 0.6 µF at 50 V. So Rev B's rails keep Rev A's effective capacitance exactly. The HRE and CCTC candidates publish no DC-bias data and are not used. RTC: C5366550 is RV-3032-C7-32.768KHZ-2.5PPM-TA-QA, same SMD3215-8P package; Micro Crystal's ordering information makes QC the commercial grade and QA the AEC-Q200 automotive grade of the same part, so the land, pins and the app manual's rules carry over (land fact and requirements fact recorded for it). Both rotations measured: 0. Separately, USBLC6-2SC6 (C7519) read 0 in stock on the same check.
29. **Rev B EXTCOMIN buffer land, U13 (74LVC1G17GM, SOT886, C548294).** **Resolved 2026-12-14:** EasyEDA's land (0.25 × 0.55 pads, centres ±0.38) ran 0.15 mm further out than Nexperia's SOT886 reflow footprint (package information 2022-06-01, Fig. 2, sot886_fr, read in the browser). The footprint now carries Nexperia's land: 0.30 × 0.40 pads, centres ±0.30, resist 0.05 out, paste 0.025 in (0.25 × 0.35), recorded as a land fact; the CPL rotation was re-measured on it. The package outline is in `docs/datasheets/nexperia_74LVC1G17GM_C548294.pdf` Fig. 12.
30. **Rev B tab-lock hinge connector, FH34D-30S-0.5SH(50), C24118878** (dip-lly.25). **Land resolved 2026-12-18** (FH34 catalogue 2026-08-01, p7 and p10, 30-position rows): n+2 contacts 0.3 × 0.8 at 0.5 pitch over B 15.5, the lock contacts outside contacts 1 and 30; tabs 0.4 × 0.8 between E 17.1 and F 17.9, at ±8.75; contact row to tab row 2.5 between centres. EasyEDA's land has the contacts right but the tabs at ±8.69, 0.37 wide, so the pads come from a land fact. easyeda2kicad numbers the lock contacts 31 (+x) and 32 (−x) and the tabs 33 (−x) and 34 (+x); pad 1 is at +7.25, the FH34SRJ-30S's end, so the pin map and its mirroring carry over. Courtyard the 18.0 × 3.8 body plus 0.25; box model at A 18.0. The recorded rotation fact for C24118878 gives 0° correction against EasyEDA (0.004 mm residual, 2026-12-18). Check both connectors in the assembly preview.

    **Open before ordering.** Confirm stock for two per reader. The outer fingers stand 0.20 mm from the notches, at JLCPCB's [gold finger limit](rev-b-order.md#hinge-flex-settings), so it trims nothing. Inspect the first cut against the connector and measure the contact ends (0.30 ±0.03 mm thick). The 0.65 and 1.17 mm notch positions come from the drawing on p10.

    **Before first power.** P1 finger 30 and P2 finger 1 carry `FL_WARM_RET` beside the grounded locks. A bridge to a lock would bypass U10's current sense resistor R12. This is a possible fault. Inspect the notch edges for exposed or displaced copper. Disconnect USB and battery, then measure R12 to ground at its feedback end before fitting the cable. Expect about 14 Ω through R12, so a continuity beep alone is inconclusive. Repeat with both locks closed while slowly opening and closing the book. Stop if the reading drops towards a short or changes intermittently. Check end-to-end continuity separately and inspect for wear after cycling.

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
kforge gate --stage sch --repo . --sch hardware/main/main.kicad_sch
```

What it asserts:

1. Every golden net exists and contains **at least** the listed members. A net with some of its members is reported **partial**, not failed, so a half-captured board can still go green. Nearly every net here spans sheets, so per-sheet capture would otherwise have nothing to turn green until the last sheet landed.
2. **No member sits on a net it isn't listed for.** This is the short and mis-wire check, and it fails during capture, not only at the end.
3. Pins in `no_connect` are genuinely unconnected.
4. `kforge gate --stage fab` demands every net **complete**. That is the gate before ordering; capture-stage runs do not.

Members are `REF:PIN`, matched against the pin number first and then the pin name. Net names match exactly, or on the last path segment for nets local to a hierarchical sheet.
