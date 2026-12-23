#!/usr/bin/env node
// Signal Column layout tool. Reads and writes layout.json.
//
//   node layout_tool.mjs check                 report gaps between boards, edges and LEDs
//   node layout_tool.mjs pack [options]        re-pack screens (positions + tilt), then re-place LEDs
//   node layout_tool.mjs leds [options]        re-place LEDs only
//   node layout_tool.mjs chain                 re-order the LEDs (without moving them) into wiring order
//
// pack options:  --min-tilt 12  --max-tilt 22  --iters 70000  --seeds 4  --hole-weight 0.8  --keep-leds
// leds options:  --count <current>  --clearance 4  --spacing 16
// common:        --file layout.json  --out <same as --file>  --edge 3   (mm kept clear at top and bottom)
//
// LEDs are always written in chain order: the order they're wired, data-out to data-in, so
// LED i in layout.json is LED i in the firmware. The chain is a short path starting near a
// back-slot edge, where the spine is.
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
// A board is one or more parts: a rectangle, or a disc plus an optional tab (round modules
// with "tab_mm": [width, length past the disc], on the board's bottom edge, opposite "up").
// A part is { u, z, rot, w, h } or { u, z, r }.
function parts(s) {
  if (!isRound(s)) { const [w, h] = size(s); return [{ u: s.u, z: s.z, rot: s.rot, w, h }]; }
  const r = size(s)[0] / 2, out = [{ u: s.u, z: s.z, r }], tab = MOD[s.module].tab_mm;
  if (tab) {
    const [w, len] = tab, d = (r + len) / 2, a = s.rot * Math.PI / 180;
    out.push({ u: s.u + d * Math.sin(a), z: s.z - d * Math.cos(a), rot: s.rot, w, h: r + len });
  }
  return out;
}
function corners(p) {
  const { w, h } = p, a = p.rot * Math.PI / 180, c = Math.cos(a), n = Math.sin(a);
  return [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]].map(([x, y]) => [p.u + x * c - y * n, p.z + x * n + y * c]);
}
function partSdf(p, pu, pz) {
  if (p.r !== undefined) return Math.hypot(pu - p.u, pz - p.z) - p.r;
  const a = -p.rot * Math.PI / 180, du = pu - p.u, dz = pz - p.z;
  const lx = du * Math.cos(a) - dz * Math.sin(a), ly = du * Math.sin(a) + dz * Math.cos(a);
  const qx = Math.abs(lx) - p.w / 2, qy = Math.abs(ly) - p.h / 2;
  return Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0);
}
function partGap(a, b) {
  if (a.r !== undefined && b.r !== undefined) return Math.hypot(a.u - b.u, a.z - b.z) - a.r - b.r;
  if (a.r !== undefined) return partSdf(b, a.u, a.z) - a.r;
  if (b.r !== undefined) return partSdf(a, b.u, b.z) - b.r;
  const p = corners(a), q = corners(b);
  let sep = -Infinity;
  for (const P of [p, q]) for (let i = 0; i < 4; i++) {
    const e = [P[(i + 1) % 4][0] - P[i][0], P[(i + 1) % 4][1] - P[i][1]], l = Math.hypot(...e), ax = [-e[1] / l, e[0] / l];
    const pa = p.map(v => v[0] * ax[0] + v[1] * ax[1]), qa = q.map(v => v[0] * ax[0] + v[1] * ax[1]);
    sep = Math.max(sep, Math.min(...qa) - Math.max(...pa), Math.min(...pa) - Math.max(...qa));
  }
  if (sep <= 0) return sep;
  let d = Infinity;
  for (const v of p) d = Math.min(d, partSdf(b, ...v));
  for (const v of q) d = Math.min(d, partSdf(a, ...v));
  return d;
}
// signed distance from a point to a board (negative inside)
const sdf = (s, pu, pz) => Math.min(...parts(s).map(p => partSdf(p, pu, pz)));
// gap between two boards (negative = overlapping by roughly that much)
function pairGap(a, b) {
  let d = Infinity;
  for (const p of parts(a)) for (const q of parts(b)) d = Math.min(d, partGap(p, q));
  return d;
}
// distance from a board to the edges of the usable area
function edgeGap(s) {
  let d = Infinity;
  for (const p of parts(s)) {
    if (p.r !== undefined) d = Math.min(d, p.u + HU - p.r, HU - p.u - p.r, p.z - EDGE - p.r, H - EDGE - p.z - p.r);
    else for (const [u, z] of corners(p)) d = Math.min(d, u + HU, HU - u, z - EDGE, H - EDGE - z);
  }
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
  return chainOrder(leds);
}
// order LEDs into a short wiring path: try each start, nearest neighbour, then 2-opt;
// the cost includes the lead from the nearer back-slot edge to the first LED
const SLOT_U = Math.PI * R - L.column.back_slot_mm / 2;      // slot edges at u = ±SLOT_U
const pathLen = (p, leds) => p.slice(1).reduce((t, j, k) => t + Math.hypot(leds[j].u - leds[p[k]].u, leds[j].z - leds[p[k]].z), 0);
const leadLen = l => SLOT_U - Math.abs(l.u);
function chainOrder(leds) {
  const n = leds.length;
  if (n < 2) return leds;
  const dist = (a, b) => Math.hypot(leds[a].u - leds[b].u, leds[a].z - leds[b].z);
  let best = null;
  for (let start = 0; start < n; start++) {
    let p = [start];
    const rest = new Set(leds.keys()); rest.delete(start);
    while (rest.size) {
      let nx = null;
      for (const j of rest) if (nx === null || dist(p.at(-1), j) < dist(p.at(-1), nx)) nx = j;
      p.push(nx); rest.delete(nx);
    }
    for (let improved = true; improved;) {
      improved = false;
      for (let i = 1; i < n - 1; i++) for (let j = i + 1; j < n; j++) {
        const q = [...p.slice(0, i), ...p.slice(i, j + 1).reverse(), ...p.slice(j + 1)];
        if (pathLen(q, leds) < pathLen(p, leds) - 1e-9) { p = q; improved = true; }
      }
    }
    if (leadLen(leds[p.at(-1)]) < leadLen(leds[p[0]])) p.reverse();
    const cost = pathLen(p, leds) + leadLen(leds[p[0]]);
    if (!best || cost < best.cost) best = { cost, p };
  }
  return best.p.map(i => leds[i]);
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
  if (leds.length) {
    const len = pathLen([...leds.keys()], leds), ideal = chainOrder(leds), idealLen = pathLen([...ideal.keys()], ideal);
    console.log(`LED chain (in file order): ${len.toFixed(0)} mm on the surface, plus ${leadLen(leds[0]).toFixed(0)} mm from the slot edge`);
    // inside the skin, each screen centre has an M10 nut + washer (~Ø20): wires go round them
    const segDist = (p, a, b) => { const dx = b.u - a.u, dz = b.z - a.z, t = Math.max(0, Math.min(1, ((p.u - a.u) * dx + (p.z - a.z) * dz) / (dx * dx + dz * dz)));
      return Math.hypot(p.u - a.u - t * dx, p.z - a.z - t * dz); };
    for (let k = 0; k + 1 < leds.length; k++) for (const sc of screens) {
      const d = segDist(sc, leds[k], leds[k + 1]);
      if (d < 12) console.log(`   LED wire L${k}→L${k + 1} passes ${d.toFixed(0)} mm from screen ${sc.id}'s centre: route it round the nut inside`);
    }
    if (len > idealLen + 1) console.log(`!! A shorter wiring order exists (${idealLen.toFixed(0)} mm): run \`node layout_tool.mjs chain\``);
  }
  checkPins(screens);
  console.log(`${screens.length} screens, ${leds.length} LEDs`);
}
// controller pins: no pin used twice, none reserved, enough CS pins for every screen
function checkPins(screens) {
  const C = L.controllers;
  if (!C) return;
  const used = Object.entries(C.pins).flatMap(([k, v]) => Array.isArray(v) ? v.map((p, i) => [`${k}${i + 1}`, p]) : [[k, v]]);
  const byPin = {};
  for (const [name, p] of used) (byPin[p] ??= []).push(name);
  let ok = true;
  for (const [p, names] of Object.entries(byPin)) {
    if (names.length > 1) { console.log(`!! GPIO ${p} is used for ${names.join(' and ')}`); ok = false; }
    if (C.reserved[p]) { console.log(`!! GPIO ${p} (${names.join(', ')}) is reserved: ${C.reserved[p]}`); ok = false; }
  }
  for (const s of screens) if (!(s.cs >= 1 && s.cs <= C.pins.cs.length)) { console.log(`!! Screen ${s.id} uses cs ${s.cs}, but only ${C.pins.cs.length} CS pins are defined`); ok = false; }
  const nodes = [...new Set(screens.map(s => s.node))].sort();
  for (const n of nodes) {
    const cs = screens.filter(s => s.node === n).map(s => s.cs);
    if (new Set(cs).size !== cs.length) { console.log(`!! Node ${n} has two screens on the same cs`); ok = false; }
  }
  if (ok) console.log(`Pins OK: ${used.length} GPIOs per board, none reserved or doubled (${C.status})`);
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
} else if (cmd === 'chain') {
  const leds = chainOrder(L.leds);
  report(L.screens, leds);
  write({ ...L, leds });
} else {
  console.log(fs.readFileSync(new URL(import.meta.url)).toString().split('\n').filter(l => l.startsWith('//')).map(l => l.slice(3)).join('\n'));
}
