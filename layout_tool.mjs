#!/usr/bin/env node
// Signal Column layout tool. Reads and writes layout.json.
//
//   node layout_tool.mjs check                 report gaps between boards, edges and LEDs
//   node layout_tool.mjs pack [options]        re-pack screens (positions + tilt), then re-place LEDs
//   node layout_tool.mjs leds [options]        re-place LEDs only
//
// pack options:  --min-tilt 12  --max-tilt 22  --iters 70000  --seeds 4  --hole-weight 0.8  --keep-leds
// leds options:  --count <current>  --clearance 4  --spacing 16
// common:        --file layout.json  --out <same as --file>  --edge 3   (mm kept clear at top and bottom)
//
// Packing is simulated annealing. It maximises the smallest gap between boards while
// penalising large empty patches. Each screen keeps the direction of its current tilt;
// screens near 90° (sideways) tilt around 90°. Round modules rotate freely.

import fs from 'node:fs';

const argv = process.argv.slice(2);
const cmd = argv[0];
const opt = (name, def) => { const i = argv.indexOf('--' + name); return i >= 0 ? argv[i + 1] : def; };
const flag = name => argv.includes('--' + name);
const file = opt('file', 'layout.json'), out = opt('out', file);
const L = JSON.parse(fs.readFileSync(file, 'utf8'));
const R = L.column.diameter_mm / 2, H = L.column.height_mm;
const HU = Math.PI * R * L.column.display_arc_deg / 360;      // half the display arc, in mm
const EDGE = +opt('edge', 3);
const MOD = L.modules;

// ---------- geometry (u, z in mm on the unwrapped surface) ----------
const isRound = s => !!MOD[s.module].round;
const size = s => MOD[s.module].board_mm;
function corners(s) {
  const [w, h] = size(s), a = s.rot * Math.PI / 180, c = Math.cos(a), n = Math.sin(a);
  return [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]].map(([x, y]) => [s.u + x * c - y * n, s.z + x * n + y * c]);
}
// signed distance from a point to a board (negative inside)
function sdf(s, pu, pz) {
  if (isRound(s)) return Math.hypot(pu - s.u, pz - s.z) - size(s)[0] / 2;
  const [w, h] = size(s), a = -s.rot * Math.PI / 180, du = pu - s.u, dz = pz - s.z;
  const lx = du * Math.cos(a) - dz * Math.sin(a), ly = du * Math.sin(a) + dz * Math.cos(a);
  const qx = Math.abs(lx) - w / 2, qy = Math.abs(ly) - h / 2;
  return Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0);
}
// gap between two boards (negative = overlapping by roughly that much)
function pairGap(a, b) {
  if (isRound(a) && isRound(b)) return Math.hypot(a.u - b.u, a.z - b.z) - size(a)[0] / 2 - size(b)[0] / 2;
  if (isRound(a)) return sdf(b, a.u, a.z) - size(a)[0] / 2;
  if (isRound(b)) return sdf(a, b.u, b.z) - size(b)[0] / 2;
  const p = corners(a), q = corners(b);
  let sep = -Infinity;
  for (const P of [p, q]) for (let i = 0; i < 4; i++) {
    const e = [P[(i + 1) % 4][0] - P[i][0], P[(i + 1) % 4][1] - P[i][1]], l = Math.hypot(...e), ax = [-e[1] / l, e[0] / l];
    const pa = p.map(v => v[0] * ax[0] + v[1] * ax[1]), qa = q.map(v => v[0] * ax[0] + v[1] * ax[1]);
    sep = Math.max(sep, Math.min(...qa) - Math.max(...pa), Math.min(...pa) - Math.max(...qa));
  }
  if (sep <= 0) return sep;
  let d = Infinity;
  for (const v of p) d = Math.min(d, sdf(b, ...v));
  for (const v of q) d = Math.min(d, sdf(a, ...v));
  return d;
}
// distance from a board to the edges of the usable area
function edgeGap(s) {
  if (isRound(s)) { const r = size(s)[0] / 2; return Math.min(s.u + HU - r, HU - s.u - r, s.z - EDGE - r, H - EDGE - s.z - r); }
  let d = Infinity;
  for (const [u, z] of corners(s)) d = Math.min(d, u + HU, HU - u, z - EDGE, H - EDGE - z);
  return d;
}
const areaEdge = (u, z) => Math.min(u + HU, HU - u, z - EDGE, H - EDGE - z);

// ---------- LEDs ----------
function placeLeds(screens, count, clearance, spacing) {
  const pts = [];
  for (let u = -HU; u <= HU; u += 0.5) for (let z = 0; z <= H; z += 0.5) {
    let d = areaEdge(u, z) - 1;
    for (const s of screens) d = Math.min(d, sdf(s, u, z));
    if (d >= clearance) pts.push([d, u, z]);
  }
  pts.sort((a, b) => b[0] - a[0]);
  const leds = [];
  for (const [, u, z] of pts) {
    if (leds.length >= count) break;
    if (leds.every(l => Math.hypot(l.u - u, l.z - z) >= spacing)) leds.push({ u: Math.round(u), z: Math.round(z) });
  }
  return leds;
}

// ---------- packing ----------
function pack({ minTilt, maxTilt, iters, seeds, holeWeight }) {
  const grid = [];
  for (let u = -HU + 2; u <= HU - 2; u += 3.5) for (let z = EDGE + 2; z <= H - EDGE - 2; z += 3.5) grid.push([u, z]);
  const tiltRule = L.screens.map(s => {
    if (isRound(s)) return null;
    const base = Math.abs(s.rot) > 45 ? 90 * Math.sign(s.rot) : 0;
    return { base, sign: Math.sign(s.rot - base) || 1 };
  });
  const clampTilt = (i, r) => {
    const t = tiltRule[i]; if (!t) return r;
    const d = Math.max(minTilt, Math.min(maxTilt, (r - t.base) * t.sign));
    return t.base + d * t.sign;
  };
  let overall = null;
  for (let seedNo = 1; seedNo <= seeds; seedNo++) {
    let seed = seedNo * 7919;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const gauss = () => Math.sqrt(-2 * Math.log(rnd() || 1e-9)) * Math.cos(2 * Math.PI * rnd());
    const S = L.screens.map((s, i) => ({ ...s, rot: clampTilt(i, s.rot) }));
    const field = S.map(s => Float32Array.from(grid, ([u, z]) => sdf(s, u, z)));
    const refield = i => { const f = field[i]; grid.forEach(([u, z], k) => { f[k] = sdf(S[i], u, z); }); };
    const score = () => {
      let gap = Infinity;
      for (let i = 0; i < S.length; i++) {
        gap = Math.min(gap, 2 * edgeGap(S[i]));
        for (let j = i + 1; j < S.length; j++) gap = Math.min(gap, pairGap(S[i], S[j]));
      }
      let hole = 0;
      for (let k = 0; k < grid.length; k++) {
        let m = areaEdge(...grid[k]) * 1.6;
        for (let i = 0; i < S.length; i++) if (field[i][k] < m) m = field[i][k];
        if (m > hole) hole = m;
      }
      return { v: gap - holeWeight * hole, gap, hole };
    };
    let cur = score(), best = { ...cur, S: S.map(s => ({ ...s })) }, temp = 1.5;
    for (let it = 0; it < iters; it++) {
      const i = Math.floor(rnd() * S.length), old = { ...S[i] };
      S[i].u += gauss() * 1.5; S[i].z += gauss() * 1.5; S[i].rot = clampTilt(i, S[i].rot + gauss() * 1.2);
      refield(i);
      const next = score();
      if (next.v >= cur.v || rnd() < Math.exp((next.v - cur.v) / temp)) {
        cur = next;
        if (cur.v > best.v) best = { ...cur, S: S.map(s => ({ ...s })) };
      } else { S[i] = old; refield(i); }
      temp = Math.max(0.01, temp * 0.99992);
    }
    console.log(`  seed ${seedNo}: smallest gap ${best.gap.toFixed(1)} mm, largest empty patch r=${best.hole.toFixed(1)} mm`);
    if (!overall || best.v > overall.v) overall = best;
  }
  return overall.S.map(s => ({ ...s, u: Math.round(s.u), z: Math.round(s.z), rot: Math.round(s.rot) }));
}

// ---------- reporting & output ----------
function report(screens, leds) {
  const pairs = [];
  for (let i = 0; i < screens.length; i++) for (let j = i + 1; j < screens.length; j++) pairs.push([pairGap(screens[i], screens[j]), screens[i].id + '–' + screens[j].id]);
  pairs.sort((a, b) => a[0] - b[0]);
  console.log('Tightest board gaps: ' + pairs.slice(0, 5).map(([g, n]) => `${n} ${g.toFixed(1)}`).join(', ') + ' mm');
  const e = screens.map(s => [edgeGap(s), s.id]).sort((a, b) => a[0] - b[0])[0];
  console.log(`Closest to an edge: ${e[1]} ${(e[0] + EDGE).toFixed(1)} mm from the top/bottom or side limit`);
  if (pairs[0][0] < 0) console.log('!! Some boards overlap.');
  leds.forEach((l, i) => {
    const d = Math.min(...screens.map(s => sdf(s, l.u, l.z)));
    if (d < 3) console.log(`!! LED ${i} at (${l.u}, ${l.z}) is ${d.toFixed(1)} mm from a board`);
  });
  console.log(`${screens.length} screens, ${leds.length} LEDs`);
}
function write(layout) {
  const row = o => '{ ' + Object.entries(o).map(([k, v]) => `"${k}": ${JSON.stringify(v)}`).join(', ') + ' }';
  const mods = Object.entries(layout.modules).map(([k, m]) => `"${k}": ${row(m)}`);
  const txt = JSON.stringify({ ...layout, column: '@C', modules: '@M', screens: '@S', leds: '@L' }, null, 2)
    .replace('"@C"', row(layout.column))
    .replace('"@M"', '{\n    ' + mods.join(',\n    ') + '\n  }')
    .replace('"@S"', '[\n    ' + layout.screens.map(row).join(',\n    ') + '\n  ]')
    .replace('"@L"', '[\n    ' + layout.leds.map(row).join(',\n    ') + '\n  ]');
  fs.writeFileSync(out, txt + '\n');
  console.log(`Wrote ${out}`);
}

if (cmd === 'check') {
  report(L.screens, L.leds);
} else if (cmd === 'pack') {
  const o = { minTilt: +opt('min-tilt', 12), maxTilt: +opt('max-tilt', 22), iters: +opt('iters', 70000), seeds: +opt('seeds', 4), holeWeight: +opt('hole-weight', 0.8) };
  console.log(`Packing ${L.screens.length} screens on a ${L.column.display_arc_deg}° arc (tilt ${o.minTilt}–${o.maxTilt}°)…`);
  const screens = pack(o);
  const leds = flag('keep-leds') ? L.leds : placeLeds(screens, +opt('count', L.leds.length), +opt('clearance', 4), +opt('spacing', 16));
  report(screens, leds);
  write({ ...L, screens, leds });
} else if (cmd === 'leds') {
  const leds = placeLeds(L.screens, +opt('count', L.leds.length), +opt('clearance', 4), +opt('spacing', 16));
  if (leds.length < +opt('count', L.leds.length)) console.log(`Only found room for ${leds.length} LEDs.`);
  report(L.screens, leds);
  write({ ...L, leds });
} else {
  console.log(fs.readFileSync(new URL(import.meta.url)).toString().split('\n').filter(l => l.startsWith('//')).map(l => l.slice(3)).join('\n'));
}
