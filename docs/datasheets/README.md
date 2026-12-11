# Datasheets

Vendor PDFs live here locally and are **not committed**: the repo will go public and the documents aren't ours to publish. This index records exactly which revision each design decision was checked against.

| File | Part | Revision | Date | Source | Used for |
|---|---|---|---|---|---|
| `GDEQ0426T82-FL01C.pdf` | GDEQ0426T82-FL01C panel with frontlight | 1.0 | 2025-10-05 | Good Display | Pin map, reference circuit (`docs/schematic.md` §3.3), outline and stack (spec DSP-04) |
| `GDEQ0426T82-FL01C-drawing.pdf` | Same, mechanical drawing | | 2025-09-25 | Good Display | Frontlight FPC pinout (spec §4.8a). Same drawing as page 5 of the spec. Albert's copy was named `GDEY0426T82-FL01C.pdf`, but the title block reads GDEQ; GDEY is a different series, so save it under the GDEQ name |
| `GDEQ0426T82-FL01C-drawing-hires.jpg` | Same drawing, high-resolution export | | 2025-09-25 | Good Display | Every FPC dimension in `mechanical/reference/README.md` |
| `GDEQ0426T82-FL01C.dwg` | Same panel, CAD drawing | AutoCAD 2013 (AC1027) | received 2026-10-08 | Good Display, by email | Read 2026-10-08 (dip-m94): panel FPC taper, backplane ledge, active and viewing areas, mylar (`mechanical/reference/README.md`). It does not draw the driver IC; Good Display later said the light bar covers it. Good Display has no STEP model |
| `CV0426.pdf` | Good Display frontlight test adapter schematic | | 2026-08-28 | Good Display | Second source for the frontlight FPC pinout. Its connector labels are sloppy (a 6-pin part is marked "FPC18"), so it is corroboration, not a primary source |
| `FH34_CAT.pdf` | Hirose FH34 series catalogue | | 2026-08-01 | hirose.com | FH34SRJ has contacts on top and bottom; needs 0.3 mm FPC with stiffener |
| `J-ST-4A.pdf` | Southco ST-4A hinge assembly trade drawing | G | 2022-01-25 | Southco | ST-4A-3S-33 torque 0.3 ± 0.2 in-lbf, polymer and metal panel prep, 3.40 mm max pocket depth (`params.HINGE_CARTRIDGE`, MEC-04). States no rotation range |
| `TD-ST-4-J.pdf` | Southco ST-4A performance data | | 2006-02-24 | Southco | ST-4A-3S-33 only: 200 N single radial load, 0.03 ± 0.02 N·m, 20,000 cycles of 0 to 180° and back, at ambient, with a 0.08 kg, 60 × 75 × 6.35 mm panel. Southco confirmed on 2026-10-06 that these figures apply to the 8S |
| `J-ST-5A.pdf`, `TD-ST-5-J.pdf`, `southco_st-cte_catalog.pdf` | Southco ST-5A hinge drawing, its test data, and the ST catalogue pages | G | 2022-01-25 | southco.com | The ST-5A, weighed against the ST-4A-3S on 2026-10-07 and not chosen: Ø5.5 bore with the axis 0.45 mm off it, key reaching 4.70 to 4.80 mm from the axis, which leaves 0.7 to 0.8 mm of the 11 mm barrel's wall (MEC-07 wants 1.2); one 10S per end is 0.226 N·m ±20% |
| `esp32-s3-wroom-1_wroom-1u_datasheet_en_v1.8.pdf` | Espressif ESP32-S3-WROOM-1/1U | v1.8 | 2026-03-02 | espressif.com | Figure 11-2 WROOM-1U land pattern: U1's land fact (`kforge.facts/lands/`), including the bottom row's 0.9 x 1.5 pads. Pre-order check 2026-10-03: Table 3-1 pins 1 to 41, Table 4-1 strap defaults, §9 EPAD vias |
| `../../step/Southco-ST-4A-8S-33.STEP` | Southco ST-4A-8S-33 3D model | | 2022-11-08 | Southco, with the sample answers | Fusion reference for the knuckle pockets. Two halves of Ø4.0 × 9.5 mm on a Ø2.15 × 18 mm shaft; each key 1.5 wide, reaching 3.5 from the axis, against J-ST-4A's 1.47 slot reaching 3.7. Agrees with `params.HINGE_CARTRIDGE` |
| `../../step/Southco-ST-5A-10S-33.step` | Southco ST-5A-10S-33 3D model | SolidWorks 2018 export | 2019-01-23 | Southco, Albert's download, 2026-11-13 | The print's pressed-in pockets (`params.PRINT_ST5A`). Housing 7.5 and adapter 4.25 long on a Ø2.87 shaft; body Ø5.5 with the shaft's axis 0.45 off its centre; key 2.27 wide, its tip 4.05 from the body's centre with 2X R0.5; 2X R1.0 where the key meets the body, which J-ST-5A's figures in `params.CNC_HINGE_CARTRIDGE` did not record (`key_root_radius`). A plain bore and slot meeting in a sharp corner fouls those fillets |
| `hirose_UFL_CAT.pdf` | Hirose U.FL series catalogue | | 2025-08 | DigiKey mirror of hirose.com | p12 U.FL-R-SMT-1 land pattern (matches KiCad's stock footprint), p4 VSWR 1.3 to 3 GHz, p7 φ1.13 cable loss: the antenna relay board (`docs/schematic.md` §3.10). Hirose's 2011 edition (RS mirror) lists the (10) reel suffix and 30 matings; the 2025 table lists only (01), (60), (80), though DigiKey and LCSC still sell (10) |
| `megastar_ZX-SH1.0-3PWT_C7430445.pdf` | Megastar ZX-SH1.0-3PWT, SH 1.0 3-pin side entry | 2.0 | | LCSC C7430445 | half-b J4 (decided 2026-10-06): 20 mΩ contacts, 3.15 ±0.2 mm tall, land 0.5 × 1.7 and 1.2 × 2.5 pads, rows 3.40 apart. `xunpu_WAFER-SH1.0-3PWB_C3029342.pdf` is the same drawing at 30 mΩ max, the rejected alternative |
| `megastar_ZX-SH1.0-4PWT_C7430446.pdf` | Megastar ZX-SH1.0-NPWT family drawing (SH 1.0 side entry, 2 to 20 pins) | 2.0 | | LCSC C7430446, fetched 2026-12-11 | half-b J4, Rev B (VERIFY 25): 4-pin row A 3.00, B 6.35, C 4.60; land 0.50 × 1.70 at 1.00 pitch, mount pads 1.20 × 2.50, rows 3.40 apart; 3.15 ±0.2 tall; 1.0 A, 20 mΩ. Contacts not numbered |
| `megastar_ZX-SH1.0-NPJK_C7462664.pdf` | Megastar ZX-SH1.0-NPJK housing family drawing | A | | LCSC C7462664, fetched 2026-12-11 | The 4-pin plug for Rev B J4: A 3.00, B 7.00, C 4.40. A triangle marks one end cavity; contacts not numbered |
| `sharp_LS032B7DD02_LD-29205C.pdf` | Sharp LS032B7DD02 memory LCD specification | LD-29205C | 2018-10-31 | Sharp, via a distributor CDN | Figure 14-1 (p44): FPC tail 13.63 ±0.5 mm beyond the glass, last 4.5 mm stiffened to 0.3, 9.47 wide and centred; contacts on the back, contact 1 on the right seen from the display face (VERIFY 6, dip-d9r). Table 4-1 pin order (§3.5) |
| `SSD1677.pdf` | Solomon Systech SSD1677 EPD driver, on the GDEQ0426T82's glass | Rev 1.0 | Nov 2018 | Albert's copy, 2026-11-07 | Firmware refresh sequences (dip-7t5): p27 Display Update Control 2 (0x22) bits, 0x20 load temperature, 0x10 load LUT, 0x08 display mode 2, 0x04 display; §6.8.3 the 0x1A temperature is 12-bit, /16 = °C, so the driver's 0x5A byte is 90 °C |

## Good Display answers, 2026-10-08

By email, to questions sent about the GDEQ0426T82-FL01C. The documents above cite this list as "Good Display, 2026-10-08".

- Both FPCs, 24-pin and 6-pin frontlight: minimum inner bend radius 1 mm, bending area starting at the glass edge; 0.3 mm thick at the contacts, stiffener included.
- 24-pin FPC: gold contacts on the display (front) side, stiffener on the back. 6-pin frontlight FPC: contacts on the back.
- Frontlight pinout (1 C+, 2 C−, 3 NC, 4 NC, 5 W+, 6 W−) is correct for all FL01C production. Other sizes may differ. The FPC revision is the number printed on the FPC.
- Each 5-LED string: VF about 15 V (about 3 V per LED), no minimum current. They first gave 60 mA maximum continuous; the second reply withdraws it (below).
- Panel pins 6 and 7 can be left unconnected.
- GDR "output high voltage 0.8 V". Not usable as stated (VERIFY 10). For gate charge, refer to the Si1308EDL datasheet. Superseded by the second reply.
- The driver IC area is not shielded from light; for direct sunlight they recommend black tape over it. Its position is in the DWG. The second reply contradicts both halves of this.
- They warn that standard e-paper is not recommended for direct sunlight: UV and heat can damage the panel over time.

### Second reply, 2026-10-08

To the follow-up questions (dip-7re). Cited as "Good Display, 2026-10-08 (second reply)".

- GDR: no data beyond the first reply. Choose the MOSFET for a turn-on voltage of 0.6 V minimum, 1.5 V maximum. That is the Si1308EDL's Vgs(th) range (Vishay 63399); they still give no GDR output level or drive current.
- Frontlight: the 2025-09-25 drawing is authoritative: IF ≤15 mA per string. The 60 mA figure does not apply.
- Driver IC: already covered by the light bar. No black tape or other shielding is needed, and they will not mark its outline.
- Mylar: protective film pull-tabs, removed before assembly. Not part of the final assembly, not folded.

## NextPCB answers, 2026-10-09

By email (Riley), to the flex and stackup questions sent with the Rev A order (dip-jky). Cited as "NextPCB, 2026-10-09".

- Q1 coverlay: 12.5 µm PI plus 25 µm adhesive.
- Q2 stiffener: supplied with or without adhesive, chosen to hit the total thickness asked for; the adhesive is typically 12.5 µm.
- Q3 ENIG nickel: 3 to 5 µm.
- Q4 they will hold 0.30 ±0.03 mm over the contacts, choosing the stiffener and adhesive to land inside it.
- Q5 adhesiveless rolled-annealed copper is available on the 1-layer, 0.1 mm, 1 oz build.
- Q6 copper to edge on flex: 0.5 mm recommended, 0.3 mm minimum. The hinge flex complies.
- Q7 for 10,000 or more dynamic cycles, a bend radius of at least 30 × thickness: 3 mm on the 0.1 mm flex, in the bend zone.
- Q8 the separate `*-Stiffener.gbr` is enough; the packages are complete as sent.
- Q17 their standard 0.8 mm 2-layer board: 0.665 mm dielectric between the layers, Dk 4.4.

## Pre-order pin check, 2026-10-03

Every IC, transistor, diode, connector and switch on `main` and `half-b` checked against these: pin table, package code, footprint pad 1 and winding (no mirrored footprint), land pattern, connections and ratings. No pin, polarity or land-pattern error found.

| File | Part | Document | Revision | Used for |
|---|---|---|---|---|
| `tps63802.pdf` | U3 TPS63802 | TI SLVSEU9D | D, Jan 2021 | Table 7-1 pins, DLA0010A land, §12 layout (L2 placed per fig. 12-1), L2 in Table 10-2 |
| `bq25180.pdf` | U2 BQ25180 | TI SLUSE99C | C, Jan 2023 | Table 6-1 balls, YBG0008 land (rotation, not mirror), caps, abs max |
| `tps61099.pdf` | U11 TPS610997 | TI SLVSD88M | M, Aug 2026 | Table 5-1 balls, YFF0006 land, §6.3 COUT 10 µF min / 20 µF nom, L5 in Table 8-2. The `tps610997` symlink 404s; this is the family sheet |
| `tps61161.pdf` | U9, U10 TPS61161 | TI SLVS791E | E, Jul 2016 | Pins, DRV0006A land, OVP 37 to 39 V, SW 40 V abs max, COMP, D4/D5 choice |
| `tps22917.pdf` | U6 TPS22917 | TI SLVSDW8B | B, Dec 2021 | Table 6-1 pins, DBV0006A land, ON, CT, QOD |
| `tpd4e05u06.pdf` | U7 TPD4E05U06 | TI SLVSBO7O | O, Aug 2024 | Table 4-2 pins, DQA0010A/B land |
| `drv5032.pdf` | U8 DRV5032FA | TI SLVSDC7H | H, Dec 2024 | FA = omnipolar push-pull 20 Hz; Table 5-1 pins, DBZ0003A land |
| `max17048-max17049.pdf` | U4 MAX17048G+T10 | Maxim 19-6171 | Rev 7, Nov 2016 | Pins, CTG/QSTRT/EP to GND, abs max |
| `maxim_21-0168_tdfn-outline.pdf`, `maxim_90-0065_tdfn-land-pattern.pdf` | U4 package | Maxim 21-0168, 90-0065 | M, E | T822-3 outline and land |
| `rv-3032-c7_app-manual.pdf` | U5 RV-3032-C7 | Micro Crystal application manual | Rev 1.3, May 2023 | §2.2 pins, §9.1 land (pad centres ±0.60), §8.1 circuit |
| `rv-3032-c7_datasheet.pdf` | U5 | Micro Crystal datasheet | 1.4, Nov 2022 | Summary only |
| `usblc6-2_lcsc_C7519.pdf` | U12 USBLC6-2SC6 | ST Doc ID 11265, LCSC mirror | Rev 5, Oct 2011 | Fig. 1 pins, SOT23-6 land. st.com refused downloads; re-check against the current revision when reachable |
| `si1308edl.pdf` | Q1 Si1308EDL | Vishay 63399 | Rev C, Oct 2014 | 1 G, 2 S, 3 D; SC-70 land |
| `onsemi_MBR0530T1G.pdf` | D1 to D3, both boards (C82046) | onsemi MBR0530T1/D | Rev 8, Dec 2014 | SOD-123 pin 1 = cathode band, 30 V |
| `jscj_MBR0540_C77337.pdf` | D4, D5 (C77337 is JSCJ, not onsemi) | JSCJ MBR0520 to MBR0580 | E, Mar 2015 | Cathode bar, 40 V |
| `mcc_ESD5V0D3.pdf` | D6 | MCC ESD5V0D3 | Rev 3-2, Oct 2019 | Unidirectional, cathode on VBUS |
| `shouhan_TYPE-C-16P-CB0.8-073_C2906289.pdf` | J1 | SHOU HAN approval spec | Drawing rev A, 2018-03-28 | Pad order, slots, notch |
| `shouhan_TYPE-C-16PFS-2JCB0.8-H7.45_C3020051.pdf` | SHOU HAN TYPE-C 16PFS 2JCB0.8-H7.45 IPX8, approval spec and drawing | A0 | 2021-10-27 | LCSC C3020051, fetched 2026-12-11 | main J1, Rev B (VERIFY 26): pin table; recommended layout (notch 10.20 × 4.95, signal pads 1.00 long, 0.30 and 0.60 wide; shell pads 1.20 × 1.40 at ±5.70, staggered); nose 2.50 long past the 4.95 body, 10.04 × 4.26 with its ring; 3 A, 20 V, IPX8 |
| `gct_USB4105.pdf` | J1 contact functions | GCT USB4105 drawing | 2023-12-18 | Type-C contact IDs to functions (the SHOU HAN drawing names IDs only) |
| `molex_104031-0811_C585350.pdf` | J2 microSD | Molex SD-104031-001 | B2 | Pin map, card-detect pads |
| `jst_eSH.pdf` | `half-b` J4 | JST SH catalogue | Oct 2024 | Side-entry layout, pin 1 position. LCSC's PDF for C160403 is the old SR/SZ catalogue |
| `panasonic_EVQP7A01P_C79167.pdf`, `panasonic_EVQP7J01P_C2828254.pdf` | SW1 to SW4 | Panasonic EVQP7 | Sep 2013; ANCTB21E 2017-03 | 1-1′ and 2-2′ joined inside |
| `murata_DFE201612E_C668312.pdf` | L2 | Murata JTE243A-0006B-01 | -01 | Isat 5.5 A, land |
| `tdk_VLS201610CX_C2041554.pdf` | L5 | TDK VLS201610CX-1 | 2018-07-10 | Isat 1.31 A max against the TPS610997's 1.25 A limit |
| `samsung_CL21A226MAQNNNE_spec.pdf` | C8, C29, C30 | Samsung reference spec sheet | Issued 2024-05-09 | X5R, 0805 body. No per-part DC-bias data: the 5 V reading in VERIFY 19 comes from Samsung's product-page curve |
| `sunlord_SWPA_series_rev2021-05-15.pdf` | L1, L3, L4 | Sunlord SWPA catalogue | 2021-05-15 | Isat and land (L3/L4 are SWPA5020S; the footprint name says 5040S, same land) |

Panel connector, re-checked 2026-10-03 against `GDEQ0426T82-FL01C.pdf` (rev 1.0, 2025-10-05): §5 Module Interface pins 1 to 24 match `main` J3 and `half-b` J2 exactly (BS1 to GND selects 4-wire SPI; VPP open, as in the reference circuit), and §8.2 Reference Circuit matches both boards part for part, diode orientation included. Its L1 note reads "refer to NR3015: Io=500mA(max)"; L1's 0.35 A rating rests on VERIFY 18.
| `seiko_CPH3225A_spec_STDE-B-CPH3225A1AG-0019-1.pdf` | Seiko CPH3225A product specification, with capacitor drawing 3048 CPH1 rev 1 and reliability data | 01 | 2018-04-24 | DigiKey (Seiko standard spec sheet), fetched 2026-12-11 | main C38, Rev B (VERIFY 27): 3.3 V max charge; 4.0 µAh nominal (3.3 to 2.0 V at 5 µA), 3.5 µAh min at 24 °C, 2.1 µAh at −20 and 60 °C; 160 Ω (850 Ω max initial at 24 °C); recommended land 1.4 × 1.4 pads, 3.6 overall; metal top is the negative terminal; leak current curve (reference only) |
| `seiko_CPH3225A_CP3225A.pdf` | Seiko CPH3225A / CP3225A one-page datasheet | | | DigiKey, fetched 2026-12-11 | Summary figures only; the spec above is the authority |
