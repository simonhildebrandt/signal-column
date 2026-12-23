"""Write include/layout_pins.h from ../layout.json.

Runs before every PlatformIO build (extra_scripts = pre:...), and on its own:
    python3 scripts/gen_layout_pins.py
"""
import json, os

try:
    Import("env")  # noqa: F821 (provided by PlatformIO)
    ROOT = env.subst("$PROJECT_DIR")  # noqa: F821
except NameError:
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LAYOUT = os.path.join(ROOT, "..", "layout.json")
OUT = os.path.join(ROOT, "include", "layout_pins.h")

L = json.load(open(LAYOUT))
ctl, pins, modules = L["controllers"], L["controllers"]["pins"], L["modules"]

o = ["// Generated from layout.json by scripts/gen_layout_pins.py. Don't edit: change layout.json.",
     "#pragma once", "#include <stdint.h>", "",
     f"#define MASTER_NODE {ctl['master_node']}",
     "#define IS_MASTER (NODE_ID == MASTER_NODE)", "",
     "// Same pins on every node"]
for k, v in pins.items():
    if k == "cs":
        continue
    o.append(f"#define PIN_{k.upper():<12} {v}")
o.append(f"static constexpr uint8_t PIN_CS[] = {{{', '.join(map(str, pins['cs']))}}};   // cs n -> PIN_CS[n-1]")
o += ["", "struct ScreenDef {",
      "    char id;                 // screen letter in layout.json",
      "    const char *controller;  // ST7789, GC9A01",
      "    uint16_t width, height;  // pixels",
      "    bool round;",
      "    uint8_t cs;              // chip-select GPIO",
      "};", ""]
nodes = sorted({s["node"] for s in L["screens"]})
for i, n in enumerate(nodes):
    o.append(f"{'#if' if i == 0 else '#elif'} NODE_ID == {n}")
    rows = []
    for s in sorted((s for s in L["screens"] if s["node"] == n), key=lambda s: s["cs"]):
        m = modules[s["module"]]
        w, h = m["resolution"]
        rows.append(f'    {{\'{s["id"]}\', "{m["controller"]}", {w}, {h}, {str(bool(m.get("round"))).lower()}, '
                    f'{pins["cs"][s["cs"] - 1]}}},   // {m["name"]}, cs {s["cs"]}')
    o += ["static constexpr ScreenDef SCREENS[] = {", *rows, "};"]
o += ["#else", '#error "NODE_ID must be set by the build environment (see platformio.ini)"', "#endif",
      "static constexpr int SCREEN_COUNT = sizeof(SCREENS) / sizeof(SCREENS[0]);", ""]

text = "\n".join(o)
if not os.path.exists(OUT) or open(OUT).read() != text:   # leave it alone if unchanged, so it doesn't force a rebuild
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(text)
    print(f"gen_layout_pins: wrote {OUT}")
