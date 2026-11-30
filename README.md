# Signal Column

A desktop cyberpunk "stack of TVs": a Ø80 × 150 mm column with 10 small TFT screens on a
240° arc, 12 WS2812 LEDs, and three ESP32-S3 boards in a slot at the back. Video is sliced
ahead of time on a computer and played back in sync across all the screens.

## Files

| File | What it is |
|---|---|
| `PROJECT.md` | Build status: next steps, parts list, decisions and their reasons, open questions, log. |
| `layout.json` | **The single source of truth**: column size, screen modules, each screen's position/tilt/node/CS, LED positions. |
| `layout_tool.mjs` | Checks the layout, re-packs the screens, and places LEDs. Writes `layout.json`. |
| `make_template.py` | Generates the 1:1 A4 skin template from `layout.json`. |
| `skin-template.pdf` / `.svg` / `.html` | The generated template. |
| `mockup.html` | Interactive 3D mockup. Reads `layout.json`. |
| `end_cap.scad` | OpenSCAD model of the 3D-printed top and bottom caps. |
| `stl/` | Exported caps, ready to send to a print service: `end_cap_bottom.stl`, `end_cap_top.stl`, `end_cap_test.stl`. |

## Coordinates

Positions are on the **unwrapped outer surface**:

- `u`: arc distance in mm from the front centre (+ is right, seen from the front)
- `z`: height in mm from the bottom
- `rot`: tilt in degrees, counter-clockwise seen from the front

Each screen is mounted by a hollow M10 lamp nipple glued to the centre of its back, with the
wires running through it.

## Common tasks

**Check the current layout** (gaps between boards, edge clearance, LED clearance):

```sh
node layout_tool.mjs check
```

**Change something and re-pack**, e.g. after measuring real modules: edit `board_mm` in
`layout.json`, then

```sh
node layout_tool.mjs pack                       # tilt 12–22°, 4 attempts (about a minute)
node layout_tool.mjs pack --min-tilt 8 --seeds 8
node layout_tool.mjs pack --out trial.json      # try it without overwriting layout.json
```

Packing re-places the LEDs too (`--keep-leds` to skip). To re-place only the LEDs:
`node layout_tool.mjs leds --count 12 --clearance 4 --spacing 16`.

Node and CS assignments are not changed by packing. Check them by hand if screens move a lot.

**Regenerate the skin template:**

```sh
python3 make_template.py                         # 1 mm sheet, Ø10.5 mount holes, Ø6.3 LED holes
python3 make_template.py --thickness 0.5 --led 8
```

Then open `skin-template.html` in a browser and print to PDF at 100% with no margins. Always
measure the 100 mm scale bar on the printout before cutting.

**View the mockup locally.** Browsers block `mockup.html` from reading `layout.json` when it's
opened straight from disk, so serve the folder:

```sh
python3 -m http.server
# then open http://localhost:8000/mockup.html
```

## Build notes

- Skin: flat sheet (1 mm styrene to start), template stuck on the outside face, drilled and
  painted flat, then rolled onto top and bottom discs. The gap between the sheet's two ends is
  the 30 mm back slot.
- Mount the screens after rolling, before the ESP32 spine goes in.

### Skin and end disc dimensions

For a sheet of thickness `t` (1 mm shown):

| What | Formula | 1 mm sheet |
|---|---|---|
| Skin outside diameter (the column size; screens mount on this) | 80 | **80 mm** |
| Skin inside diameter | 80 − 2t | **78 mm** |
| Sheet centre-line diameter (the template's flat length is based on this) | 80 − t | 79 mm |
| Flat sheet size (from `make_template.py`) | (2π − 30/40) × (40 − t/2) × 150 | 218.6 × 150 mm |

End discs, top and bottom, two options:

- **Discs inside the skin** (skin wraps around the disc edge): disc diameter = skin inside
  diameter, **78 mm** for 1 mm sheet. Disc thickness 3–6 mm (plywood or acrylic) gives enough
  edge to glue or pin the skin to.
- **Caps over the outside** (a lip that slips over the skin): cap inside diameter = **80 mm**.
- **Printed caps with a channel** (the current plan, `end_cap.scad`): see below.

Either way, the 30 mm back slot is open in the skin only. The discs are full circles and
carry the spine (the ESP32 rack) between them. Pre-curve the sheet around a 70–75 mm former
first, because styrene and aluminium spring back a little. The discs then hold it at 78/80 mm.
- Board sizes in `layout.json` are estimates. Measure real modules and re-pack before cutting.
- Wiring per screen: VCC, GND, SCK, MOSI, DC, RST, CS, BL (6 minimum with BL tied to VCC and
  RST tied high). Only CS is per-screen; the rest is shared within each ESP32's group.

### Printed end caps (`end_cap.scad`)

Each cap is 10 mm thick and Ø86.4 mm, with a channel 5 mm deep that the skin slots into.
The channel is 1.4 mm wide (1 mm skin + 0.4 mm printing clearance), from Ø77.6 to Ø80.4 mm
(the skin runs from Ø78 to Ø80, so there's 0.2 mm each side).
It stops at the back slot, so the ends of the skin butt against its ends and the slot comes
out exactly 30 mm wide. Use a little epoxy in the channel for a firm fit.

Other features:
- **M4 tie rod** through the centre, with a nut trap on each outer face, clamps the two caps
  together. With the skin 5 mm into each cap, the column is 160 mm tall overall and the rod is
  about 159 mm long (cut from a 200 mm length).
- **Spine socket** at the back for the ESP32 rack plate (3.2 mm wide, 22 mm long, 4 mm deep).
- **Bottom cap:** 7 mm cable hole for power. **Top cap:** four vent slots over the ESP32s.
- A small groove on the rim marks the front centre, to line up with the template.

All of these are parameters at the top of the file. To make STLs: open the file in OpenSCAD,
set `part` to `bottom`, `top` or `test`, render (F6), then File → Export → STL. Ready-made
STLs are in `stl/`; regenerate them after changing a parameter:

```sh
for p in bottom top test; do
  /Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD --backend=manifold \
    -D "part=\"$p\"" -o stl/end_cap_$p.stl end_cap.scad
done
```

**Order a `test` segment first.** It's a 40° slice of the cap, cheap to print, and shows
whether the skin fits the channel. Adjust `channel_clearance` if it's too tight or loose:
0.4 mm suits printed nylon (MJF/SLS) or PLA, and 0.2–0.3 mm suits resin. Black MJF nylon is
a good choice: strong, matte and dark without painting.

Coordinates: front of the column is +Y, the back slot is −Y, and the channel is on the +Z
face. Print both caps channel-up, and flip the top cap over when assembling.
