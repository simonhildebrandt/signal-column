#!/usr/bin/env python3
"""Signal Column laser-cut acrylic parts: end caps and screen spacers.

Writes caps-cut.svg, a 1:1 cut file (1 unit = 1 mm, red hairlines = cut through) for one
sheet of acrylic, holding:

  - Bottom cap, two layers:
      base     full disc, hex trap for the M4 nut, cable hole
      channel  disc with the skin channel cut through it, spine socket, rod hole, cable hole
  - Top cap, two layers:
      base     full disc, rod hole, vent slots
      channel  as the bottom's, with vent slots instead of the cable hole
  - C-shaped spacers, one per screen plus spares (board -> spacer -> glued nut -> skin)
  - The spine: a plain plate that stands in the caps' spine sockets and carries the ESP32s.
    Solid for now; add holes once the boards' mounting is known. A little shorter than the
    skin, so the tie rod clamps the caps on the skin, not on the plate
  - A fit-test coupon: four slots 1.0 / 1.1 / 1.2 / 1.3 mm wide, left to right, to check
    the skin fit and the laser's kerf

Glue each base and channel layer together with acrylic cement, lined up on the rod hole and
the front notch. The channel layer's thickness is the channel depth. The channel stops at the
back slot, so the uncut 30 mm there keeps the channel layer's inner disc joined to its rim.
Seen from inside the column (channel layer on top), front at the top of the drawing.

Cap features match end_cap.scad (the 3D-printed alternative); keep the two in step.

Usage:  python3 make_caps.py [--layout layout.json] [--skin 1.0] [--clearance 0.1] [--sheet 3]
"""
import argparse, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('--layout', default=os.path.join(HERE, 'layout.json'), help='layout file')
ap.add_argument('--skin', type=float, default=1.0, help='skin sheet thickness in mm')
ap.add_argument('--clearance', type=float, default=0.1,
                help='added to the skin thickness for the channel width; the kerf (~0.15) adds more')
ap.add_argument('--sheet', type=float, default=3.0, help='acrylic thickness in mm (only for the notes)')
ap.add_argument('--rim', type=float, default=3.0, help='solid wall outside the channel')
ap.add_argument('--spacers', type=int, default=None, help='number of C-spacers (default: screens + 2)')
ap.add_argument('--spacer-od', type=float, default=20.0, help='C-spacer outside diameter (fits a 17 mm AF M10 nut)')
ap.add_argument('--spacer-id', type=float, default=8.0, help='C-spacer hole: below the nipple OD, so the nipple stops against it')
ap.add_argument('--spine-short', type=float, default=0.5, help='how much shorter the spine plate is than the skin height')
ap.add_argument('--spacer-gap', type=float, default=7.0, help='C-spacer opening for the wires')
ap.add_argument('--out', default=os.path.join(HERE, 'caps-cut.svg'))
a = ap.parse_args()

layout = json.load(open(a.layout))
col = layout['column']
R, SLOT, H_COL = col['diameter_mm'] / 2, float(col['back_slot_mm']), float(col['height_mm'])
n_spacers = a.spacers if a.spacers is not None else len(layout['screens']) + 2

# --- cap geometry (same names and values as end_cap.scad) ---
ch_w = a.skin + a.clearance
ch_mid = R - a.skin / 2
ch_in, ch_out = ch_mid - ch_w / 2, ch_mid + ch_w / 2
cap_r = ch_out + a.rim
slot_ang = SLOT / R                                  # radians, measured on the outer surface
rod_d, nut_af = 4.4, 7.0
spine_t, spine_len, spine_r0 = 3.2, 22.0, 14.0
cable_d, cable_pos = 7.0, (12.0, -24.0)              # (x, y), y + = front
vent_w, vent_y, vent_x = 2.5, (-33.0, -12.0), (-15.0, -9.0, 9.0, 15.0)
notch_w, notch_d = 2.0, 1.2

CUT = 'fill="none" stroke="#ff0000" stroke-width="0.1"'
f = lambda v: f'{v:.3f}'

def polar(r, th):                             # th = 0 at the front, clockwise seen from inside
    return r * math.sin(th), r * math.cos(th)

def svg_cap(ox, oy, layer, kind):
    P = lambda x, y: f'{f(ox + x)} {f(oy - y)}'
    s = []
    # outline with a small V notch at the front
    dl = math.asin(notch_w / 2 / cap_r)
    s.append(f'<path d="M{P(*polar(cap_r, dl))} A{f(cap_r)} {f(cap_r)} 0 1 1 {P(*polar(cap_r, -dl))} '
             f'L{P(0, cap_r - notch_d)} Z" {CUT}/>')
    if layer == 'channel':
        t1 = math.pi - slot_ang / 2           # channel runs from -t1 round the front to +t1
        s.append(f'<path d="M{P(*polar(ch_out, -t1))} A{f(ch_out)} {f(ch_out)} 0 1 1 {P(*polar(ch_out, t1))} '
                 f'L{P(*polar(ch_in, t1))} A{f(ch_in)} {f(ch_in)} 0 1 0 {P(*polar(ch_in, -t1))} Z" {CUT}/>')
        s.append(f'<rect x="{f(ox - spine_t/2)}" y="{f(oy + spine_r0)}" width="{f(spine_t)}" height="{f(spine_len)}" {CUT}/>')
    # tie rod: hex trap in the bottom base (holds the nut), round hole everywhere else
    if layer == 'base' and kind == 'bottom':
        rc = nut_af / math.sqrt(3)
        pts = ' L'.join(P(rc * math.cos(math.radians(60 * i)), rc * math.sin(math.radians(60 * i))) for i in range(6))
        s.append(f'<path d="M{pts} Z" {CUT}/>')
    else:
        s.append(f'<circle cx="{f(ox)}" cy="{f(oy)}" r="{f(rod_d/2)}" {CUT}/>')
    if kind == 'bottom':
        s.append(f'<circle cx="{f(ox + cable_pos[0])}" cy="{f(oy - cable_pos[1])}" r="{f(cable_d/2)}" {CUT}/>')
    else:
        r = vent_w / 2
        for x in vent_x:
            y0, y1 = vent_y
            s.append(f'<path d="M{P(x - r, y1)} A{f(r)} {f(r)} 0 0 1 {P(x + r, y1)} L{P(x + r, y0)} '
                     f'A{f(r)} {f(r)} 0 0 1 {P(x - r, y0)} Z" {CUT}/>')
    return s

def svg_spacer(ox, oy):
    P = lambda x, y: f'{f(ox + x)} {f(oy - y)}'
    ro, ri, g = a.spacer_od / 2, a.spacer_id / 2, a.spacer_gap / 2
    to, ti = math.asin(g / ro), math.asin(g / ri)
    return [f'<path d="M{P(*polar(ro, to))} A{f(ro)} {f(ro)} 0 1 1 {P(*polar(ro, -to))} '
            f'L{P(*polar(ri, -ti))} A{f(ri)} {f(ri)} 0 1 0 {P(*polar(ri, ti))} Z" {CUT}/>']

def svg_coupon(x0, y0):
    w, h, slot_len, pitch = 50.0, 16.0, 10.0, 11.0
    s = [f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(w)}" height="{f(h)}" {CUT}/>']
    for i, sw in enumerate((1.0, 1.1, 1.2, 1.3)):
        cx = x0 + w / 2 + (i - 1.5) * pitch
        s.append(f'<rect x="{f(cx - sw/2)}" y="{f(y0 + (h - slot_len)/2)}" width="{f(sw)}" height="{f(slot_len)}" {CUT}/>')
    return s

# --- sheet layout ---
M, GAP = 5.0, 4.0
D = 2 * cap_r
o = []
for row, kind in enumerate(('bottom', 'top')):
    for c, layer in enumerate(('base', 'channel')):
        o += svg_cap(M + cap_r + c * (D + GAP), M + cap_r + row * (D + GAP), layer, kind)
y = M + 2 * D + 2 * GAP
inner_w = 2 * D + GAP                                 # usable width between the margins
o += svg_coupon(M + inner_w - 50, y)
# spacers fill rows left to right; the first row stops short of the coupon
pitch = a.spacer_od + 3
row, col_, placed = 0, 0, 0
while placed < n_spacers:
    limit = inner_w - (50 + GAP if row == 0 else 0)
    if col_ * pitch + a.spacer_od > limit:
        row, col_ = row + 1, 0
        continue
    o += svg_spacer(M + a.spacer_od / 2 + col_ * pitch, y + a.spacer_od / 2 + row * pitch)
    col_, placed = col_ + 1, placed + 1
y += (row + 1) * pitch - 3 + GAP if n_spacers else 16 + GAP
# spine plate, lying flat along the bottom of the sheet
spine_l = H_COL - a.spine_short
assert spine_l <= inner_w, 'spine plate does not fit across the sheet'
o.append(f'<rect x="{f(M)}" y="{f(y)}" width="{f(spine_l)}" height="{f(spine_len)}" {CUT}/>')
W = M * 2 + inner_w
H = y + spine_len + M

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(W)}mm" height="{f(H)}mm" viewBox="0 0 {f(W)} {f(H)}">\n'
       f'<!-- Signal Column acrylic parts, {a.sheet:g} mm sheet, 1:1 mm, red = cut through. '
       f'Row 1: bottom cap base (hex nut trap, cable hole), bottom cap channel layer. '
       f'Row 2: top cap base (vents), top cap channel layer. Then {n_spacers} C-spacers, a fit coupon '
       f'(slots 1.0/1.1/1.2/1.3 mm, left to right) and the {spine_l:g} x {spine_len:g} mm spine plate. Channel {ch_w:g} mm drawn (+kerf) from '
       f'Ø{2*ch_in:g} to Ø{2*ch_out:g}, for a {a.skin:g} mm skin. Seen from inside the column, front at the top. -->\n'
       + '\n'.join(o) + '\n</svg>\n')
open(a.out, 'w').write(svg)
print(f'caps Ø{D:.1f} mm, channel {ch_w:g} mm wide (+kerf) from Ø{2*ch_in:g} to Ø{2*ch_out:g}, '
      f'{n_spacers} spacers, spine {spine_l:g} x {spine_len:g}; sheet {W:.0f} x {H:.0f} mm of {a.sheet:g} mm acrylic -> {a.out}')
