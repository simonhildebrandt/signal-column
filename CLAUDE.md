# Signal Column

A desktop cyberpunk column of 10 small TFT screens and 12 WS2812 LEDs, driven by three
ESP32-S3s, playing video in sync. Start by reading `PROJECT.md`, which has the current
status, decisions with their reasons, the parts list and open questions, and `README.md`,
which describes the files and tools.

- **`layout.json` is the single source of truth** for the geometry. `layout_tool.mjs`,
  `make_template.py` and `mockup.html` all read it. After changing the layout, regenerate the
  template. After changing `end_cap.scad`, re-export the STLs (command in the README).
- OpenSCAD is installed (Homebrew cask `openscad@snapshot`) at
  `/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD`. Use `--backend=manifold`.
- PlatformIO is installed (Homebrew, `pio` on the PATH). The firmware is in `firmware/`; build
  with `pio run` there (all nodes) or `pio run -e node1`.
- The owner has programmed microcontrollers but has little circuit-design experience.
  Explain electronics in practical terms. They have no 3D printer, so printed parts go to a
  print service.
- Ask before committing or pushing. Do mention when a lot of work has built up uncommitted.
- Keep `PROJECT.md` up to date: tick off steps, record decisions with their reasons, and add
  a dated line to the log.
