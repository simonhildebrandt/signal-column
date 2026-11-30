# Signal Column: project status

The running record of where the build is up to: what's decided, what's still open, what's
been bought, and what's next. Update it whenever something changes. Add a dated line to the
log at the bottom.

## Next steps

Bench prototype (one controller, a few screens), before cutting the skin:

- [ ] Buy the prototype parts (see Parts below)
- [ ] One screen running a LovyanGFX demo
- [ ] Measure each real module with calipers → update `board_mm` in `layout.json` →
      `node layout_tool.mjs pack` → `check` → `python3 make_template.py`
- [ ] 3–4 screens on one SPI bus with separate CS. Measure fps, using 15–20 cm wires
- [ ] Play pre-sliced RGB565 frames from SD (use 4-bit SDMMC if the board supports it).
      Is SD read speed enough for ~5–8 MB/s per board?
- [ ] Two boards in sync over the frame-tick wire
- [ ] WS2812s through the 74AHCT125
- [ ] One mechanical mount on scrap styrene: nipple + C-spacer + nut. Check the stack height and that the wires fit through
- [ ] Order the end-cap `test` segment and check the skin fit. Adjust `channel_clearance`
- [ ] Cut the skin, order both caps, build

Software still to write: the PC slicer (video → per-screen RGB565 frames from `layout.json`)
and the ESP32 player firmware.

## Parts

| Part | Qty | Status | Notes |
|---|---|---|---|
| ESP32-S3 dev board with PSRAM (e.g. DevKitC-1 N16R8) | 3 (+1 spare) | | 2 needed for the prototype |
| 2.0" ST7789 240×320 IPS | 2 | | |
| 1.69" ST7789 240×280 IPS | 4 | | |
| 1.14" ST7789 135×240 IPS | 3 | | |
| 1.28" GC9A01 240×240 round | 1 | | |
| microSD breakout (if the board has no slot) + cards | 3 | | |
| WS2812 LEDs (fit a Ø6.3 hole) | 12 + spares | | |
| 74AHCT125 level shifter | 1–3 | | |
| M10×1 hollow lamp nipple, 15 mm | 10 | | |
| M10 thin lamp nuts | 20 | | 1 glued to the C-spacer, 1 inside |
| M10 washers | 10 | | |
| 1 mm styrene sheet, A4 or larger | 1–2 | | |
| M4 threaded rod 200 mm + 2 nuts | 1 | | cut to ~159 mm |
| 5 V 3 A supply | 1 | | barrel plug for the bench |
| Barrel jack → screw terminal adapter | 1 | | bench only |
| USB-C power-only breakout (5.1 kΩ on CC) | 1 | | finished product, optional |
| 3 A polyfuse, 1000 µF capacitor, perfboard, screw terminals | 1 | | power distribution |
| Thin dark wire (ribbon or silicone 28–30 AWG) | | | 6–8 wires per screen |
| Printed end caps (`stl/`), black MJF nylon | test, then 2 | | |

## Decisions (and why)

- **Form:** a Ø80 × 150 mm column. Screens sit on a 240° arc at the front. There's a 30 mm
  slot at the back for the ESP32 rack. A 240° arc instead of 270° avoids wasting screens
  where nobody looks.
- **Screens:** 10 screens: 2 × 2.0", 4 × 1.69", 3 × 1.14" and 1 × 1.28" round. They're tilted
  12–22° and packed by `layout_tool.mjs`. With 17 in the first sketch, there were too many to
  manage.
- **LEDs:** 12 × WS2812, driven through a 74AHCT125, because they need 5 V logic.
- **Controllers:** 3 × ESP32-S3 with PSRAM, each driving a group of screens on one SPI bus.
  Only CS is per-screen. Node and CS assignments are in `layout.json`.
- **Video:**
  - It's sliced ahead of time on a PC into raw RGB565 frames for each screen, stored on SD.
  - A GPIO "frame tick" from the master board keeps the boards in sync.
  - Modes: label wrap, front projection, or separate feeds.
- **Bandwidth:** about px × 2 bytes × fps. The budget is about 8 MB/s per board. Node 3 needs
  about 5.6 MB/s at 12 fps.
- **Skin:**
  - It's made flat and rolled. Flat size: 218.6 × 150 mm of 1 mm styrene, which fits A4.
  - Mark it out with the 1:1 template.
  - Pre-curve it on a 70–75 mm former.
  - Chosen because there's no 3D printer at home.
- **Screen mount:**
  - A hollow M10×1 lamp nipple, 15 mm long, glued to the centre of each screen's back. It
    goes through a Ø10.5 hole.
  - Stack, from the screen inwards: board, 3 mm C-shaped spacer (6–7 mm gap for the wires),
    a nut glued to the spacer, skin, washer, nut. The screen stands about 6 mm proud.
  - Rejected: a hacksaw slot in the nipple or a side-drilled hole (both weaken it), and a
    side-entry lamp coupler (it adds 15–20 mm of standoff).
- **End caps:**
  - Printed by a service (`end_cap.scad`): Ø86.4 × 10 mm, with a channel 5 mm deep and
    1.4 mm wide that stops at the back slot.
  - An M4 tie rod clamps both caps. The column is 160 mm tall overall.
  - The bottom cap has a cable hole and the top cap has vents.
- **Power:**
  - 5 V 3 A. The ESP32s are powered through their 5V pins.
  - A 3 A polyfuse and a 1000 µF capacitor at the input.
  - Avoid MB102 breadboard power modules, because they're too weak.

## Open questions and risks

- The board sizes in `layout.json` are estimates. Measure real modules, then re-pack.
- SD read speed and SPI fps at the column's real wire lengths are unproven, so test them
  first.
- The end-cap channel fit is unproven, so print the test segment first.
- For the power entry, choose between a cable through the 7 mm hole (the look) and a
  USB-C breakout in the bottom cap. The latter needs a change to `end_cap.scad`.
- Skin cutting: by hand (score and snap, step drill), or a laser service that accepts
  polystyrene/HIPS. Never PVC.
- Calibration (ArUco markers or a live alignment grid) can come later. `layout.json` is the
  reference.

## Links

- 3D mockup: https://claude.ai/artifact/UvKpd9auMsSMmdrsoUHRt1. To republish it, publish
  `mockup.html` with `layout.json` alongside.

## Log

- 2026-11-30: Design settled: layout, template, mount, end caps (STLs exported). Next:
  prototype parts.
