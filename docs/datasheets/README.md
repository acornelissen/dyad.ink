# Datasheets

Vendor PDFs live here locally and are **not committed**: the repo will go public and the documents aren't ours to publish. This index records exactly which revision each design decision was checked against.

| File | Part | Revision | Date | Source | Used for |
|---|---|---|---|---|---|
| `GDEQ0426T82-FL01C.pdf` | GDEQ0426T82-FL01C panel with frontlight | 1.0 | 2025-10-05 | Good Display | Pin map, reference circuit (`docs/schematic.md` §3.3), outline and stack (spec DSP-04) |
| `GDEQ0426T82-FL01C-drawing.pdf` | Same, mechanical drawing | | 2025-09-25 | Good Display | Frontlight FPC pinout (spec §4.8a). Same drawing as page 5 of the spec. Albert's copy was named `GDEY0426T82-FL01C.pdf`, but the title block reads GDEQ; GDEY is a different series, so save it under the GDEQ name |
| `GDEQ0426T82-FL01C-drawing-hires.jpg` | Same drawing, high-resolution export | | 2025-09-25 | Good Display | Every FPC dimension in `mechanical/reference/README.md` |
| `CV0426.pdf` | Good Display frontlight test adapter schematic | | 2026-08-28 | Good Display | Second source for the frontlight FPC pinout. Its connector labels are sloppy (a 6-pin part is marked "FPC18"), so it is corroboration, not a primary source |
| `FH34_CAT.pdf` | Hirose FH34 series catalogue | | 2026-08-01 | hirose.com | FH34SRJ has contacts on top and bottom; needs 0.3 mm FPC with stiffener |
| `esp32-s3-wroom-1_wroom-1u_datasheet_en_v1.8.pdf` | Espressif ESP32-S3-WROOM-1/1U | v1.8 | 2026-03-02 | espressif.com | Figure 11-2 WROOM-1U land pattern: U1's land fact (`forge.facts/lands/`), including the bottom row's 0.9 x 1.5 pads |
