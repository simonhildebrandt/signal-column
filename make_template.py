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
ap.add_argument('--stock', default='300x300', help='cut-file canvas (stock sheet) size in mm, WxH; the skin is centred on it')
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
TAB = {k: m['tab_mm'] for k, m in layout['modules'].items() if m.get('tab_mm')}   # round boards' pin tab: [width, length past the disc]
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
        if t in TAB:   # the pin tab, on the board's bottom edge (opposite the up arrow)
            tw, tl = TAB[t]; r = bw / 2; yc = math.sqrt(max(r * r - tw * tw / 4, 0))
            o.append(f'<path d="M{-tw/2:.2f} {yc:.2f} L{-tw/2:.2f} {r+tl:.2f} L{tw/2:.2f} {r+tl:.2f} L{tw/2:.2f} {yc:.2f}" '
                     f'transform="translate({cx:.2f} {cy:.2f}) rotate({-rot})" fill="none" stroke="{col}" stroke-width="0.3" stroke-dasharray="1.2 0.8"/>')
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
# LED chain: the wiring order (L0 first), which layout.json keeps; data enters L0 from the nearer slot edge
if LEDS:
    edge_x = ox - sheet_w / 2 if LEDS[0][0] < 0 else ox + sheet_w / 2
    pts = [(edge_x, Y(LEDS[0][1]))] + [(X(u), Y(z)) for u, z in LEDS]
    o.append(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in pts)}" fill="none" stroke="#c0392b" '
             f'stroke-width="0.25" stroke-dasharray="0.8 1.2" stroke-opacity="0.6"/>')
    o.append(f'<text x="{(edge_x + X(LEDS[0][0])) / 2:.2f}" y="{Y(LEDS[0][1]) - 1.2:.2f}" font-size="1.8" '
             f'text-anchor="middle" fill="#c0392b">LED DATA IN</text>')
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
o.append(f'<text x="{PW-20}" y="{sy+5.8}" font-size="2.2" text-anchor="end" fill="#333">Print at 100% / Actual size. Dashed = module board, tinted = visible glass, arrow = top of screen, red dots = LED wiring order L0 → L{len(LEDS) - 1}.</text>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}" '
       f'font-family="Helvetica, Arial, sans-serif">\n<rect width="{PW}" height="{PH}" fill="#fff"/>\n' + '\n'.join(o) + '\n</svg>\n')
open(a.out + '.svg', 'w').write(svg)
open(a.out + '.html', 'w').write('<!doctype html><meta charset="utf-8"><style>@page{size:297mm 210mm;margin:0}'
                                  'html,body{margin:0}svg{display:block}</style>' + svg)

# cut file: the flat sheet centred on the stock sheet, 1 unit = 1 mm.
# Red hairline = cut through, blue = score/etch (front-centre ticks, inside the end-cap channel).
CUT, SCORE = 'stroke="#ff0000" stroke-width="0.1" fill="none"', 'stroke="#0000ff" stroke-width="0.1" fill="none"'
SW, SH = (float(v) for v in a.stock.lower().split('x'))
if sheet_w > SW or H > SH:
    raise SystemExit(f'skin {sheet_w:.1f} x {H:g} mm does not fit on {a.stock} mm stock')
x0, y0 = (SW - sheet_w) / 2, (SH - H) / 2         # skin's top-left corner on the stock
cx0 = x0 + sheet_w / 2                            # front centre
CX = lambda u: cx0 + u * k
CY = lambda z: y0 + H - z
c = [f'<rect x="{x0:.3f}" y="{y0:.3f}" width="{sheet_w:.3f}" height="{H:g}" {CUT}/>']
c += [f'<circle cx="{CX(u):.3f}" cy="{CY(z):.3f}" r="{a.mount/2:.3f}" {CUT}/>' for _, _, u, z, _, _ in SCREENS]
c += [f'<circle cx="{CX(u):.3f}" cy="{CY(z):.3f}" r="{a.led/2:.3f}" {CUT}/>' for u, z in LEDS]
tick = 3                                          # < 5 mm channel depth, so the caps hide it
score = [f'<line x1="{cx0:.3f}" y1="{y0:.3f}" x2="{cx0:.3f}" y2="{y0 + tick:.3f}" {SCORE}/>',
         f'<line x1="{cx0:.3f}" y1="{y0 + H - tick:.3f}" x2="{cx0:.3f}" y2="{y0 + H:.3f}" {SCORE}/>']
cut_svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW:g}mm" height="{SH:g}mm" viewBox="0 0 {SW:g} {SH:g}">\n'
           f'<!-- Signal Column skin, 1:1 mm, seen from the OUTSIDE face. Sheet {a.thickness:g} mm, '
           f'{len(SCREENS)} x mount Ø{a.mount:g} (M10 nipple), {len(LEDS)} x LED Ø{a.led:g}. '
           f'Centred on {SW:g} x {SH:g} mm stock. Red = cut, blue = score on the outside face (front centre). -->\n'
           f'<g id="cut">\n' + '\n'.join(c) + '\n</g>\n<g id="score">\n' + '\n'.join(score) + '\n</g>\n</svg>\n')
open(os.path.join(os.path.dirname(a.out), 'skin-cut.svg'), 'w').write(cut_svg)

# sanity checks
for sid, t, u, z, rot, node in SCREENS:
    for i, (lu, lz) in enumerate(LEDS):
        d = math.hypot((u - lu) * k, z - lz)
        if d < a.mount / 2 + 9.8 + a.led / 2:   # M10 nut is ~19.6 mm across corners
            print(f'warning: LED L{i} is {d:.1f} mm from screen {sid} centre; check nut clearance inside')
print(f'flat sheet {sheet_w:.1f} x {H:g} mm (thickness {a.thickness:g} mm) -> {a.out}.svg / .html')
