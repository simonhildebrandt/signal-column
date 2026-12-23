# Signal Column: project status

The running record of where the build is up to: what's decided, what's still open, what's
been bought, and what's next. Update it whenever something changes. Add a dated line to the
log at the bottom.

## Next steps

Bench prototype (one controller, a few screens), before cutting the skin:

- [ ] Buy the prototype parts (see Parts below)
- [x] Flash `firmware/` to one board: check it reports 16 MB flash and ~8 MB PSRAM
- [x] One screen running a LovyanGFX demo (the 1.14" ST7789, screen G)
- [x] Measure each real module with calipers → update `board_mm` in `layout.json` →
      `node layout_tool.mjs pack` → `check` → `python3 make_template.py`
- [ ] 3–4 screens on one SPI bus with separate CS. Measure fps, using 15–20 cm wires
- [ ] Play pre-sliced RGB565 frames from SD (use 4-bit SDMMC if the board supports it).
      Is SD read speed enough for ~5–8 MB/s per board?
- [ ] Two boards in sync over the frame-tick wire
- [ ] WS2812s through the 74AHCT125
- [ ] One mechanical mount on scrap styrene: nipple + C-spacer + nut. Check the stack height and that the wires fit through
- [ ] Get `caps-cut.svg` laser cut in 3 mm acrylic (caps, C-spacers, spine, fit coupon). Check the
      skin in the coupon slots and adjust `--clearance` if needed
- [ ] Cut the skin by hand from the template (1 mm styrene), glue up the caps, build
- [ ] Once the bench prototype works: design the controller card PCB in KiCad (see the
      controller cards decision), re-run the clash check with its outline, order 5

Software still to write: the PC slicer (video → per-screen RGB565 frames from `layout.json`)
and the ESP32 player firmware.

## Parts

| Part | Qty | Status | Notes |
|---|---|---|---|
| ESP32-S3 dev board with PSRAM: DevKitC-1 style, N16R8, two USB-C | 5 | arrived | 3 for the column, 2 spare / prototype |
| 2.0" ST7789 240×320 IPS | 2 | bought, 1 arrived | measured: board 38 × 62 mm, glass centred. Generic "ST7735/ILI9341" breakout with its own SD slot (unused). Check the back has a flat Ø20 area at the centre for the nipple and C-spacer |
| 1.69" ST7789 240×280 IPS | 4 | bought, 0 arrived | measured: board 30 × 48 mm, glass centred |
| 1.14" ST7789 135×240 IPS | 3 | bought, 1 arrived | measured: board 27 × 30 mm (30 along the glass's long side), glass roughly centred |
| 1.28" GC9A01 240×240 round | 1 | arrived | measured: 45 × 36 mm overall, a Ø36 disc with the glass on it plus a pin tab 23 mm wide, 9 mm past the disc |
| microSD breakout + cards | 3 | bought | Adafruit 4682 chosen (~24 × 21 mm; pins 3V GND CLK D0 CMD D3 D1 DAT2 DET). | The boards have no SD slot. **Must bring out all of CLK, CMD, DAT0–DAT3 with no level shifter** (a plain SDIO breakout: Adafruit 4682 "Micro SD SPI or SDIO, 3V only", which has pull-ups, or SparkFun BOB-00544 Transflash breakout). **Not** the SparkFun "Level Shifting microSD Breakout" or 5 V Arduino SD modules: SPI-only behind a level shifter, no 4-bit SDMMC. Check the labels: you want D0–D3 + CMD + CLK, not just CS/DI/DO/SCK |
| 10 kΩ resistors | | | not needed: the Adafruit 4682 has 47 kΩ pull-ups on board |
| WS2812 5 mm through-hole LEDs + Ø6.3 clips | 12 + spares | to buy (not found) | check the pinout and colour order of the exact part |
| 100 nF ceramic capacitors | 13 + spares | bought | one across 5 V/GND at each LED, one at the 74AHCT125 |
| 330 Ω resistor | 1 | have | LED data line, before L0 |
| JST PH or XH 3-pin pair | 1 | | LED chain to the spine board |
| 26 AWG silicone wire, 2 colours | ~1 m each | | LED 5 V and GND |
| 74AHCT125 level shifter | 1–3 | arrived | |
| M10×1 hollow lamp nipple, 15 mm | 10 | | |
| M10 thin lamp nuts | 20 | | 1 glued to the C-spacer, 1 inside |
| M10 washers | 10 | | |
| 1 mm polystyrene sheet, 155 × 305 mm | | bought | skin (218.6 × 150) along the 305 side; offcut ~86 × 155 for the mount test and coupon check |
| 3 mm acrylic, laser cut from `caps-cut.svg` (~186 × 259 mm) | 1 sheet | | caps, C-spacers, spine plate, fit coupon |
| Acrylic cement (e.g. Weld-On 4) | 1 | | glues the cap layers |
| M4 dome nut + washer, thin M4 nut | 1 each | | top / bottom of the tie rod |
| Small rubber feet | 4 | | under the bottom cap |
| M4 threaded rod 200 mm | 1 | | cut to ~160 mm |
| 5 V 3 A supply | 1 | arrived | barrel plug for the bench |
| Barrel jack → screw terminal adapter | 1 | arrived | bench only |
| USB-C power-only breakout (5.1 kΩ on CC) | 1 | | finished product, optional |
| 3 A polyfuse, 1000 µF capacitor, perfboard, screw terminals | 1 | | power distribution |
| Thin dark wire (silicone 28–30 AWG) | | | for the shared bus wiring on the spine boards, and the LED data hops (a third colour, e.g. yellow or white, helps) |
| 1.25 mm (Molex PicoBlade-style, "Micro JST 1.25") 6-pin pairs with wires on **both** halves, ~10 cm leads | 10 + spares | | one per screen. Housing must be ≤ ~9.5 × 3.3 mm to pass the Ø10.5 skin hole. Not JST GH (bigger, latched). Kits with one bare half are board sockets |
| 2.54 mm female header strip | 2 × 22-pin per ESP32 | | the ESP32s plug into the spine perfboards |
| Breadboards + Dupont jumpers (M-M, M-F, some 15–20 cm) | 2 per ESP32 on the bench | | bench prototype only; the ESP32 is too wide for one breadboard |
| Heatshrink (small) for labels and joints | | | label both halves A–J |
| Printed end caps (`stl/`), black MJF nylon | | | alternative to the acrylic caps |

## Decisions (and why)

- **Form:** a Ø80 × 150 mm column. Screens sit on a 240° arc at the front. There's a 30 mm
  slot at the back for the ESP32 rack. A 240° arc instead of 270° avoids wasting screens
  where nobody looks.
- **Screens:** 10 screens: 2 × 2.0", 4 × 1.69", 3 × 1.14" and 1 × 1.28" round. They're tilted
  12–22° and packed by `layout_tool.mjs`. With 17 in the first sketch, there were too many to
  manage.
- **LEDs:** 12 × WS2812, driven through a 74AHCT125, because they need 5 V logic.
  - One chain, wired in a short route (about 45 cm instead of 87 cm in the old numbering).
    `layout.json` stores LEDs in chain order, so the index is the firmware index.
    `layout_tool.mjs` keeps it that way and warns about wires passing over a screen's nut.
  - Wired flat on the inside face before rolling, with a 100 nF capacitor at each LED and
    330 Ω in the data line. The chain unplugs at one 3-pin connector.
- **Firmware:** PlatformIO (in VS Code or on the command line) with the Arduino framework, in
  `firmware/`. Why: same Arduino code and libraries the owner knows, but the N16R8's flash and
  octal-PSRAM settings live in `platformio.ini` instead of IDE menus, one environment per node,
  and OTA built in. Platform is pioarduino (the official one stopped at Arduino core 2.x).
  Pins and each node's screens are generated from `layout.json`. Screens: LovyanGFX, not
  TFT_eSPI (problems on the S3 with current cores). Plain ESP-IDF only if Arduino gets in the way.
- **Controllers:** 3 × ESP32-S3 with PSRAM, each driving a group of screens on one SPI bus.
  Only CS is per-screen. Node and CS assignments are in `layout.json`.
  - Each ESP32 plugs into female header strip on a perfboard on the spine. The perfboard splits
    its bus to its 3–4 screens and carries their 1.25 mm connector leads, soldered in at the bare end.
  - The boards are N16R8, whose octal PSRAM uses GPIO 35, 36 and 37 internally. Don't assign
    those to screens or LEDs.
  - Pins (proposed, confirm on the bench) are in `layout.json` under `controllers`, the same on
    every board: SCK 12, MOSI 11, DC 13, CS 4/5/6/7, SD CMD 39, CLK 40, D0–D3 41/42/2/1, card detect 8,
    frame tick 9, LED data 21 (master only, node 1). 12 and 11 are the SPI peripheral's native
    pins, the fastest path, and node 3 needs a ~50 MHz bus. The six SD pins sit side by side
    on one header row. Avoided: strapping pins (0, 3, 45, 46), USB (19, 20), serial (43, 44),
    PSRAM (35–37) and the on-board RGB LED (48, or 38 on some boards; check yours).
    `node layout_tool.mjs check` checks for clashes and reserved pins.
  - **Controller cards** (`controller_card.scad`, a sketch with estimated sizes): one perfboard
    per node, carrying the ESP32 in female header strips and the Adafruit 4682 SD breakout
    on its outer face. The cards stand upright in the back wedge, two on one face of the
    spine and one on the other above the power board. Why: the screens' inside hardware fills
    the front of the column to ~20 mm from the centre, so horizontal cards (USB at the slot)
    hit screens. The SD breakout (~22 × 21 mm) doesn't fit between the header rows (~20 mm).
    Consequence: USB and SD aren't reachable when installed, so flash on the bench, then
    use OTA updates and Wi-Fi uploads, or take the card out. The fit is tight (<1 mm), so
    re-run the clash check with the real board sizes.
  - **Plan: prove it on a breadboard, then a custom PCB** (no hand-wired stripboard cards). The
    ESP32 needs two breadboards side by side (it's too wide for one). Keep the screen leads at
    the real 15–20 cm. Breadboard contacts make SPI speed results a little pessimistic. The bench prototype settles SPI speed,
    SD throughput, sync, screen VCC and board sizes. Then a KiCad carrier board in the card's
    exact outline (~66 × 26 mm) with standoff holes. One design for all three nodes, with the
    master-only parts (74AHCT125, 330 Ω, LED connector) left off nodes 2 and 3. 1.25 mm (PicoBlade-style) SMD
    sockets for the screens. Optionally an on-board microSD socket instead of the breakout,
    which removes the 6 mm breakout stack and gives back most of the fit margin.
    If a hand-wired card is ever needed: ~100 joints and 30–40 wires. On stripboard, run the
    strips across the card as the shared bus and cut them between the ESP32's header rows.
- **Video:**
  - It's sliced ahead of time on a PC into raw RGB565 frames for each screen, stored on SD.
  - A GPIO "frame tick" from the master board keeps the boards in sync.
  - Modes: label wrap, front projection, or separate feeds.
- **Frame rate:** play at 24 fps or less, and avoid rates near the panels' ~60 Hz refresh or half
  of it (30). The screens' tearing-effect (TE) pin isn't brought out, so frame writes can't be
  synced to the refresh. On the bench (screen G, 80 MHz), 12 and 24 fps looked fine, 30 marginal,
  and at 60 the split line stood still mid-screen. If ever needed, the panel refresh rate can be
  raised in software to move the bad rates.
- **Bandwidth:** about px × 2 bytes × fps. The budget is about 8 MB/s per board. Node 3 needs
  about 5.6 MB/s at 12 fps.
- **Skin:**
  - It's made flat and rolled. Flat size: 218.6 × 150 mm of 1 mm styrene, which fits A4.
  - Cut by hand, at least for the prototype: mark it out with the 1:1 template, score and
    snap, step drill.
  - Rejected for now: 0.3 mm Mylar polyester (the only laser-cut plastic offered; about 1/20
    as stiff in bending as 1 mm styrene) and laser-cut aluminium from Ponoko (shipping too
    expensive). Heat-formed acrylic was considered: extruded acrylic shrinks when reheated, so
    the holes would drift, and it cracks near clamped nuts.
  - `skin-cut.svg` (300 × 300 laser file) is still generated, in case a service turns up.
  - Pre-curve it on a 70–75 mm former.
  - Chosen because there's no 3D printer at home.
- **Screen mount:**
  - A hollow M10×1 lamp nipple, 15 mm long, glued to the centre of each screen's back. It
    goes through a Ø10.5 hole.
  - Stack, from the screen inwards: board, 3 mm laser-cut acrylic C-spacer (Ø20, with a Ø8
    hole that stops the nipple and a 7 mm opening for the wires), a nut glued to the spacer, skin, washer, nut. The screen stands about 6 mm proud.
  - Rejected: a hacksaw slot in the nipple or a side-drilled hole (both weaken it), and a
    side-entry lamp coupler (it adds 15–20 mm of standoff).
- **Screen wiring and connectors:**
  - 6 wires per screen, in this order: VCC, GND, SCK, MOSI, DC, CS. GND sits next to SCK to
    help the clock signal. RST and BL are tied to VCC at the screen end. The ST7789 and GC9A01
    are reset by software command at startup, and the backlight is always fully on. To get
    brightness control later, go to 7 pins and share one BL line per ESP32.
  - Each screen has a pigtail: a short lead soldered to its pads, threaded through the nipple
    before the nipple goes on, ending in a 1.25 mm (Molex PicoBlade-style, sold as "Micro JST
    1.25") 6-pin connector. The matching half is on a lead from the ESP32's spine board. The
    join is inside the column. Put the smaller female housing (PicoBlade 51021 style, 9.25 ×
    3.2 mm) on the screen and the larger plug on the spine side.
  - Why 1.25 mm (changed from JST SH 1.0 mm on 2026-12-19): SH wire-to-wire pairs with wires on
    both halves couldn't be found. The 1.25 mm female housing's diagonal (~9.8 mm) still passes
    the Ø10.5 skin hole, with ~0.7 mm to spare. It does **not** pass the inside M10×1 nut (bore
    ~8.9 mm), and SH only just did (~8.5 mm diagonal). So the inside washer and nut go on over
    the bare wires: lift each crimped pin out of the housing with a needle (photo the order
    first), thread the six wires through the nut and washer, then click the pins back in. No
    crimp tool is needed. Taking a screen off means doing the same in reverse. JST GH and
    anything larger don't fit the skin hole. Dupont (2.54 mm) is too big and works loose, so
    it's only for first bench tests.
  - For the custom PCB (planned), use 1.25 mm PicoBlade-style SMD sockets on the board, with
    each screen's pigtail being the female half of a pair. On the breadboard, use Dupont
    jumpers.
  - Every screen uses the same pinout. CS is chosen on the spine side, so a screen plugged into
    the wrong lead only shows the wrong video. The connectors are keyed. Label both halves A–J.
  - Don't fit the 2.54 mm header pins that come with the modules. Solder the pigtail to the pads.
  - The same spine-board harness is used on the bench, so the bench test checks the real wiring.
- **End caps:**
  - Laser-cut 3 mm acrylic (`make_caps.py` → `caps-cut.svg`), two layers glued per cap: a
    full base disc and a channel layer with the channel cut through it, so the channel is
    3 mm deep. Ø86.1 mm. A laser can't cut a groove part-way through, so the layers make the
    channel and the sockets. The channel stops at the back slot, so the channel layer stays
    in one piece. Cheaper and easier to source than printing.
  - The spine (the ESP32 rack plate) is on the same sheet: 149.5 × 22 × 3 mm, standing in
    the caps' spine sockets. It's solid for now, because how the ESP32s mount isn't decided.
    The DevKitC-1 has no mounting holes, so the likely route is perfboard carriers with header
    sockets fixed to the plate. Two boards on one face and one on the other, since three
    stacked (~190 mm) don't fit in 150. It's 0.5 mm shorter than the skin so the caps clamp
    on the skin.
  - The printed design (`end_cap.scad`, Ø86.4 × 10 mm, 5 mm channel) is kept as the alternative.
  - An M4 tie rod clamps both caps: a hex nut trap in the bottom only and a dome nut on top.
    With nuts trapped at both ends the rod can't be tightened. The column is 156 mm tall overall.
  - The bottom cap has a cable hole and the top cap has vents.
- **Power:**
  - 5 V 3 A. The ESP32s are powered through their 5V pins.
  - A 3 A polyfuse and a 1000 µF capacitor at the input.
  - Avoid MB102 breadboard power modules, because they're too weak.

## Open questions and risks

- Controller card fit is tight (<1 mm) with estimated board sizes. Measure the real ESP32s and SD
  breakouts, update `controller_card.scad`, re-run its clash check.
- All four board sizes in `layout.json` are measured. Check the other modules of each type
  match as they arrive.
- SD read speed and SPI fps at the column's real wire lengths are unproven, so test them
  first.
- The end-cap channel fit is unproven. Check it with the fit coupon on the acrylic sheet.
- The M10 lamp nut and nipple sizes are assumed (nut ≤ Ø20 across corners, bore < Ø8). Check
  them against the real parts before cutting the spacers.
- For the power entry, choose between a cable through the 7 mm hole (the look) and a
  USB-C breakout in the bottom cap. The latter needs a change to `end_cap.scad`.
- Skin cutting: by hand for now. No Australian laser service found that cuts styrene. Never PVC.
- Calibration (ArUco markers or a live alignment grid) can come later. `layout.json` is the
  reference.

- The 2.0" modules bought are ILI9225 176×220 boards (probably TN, not IPS), not the 240×320
  ST7789 IPS the listing described. LovyanGFX's ILI9225 driver doesn't work with them (the
  TFT_22_ILI9225 library does, by software and hardware SPI). Decide: replace both with genuine
  2.0" ST7789 240×320 IPS modules (recommended), or keep them and support a second driver.

## Links

- 3D mockup: https://claude.ai/artifact/UvKpd9auMsSMmdrsoUHRt1. To republish it, publish
  `mockup.html` with `layout.json` alongside.

## Log

- 2026-11-30: Design settled: layout, template, mount, end caps (STLs exported). Next:
  prototype parts.
- 2026-12-06: `make_template.py` also writes `skin-cut.svg`, a laser cut file (outline, Ø10.5
  M10 nipple holes, LED holes, front-centre score ticks), centred on 300 × 300 mm stock for the
  laser service, which recommends Mylar polyester. Briefly re-generated for 0.3 mm, then
  reverted (see 2026-12-07).
- 2026-12-07: Skin back to 1 mm styrene, cut by hand (Mylar too thin, Ponoko aluminium
  shipping too expensive). New `make_caps.py` → `caps-cut.svg`: two-layer 3 mm acrylic
  caps, 12 C-spacers and a channel fit coupon. Printed caps kept as the alternative.
- 2026-12-08: Spine plate (149.5 × 22 mm, solid) added to `caps-cut.svg`. Holes to come once
  the ESP32 mounting is known.
- 2026-12-09: Screen connectors decided: 6 wires (RST and BL tied to VCC at the screen), JST SH
  1.0 mm 6-pin wire-to-wire pairs, with a pigtail on each screen threaded through the nipple.
- 2026-12-09: LEDs renumbered into wiring order (L0 → L11, 446 mm chain). `layout_tool.mjs`
  orders LEDs as a chain (`chain` command) and flags wires near screen nuts. The template
  draws the route. LED wiring notes and parts added.
- 2026-12-09: ESP32-S3 boards ordered (5 × DevKitC-1 style, N16R8). GPIO 35–37 are reserved
  for PSRAM. JST SH pairs must have wires on both halves; the ESP32s plug into header strip
  on the spine perfboards.
- 2026-12-09: 1 mm polystyrene sheets bought (155 × 305 mm). The skin fits with 5 mm spare in height.
- 2026-12-09: Proposed controller pins added to `layout.json` (`controllers`), checked by
  `layout_tool.mjs check`. SD breakout warning added to parts: it must be 4-bit-capable, with
  no level shifter.
- 2026-12-09: `controller_card.scad`: sketch of the controller card and a clash check against
  the screens, LEDs, skin and caps (reads `layout.json`). Cards must stand upright in the back
  wedge. USB/SD only reachable with the card out, so plan on OTA.
- 2026-12-09: SD breakout pinout confirmed from a photo (Adafruit 4682: all six SDIO lines,
  DET and built-in 47 kΩ pull-ups). Card detect assigned to GPIO 8. Breakout ~24 × 21 mm;
  `controller_card.scad` updated (pin row along the card) and the clash check still passes.
- 2026-12-09: Plan: prove the controller card on a breadboard, then a custom KiCad PCB (one design
  for all nodes, JST SH SMD sockets, optional on-board microSD). Fixed the SD breakout in
  `controller_card.scad`: its pins now come through between the ESP32's header rows.
- 2026-12-16: README: added 74AHCT125 level-shifter wiring (pin table, master node only, common ground).
- 2026-12-16: `controller_card.scad`: 74AHCT125 (DIP-14 + 100 nF) on the master card, under the ESP32 between the header rows; fits with or without a socket, clash check still empty.
- 2026-12-16: `controller_card.scad`: added the 330 Ω resistor and JST PH 3-pin LED connector (side entry, outer face) to the master card. Master moved to the +x card, nearest L0. Clash check still empty.
- 2026-12-16: Set up the PlatformIO project in `firmware/` (environments node1–3, N16R8 flash/PSRAM settings, pin header generated from `layout.json`, first sketch prints the board info and screens, blinks the RGB LED). Installed PlatformIO with Homebrew; all three nodes build (pioarduino 61.4.0, Arduino-ESP32 4.0.0). Not yet flashed to a board.
- 2026-12-18: Screens (all 10), WS2812 LEDs and the 5 V supply bought. Still to buy: the rest of the electronics in Parts.
- 2026-12-18: ESP32-S3 boards arrived (with header strips), microSD breakouts and cards bought.
- 2026-12-18: 74AHCT125 level shifter bought.
- 2026-12-18: Barrel jack → screw terminal adapter ordered.
- 2026-12-18: 330 Ω resistors on hand (from stock).
- 2026-12-18: WS2812 LEDs not found after all, back on the shopping list.
- 2026-12-19: Arrived: ESP32-S3 boards, 74AHCT125, 5 V supply, barrel jack adapter, and the first screens (1 × 2.0", 1 × 1.14", the round 1.28"). 100 nF capacitors bought. Enough to start the bench prototype.
- 2026-12-19: Screen connectors changed from JST SH 1.0 mm to 1.25 mm PicoBlade-style 6-pin pairs (SH wire-to-wire pairs couldn't be found). The 1.25 housing passes the Ø10.5 skin hole but not the inside M10 nut, so the inside nut and washer go on over the bare wires with the pins lifted out of the housing.
- 2026-12-19: 1.14" module measured: 27 × 30 mm (estimate was 19 × 38). Re-packed (`pack`, then `leds --spacing 18` to keep LED wires off the screen nuts): smallest board gap 4.0 mm (was 3.3), one LED detour (L10 → L11 round screen I). Node and CS assignments unchanged. Controller card clash check still empty. Template and laser files regenerated; the PDF needs re-printing from `skin-template.html`.
- 2026-12-19: Round module measured: 45 × 36 mm, a Ø36 disc plus a pin tab. New `tab_mm` field for round modules ([20, 9], width assumed); `layout_tool.mjs`, `make_template.py` and `mockup.html` handle it. Re-packed: smallest board gap 3.6 mm, closest to an edge 4.7 mm; one LED detour (L0 → L1 round screen C); LED chain 392 mm. Node and CS assignments unchanged. Clash check still empty. Template regenerated; the PDF needs re-printing.
- 2026-12-19: 2.0" (38 × 62 mm) and 1.69" (30 × 48 mm) modules measured, both with the glass centred. All four sizes now measured. Re-packed; the first result put screen H's inside hardware 0.8 mm into the upper −x controller card, so H moved 2 mm forward (u 63), A 2 mm (u 21) and E 1 mm (u −14) by hand. Smallest board gap 2.7 mm (B–E), closest to an edge 4.7 mm. LED chain 456 mm, no detours. Clash check empty. Node and CS assignments unchanged. Template regenerated; the PDF needs re-printing.
- 2026-12-19: 3D mockup artifact updated with the measured layout (round tab shown).
- 2026-12-19: Round module's tab measured: 23 mm wide (`tab_mm` [23, 9]). Layout unchanged (gaps and clash check the same); template and mockup updated.
- 2026-12-20: First board flashed (node 1): ESP32-S3 rev 2, 16 MB flash, 8192 KB PSRAM (8188 KB free), 344 KB heap. The `platformio.ini` memory settings are confirmed. Removed `monitor_filters = esp32_exception_decoder` (pioarduino dropped it; it only warned).
- 2026-12-20: On-board RGB LED confirmed on GPIO 48 (cycles red, green, blue), so GPIO 38 is free.
- 2026-12-21: One-screen bench test written (`firmware/src/main.cpp`, `include/screens.h`, LovyanGFX 1.3.1): test card, then SPI speed test at 40/60/80 MHz pushing byte-swapped RGB565 frames from PSRAM by DMA. Builds; not yet run on a screen. First screen: the 2.0" (B) on node 1, VCC from 3V3, RST and BL tied to 3V3.
- 2026-12-21: The 2.0" breakout is labelled "ST7735/ILI9341" (a generic board), so the chip may be an ILI9341 rather than the ST7789 the listing gave. Added a `-DFORCE_ILI9341` build flag in `firmware/include/screens.h` (no inversion for ILI9341). Builds both ways. To confirm on the bench.
- 2026-12-21: First screen speed test (2.0" B, short wires, frames from PSRAM by DMA): 40 MHz 32.5 fps / 4.99 MB/s, 60 MHz the same (the S3 divides an 80 MHz clock by whole numbers, so 60 falls back to 40), 80 MHz 65 fps / 9.98 MB/s. The PSRAM-to-SPI path keeps up with the bus at both. 80 MHz is needed for node 3 (5.6 MB/s); still to check: clean picture at 80 MHz, and 80 MHz over 15-20 cm wires.
- 2026-12-21: The 2.0" module flickers black/white with the ST7789 driver. Its pins (VCC GND GND NC NC NC CLK SDA RS RST CS, no backlight pin, separate SD pins) match the common 2.0" ILI9225 176x220 module, not a 240x320 ST7789. Added `-DFORCE_ILI9225` (LovyanGFX has a driver); the bench test now sizes its frames from the driver. To confirm on the bench, then decide whether to keep it (176x220, probably not IPS) or replace it.
- 2026-12-21: ILI9225 driver gave the same flicker. LovyanGFX's ILI9225 start-up has no software reset, so RST tied to VCC may be why. Added bench options `-DTFT_RST=<gpio>` (RST from a GPIO; 14 is free, beside 13) and `-DNO_SPEED_TEST` (leave the test card up). If a screen needs a hardware reset, the column design (RST tied to VCC) has to change: one shared RST line per ESP32.
- 2026-12-21: Still no picture with ILI9225 + RST on GPIO 14 + 10 MHz, or ST7789 + reset; CLK and SDA confirmed not swapped. Added `-DPIN_TEST` (sets each signal pin high in turn for a multimeter check at the screen). Next: check VCC at the screen and try VCC from 5V, then the pin test.
- 2026-12-21: Screen VCC on the ESP32's 5V pin: no backlight at all. Likely the 5V pin doesn't pass USB power out on these two-USB-C boards without bridging the IN-OUT pads (to confirm with a meter). Don't bridge it: the column feeds 5 V in through that pin, and bridged it would join the supply to the USB port. For a 5 V bench test, power the screen from the bench supply with a common GND.
- 2026-12-21: Measured 2.64 V between the 2.0" screen's VCC and GND joints with 3.3 V at the ESP32: 0.66 V lost in the breadboard/jumper power path, so the ILI9225 board's regulator leaves the chip around 2.3 V (below its ~2.5 V minimum). Likely cause of the flicker. Next: find the lossy wire, and power the screen from the 5 V bench supply (common GND). Screen VCC over the column's 15-20 cm leads needs settling.
- 2026-12-21: Screen VCC now 3.24 V after rewiring; still solid white with the ILI9225 and ST7789 drivers. Pin test passed (all five signals reach the screen, at the right times only). Added `firmware/bench/ili9225_softspi.cpp` and env `bench9225`: the TFT_22_ILI9225 library in software SPI, bypassing LovyanGFX and the SPI hardware, to tell a driver/SPI problem from a screen problem.
- 2026-12-21: The software-SPI check works: the 2.0" is a working ILI9225 (176x220), and wiring and power are fine. So the fault is in the main firmware's path (LovyanGFX's ILI9225 driver, whose start-up is much shorter than TFT_22_ILI9225's and has no reset, or the SPI hardware). Added env `bench9225hw`: the same library on the SPI hardware at 40 MHz, to separate the two. Note: Arduino's default SPI.begin() on the S3 puts MISO on GPIO 13, our DC pin.
- 2026-12-21: `bench9225hw` works too: TFT_22_ILI9225 on the SPI hardware at 40 MHz draws correctly. So the SPI hardware, pins, wiring and power are all fine; the fault is LovyanGFX's ILI9225 driver (short start-up, no reset). Since the column is designed around ST7789/GC9A01, next: the 1.14" (ST7789) on the main firmware. Open question added on replacing the 2.0" modules.
- 2026-12-22: The 1.14" (screen G, ST7789 135x240, CS GPIO 6) worked first time on the main firmware with RST tied to 3V3, so the column's no-reset-line design holds for the ST7789.
- 2026-12-22: Screen G test card: all four edges right (offset OK), but the colours come out as if each RGB565 value were shifted right 6 bits (red→green, green→blue, blue→black, white→cyan, yellow→cyan, cyan→blue, magenta→green). Either 40 MHz timing on the breadboard or a pixel-format setting. The test now starts with named full-screen fills; next: the same at 10 MHz.
- 2026-12-22: Same colours at 10 MHz, so not timing. Cause found: a bug in the test sketch. It stored the RGB565 colour constants in uint32_t variables, which LovyanGFX reads as 24-bit RGB888 (0xF800 red became green, 0xFFFF white became cyan). Fixed (uint16_t). The screen and SPI were fine all along. Remember for the player: pass RGB565 colours to LovyanGFX as uint16_t/int, never uint32_t.
- 2026-12-22: Screen G (1.14" ST7789) correct colours and edges. Speed test (short breadboard wires, frames from PSRAM by DMA): 40 MHz 76.9 fps / 4.99 MB/s, 80 MHz 153.6 fps / 9.95 MB/s, both at the bus limit.
- 2026-12-22: No noise or freezing at 80 MHz on screen G, but visible tearing at 150 fps (expected: writes aren't synced to the panel's ~60 Hz refresh, and the modules don't bring out the TE pin). Added a paced demo to the bench test (a bar sliding across at 12/24/30/60 fps, 80 MHz) to judge tearing at video rates.
- 2026-12-22: Paced demo on screen G: 12 and 24 fps fine, 30 marginal, 60 stalls mid-screen (writes at the panel refresh rate). No colour noise or freezing at 80 MHz. Decision recorded: video at ≤24 fps, avoiding rates near 60 and 30.
