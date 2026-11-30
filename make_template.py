#!/usr/bin/env python3
"""Signal Column skin template generator.

Writes a 1:1 A4-landscape SVG (and an HTML wrapper for PDF printing) of the flat
skin sheet: outline, screen footprints with centre mounting holes, LED holes,
reference lines and a scale bar.

Usage:  python3 make_template.py [--layout layout.json] [--thickness 1.0] [--mount 10.5] [--led 6.3]

Screen and LED positions come from layout.json (shared with mockup.html and layout_tool.mjs).
To make a PDF, open skin-template.html in a browser and print at 100% with no margins.
"""
import argparse, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('--layout', default=os.path.join(HERE, 'layout.json'), help='layout file')
ap.add_argument('--thickness', type=float, default=1.0, help='sheet thickness in mm')
ap.add_argument('--mount', type=float, default=10.5, help='centre mounting hole diameter (M10 lamp nipple: 10.5)')
ap.add_argument('--led', type=float, default=6.3, help='LED hole diameter (5 mm LED in plastic clip: 6.3)')
ap.add_argument('--out', default=os.path.join(HERE, 'skin-template'), help='output path without extension')
a = ap.parse_args()

layout = json.load(open(a.layout))
col = layout['column']
R, H, SLOT = col['diameter_mm'] / 2, float(col['height_mm']), float(col['back_slot_mm'])
ARC_DEG = col['display_arc_deg']
TYPES = {k: (tuple(m['board_mm']), tuple(m['active_mm']),
             f'{m["name"].replace(" IPS", "")} {m["controller"]} {m["resolution"][0]}x{m["resolution"][1]}')
         for k, m in layout['modules'].items()}
ROUND = {k for k, m in layout['modules'].items() if m.get('round')}
SCREENS = [(s['id'], s['module'], s['u'], s['z'], s['rot'], s['node']) for s in layout['screens']]
LEDS = [(l['u'], l['z']) for l in layout['leds']]
NODE_COL = {1: '#1b8fa6', 2: '#c77a12', 3: '#7a4fc0', 4: '#3c8d3a', 5: '#b8325a'}

k = (R - a.thickness / 2) / R                    # outer-surface arc -> neutral-axis (flat) length
sheet_w = (2 * math.pi - SLOT / R) * (R - a.thickness / 2)
PW, PH = 297.0, 210.0
ox, oy = PW / 2, (PH - H) / 2 + 6                 # x of front centre line; y of top edge
X = lambda u: ox + u * k
Y = lambda z: oy + (H - z)

def rect(cx, cy, w, h, rot, **kw):
    attrs = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
    return f'<rect x="{-w/2:.2f}" y="{-h/2:.2f}" width="{w:.2f}" height="{h:.2f}" transform="translate({cx:.2f} {cy:.2f}) rotate({-rot})" {attrs}/>'

def cross(x, y, r, col='#000', sw=0.15):
    return (f'<line x1="{x-r:.2f}" y1="{y:.2f}" x2="{x+r:.2f}" y2="{y:.2f}" stroke="{col}" stroke-width="{sw}"/>'
            f'<line x1="{x:.2f}" y1="{y-r:.2f}" x2="{x:.2f}" y2="{y+r:.2f}" stroke="{col}" stroke-width="{sw}"/>')

o = []
o.append(f'<rect x="{ox - sheet_w/2:.2f}" y="{oy}" width="{sheet_w:.2f}" height="{H}" fill="none" stroke="#000" stroke-width="0.35"/>')
# cut-line labels on the slot edges
for sx, anchor, rotdeg in ((ox - sheet_w/2 - 2, 'end', -90), (ox + sheet_w/2 + 2, 'start', 90)):
    o.append(f'<text x="{sx:.2f}" y="{oy + H/2}" font-size="2.6" text-anchor="middle" transform="rotate({rotdeg} {sx:.2f} {oy + H/2})">SLOT EDGE · CUT</text>')
# reference lines
arc = math.pi * ARC_DEG / 360 * R
for u, lab, dash in ((0, 'FRONT CENTRE', '3 1.5'), (-math.pi/2*R, '−90°', '1 1.5'), (math.pi/2*R, '+90°', '1 1.5'),
                     (-arc, 'DISPLAY EDGE', '0.6 1'), (arc, 'DISPLAY EDGE', '0.6 1')):
    o.append(f'<line x1="{X(u):.2f}" y1="{oy}" x2="{X(u):.2f}" y2="{oy+H}" stroke="#999" stroke-width="0.2" stroke-dasharray="{dash}"/>')
    o.append(f'<text x="{X(u):.2f}" y="{oy + H + 3.4:.2f}" font-size="2.2" text-anchor="middle" fill="#666">{lab}</text>')
# screens
for sid, t, u, z, rot, node in SCREENS:
    (bw, bh), (aw, ah), label = TYPES[t]
    cx, cy, col = X(u), Y(z), NODE_COL[node]
    if t in ROUND:
        o.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{bw/2}" fill="none" stroke="{col}" stroke-width="0.3" stroke-dasharray="1.2 0.8"/>')
        o.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{aw/2}" fill="{col}" fill-opacity="0.08" stroke="{col}" stroke-width="0.15"/>')
    else:
        o.append(rect(cx, cy, bw, bh, rot, fill='none', stroke=col, stroke_width=0.3, stroke_dasharray='1.2 0.8'))
        o.append(rect(cx, cy, aw, ah, rot, fill=col, fill_opacity=0.08, stroke=col, stroke_width=0.15))
    # "up" arrow on the board's top edge so tilt is unambiguous
    th = math.radians(rot); ux, uy = -math.sin(th), -math.cos(th)
    tip = bh / 2 - 1.2 if t not in ROUND else bw / 2 - 1.2
    tx, ty = cx + ux * tip, cy + uy * tip
    px, py = -uy, ux
    o.append(f'<path d="M{tx:.2f} {ty:.2f} L{tx - ux*3 + px*1.6:.2f} {ty - uy*3 + py*1.6:.2f} L{tx - ux*3 - px*1.6:.2f} {ty - uy*3 - py*1.6:.2f} Z" fill="{col}"/>')
    # mounting hole
    o.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{a.mount/2:.2f}" fill="#fff" stroke="#000" stroke-width="0.3"/>')
    o.append(cross(cx, cy, a.mount / 2 + 2))
    o.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="0.4" fill="#000"/>')
    # label, kept upright
    lx, ly = cx - ux * (a.mount / 2 + 4.2), cy - uy * (a.mount / 2 + 4.2)
    o.append(f'<text x="{lx:.2f}" y="{ly:.2f}" font-size="4" font-weight="700" text-anchor="middle" dominant-baseline="central" fill="{col}">{sid}</text>')
    o.append(f'<text x="{lx:.2f}" y="{ly + 3.6:.2f}" font-size="1.7" text-anchor="middle" fill="#333">{label} · {rot:+d}° · N{node}</text>')
# LEDs
for i, (u, z) in enumerate(LEDS):
    x, y = X(u), Y(z)
    o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{a.led/2:.2f}" fill="#fff" stroke="#c0392b" stroke-width="0.3"/>')
    o.append(cross(x, y, a.led / 2 + 1.2, '#c0392b'))
    o.append(f'<text x="{x + a.led/2 + 0.8:.2f}" y="{y - a.led/2:.2f}" font-size="2" fill="#c0392b">L{i}</text>')
# scale bars
sy = PH - 10
o.append(f'<path d="M20 {sy} h100 M20 {sy-2} v4 M120 {sy-2} v4 M70 {sy-1.2} v2.4" stroke="#000" stroke-width="0.35" fill="none"/>')
o.append(f'<text x="70" y="{sy+5}" font-size="2.8" text-anchor="middle">100 mm: measure this before cutting</text>')
o.append(f'<path d="M12 {oy} v50 M10 {oy} h4 M10 {oy+50} h4" stroke="#000" stroke-width="0.35" fill="none"/>')
o.append(f'<text x="9" y="{oy+25}" font-size="2.4" text-anchor="middle" transform="rotate(-90 9 {oy+25})">50 mm</text>')
# title block
o.append(f'<text x="{PW-20}" y="{sy-2}" font-size="3.6" font-weight="700" text-anchor="end">SIGNAL COLUMN · SKIN TEMPLATE · 1:1</text>')
o.append(f'<text x="{PW-20}" y="{sy+2.5}" font-size="2.2" text-anchor="end" fill="#333">Outside face · sheet {a.thickness:g} mm · flat {sheet_w:.1f} × {H:g} mm · '
         f'mount Ø{a.mount:g} · LED Ø{a.led:g} · Ø{2*R:g} mm column</text>')
o.append(f'<text x="{PW-20}" y="{sy+5.8}" font-size="2.2" text-anchor="end" fill="#333">Print at 100% / Actual size. Dashed = module board, tinted = visible glass, arrow = top of screen.</text>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}" '
       f'font-family="Helvetica, Arial, sans-serif">\n<rect width="{PW}" height="{PH}" fill="#fff"/>\n' + '\n'.join(o) + '\n</svg>\n')
open(a.out + '.svg', 'w').write(svg)
open(a.out + '.html', 'w').write('<!doctype html><meta charset="utf-8"><style>@page{size:297mm 210mm;margin:0}'
                                  'html,body{margin:0}svg{display:block}</style>' + svg)

# sanity checks
for sid, t, u, z, rot, node in SCREENS:
    for i, (lu, lz) in enumerate(LEDS):
        d = math.hypot((u - lu) * k, z - lz)
        if d < a.mount / 2 + 9.8 + a.led / 2:   # M10 nut is ~19.6 mm across corners
            print(f'warning: LED L{i} is {d:.1f} mm from screen {sid} centre; check nut clearance inside')
print(f'flat sheet {sheet_w:.1f} x {H:g} mm (thickness {a.thickness:g} mm) -> {a.out}.svg / .html')
