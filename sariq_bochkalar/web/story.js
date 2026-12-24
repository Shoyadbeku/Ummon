// "Sariq bochkalar": the ex-racer who stopped crashes with sand barrels. 43.56 s, 1307 frames.
export const FPS = 30, TOTAL = 1307;
export const SHOTS = [
  { id: 'open', a: 0, b: 33 }, { id: 'crash', a: 34, b: 76 }, { id: 'pile', a: 77, b: 110 }, { id: 'racer', a: 111, b: 160 }, { id: 'fill', a: 161, b: 213 }, { id: 'place', a: 214, b: 270 },
  { id: 'office', a: 271, b: 324, set: 'office' }, { id: 'laugh', a: 325, b: 362, set: 'office' }, { id: 'speed', a: 363, b: 430 }, { id: 'iron', a: 431, b: 484 }, { id: 'thin', a: 485, b: 547, set: 'office' }, { id: 'shred', a: 548, b: 621, set: 'office' },
  { id: 'genius', a: 622, b: 680 }, { id: 'why', a: 681, b: 727 }, { id: 'less', a: 728, b: 790 }, { id: 'more', a: 791, b: 868 }, { id: 'run', a: 869, b: 901 }, { id: 'burst', a: 902, b: 951 }, { id: 'sand', a: 952, b: 991 },
  { id: 'glove', a: 992, b: 1066 }, { id: 'stop', a: 1067, b: 1122 }, { id: 'reaper', a: 1123, b: 1168 }, { id: 'many', a: 1169, b: 1213 }, { id: 'row', a: 1214, b: 1255 }, { id: 'end', a: 1256, b: 1306 } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 62, el: 44, sky: '#e4e2ff', ground: '#d09070', hemi: 1.7, sun: '#ffe9c0', sunI: 1.9, fog: '#ffd9a4', fogNear: 60, fogFar: 300, skyTop: '#2b9fdc', skyHor: '#ffe0ae', sat: 1.2, vig: 0.42, shadowExt: 12, bloom: 0.5, ao: 0.5, rim: 0.14 };
const OFF = { az: 60, el: 58, sky: '#e6e4ff', ground: '#b08a8a', hemi: 1.75, sunI: 1.6, fogNear: 30, fogFar: 120, shadowExt: 8 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.set === 'office' ? OFF : {}),
  ...(S.id === 'pile' ? { skyTop: '#c8506a', skyHor: '#ffb070', sun: '#ffc08a', sky: '#e0b8d8', fog: '#ffab78', vig: 0.6, shadowExt: 16 } : {}),
  ...(S.id === 'speed' ? { shadowExt: 9 } : {}), ...(S.id === 'iron' ? { az: 40, vig: 0.55 } : {}),
  ...(S.id === 'genius' ? { skyTop: '#ff8a2e', skyHor: '#ffe07a', fog: '#ffd27a', az: 30, vig: 0.5, bloom: 0.7 } : {}),
  ...(S.id === 'reaper' ? { vig: 0.55 } : {}), ...(S.id === 'many' ? { shadowExt: 26 } : {}), ...(['less', 'more', 'glove'].includes(S.id) ? { az: 24 } : {}) });

// ---------- where the hero car is (z of its nose; the pier face is at 0.9) ----------
const pl = (K, f) => { if (f <= K[0][0]) return K[0][1]; for (let i = 0; i < K.length - 1; i++) if (f <= K[i + 1][0]) return lerp(K[i][1], K[i + 1][1], (f - K[i][0]) / (K[i + 1][0] - K[i][0])); return K[K.length - 1][1]; };
const ROW = [10.5, 9.1, 7.7, 6.3, 4.9, 3.5], HIT = [902, 917, 930, 944, 958, 973];
export const noseZ = (f) => pl([[869, 34], [902, 11], [917, 9.6], [930, 8.2], [944, 6.8], [958, 5.4], [973, 4.0], [991, 1.75], [1067, 1.75]], f);
const LAY = []; ROW.forEach((z, r) => { const n = [1, 1, 2, 2, 3, 3][r]; for (let i = 0; i < n; i++) LAY.push({ x: (i - (n - 1) / 2) * 1.12, z, r }); });
const openZ = (f) => lerp(6.6, 2.7, Math.pow(ramp(f, 0, 33), 1.2));
const spZ = (f) => 84 - (f - 363) * 0.95;
const dropF = (i) => 214 + i * 4;
const gz = (f) => pl([[992, 15], [1006, 10.4], [1019, 8.6], [1032, 6.8], [1045, 5.0], [1057, 3.2], [1064, 2.0], [1066, 1.95]], f), GH = [1003, 1016, 1029, 1042, 1054], GZ = [9.2, 7.6, 6.0, 4.4, 2.9];
const gs = (f) => pl([[992, 1.55], [1003, 1.55], [1008, 1.25], [1016, 1.25], [1021, 0.98], [1029, 0.98], [1034, 0.72], [1042, 0.72], [1047, 0.48], [1054, 0.48], [1059, 0.27]], f);
const CUTZ = [10.4, 8.9, 7.4, 5.9, 4.4, 2.9], CUTF = [0.16, 0.3, 0.46, 0.62, 0.8, 0.98];
const wob = (f, a, k = 8, w = 1.1) => (f < a ? 0 : Math.sin((f - a) * w) * Math.exp(-(f - a) / k));
const shred = 584, splitF = 707;

export const worldAt = (f) => { const S = shotAt(f), W = { cars: [], barrels: [], smoke: [] };
  const car = (id, c, x, z, o = {}) => { W.cars.push({ id, c, x, z, ...o }); };
  const full = (o = {}) => LAY.map((q) => ({ ...q, ...o }));
  switch (S.id) {
    case 'open': car('a', 'mint', 0, openZ(f) + 2.2, { roll: f * 0.9, rz: 0.02 * Math.sin(f * 0.9), dive: 0.03 * ramp(f, 10, 30), y: 0.03 * Math.abs(Math.sin(f * 1.3)) }); W.streak = { x: 0, z: 6, v: 1.6 }; break;
    case 'crash': { const h1 = 42, h2 = 67, n1 = f < h1 ? 0.95 + (h1 - f) * 0.85 : 0.95, k1 = back(ramp(f, h1, h1 + 5), 2.2), push = 0.22 * ramp(f, h2, h2 + 3);
      car('a', 'mint', 0, n1 + 2.2 - 0.78 * k1, { roll: f < h1 ? f * 0.9 : 0, k: k1 + push, rx: -0.10 * Math.max(0, wob(f, h1, 5, 0.6)) * (f > h1 ? 1 : 0), y: f > h1 ? 0.25 * Math.max(0, wob(f, h1, 5, 0.6)) : 0, rz: 0.05 * wob(f, h1, 6) });
      const n2 = f < h2 ? 4.75 + (h2 - f) * 0.62 : 4.75, k2 = back(ramp(f, h2, h2 + 5), 2.2); if (f > 48) car('b', 'orange', 0.5, n2 + 2.2 - 0.78 * k2 - 0.3 * k2, { ry: 0.12 + 0.2 * k2, roll: f < h2 ? f * 0.9 : 0, k: k2 * 0.9, rx: 0.13 * k2, y: 0.3 * k2, rz: 0.05 * wob(f, h2, 6) });
      if (f > h1 + 2) W.smoke.push({ x: 0.1, y: 1.0, z: 1.9, s: 0.7, t: f - h1 - 2 }); break; }
    case 'pile': [[-8, 'pink', 0.1], [-6.4, 'lime', -0.75], [0, 'mint', 0.05], [1.7, 'orange', 0.55], [8, 'sky', -0.1], [9.8, 'violet', 0.7]].forEach(([x, c, ry], i) => { car('p' + i, c, x, i % 2 ? 4.7 : 2.3, { ry, k: 1, lean: 0.05 * (i % 3 - 1), idle: 0 }); if (i % 2 === 0) W.smoke.push({ x, y: 1.0, z: 1.7, s: 1.1 }); }); W.smoke.push({ x: 1.6, y: 1, z: 3.5, s: 0.8 }); break;
    case 'racer': { const t = ramp(f, 111, 130), e = 1 - Math.pow(1 - t, 2.4); W.cars.push({ id: 'r', type: 'racer', x: lerp(-1.3, -0.5, e), z: lerp(12.6, 6.3, e), ry: lerp(0, -0.95, smooth(ramp(f, 118, 131))), roll: e * 24, lean: 0.12 * wob(f, 129, 6, 0.8) }); break; }
    case 'fill': { const u = ramp(f, 168, 208), fl = 0.95 * u; W.barrels.push({ x: 0, z: 5, open: 1, fill: fl, pour: u > 0 && u < 1 ? 1 : 0, sy: 1 + 0.02 * Math.sin(f * 1.2) * (u < 1 ? 1 : 0) }); W.barrels.push({ x: -1.3, z: 4.4, open: 1, fill: 0.95 }, { x: -1.0, z: 3.0 }, { x: 0.6, z: 3.1 });
      const tl = smooth(ramp(f, 161, 168)), on = f > 167 && f < 209; W.crate = [1.0, 0, 4.2]; W.sack = { s: 0.82, x: 0.6, y: 1.62 + 0.03 * Math.sin(f * 0.7), z: 4.95, rz: 0.3 + 1.5 * tl, h: on ? Math.max(0.05, 1.52 - (0.05 + fl)) : 0, sx: 0.1, sy: 0.05 + fl }; break; }
    case 'place': LAY.forEach((q, i) => { const d = dropF(i), t = f - d; if (t < -7) return; const u = t < 0 ? -t / 7 : 0; W.barrels.push({ ...q, y: 6 * u * u + (t > 0 && t < 5 ? 0.12 * Math.sin(t / 5 * Math.PI) : 0), sx: 1 + 0.16 * (t >= 0 ? Math.cos(t * 1.1) * Math.exp(-t / 3) : -0.4 * u), sy: 1 - 0.2 * (t >= 0 ? Math.cos(t * 1.1) * Math.exp(-t / 3) : -0.4 * u) }); }); break;
    case 'office': case 'laugh': W.barrels.push({ x: S.id === 'laugh' ? 297.6 : 298.98, z: 1.15, sy: 1 + 0.02 * Math.sin(f * 0.5) }); break;
    case 'speed': car('a', 'sky', 0, spZ(f), { roll: f * 1.1, y: 0.03 * Math.abs(Math.sin(f * 1.1)), dive: -0.02 }); W.streak = { x: 0, z: spZ(f), v: 1.5 }; break;
    case 'iron': { const c = Math.max(wob(f, 439, 5, 1.6), wob(f, 453, 5, 1.6), wob(f, 467, 5, 1.6)); W.cars.push({ id: 'i', type: 'iron', c: 'iron', x: 0.5, z: 9.3, ry: -0.5, s: 1.12, sy: 1 + 0.02 * c, rz: 0.012 * c }); for (const s of [0]) W.smoke.push({ x: 2.2, y: 2.3, z: 10.4, s: 0.6 }); break; }
    case 'thin': { const w = wob(f, 494, 14, 0.75) + wob(f, 520, 14, 0.75); W.barrels.push({ x: 300.05, z: 1.7, tilt: 0.16 * w, sx: 1 + 0.1 * w, sy: 1 - 0.08 * w }); break; }
    case 'shred': W.barrels.push({ x: 300.2, z: 1.9, n: 0.45, sy: f >= shred ? 1 : 1, bt: f >= shred ? (f - shred) * 0.9 : -1 }); break;
    case 'genius': W.barrels.push({ x: -1.15, z: 30.5 }, { x: 1.2, z: 30.9 }, { x: 1.9, z: 32.4 }, { x: -1.9, z: 32.2 }); W.sun = [4, 26, 165]; break;
    case 'why': W.barrels.push({ x: 0.3, z: 7, crack: f >= 694, crackA: 0.05, sx: 1 + 0.05 * wob(f, 694, 4), n: 0.8, bt: f >= splitF ? (f - splitF) * 0.8 : -1 }, { x: 1.5, z: 4.6 }, { x: -1.4, z: 4.2 }, { x: 0.2, z: 3.4 }); break;
    case 'less': case 'more': CUTZ.forEach((z, i) => { const t0 = i < 1 ? 740 : 792 + (i - 1) * 9, u = i < 1 ? smooth(ramp(f, 740, 772)) : smooth(ramp(f, t0, t0 + 14)); W.barrels.push({ x: 0, z, cut: 1, open: 1, ry: -0.15, fill: CUTF[i] * u, pour: u > 0 && u < 1 ? 1 : 0, sy: 1 + 0.05 * wob(f, t0 + 12, 5) }); });
      if (S.id === 'less') W.sack = { s: 0.85, ry: -1.35, x: 0, y: 1.95, z: 9.95, rz: 0.4 + 1.3 * smooth(ramp(f, 733, 741)) * (1 - smooth(ramp(f, 768, 776))), h: f > 741 && f < 768 ? 1.75 - CUTF[0] * smooth(ramp(f, 740, 772)) : 0, sx: 0, sy: 0.05 + CUTF[0] * smooth(ramp(f, 740, 772)) }; if (S.id === 'less') { W.sack.z = 10.95; W.sack.sz = 10.42; } break;
    case 'run': case 'burst': case 'sand': case 'stop': case 'reaper': { const n = noseZ(f), j = HIT.reduce((s, h) => s + wob(f, h, 5, 0.9), 0); car('a', 'pink', 0, n + 2.2, { roll: (34 - n) * 2.4, k: 0.3 * ramp(f, 902, 973), dive: 0.05 * j, y: 0.05 * Math.abs(j), lean: 0.03 * j, idle: f > 991 ? 0.4 : 1 });
      const st = S.id === 'sand' ? 0.8 : 1; LAY.forEach((q) => { const t = f - HIT[q.r]; W.barrels.push({ ...q, n: 0.45 + 0.11 * q.r, dz: 0.5, bt: t >= 0 ? t * st : -1 }); }); if (S.id === 'run') W.streak = { x: 0, z: n - 2, v: 1.6 }; if (S.id === 'stop' || S.id === 'reaper') W.barrels.forEach((b) => { b.bt = 400; }); break; }
    case 'glove': { GZ.forEach((z, i) => W.barrels.push({ x: 0, z, n: 0.4 + 0.1 * i, ps: 0.95 - 0.12 * i, dz: 0.35, bt: f >= GH[i] ? f - GH[i] : -1 })); const h = GH.reduce((s, q) => s + wob(f, q, 4, 1), 0); W.glove = { x: 0, y: Math.max(0.55, gs(f) * 0.95) + 0.05 * Math.sin(f * 0.5), z: gz(f), s: gs(f), sq: 1 + 0.12 * h, sad: ramp(f, 1008, 1048) }; break; }
    case 'many': { const C = ['mint', 'orange', 'sky', 'violet', 'lime', 'red', 'pink', 'white']; for (let i = 0; i < 24; i++) { const r = (i / 4) | 0, c = i % 4; car('m' + i, C[(i * 3 + r) % 8], (c - 1.5) * 3.9, 11 + r * 6.4, { ry: Math.PI, idle: 2, y: 0.12 * Math.max(0, Math.sin(f * 0.5 + i * 1.3)) }); } break; }
    case 'row': W.barrels.push(...full()); W.barrels.forEach((b, i) => { b.sy = 1 + 0.05 * wob(f, 1216 + i * 3, 6, 0.9); b.sx = 1 - 0.04 * wob(f, 1216 + i * 3, 6, 0.9); }); break;
    case 'end': W.barrels.push({ x: -0.0, z: 7.1 }, { x: -1.7, z: 5.6 }, { x: 1.7, z: 5.6 }, { x: -0.6, z: 5.0 }, { x: 0.6, z: 5.0 }, { x: 0, z: 3.6 }); car('a', 'pink', -2.6, 3.4, { ry: 0.5, k: 0.3 }); break;
  } return W; };

const CAMS = {
  open: [ { f: 0, pos: [1.5, 0.75, 2.2], look: [0.0, 1.15, 10], fov: 40, roll: -7 }, { f: 33, pos: [0.45, 1.0, 0.95], look: [0.0, 1.2, 6], fov: 62, roll: 5 } ],
  crash: [ { f: 34, pos: [6.8, 1.3, -0.4], look: [0.2, 1.8, 2.2], fov: 62, roll: 4 }, { f: 76, pos: [6.6, 2.3, 1.6], look: [0.2, 1.4, 3.0], fov: 64, roll: -3 } ],
  pile: [ { f: 77, pos: [-8.6, 2.0, 13.0], look: [-6.9, 2.0, 0], fov: 54, roll: -3 }, { f: 110, pos: [3.4, 3.0, 13.5], look: [1.6, 2.1, 0], fov: 56, roll: 3 } ],
  racer: [ { f: 111, pos: [1.0, 0.7, 16.0], look: [-0.5, 1.4, 5], fov: 54, roll: 6 }, { f: 133, pos: [0.4, 1.0, 14.2], look: [-0.15, 1.5, 5], fov: 52, roll: 0 }, { f: 160, pos: [0.1, 1.2, 13.4], look: [-0.05, 1.5, 5], fov: 50, roll: -2 } ],
  fill: [ { f: 161, pos: [1.0, 2.3, 8.6], look: [0.3, 1.6, 4.8], fov: 52, roll: 3 }, { f: 213, pos: [-0.3, 2.6, 8.4], look: [0.3, 1.5, 4.8], fov: 50, roll: -3 } ],
  place: [ { f: 214, pos: [2.4, 1.3, 14.6], look: [0, 1.7, 5], fov: 54, roll: -4 }, { f: 258, pos: [-0.7, 3.2, 17.0], look: [0.3, 1.4, 5.5], fov: 48, roll: 1 }, { f: 270, pos: [-0.8, 3.1, 16.6], look: [0.35, 1.4, 5.5], fov: 47, roll: 2 } ],
  office: [ { f: 271, pos: [300.9, 1.2, 7.4], look: [300.1, 1.35, 0], fov: 56, roll: 4 }, { f: 324, pos: [299.8, 1.45, 6.9], look: [300.1, 1.35, 0], fov: 52, roll: -2 } ],
  laugh: [ { f: 325, pos: [299.7, 1.1, 5.2], look: [300.05, 1.5, 0.6], fov: 52, roll: -5 }, { f: 362, pos: [300.3, 1.25, 4.7], look: [300.05, 1.5, 0.6], fov: 52, roll: 4 } ],
  iron: [ { f: 431, pos: [1.2, 0.8, 1.5], look: [-0.62, 1.4, 9], fov: 54, roll: -5 }, { f: 484, pos: [-0.3, 1.2, 1.35], look: [-0.25, 1.4, 9], fov: 52, roll: 3 } ],
  thin: [ { f: 485, pos: [299.8, 1.2, 7.0], look: [300.05, 1.25, 1.5], fov: 50, roll: 3 }, { f: 547, pos: [300.3, 1.35, 6.5], look: [300.05, 1.3, 1.5], fov: 50, roll: -2 } ],
  shred: [ { f: 548, pos: [300.5, 1.2, 7.2], look: [300.1, 1.45, 1.5], fov: 50, roll: -3 }, { f: 583, pos: [300.3, 1.3, 6.8], look: [300.1, 1.4, 1.5], fov: 50, roll: 0 }, { f: 592, pos: [300.2, 1.35, 7.0], look: [300, 1.5, 1.5], fov: 56, roll: 3 }, { f: 621, pos: [299.8, 1.35, 6.4], look: [300, 1.45, 1.5], fov: 54, roll: -2 } ],
  genius: [ { f: 622, pos: [0.6, 0.4, 25.2], look: [0, 1.75, 30], fov: 52, roll: -5 }, { f: 680, pos: [-0.2, 0.7, 26.4], look: [0, 1.6, 30], fov: 50, roll: 2 } ],
  why: [ { f: 681, pos: [0.7, 1.3, 11.8], look: [-0.05, 1.05, 7], fov: 50, roll: 3 }, { f: 727, pos: [0.1, 1.2, 11.4], look: [-0.05, 1.2, 7], fov: 50, roll: -2 } ],
  less: [ { f: 728, pos: [4.4, 1.5, 12.8], look: [0, 1.25, 10.8], fov: 52, roll: 3 }, { f: 790, pos: [4.1, 1.6, 12.2], look: [0, 1.15, 10.4], fov: 50, roll: -1 } ],
  more: [ { f: 791, pos: [4.1, 1.6, 12.2], look: [0, 1.1, 10.0], fov: 50, roll: -1 }, { f: 836, pos: [3.6, 1.7, 6.0], look: [0, 1.0, 3.6], fov: 52, roll: 0 }, { f: 868, pos: [5.4, 2.8, 13.2], look: [-0.1, 0.8, 6.7], fov: 52, roll: 2 } ],
  run: [ { f: 869, pos: [0.5, 2.3, 4.0], look: [0, 1.0, 20], fov: 40, roll: -4 }, { f: 901, pos: [0.2, 2.2, 6.0], look: [0, 1.0, 16], fov: 50, roll: 4 } ],
  burst: [ { f: 902, pos: [6.0, 1.7, 7.0], look: [0, 1.3, 11.0], fov: 54, roll: -3 }, { f: 951, pos: [6.0, 1.9, 2.6], look: [0, 1.5, 7.2], fov: 56, roll: 3 } ],
  sand: [ { f: 952, pos: [2.7, 2.1, 0.0], look: [0, 1.9, 7.5], fov: 62, roll: -5 }, { f: 991, pos: [3.4, 1.7, -2.0], look: [0, 1.9, 5.0], fov: 62, roll: 3 } ],
  glove: [ { f: 992, pos: [5.6, 2.6, 5.0], look: [0, 1.4, 12.2], fov: 62, roll: -4 }, { f: 1030, pos: [5.4, 2.1, 2.0], look: [0, 1.0, 7.0], fov: 54, roll: 0 }, { f: 1066, pos: [4.0, 1.5, -0.6], look: [0, 0.8, 2.6], fov: 46, roll: 3 } ],
  stop: [ { f: 1067, pos: [3.0, 0.8, -0.1], look: [0, 0.75, 1.5], fov: 44, roll: 6 }, { f: 1076, pos: [3.0, 0.8, -0.1], look: [0, 0.75, 1.5], fov: 41, roll: 5 }, { f: 1092, pos: [4.2, 1.3, -1.8], look: [0, 1.2, 2.65], fov: 50, roll: 1 }, { f: 1122, pos: [4.6, 1.5, -1.6], look: [0, 1.25, 2.75], fov: 49, roll: -1 } ],
  reaper: [ { f: 1123, pos: [5.0, 1.3, -1.2], look: [0.5, 1.4, 1.8], fov: 52, roll: -3 }, { f: 1168, pos: [5.2, 1.4, 0.2], look: [0.9, 1.4, 1.8], fov: 52, roll: 2 } ],
  many: [ { f: 1169, pos: [0.5, 1.7, 4.6], look: [0, 1.4, 12], fov: 56, roll: -4 }, { f: 1213, pos: [-0.4, 5.2, 4.6], look: [0, 0.9, 19], fov: 56, roll: 2 } ],
  row: [ { f: 1214, pos: [0.9, 1.0, 14.6], look: [0, 1.1, 8], fov: 46, roll: 4 }, { f: 1255, pos: [-0.7, 2.7, 16.2], look: [0, 1.4, 6], fov: 48, roll: -2 } ],
  end: [ { f: 1256, pos: [0.7, 1.2, 13.4], look: [0, 1.35, 6], fov: 52, roll: -4 }, { f: 1306, pos: [0, 1.4, 12.2], look: [0, 1.4, 6], fov: 50, roll: 2 } ] };
const FOCUS = { open: [0, 1, 5], crash: [0, 1, 2.5], pile: [0, 1, 2], racer: [0, 1, 6], fill: [0, 1, 5], place: [0, 1, 7], office: [300, 1, 1], laugh: [300, 1, 0.8], iron: [0, 1, 8], thin: [300, 1, 1.9], shred: [300, 1, 1.9], genius: [0, 1, 30], why: [0, 1, 7], less: [0, 1, 10.2], more: [0, 1, 7], run: [0, 1, 9], burst: [0, 1, 8], sand: [0, 1, 5], glove: [0, 1, 6], stop: [0, 1, 2.5], reaper: [0.5, 1, 2], many: [0, 1, 16], row: [0, 1, 7], end: [0, 1, 6.5] };
const KICKS = [{ f: 42, a: 0.09 }, { f: 67, a: 0.08 }, ...LAY.map((q, i) => ({ f: dropF(i), a: 0.016 })), { f: 439, a: 0.03 }, { f: 453, a: 0.03 }, { f: 467, a: 0.03 }, { f: 584, a: 0.06 }, { f: 707, a: 0.03 }, ...HIT.map((h) => ({ f: h, a: 0.05 })), ...GH.map((h, i) => ({ f: h, a: 0.05 - i * 0.008 })) ];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f); let c;
  if (S.id === 'speed') { const z = spZ(f), u = ramp(f, 363, 430); c = { pos: [lerp(2.9, -2.3, smooth(u)), lerp(0.7, 1.3, u), z - lerp(5.4, 6.2, u)], look: [0, 1.15, z], fov: 48, roll: lerp(-6, 5, u) }; }
  else c = keyed(CAMS[S.id], f);
  const sh = S.id === 'open' || S.id === 'speed' || S.id === 'run' ? 0.022 : 0;
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13) + sh * Math.sin(f * 2.3), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1) + sh * Math.cos(f * 2.9), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), ...[42, 67].map((h) => (f >= h && f < h + 3 ? 0.35 * (1 - (f - h) / 3) : 0)));
  const F = S.id === 'speed' ? [0, 1, spZ(f)] : S.id === 'run' ? [0, 1, Math.min(14, noseZ(f))] : FOCUS[S.id]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['fill', 'racer', 'genius', 'why', 'end', 'stop'].includes(S.id) ? 6 : S.set === 'office' ? 5 : 0, near: 0.12 }; };
const CAST = {
  hero: { outfit: 'racing', hat: 'racehelm', moustache: '#c9c4cf' },
  offA: { outfit: 'plaid', top: '#e9a02c', tie: '#ff4438', hairStyle: 'combover', hair: '#7a4a34', moustache: '#7a4a34' },
  offB: { outfit: 'dress', top: '#8a4fd0', hairStyle: 'beehive', hair: '#ff6fa8' },
  offC: { outfit: 'suit', top: '#2f6f9a', tie: '#ffb51a', hat: 'bowler', hatCol: '#3a3050', goatee: '#3a3050' },
  mint: { outfit: 'tee', top: '#ff8f2e', hairStyle: 'spiky', hair: '#7a3a24' }, orange: { outfit: 'hoodie', top: '#3f6fd8', hairStyle: 'curly', hair: '#f2a03a' }, sky: { outfit: 'suit', top: '#c2405a', tie: '#ffd23f', hairStyle: 'hair', hair: '#2f2a38' },
  pink: { outfit: 'hoodie', top: '#28b5a8', hairStyle: 'hair', hair: '#3a2430', print: '#ffd23f' }, wife: { outfit: 'dress', top: '#ff6a4a', hairStyle: 'bun', hair: '#5a2f1c' }, kid: { outfit: 'overalls', top: '#ffd23f', pants: '#3f8bf0', hairStyle: 'pigtails', hair: '#e07a2a' },
  reaper: { outfit: 'reaper', hat: 'hood', hairStyle: 'hood' }, gran: { outfit: 'tee', top: '#6ab04a', hairStyle: 'bun', hair: '#d9d6e2', glasses: 'round' }, cowboy: { outfit: 'overalls', top: '#d8433a', hat: 'straw' }, biker: { outfit: 'hoodie', top: '#40384f', hairStyle: 'bald', hair: '#c98a4a', goatee: '#7a4a2e' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25, SEAT = 975 - 255 * 0.6 * CS - 18;
const talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
// ---------- Mixamo motions (Linzhan/Mixamo-Animations-Characters, motions only) driving our 2D cards ----------
const MOC = await (await fetch('mocap.json')).json();
const MJ = MOC.Talking.joints, mj = (n) => MJ.indexOf(n);
const r1 = (v) => Math.round(v * 10) / 10;
const mo = (clip, t, o = {}) => {
  const c = MOC[clip], n = c.frames.length - 1; let x = Math.max(0, t) * (o.speed || 1);
  x = o.once ? Math.min(x, n) : x % n;
  const i = Math.min(n - 1, Math.floor(x)), u = x - i, A = c.frames[i], B = c.frames[i + 1];
  const P = (j) => { const k = mj(j); return [0, 1, 2].map((d) => A[k][d] + (B[k][d] - A[k][d]) * u); };
  const F0 = c.frames[0], len = (a, b) => Math.hypot(F0[mj(a)][0] - F0[mj(b)][0], F0[mj(a)][1] - F0[mj(b)][1], F0[mj(a)][2] - F0[mj(b)][2]);
  const amp = o.amp ?? 1.35;
  const v2 = (a, b, k) => [r1((b[0] - a[0]) * k * amp), r1(-(b[1] - a[1]) * k)];
  const chest = P('Spine2'), out = {};
  for (const [side, pre] of [['L', 'Right'], ['R', 'Left']]) {
    if (o.arms === false || o['no' + side]) continue;
    const kA = 72 / len(pre + 'Arm', pre + 'ForeArm'), sh = P(pre + 'Arm'), el = P(pre + 'ForeArm'), hd = P(pre + 'Hand');
    out[side] = { mo: [v2(sh, el, kA), v2(el, hd, kA)], front: hd[2] - chest[2] > 8 };
  }
  const hips = P('Hips'), kL = 128 / len('LeftUpLeg', 'LeftLeg');
  const legs = o.legs === false ? null : ['Right', 'Left'].map((pre) => { const h = P(pre + 'UpLeg'), k = P(pre + 'Leg'), f = P(pre + 'Foot'); return [v2(h, k, kL), v2(k, f, kL)]; });
  const rest = o.rest ?? 97, rx = Math.max(-30, Math.min(30, (hips[0] - F0[0][0]) * 2.6));
  const nk = P('Neck'), hd = P('Head'), lean = Math.atan2(chest[0] - hips[0], chest[1] - hips[1]) * 57.3;
  out.mo = { root: [r1(rx), r1(o.legs === false ? 0 : -(hips[1] - rest) * 3.0)], lean: r1(lean * 0.5), legs };
  out.headTilt = r1((Math.atan2(hd[0] - nk[0], hd[1] - nk[1]) * 57.3) * 0.8);
  return out;
};

const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.3 + k * 9, { amp: 1.7 }); w.mo.lean = 11 * dir; return w; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });

const hold = (f, k = 0) => ({ L: 'hold', R: 'hold', headTilt: r1(4 * Math.sin(f * 0.5 + k)) });
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], W = worldAt(f);
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975, cs = extra.cs || CS;
    out.push({ key: who + JSON.stringify(o) + cy + cs + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(cs, cs); if (extra.pre) extra.pre(g); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  // a driver sits in a car: only the bust shows above the doors
  const D = (who, id, opts, o = {}) => { const c = W.cars.find((q) => q.id === id); if (!c) return; const s = c.s || 1, lx = (o.x ?? -0.36) * s, lz = (o.z ?? 0.3) * s, a = c.ry || 0; A(who, { pose: 'sit', ...hold(f, who.length), ...opts }, [c.x + Math.cos(a) * lx + Math.sin(a) * lz, (c.y || 0) + (o.y ?? 0.66) * s, c.z - Math.sin(a) * lx + Math.cos(a) * lz], { s: 0.8 * s * (o.k || 1), blob: false, roll: o.roll || 0, shadow: false }); };
  const scarf = { pk: 'sc' + (Math.round(Math.sin(f * 0.35) * 5) / 5), pre: (g) => { globalThis.WIND = Math.round(Math.sin(f * 0.35) * 5) / 5; T.drawProp(g, 'scarf', 40, -462, 1.1); } };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'open': D('mint', 'a', { expr: f < 16 ? 'panic' : 'hungry', L: 'hold', R: 'hold', headTilt: r1(6 * Math.sin(f * 0.9)), blink: 0 }); D('wife', 'a', { expr: f < 16 ? 'shock' : 'panic', L: 'mouth', R: 'mouth', headTilt: r1(-6 * Math.sin(f * 0.8)), blink: 0 }, { x: 0.38 }); break;
    case 'crash': { globalThis.SPIN = -f * 0.35; D('mint', 'a', { expr: f < 42 ? 'panic' : f < 54 ? 'pain' : 'dizzy', headTilt: f < 42 ? 0 : r1(14 * wob(f, 42, 12, 0.6)) }, { z: f < 42 ? 0.3 : 0.3 - 0.25 * Math.max(0, wob(f, 42, 6, 0.4)) }); if (f > 54) out[out.length - 1].key += f; D('orange', 'b', { expr: f < 67 ? 'hungry' : f < 72 ? 'pain' : 'dizzy', headTilt: f < 67 ? 0 : r1(14 * wob(f, 67, 12, 0.6)) }); break; }
    case 'pile': globalThis.SPIN = -f * 0.3; ['pink', 'mint', 'sky'].forEach((w, i) => { D(['biker', 'mint', 'sky'][i], 'p' + i * 2, { expr: i === 1 ? 'dizzy' : 'pain' }); if (i === 1) out[out.length - 1].key += f; }); A('gran', { expr: 'panic', L: 'up', R: 'up', headTilt: tilt(f, 6, 0.4) }, [-3.3, 0, 7.2]); A('cowboy', { expr: 'sad', L: 'hang', R: 'mouth', headTilt: tilt(f, 6, 0.25) }, [4.4, 0, 7.0]); break;
    case 'racer': { const t = smooth(ramp(f, 131, 141)); if (f < 131) D('hero', 'r', { expr: 'smirk', L: 'hold', R: 'hold' }, { x: 0, y: 0.68, z: 0.4, k: 1.05 });
      else A('hero', { expr: f < 142 ? 'proud' : 'stern', L: 'hip', R: f < 142 ? 'wave' : 'point', headTilt: tilt(f, 4, 0.2), squash: r1(10 * 0.12 * wob(f, 141, 4, 1)) / 10 }, [lerp(-0.6, 0.55, t), 0.9 * Math.sin(Math.PI * t) + 0.3 * (1 - t), lerp(6.4, 8.6, t)], scarf); break; }
    case 'fill': A('hero', { expr: f < 200 ? 'smile' : 'proud', L: 'hold', R: 'hold', look: -0.7, headTilt: tilt(f, 5, 0.25) }, [0.85, 0.92, 4.2], { ...scarf, g0: 0.92 }); break;
    case 'place': { const n = Math.floor((f - 214) / 4); A('hero', { expr: f < 258 ? 'grin' : 'proud', ...(f < 258 ? (n % 2 ? { L: 'up', R: 'point' } : { L: 'point', R: 'up' }) : { L: 'hip', R: 'thumb' }), headTilt: tilt(f, 6, 0.4) }, [1.35, 0.06 * bob(), 9.6], scarf); break; }
    case 'office': A('offB', { expr: f < 300 ? 'think' : 'sly', L: 'hip', R: 'chin', look: -0.6, headTilt: tilt(f, 5, 0.2) }, [300.0, 0, 0.0], { cs: 1.13 }); A('offA', { expr: f < 296 ? 'stern' : 'smirk', L: 'point', R: 'hip', look: -0.6, headTilt: tilt(f, 5, 0.22, 1) }, [300.72, 0, 0.6]); A('hero', { expr: f < 308 ? 'grin' : 'nervous', L: 'hip', R: 'hold', headTilt: tilt(f, 5, 0.25, 2) }, [298.95, 0, 0.45]); A('offC', { expr: 'sly', L: 'mouth', R: 'hip', look: -0.6, headTilt: tilt(f, 5, 0.2, 3) }, [301.42, 0, -0.1]); break;
    case 'laugh': { const j = (k) => 0.09 * bob(k), h = (k) => r1(9 * Math.sin(f * 0.7 + k)); A('offB', { expr: 'laugh', L: 'hold', R: { a: 'mouth', b: 'wave', t: osc(0.5) }, headTilt: h(1) }, [299.98, j(1), 0.0], { cs: 1.13 }); A('offA', { expr: 'laugh', L: 'point', R: 'hold', headTilt: h(0), blink: 0 }, [300.72, j(0), 1.0]); A('offC', { expr: 'laugh', L: { a: 'up', b: 'wave', t: osc(0.6) }, R: 'hold', headTilt: h(2) }, [299.3, j(2), 0.8], { roll: r1(0.12 * Math.sin(f * 0.35) * 10) / 10 }); break; }
    case 'speed': D('sky', 'a', { expr: f < 400 ? 'grin' : 'beam', headTilt: tilt(f, 5, 0.5) }); break;
    case 'iron': { const near = [439, 453, 467].map((h) => f - h).filter((d) => d > -7 && d < 4).pop(); globalThis.HAM = near == null ? 0.3 : near < 0 ? 0.3 + 0.9 * (near + 7) / 7 : -0.9; A('offC', { expr: near != null && near >= 0 ? 'pain' : 'smirk', L: near != null && near >= 0 ? 'point' : 'wave', propL: 'spanner', R: 'hip', headTilt: tilt(f, 5, 0.25) }, [-1.12, 0, 6.3], { pk: 'h' + r1(globalThis.HAM) }); { const hh = globalThis.HAM, d0 = out[out.length - 1].draw; out[out.length - 1].draw = (p) => { globalThis.HAM = hh; d0(p); }; } break; }
    case 'thin': A('offA', { expr: f < 512 ? 'sly' : 'think', ...(f < 512 ? { L: { a: 'hip', b: 'point', t: r1(smooth(ramp(f, 487, 494)) * (1 - smooth(ramp(f, 500, 508)))) }, R: 'hip' } : mo('Shrugging', (f - 512) * 1.2)), look: f < 512 ? -0.8 : 0, talk: f > 512 ? 0 : 0, headTilt: tilt(f, 6, 0.22) }, [300.98, 0, 1.6]); A('offB', { expr: f < 512 ? 'sly' : 'smirk', L: 'hip', R: f > 518 && f < 530 ? 'point' : 'chin', look: 0.7, headTilt: tilt(f, 5, 0.22, 2) }, [299.12, 0, 1.2], { cs: 1.13 }); break;
    case 'shred': { const up = smooth(ramp(f, 562, 578)), dn = ramp(f, 580, 584), after = f >= 586; globalThis.HAM = r1(after ? -1.25 : lerp(lerp(0.0, 0.7, up), -1.45, dn)); const hh = globalThis.HAM; A('offA', { expr: f < 560 ? 'smirk' : f < 584 ? 'grin' : f < 604 ? 'shock' : 'laugh', L: f < 580 ? 'up' : after ? 'point' : 'wave', propL: 'mallet', R: 'hip', headTilt: tilt(f, f > 604 ? 9 : 5, f > 604 ? 0.7 : 0.25) }, [301.05, f > 604 ? 0.07 * bob() : 0, 1.55], { pk: 'h' + hh }); { const d0 = out[out.length - 1].draw; out[out.length - 1].draw = (p) => { globalThis.HAM = hh; d0(p); }; }
      A('offC', { expr: f < 584 ? 'sly' : f < 600 ? 'proud' : 'laugh', L: f < 600 ? 'hip' : 'hold', R: f < 600 ? 'chin' : 'point', look: 0.6, headTilt: tilt(f, f > 600 ? 9 : 5, f > 600 ? 0.7 : 0.22, 2) }, [299.15, f > 604 ? 0.07 * bob(2) : 0, 1.0]); break; }
    case 'genius': A('hero', { expr: f < 660 ? 'sly' : 'wink', L: 'hip', R: f < 660 ? { a: 'chin', b: 'mouth', t: osc(0.2) } : 'thumb', headTilt: tilt(f, 5, 0.16) }, [0, 0, 30], scarf); break;
    case 'why': { const k = f < 690 ? smooth(ramp(f, 684, 690)) : f < 700 ? 1 - ramp(f, 694, 700) : 0; A('hero', { expr: f < 707 ? 'sly' : 'proud', L: 'hip', R: f < 703 ? { a: 'holdUp', b: 'point', t: r1(k) } : { a: 'wave', b: 'up', t: osc(0.4) }, look: 0.7, headTilt: tilt(f, 5, 0.22) }, [-0.75, 0, 6.8], scarf); break; }
    case 'less': A('hero', { expr: 'smile', L: { a: 'holdUp', b: 'wave', t: osc(0.4) }, R: 'up', look: 0.4, headTilt: tilt(f, 4, 0.22) }, [-0.35, 0, 9.42], scarf); break;
    case 'more': { const z = lerp(9.4, 2.2, smooth(ramp(f, 791, 838))); A('hero', { expr: f < 840 ? 'smile' : 'proud', ...(f < 838 ? run(f, 0) : { L: 'hip', R: 'thumb' }), headTilt: tilt(f, 5, 0.3) }, [-1.15, 0, z], scarf); break; }
    case 'run': case 'burst': D('pink', 'a', { expr: f < 902 ? 'panic' : 'pain', headTilt: r1(8 * Math.sin(f * 0.7)) }); if (S.id === 'run') D('kid', 'a', { expr: 'hungry', L: 'mouth', R: 'mouth' }, { x: 0.38, k: 0.9, y: 0.7 }); else D('kid', 'a', { expr: 'panic' }, { x: 0.38, k: 0.9, y: 0.7 }); break;
    case 'sand': D('pink', 'a', { expr: 'shock', headTilt: r1(6 * Math.sin(f * 0.5)) }); D('kid', 'a', { expr: 'hungry' }, { x: 0.38, k: 0.9, y: 0.7 }); break;
    case 'stop': D('pink', 'a', { expr: f < 1086 ? 'pain' : f < 1104 ? 'shock' : 'bliss', headTilt: tilt(f, f < 1086 ? 3 : 6, f < 1086 ? 1.2 : 0.25), blink: 0 }); D('kid', 'a', { expr: f < 1092 ? 'nervous' : f < 1104 ? 'shock' : 'laugh' }, { x: 0.38, k: 0.9, y: 0.7 }); break;
    case 'reaper': { const go = ramp(f, 1150, 1168); D('pink', 'a', { expr: 'smile' }); D('kid', 'a', { expr: 'laugh' }, { x: 0.38, k: 0.9, y: 0.7 }); A('reaper', { expr: f < 1138 ? 'think' : f < 1150 ? 'shock' : 'sad', L: 'hold', R: f < 1150 ? 'holdUp' : 'hang', propR: f < 1150 ? 'watch' : null, ...(go > 0 ? mo('Walking', f * 1.6, { arms: false }) : {}), look: f < 1150 ? 0.6 : -0.4, headTilt: f < 1150 ? tilt(f, 5, 0.25) : 9 }, [2.0, 0, 1.0 - 1.9 * go], { pk: 'rp', pre: (g) => T.drawProp(g, 'scythe', -104, -250, 1.05) }); break; }
    case 'many': { const N = ['mint', 'orange', 'sky', 'gran', 'cowboy', 'biker', 'wife', 'pink']; for (let i = 0; i < 12; i++) { const r = (i / 3) | 0, c = i % 3; A(N[(i * 3 + r) % 8], { expr: ['laugh', 'proud', 'beam'][(i + r) % 3], ...flap(f, i), headTilt: tilt(f, 7, 0.4, i) }, [(c - 1) * 3.9 * (r ? 1 : 0.42), 0.22 * bob(i * 1.3), 8.6 + r * 6.4], { g0: 0 }); } break; }
    case 'row': { const t = smooth(ramp(f, 1214, 1236)); A('pink', { expr: 'beam', ...(t < 1 ? run(f, 0) : flap(f)), }, [1.75, 0, lerp(2.4, 7.4, t)]); A('kid', { expr: 'laugh', ...(t < 1 ? run(f, 0, 3) : flap(f, 1)) }, [-1.75, 0.1 * bob(), lerp(2.0, 7.6, t)], { s: 0.72 }); break; }
    case 'end': A('hero', { expr: f < 1284 ? 'proud' : 'wink', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.22) }, [0.0, 0, 7.95], scarf); A('pink', { expr: 'laugh', L: 'up', R: { a: 'wave', b: 'up', t: osc(0.45) }, headTilt: tilt(f, 7, 0.4) }, [-1.02, 0.12 * bob(), 7.4]); A('wife', { expr: 'beam', L: { a: 'wave', b: 'up', t: osc(0.45, 2) }, R: 'up', headTilt: tilt(f, 7, 0.4, 1) }, [1.05, 0.12 * bob(1), 7.3]); A('kid', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 7, 0.45) }, [0.0, 1.2 + 0.18 * bob(2), 6.9], { s: 0.72, blob: false }); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a + 0.7) / n); out.push(FX('b' + t + c, (p) => { const g = p.g, k = back(Math.min(1, t * 2.2), 2) * (t > 0.6 ? 1 - (t - 0.6) * 1.6 : 1); g.translate(300, 600); g.rotate(0.3 * t); for (const [R, r, fl, lw] of [[250, 128, c, 13], [140, 74, '#ffffff', 0]]) { g.beginPath(); for (let i = 0; i < 22; i++) { const a = i / 22 * Math.PI * 2, q = k * (i % 2 ? r : R * (0.8 + 0.2 * Math.sin(i * 2.7))); i ? g.lineTo(Math.cos(a) * q, Math.sin(a) * q) : g.moveTo(Math.cos(a) * q, Math.sin(a) * q); } g.closePath(); g.fillStyle = fl; g.fill(); if (lw) { g.lineWidth = lw; g.lineJoin = 'round'; g.strokeStyle = '#241726'; g.stroke(); } } }, [x, y, z], s)); };
  const stars = (a, b, x, y, z, s) => { if (f < a || f > b) return; const t = q2(((f - a) * 0.035) % 1); out.push(FX('st' + t, (p) => { p.g.translate(90, 500); T.fxStars(p, t); }, [x, y, z], s)); };
  if (S.id === 'open') for (let i = 0; i < 6; i++) puff(i * 5, i % 2 ? 1.1 : -1.1, openZ(i * 5) + 3.8, 0.9);
  if (S.id === 'crash') { burst(42, 0.4, 0.0, 1.5, 2.2, 10); puff(43, 1.1, 1.6, 1.2); puff(44, 0.6, 2.2, 1.4); burst(67, 1.1, 0.1, 4.9, 2.0, 9, '#ff9a3c'); puff(68, 1.5, 5, 1.3); stars(50, 76, 0.2, 0.55, 2.6, 0.55); }
  if (S.id === 'racer') { for (let i = 0; i < 6; i++) puff(118 + i * 3, -1.3 + 0.25 * i, 9 - i * 0.45, 1); puff(141, 0.55, 8.9, 0.9); }
  if (S.id === 'place') LAY.forEach((q, i) => puff(dropF(i), q.x, q.z + 0.55, 0.75, 11));
  if (S.id === 'iron') [439, 453, 467].forEach((h) => burst(h, -0.25, 1.05, 6.6, 0.8, 8, '#fff3b0'));
  if (S.id === 'thin') { burst(494, 300.5, 0.5, 2.5, 0.35, 7); burst(520, 299.75, 0.5, 2.5, 0.35, 7); }
  if (S.id === 'shred') burst(584, 300.2, 0.1, 2.5, 1.2, 9);
  if (S.id === 'why') { burst(694, 0.05, 0.1, 7.6, 0.5, 8); }
  if (S.id === 'glove') GH.forEach((h, i) => burst(h, 0.6, 0.2 , GZ[i], 1.3 - i * 0.18, 8));
  if (S.id === 'end') { const C = ['#ff4438', '#3fd0a8', '#3fa4ff', '#ffcf1a', '#ff7fb0']; out.push(FX('conf' + f, (p) => { const g = p.g; for (let i = 0; i < 60; i++) { const r = (k) => { const x = Math.sin(i * 91.7 + k * 37.3) * 43758.5; return x - Math.floor(x); }, y = ((r(1) * 1100 + (f - 1256) * (7 + 6 * r(2))) % 1100) - 60, x = r(3) * 600 + 14 * Math.sin(f * 0.15 + i); g.save(); g.translate(x, y); g.rotate(f * 0.12 * (r(4) - 0.5) + i); g.scale(1, Math.cos(f * 0.2 + i)); g.fillStyle = C[i % 5]; g.fillRect(-5, -8, 10, 16); g.restore(); } }, [0, 0.0, 8.6], 1.6)); }
  return out; };
