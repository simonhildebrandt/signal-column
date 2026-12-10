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
| ESP32-S3 dev board with PSRAM: DevKitC-1 style, N16R8, two USB-C | 5 | ordered | 3 for the column, 2 spare / prototype |
| 2.0" ST7789 240×320 IPS | 2 | | |
| 1.69" ST7789 240×280 IPS | 4 | | |
| 1.14" ST7789 135×240 IPS | 3 | | |
| 1.28" GC9A01 240×240 round | 1 | | |
| microSD breakout + cards | 3 | supplier found | Adafruit 4682 chosen (~24 × 21 mm; pins 3V GND CLK D0 CMD D3 D1 DAT2 DET). | The boards have no SD slot. **Must bring out all of CLK, CMD, DAT0–DAT3 with no level shifter** (a plain SDIO breakout: Adafruit 4682 "Micro SD SPI or SDIO, 3V only", which has pull-ups, or SparkFun BOB-00544 Transflash breakout). **Not** the SparkFun "Level Shifting microSD Breakout" or 5 V Arduino SD modules: SPI-only behind a level shifter, no 4-bit SDMMC. Check the labels: you want D0–D3 + CMD + CLK, not just CS/DI/DO/SCK |
| 10 kΩ resistors | | | not needed: the Adafruit 4682 has 47 kΩ pull-ups on board |
| WS2812 5 mm through-hole LEDs + Ø6.3 clips | 12 + spares | | check the pinout and colour order of the exact part |
| 100 nF ceramic capacitors | 12 + spares | | one across 5 V/GND at each LED |
| 330 Ω resistor | 1 | | LED data line, before L0 |
| JST PH or XH 3-pin pair | 1 | | LED chain to the spine board |
| 26 AWG silicone wire, 2 colours | ~1 m each | | LED 5 V and GND |
| 74AHCT125 level shifter | 1–3 | | |
| M10×1 hollow lamp nipple, 15 mm | 10 | | |
| M10 thin lamp nuts | 20 | | 1 glued to the C-spacer, 1 inside |
| M10 washers | 10 | | |
| 1 mm polystyrene sheet, 155 × 305 mm | | bought | skin (218.6 × 150) along the 305 side; offcut ~86 × 155 for the mount test and coupon check |
| 3 mm acrylic, laser cut from `caps-cut.svg` (~186 × 259 mm) | 1 sheet | | caps, C-spacers, spine plate, fit coupon |
| Acrylic cement (e.g. Weld-On 4) | 1 | | glues the cap layers |
| M4 dome nut + washer, thin M4 nut | 1 each | | top / bottom of the tie rod |
| Small rubber feet | 4 | | under the bottom cap |
| M4 threaded rod 200 mm | 1 | | cut to ~160 mm |
| 5 V 3 A supply | 1 | | barrel plug for the bench |
| Barrel jack → screw terminal adapter | 1 | | bench only |
| USB-C power-only breakout (5.1 kΩ on CC) | 1 | | finished product, optional |
| 3 A polyfuse, 1000 µF capacitor, perfboard, screw terminals | 1 | | power distribution |
| Thin dark wire (silicone 28–30 AWG) | | | for the shared bus wiring on the spine boards |
| JST SH 1.0 mm 6-pin pairs with wires on **both** halves, ~10 cm leads | 10 + spares | | one per screen; "Micro JST 1.0 SH 6 pin male female with wire". Kits with one bare half are board sockets (1.0 mm, won't fit perfboard or the ESP32 headers) |
| 2.54 mm female header strip | 2 × 22-pin per ESP32 | | the ESP32s plug into the spine perfboards |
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
- **Controllers:** 3 × ESP32-S3 with PSRAM, each driving a group of screens on one SPI bus.
  Only CS is per-screen. Node and CS assignments are in `layout.json`.
  - Each ESP32 plugs into female header strip on a perfboard on the spine. The perfboard splits
    its bus to its 3–4 screens and carries their JST SH leads, soldered in at the bare end.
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
    master-only parts (74AHCT125, 330 Ω, LED connector) left off nodes 2 and 3. JST SH SMD
    sockets for the screens. Optionally an on-board microSD socket instead of the breakout,
    which removes the 6 mm breakout stack and gives back most of the fit margin.
    If a hand-wired card is ever needed: ~100 joints and 30–40 wires. On stripboard, run the
    strips across the card as the shared bus and cut them between the ESP32's header rows.
- **Video:**
  - It's sliced ahead of time on a PC into raw RGB565 frames for each screen, stored on SD.
  - A GPIO "frame tick" from the master board keeps the boards in sync.
  - Modes: label wrap, front projection, or separate feeds.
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
    before the nipple goes on, ending in a JST SH 1.0 mm 6-pin connector. The matching half is
    on a lead from the ESP32's spine board. The join is inside the column.
  - Why JST SH: at about 8 × 3 mm, the 6-pin housing passes through the Ø10.5 skin hole, so a
    finished screen (screen, pigtail, nipple) mounts from outside and unplugs to come off.
    8-pin SH (~10 mm) only just fits. JST GH and anything larger don't fit. Dupont (2.54 mm) is
    too big and works loose, so it's only for first bench tests. Buy them pre-crimped, because
    crimping 1.0 mm terminals needs a special tool.
  - For the custom PCB (planned), use genuine JST SH SMD sockets on the board, with each
    screen's pigtail being half of a double-ended SH cable (Pimoroni or Pololu, cut in two).
    That's the wire-to-board use SH is made for, and it avoids hunting for generic
    wire-to-wire pairs. On the breadboard, use Dupont jumpers.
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
- The board sizes in `layout.json` are estimates. Measure real modules, then re-pack.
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
