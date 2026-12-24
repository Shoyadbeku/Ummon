// "Kamar sovg'asi": uch nuqtali xavfsizlik kamari nega hammaga tekin berilgan. 44.09 s, 1323 kadr. So'zlar vaqti: words.json
export const FPS = 30, TOTAL = 1323;
export const SHOTS = [
  { id: 'open', a: 0, b: 43, set: 'crash' }, { id: 'money', a: 44, b: 124, set: 'show' }, { id: 'reveal', a: 125, b: 180, set: 'show' }, { id: 'give', a: 181, b: 231, set: 'gate' }, { id: 'free', a: 232, b: 272, set: 'gate' },
  { id: 'board', a: 273, b: 312, set: 'board' }, { id: 'mad', a: 313, b: 378, set: 'board' }, { id: 'lab', a: 379, b: 421, set: 'lab' }, { id: 'three', a: 422, b: 480, set: 'lab' }, { id: 'none', a: 481, b: 529, set: 'street' },
  { id: 'sell', a: 530, b: 588, set: 'sell' }, { id: 'rich', a: 589, b: 669, set: 'rich' }, { id: 'laugh', a: 670, b: 724, set: 'gate' }, { id: 'grab', a: 725, b: 795, set: 'gate' }, { id: 'choose', a: 796, b: 829, set: 'scale' }, { id: 'scale', a: 830, b: 909, set: 'scale' },
  { id: 'one', a: 910, b: 970, set: 'street' }, { id: 'fear', a: 971, b: 1033, set: 'street' }, { id: 'crash', a: 1034, b: 1068, set: 'street' }, { id: 'patent', a: 1069, b: 1143, set: 'patent' }, { id: 'every', a: 1144, b: 1208, set: 'street' }, { id: 'crowd', a: 1209, b: 1275, set: 'crowd' }, { id: 'end', a: 1276, b: 1322, set: 'street' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const OX = { crash: 0, show: 100, gate: 200, board: 300, lab: 400, street: 500, sell: 600, rich: 700, scale: 800, patent: 900, crowd: 1000 };
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t, lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- light ----------
const BASE = { az: 62, el: 52, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.7, sun: '#fff0d2', sunI: 1.8, fog: '#eaf4ff', fogNear: 30, fogFar: 120, skyTop: '#3f8fe8', skyHor: '#cfeaff', sat: 1.24, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
const LS = {
  crash: { sunI: 1.95, vig: 0.5 }, show: { sky: '#cdb8ff', hemi: 1.45, sun: '#fff0c0', sunI: 2.0, vig: 0.6, el: 58 }, gate: { fogNear: 60, fogFar: 260, sunI: 1.95, shadowExt: 12, az: 58 }, board: { sun: '#ffdca8', gain: '#fff4e4', vig: 0.55 }, lab: { sun: '#ffe6b0', vig: 0.5 },
  street: { fogNear: 90, fogFar: 420, sunI: 1.95, shadowExt: 14 }, sell: { vig: 0.5 }, rich: { fogNear: 60, fogFar: 300, shadowExt: 11, sunI: 2.05, bloom: 0.7 }, scale: { sky: '#bcd0ff', hemi: 1.45, sunI: 2.05, vig: 0.6, el: 56 }, patent: { sun: '#ffdca8', gain: '#fff2dc', vig: 0.55 }, crowd: { fogNear: 90, fogFar: 300, shadowExt: 22, sunI: 2.0 } };
const NIGHT = { sky: '#8f9be8', ground: '#5a4a80', hemi: 1.25, sun: '#ffb48a', sunI: 1.25, fog: '#7a6ab8', skyTop: '#2a2f8a', skyHor: '#ff9a7a', vig: 0.62, bloom: 0.8 };
export const lightFor = (S, f) => ({ ...BASE, ...(LS[S.set] || {}), ...(S.id === 'fear' || S.id === 'crash' ? NIGHT : {}), ...(S.id === 'one' ? { sky: '#b4bce8', hemi: 1.3, sunI: 1.5, vig: 0.7 } : {}), ...(S.id === 'mad' ? { gain: '#ffe9dc' } : {}) });
export const worldAt = () => ({});

// ---------- moving things shared with world.js ----------
const HIT = 4;
export const crashAt = (f) => { const t = f - HIT; if (t < 0) return { hit: HIT, z: 0.70 + t * 0.4, sq: 0, rx: 0, hood: 0 }; const k = clamp(t / 4), sq = 0.24 * back(k, 1.2), rb = smooth((t - 5) / 12); return { hit: HIT, z: 0.72 + 0.98 * k - 0.16 * rb, sq, rx: 0.13 * Math.sin(clamp(t / 10) * Math.PI), hood: 0.34 * back(t / 7) + 0.05 * Math.sin(t) * Math.exp(-t / 9) }; };
const X2 = 1038; // street collision
const fearZ = (f) => -60 + (f - 971) * 0.55 - 0.0024 * Math.max(0, f - 1002) ** 2 * 3, everyZ = (f) => -40 + (f - 1144) * 0.42, endZ = (f) => -44 + (f - 1276) * 0.36;
const GRID = []; { const C = ['blue', 'yellow', 'pink', 'green', 'purple', 'orange', 'red', 'teal', 'yellow', 'blue', 'green', 'pink', 'orange', 'purple', 'red']; for (let r = 0; r < 5; r++) [0, -3.05, 3.05].forEach((x, k) => GRID.push({ id: 'g' + (r * 3 + k), c: C[r * 3 + k], x, dz: -r * 6.2 - (k ? 3.0 + k * 0.5 : 0), r, k })); }
const NONE = [['yellow', -1.25, 0.9], ['green', 1.35, -2.3], ['pink', -1.35, -5.8]], ONE = [['gray', -3.05, 0.2], ['gray2', 3.05, -0.6], ['gray2', -0.1, -6.0], ['gray', -3.1, -6.4], ['gray', 3.1, -7.2], ['gray2', 0.2, -12.4]];
export const carsAt = (f) => { const S = shotAt(f);
  if (S.id === 'open') { const q = crashAt(f); return [{ id: 'red', c: 'red', x: 0, y: 0, z: q.z, rx: q.rx, sq: q.sq, hood: q.hood, roll: f < HIT ? f : HIT }]; }
  if (S.id === 'none') return NONE.map(([c, x, z], i) => ({ id: 'n' + i, c, x, z, y: 0 }));
  if (S.id === 'one') return [{ id: 'one', c: 'teal', x: 0, z: 0.4 }, ...ONE.map(([c, x, z], i) => ({ id: 'o' + i, c, x, z }))];
  if (S.id === 'fear') return [{ id: 'orange', c: 'orange', x: 0.15 * Math.sin(Math.max(0, f - 1000) * 0.4), z: fearZ(f), ry: 0.1 * Math.sin(Math.max(0, f - 1000) * 0.45), rx: f > 1004 ? 0.045 : 0, roll: fearZ(f) / 0.37, steer: f > 1000 ? 0.8 * Math.sin(f * 0.5) : 0.1 * Math.sin(f * 0.2) }];
  if (S.id === 'crash') { const t = f - X2, d = t < 0 ? -t * 0.24 : 0, sq = t < 0 ? 0 : 0.26 * back(t / 4, 1.2), m = t < 0 ? 0 : 0.85 * clamp(t / 4) - 0.22 * smooth((t - 4) / 12), hd = t < 0 ? 0 : 0.95 * back(t / 7), up = t < 0 ? 0 : 0.14 * Math.sin(clamp(t / 11) * Math.PI);
    return [{ id: 'orange', c: 'orange', x: -2.32 - d + m, z: 0.1, ry: Math.PI / 2 - 0.12 * clamp(t / 6), rx: up, sq, hood: hd, roll: f * 1.2 }, { id: 'blue', c: 'blue', x: 2.32 + d - m, z: -0.1, ry: -Math.PI / 2 + 0.16 * clamp(t / 6), rx: up, sq, hood: hd * 0.8, roll: f * 1.2, lost: t >= 0 }]; }
  if (S.id === 'every') return GRID.map((g) => ({ id: g.id, c: g.c, x: g.x + 0.05 * Math.sin(f * 0.07 + g.r), z: everyZ(f) + g.dz + 0.4 * Math.sin(f * 0.03 + g.k * 2), roll: everyZ(f) / 0.37 }));
  if (S.id === 'end') return [{ id: 'red', c: 'red', x: 0, z: endZ(f), roll: endZ(f) / 0.37, steer: 0.12 * Math.sin(f * 0.15) }, { id: 'g1', c: 'yellow', x: -3.05, z: endZ(f) - 6 }, { id: 'g2', c: 'purple', x: 3.05, z: endZ(f) - 8 }];
  return []; };
// tarozi
export const scaleAt = (f) => { if (f < 834) return { a: 0.02 * Math.sin(f * 0.1) }; const l = 0.27 * back((f - 834) / 12), t = f - 868; if (t < 0) return { a: l }; const k = clamp(t / 9), w = t > 9 ? 0.07 * Math.exp(-(t - 9) / 9) * Math.sin((t - 9) * 0.6) : 0; return { a: lerp(0.27, -0.29, k * k * (3 - 2 * k)) + w }; };
export const launchAt = (f, i) => { const t = f - 874; if (t < 0) return [0, 0, 0, 0]; return [-0.035 * t * (1 + i * 0.25), 0.33 * t - 0.009 * t * t, 0.05 * t * (i % 2 ? 1 : 0.3), 0.14 * t * (i % 2 ? 1 : -1)]; };
export const padAt = () => 0;
// sovg'alar: stol ustida -> qo'lda
const TB = [[-0.72, 0.77, 0.6], [0.72, 0.77, 0.6], [0, 0.77, 0.62], [-0.4, 1.3, 0.55], [0.4, 1.3, 0.55]];
const GIVE = { raqA: [-1.32, 1.3], raqB: [0.95, 1.55], raqC: [1.72, 0.7] };
const grabPos = (who, f) => { const i = ['raqA', 'raqB', 'raqC'].indexOf(who), s = [-1, 1, 1][i], t0 = [744, 750, 757][i], inn = smooth(ramp(f, 722 + i * 4, t0 - 4)), out = ramp(f, t0 + 9, t0 + 34), o2 = out * out; const x0 = [-2.6, 2.7, 1.9][i], x1 = [-0.95, 0.98, 0.1][i], z1 = [1.25, 1.25, 1.75][i]; return { x: lerp(x0, x1, inn) + (i < 2 ? s * 2.4 * o2 : -0.2 * o2), z: lerp(1.5, z1, inn) + (i < 2 ? 0.9 * o2 : 5.4 * o2), t0, go: out > 0, inn }; };
export const giftsAt = (f) => { const S = shotAt(f), L = [];
  if (S.id === 'give') { ['raqA', 'raqB', 'raqC'].forEach((w, i) => { const t = ramp(f, 197 + i * 9, 209 + i * 9), a = TB[i], [x, z] = GIVE[w], q = smooth(t); L.push({ x: lerp(a[0], x, q), y: lerp(a[1], 1.92, q) + 1.0 * Math.sin(q * Math.PI) + (t >= 1 ? 0.06 * Math.abs(Math.sin(f * 0.35 + i)) : 0), z: lerp(a[2], z + 0.05, q), ry: q * 6.28, rz: 0.4 * Math.sin(q * 6.28) }); }); L.push(...TB.slice(3).map(([x, y, z], i) => ({ x: x, y: 0.77, z, s: 0.85, ry: 0.2 * i }))); }
  if (S.id === 'free') { const o = smooth(ramp(f, 238, 247)), j = f < 238 ? Math.sin(f * 1.4) * 0.05 : 0; L.push({ x: 0, y: 0.77, z: 0.65, s: 1.3, open: o * 1.0, rz: j, sy: f < 238 ? 1 - 0.1 * Math.abs(Math.sin((f - 232) * 0.5)) : 1 + 0.12 * Math.exp(-(f - 238) / 5) }); }
  if (S.id === 'laugh') L.push({ x: 0.98, y: 1.93 + 0.03 * Math.sin(f * 0.15), z: 0.75, s: 1.0 });
  if (S.id === 'grab') TB.forEach((a, i) => { const w = ['raqA', 'raqB', 'raqC'][i]; if (!w) return L.push({ x: a[0], y: 0.77, s: 0.85, z: a[2] - 0.12, ry: 0.15 * i }); const g = grabPos(w, f), t = smooth(ramp(f, g.t0, g.t0 + 9)); L.push({ x: lerp(a[0], g.x, t), y: lerp(a[1], 1.92 + (g.go ? 0.07 * Math.abs(Math.sin(f * 0.5 + i)) : 0), t) + 0.35 * Math.sin(t * Math.PI), z: lerp(a[2], g.z + 0.05, t), rz: 0.3 * Math.sin(t * Math.PI) + (g.go ? 0.08 * Math.sin(f * 0.5) : 0) }); });
  return L; };

// ---------- camera (x is relative to the set) ----------
const CAMS = {
  open: [ { f: 0, pos: [1.35, 1.7, 5.0], look: [0.3, 1.5, 1.2], fov: 50, roll: -7 }, { f: 9, pos: [1.0, 1.95, 5.0], look: [0.3, 1.6, 1.2], fov: 52, roll: 3 }, { f: 43, pos: [0.62, 2.15, 4.05], look: [0.4, 1.66, 1.0], fov: 44, roll: 0 } ],
  money: [ { f: 44, pos: [-0.6, 1.3, 6.4], look: [-0.15, 1.5, 0.3], fov: 50, roll: 4 }, { f: 124, pos: [0.2, 1.95, 7.6], look: [-0.05, 1.55, 0], fov: 50, roll: -2 } ],
  reveal: [ { f: 125, pos: [0.9, 1.7, 7.0], look: [0.0, 1.75, 0], fov: 46, roll: -4 }, { f: 180, pos: [-0.3, 1.9, 6.0], look: [0.0, 1.85, 0], fov: 46, roll: 2 } ],
  give: [ { f: 181, pos: [0.6, 1.5, 8.6], look: [0.0, 1.75, 0.3], fov: 50, roll: 3 }, { f: 231, pos: [-0.3, 1.75, 8.0], look: [0.0, 1.75, 0.3], fov: 50, roll: -2 } ],
  free: [ { f: 232, pos: [0.5, 1.75, 5.6], look: [0, 1.35, 0.4], fov: 46, roll: -3 }, { f: 272, pos: [-0.2, 1.65, 5.2], look: [0, 1.65, 0.4], fov: 46, roll: 2 } ],
  board: [ { f: 273, pos: [-1.2, 1.5, 4.4], look: [-0.95, 1.4, -0.3], fov: 48, roll: 3 }, { f: 294, pos: [-0.9, 1.55, 4.2], look: [-0.9, 1.4, -0.3], fov: 48, roll: 1 }, { f: 303, pos: [1.2, 1.55, 4.2], look: [1.35, 1.4, -0.3], fov: 48, roll: -3 }, { f: 312, pos: [1.35, 1.55, 4.0], look: [1.35, 1.4, -0.3], fov: 48, roll: -1 } ],
  mad: [ { f: 313, pos: [0.5, 1.6, 8.0], look: [0, 1.5, 0.3], fov: 50, roll: -3 }, { f: 378, pos: [-0.15, 1.75, 7.2], look: [0, 1.6, 0.3], fov: 50, roll: 3 } ],
  lab: [ { f: 379, pos: [0.7, 1.4, 5.2], look: [-0.05, 1.45, 0.8], fov: 48, roll: 3 }, { f: 421, pos: [-0.2, 1.6, 4.7], look: [-0.05, 1.5, 0.8], fov: 48, roll: -2 } ],
  three: [ { f: 422, pos: [0.55, 1.5, 4.5], look: [0, 1.2, 0.7], fov: 46, roll: -3 }, { f: 480, pos: [-0.1, 1.35, 3.5], look: [0, 1.22, 0.7], fov: 46, roll: 1 } ],
  none: [ { f: 481, pos: [0.7, 2.3, 7.9], look: [0.1, 1.5, 0], fov: 50, roll: 3 }, { f: 529, pos: [0.1, 2.8, 8.1], look: [0, 1.45, 0], fov: 50, roll: -2 } ],
  sell: [ { f: 530, pos: [-0.2, 1.5, 7.2], look: [0.25, 1.45, 0.2], fov: 50, roll: -3 }, { f: 588, pos: [0.5, 1.8, 6.8], look: [0.28, 1.4, 0.2], fov: 50, roll: 2 } ],
  rich: [ { f: 589, pos: [0.3, 1.6, 11.6], look: [0, 1.9, 0.5], fov: 50, roll: 3 }, { f: 628, pos: [0.2, 2.2, 12.2], look: [0, 2.75, 0.5], fov: 50, roll: -1 }, { f: 669, pos: [-0.5, 2.5, 11.6], look: [0, 2.9, 0.5], fov: 50, roll: 1 } ],
  laugh: [ { f: 670, pos: [-0.5, 1.4, 6.9], look: [0, 1.4, 1], fov: 50, roll: -4 }, { f: 724, pos: [0.2, 1.6, 6.7], look: [0.05, 1.45, 1], fov: 50, roll: 3 } ],
  grab: [ { f: 725, pos: [-0.5, 1.6, 7.0], look: [0, 1.35, 0.6], fov: 50, roll: 2 }, { f: 766, pos: [0.3, 1.6, 6.9], look: [0, 1.35, 0.6], fov: 50, roll: -2 }, { f: 795, pos: [0.0, 1.55, 4.6], look: [0, 1.4, 0], fov: 48, roll: 1 } ],
  choose: [ { f: 796, pos: [0.4, 1.5, 4.9], look: [0, 1.5, 1.7], fov: 44, roll: 3 }, { f: 829, pos: [-0.05, 1.5, 4.3], look: [0, 1.5, 1.7], fov: 44, roll: -1 } ],
  scale: [ { f: 830, pos: [-0.8, 2.0, 8.6], look: [-0.05, 2.3, 0], fov: 50, roll: -3 }, { f: 868, pos: [0.0, 2.3, 8.8], look: [0, 2.35, 0], fov: 50, roll: 0 }, { f: 909, pos: [0.9, 2.2, 7.6], look: [0.45, 2.15, 0], fov: 50, roll: 2 } ],
  one: [ { f: 910, pos: [0.9, 2.2, 5.9], look: [0, 1.4, 0.4], fov: 46, roll: 3 }, { f: 970, pos: [0.0, 4.4, 9.6], look: [0, 0.9, -1.2], fov: 50, roll: -2 } ],
  crash: [ { f: 1034, pos: [0.5, 2.1, 12.0], look: [0, 1.25, 0], fov: 50, roll: 3 }, { f: 1044, pos: [0.3, 1.9, 9.6], look: [0, 1.25, 0], fov: 50, roll: -3 }, { f: 1068, pos: [0.15, 1.45, 7.6], look: [0.05, 0.95, 0.6], fov: 50, roll: 0 } ],
  patent: [ { f: 1069, pos: [0.8, 1.7, 6.6], look: [-0.1, 1.85, 0], fov: 50, roll: 3 }, { f: 1104, pos: [0.1, 1.85, 5.6], look: [-0.1, 1.85, 0], fov: 50, roll: 0 }, { f: 1143, pos: [-0.3, 2.0, 6.7], look: [0, 2.0, 0], fov: 52, roll: -3 } ],
  crowd: [ { f: 1209, pos: [0.8, 1.35, 13.4], look: [0, 1.35, 8], fov: 50, roll: 3 }, { f: 1230, pos: [0.2, 1.8, 14.0], look: [0, 1.4, 7], fov: 50, roll: 0 }, { f: 1264, pos: [0, 28, 17.5], look: [0, 0, 1.2], fov: 52, roll: 0 }, { f: 1275, pos: [0, 28.8, 17], look: [0, 0, 1.0], fov: 52, roll: 1 } ] };
const FOCUS = { open: [0.4, 1.6, 0.9], money: [0, 1.5, 0.8], reveal: [0, 1.9, 0.3], give: [0, 1, 0.8], free: [0, 1.4, 0.6], board: [0, 1.4, -0.3], mad: [0, 1.4, 1], lab: [-0.35, 1.4, 1], three: [0, 1.2, 0.8], none: [0, 1, -1], sell: [0, 1.2, 1], rich: [0, 2, 2], laugh: [0, 1.4, 1.6], grab: [0, 1, 1], choose: [0, 1.5, 1.7], scale: [0, 2, 0.5], one: [0, 1.4, 0.4], crash: [0, 1, 0], patent: [0, 1.8, 0], crowd: [0, 1, 9] };
const KICKS = [{ f: HIT, a: 0.07 }, { f: 125, a: 0.02 }, { f: 239, a: 0.03 }, { f: 290, a: 0.035 }, { f: 342, a: 0.03 }, { f: 358, a: 0.02 }, { f: 424, a: 0.015 }, { f: 434, a: 0.015 }, { f: 444, a: 0.015 }, { f: 497, a: 0.015 }, { f: 505, a: 0.015 }, { f: 513, a: 0.015 }, { f: 624, a: 0.02 }, { f: 834, a: 0.03 }, { f: 877, a: 0.04 }, { f: X2, a: 0.08 }, { f: 1106, a: 0.04 }];
const keyed = (K, f) => { if (f <= K[0].f) return { ...K[0] }; if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) { const u = (f - K[i].f) / (K[i + 1].f - K[i].f), t = lerp(u, smooth(u), K.length > 2 ? 0.75 : 0.35), a = K[i], b = K[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) }; } };
export const camAt = (f) => { const S = shotAt(f), o = OX[S.set], u = ramp(f, S.a, S.b); let c, F = FOCUS[S.id];
  if (S.id === 'fear') { const z = fearZ(f); c = { pos: [lerp(1.2, -0.3, u), lerp(2.1, 1.95, u), z + lerp(5.6, 4.5, u)], look: [0, 1.55, z], fov: 48, roll: lerp(-3, 4, u) }; F = [0, 1.5, z]; }
  else if (S.id === 'every') { const z = everyZ(f), t = smooth(u); c = { pos: [lerp(0.9, 0, t), lerp(2.0, 6.0, t), z + lerp(5.4, 10.5, t)], look: [0, lerp(1.5, 0.6, t), z - lerp(0, 5, t)], fov: 50, roll: lerp(4, -1, u) }; F = [0, 1.5, z]; }
  else if (S.id === 'end') { const z = endZ(f), t = smooth(u); c = { pos: [lerp(1.3, 0.25, t), lerp(2.1, 1.95, t), z + lerp(6.2, 4.3, t)], look: [lerp(0, 0.12, t), 1.55, z], fov: 46, roll: lerp(-4, 1, u) }; F = [0, 1.5, z]; }
  else c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + o + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + o, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 9) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 9); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, f >= HIT && f < HIT + 2 ? 0.3 : 0, f >= X2 && f < X2 + 3 ? 0.55 * (1 - (f - X2) / 3) : 0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.06 * (1 - (f - s.a) / 2) : 0)));
  c.F = [F[0] + o, F[1], F[2]]; c.shadowAt = [c.F[0], 0, S.id === 'crowd' ? lerp(8, 0, smooth(ramp(f, 1228, 1255))) : F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { crowd: 0, rich: 0, every: 2, one: 3, scale: 3, crash: 5, none: 3 }[S.id] ?? 9, near: 0.12 }; };

// ---------- cast ----------
const CAST = {
  boss: { outfit: 'suit', top: '#14a3b2', tie: '#ff3f5e', hairStyle: 'hair', hair: '#dfe3ee', goatee: '#dfe3ee' },
  muh: { outfit: 'lab', shirt: '#ffb03a', hairStyle: 'spiky', hair: '#ff7a2a', glasses: 'round' },
  aksA: { outfit: 'suit', top: '#6a2f8f', tie: '#ffc21e', hat: 'tophat', moustache: '#4a3a40' }, aksB: { outfit: 'suit', top: '#e0347a', shirt: '#fff0c8', hairStyle: 'long', hair: '#c9472a' },
  yurA: { outfit: 'suit', top: '#2b2933', tie: '#3f9bff', hairStyle: 'bald', hair: '#b9a48f', glasses: 'round', moustache: '#8a7a70' }, yurB: { outfit: 'suit', top: '#2f6b3f', shirt: '#ffffff', tie: '#ff8a2a', hairStyle: 'curly', hair: '#2b1d18' },
  raqA: { outfit: 'trench', top: '#d8943a', tie: '#7a2f8f', hat: 'fedora', hatCol: '#7a4a2e', band: '#ef2f2f' }, raqB: { outfit: 'suit', top: '#d93a2e', tie: '#2b2933', hairStyle: 'spiky', hair: '#2b2430', goatee: '#2b2430' }, raqC: { outfit: 'suit', top: '#5fae2f', tie: '#ffe14a', hairStyle: 'hair', hair: '#8a4a24', moustache: '#8a4a24' },
  anor: { outfit: 'tee', top: '#ff9a3f', hat: 'cap', hatCol: '#3fae5a' }, zuhra: { outfit: 'hoodie', top: '#ff6fae', hairStyle: 'bun', hair: '#3a2420' }, davron: { outfit: 'hoodie', top: '#3f8bf0', hairStyle: 'curly', hair: '#6b3a20', print: '#ffe14a' }, gulnor: { outfit: 'tee', top: '#b05cf0', hairStyle: 'long', hair: '#e0a441' }, rustam: { outfit: 'vest', top: '#4a5a8a', hat: 'beanie', hatCol: '#ff5a3a' }, malik: { outfit: 'overalls', top: '#ffe08a', pants: '#3f6fc0', hat: 'straw' },
  ona: { outfit: 'tee', top: '#ff5a7a', pants: '#7a3fb0', hairStyle: 'bun', hair: '#4a2a1c' }, bola: { kid: true, outfit: 'hoodie', top: '#ffc81e', hairStyle: 'spiky', hair: '#4a2a1c', print: '#ff3f5e' }, qiz: { kid: true, outfit: 'hoodie', top: '#5fcf4a', hairStyle: 'pigtails', hair: '#8a4a24' }, bobo: { outfit: 'suit', top: '#8a6a4a', hairStyle: 'bald', hair: '#efece4', beard: '#f2efe8' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25, SEAT = 975 - 255 * 0.6 * CS - 18, HIP = 0.47;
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
const DRV = ['davron', 'gulnor', 'malik', 'rustam', 'zuhra', 'anor', 'bobo', 'ona'];
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], o0 = OX[S.set], u = ramp(f, S.a, S.b);
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0] + o0, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const cars = carsAt(f), sit = (who, opts, id, side = 1, row = 0, extra = {}) => { const c = cars.find((q) => q.id === id), ry = c.ry || 0, lx = side * 0.4, lz = (row ? -0.76 : -0.1) - (c.sq || 0) * 2 + (extra.dz || 0); A(who, { pose: 'sit', L: 'hold', R: 'hold', ...opts }, [c.x + Math.cos(ry) * lx + Math.sin(ry) * lz, 1.03 - HIP + (extra.up || 0) + (c.y || 0) + 0.014 * Math.sin(f * 0.8 + side + c.x), c.z - Math.sin(ry) * lx + Math.cos(ry) * lz], { cy: SEAT, blob: false, ...extra }); };
  const ON = [1, 1, null];
  switch (S.id) {
    case 'open': { const t = f - HIT, noBlink = { blink: 0 }, j = t < 0 ? 0 : Math.sin(clamp(t / 13) * Math.PI), calm = f > 21; sit('boss', { expr: f < 2 ? 'grin' : t < 14 ? 'shock' : f < 26 ? 'nervous' : f < 34 ? 'smile' : 'proud', ...(calm ? { L: 'thumb', R: 'hold' } : t < 0 ? {} : { L: { a: 'hold', b: 'wave', t: r1(j) }, R: { a: 'hold', b: 'wave', t: r1(j) } }), belt: [1, 1, f > 16 ? [r1((f - 16) / 9), r1((f - 18) / 9), r1((f - 20) / 9)].map((q) => Math.max(0, Math.min(2.2, q))) : null], headTilt: t < 0 ? 0 : r1(16 * j * Math.sin(t * 0.9)), squash: r1(-j * 0.9) / 10, ...noBlink }, 'red', 1, 0, { dz: 0.42 * j }); break; }
    case 'money': { A('boss', { expr: f < 74 ? 'proud' : f < 100 ? 'laugh' : 'beam', ...(f < 74 ? { L: 'hip', R: 'point' } : flap(f)), headTilt: tilt(f, 5, 0.28) }, [-1.02, 0.09 * (f > 74 ? bob() : 0), 1.75]); break; }
    case 'reveal': { A('boss', { expr: 'proud', L: { a: 'wave', b: 'up', t: osc(0.3) }, R: 'point', headTilt: tilt(f, 5, 0.24) }, [-1.12, 0.44, 0.35]); A('muh', { expr: f < 150 ? 'smile' : 'laugh', R: { a: 'wave', b: 'up', t: osc(0.3, 1) }, L: 'point', headTilt: tilt(f, 5, 0.26, 2) }, [1.12, 0.44, 0.3]); break; }
    case 'give': { A('boss', { expr: 'beam', L: { a: 'point', b: 'wave', t: osc(0.4) }, R: { a: 'point', b: 'wave', t: osc(0.4, 2) }, headTilt: tilt(f, 6, 0.25), talk: 0 }, [-0.05, 0.42 + 0.03 * bob(), -0.35]); ['raqA', 'raqB', 'raqC'].forEach((w, i) => { const [x, z] = GIVE[w], got = f > 207 + i * 9; A(w, { expr: got ? 'laugh' : f < 197 + i * 9 ? 'think' : 'hungry', L: 'up', R: 'up', ...(f < 194 + i * 9 ? { L: 'chin', R: 'hip' } : {}), headTilt: tilt(f, 6, 0.3, i) }, [x, got ? 0.05 * bob(i) : 0, z]); }); break; }
    case 'free': { A('boss', { expr: f < 240 ? 'smile' : 'proud', L: 'hip', R: 'point', headTilt: tilt(f, 5, 0.25) }, [-0.82, 0, 0.0]); A('raqB', { expr: f < 240 ? 'think' : 'hungry', ...(f < 240 ? { L: 'hip', R: 'chin' } : { L: 'wave', R: 'wave' }), look: -0.7, headTilt: tilt(f, 6, 0.35, 1) }, [0.86, 0, 0.0]); break; }
    case 'board': { const sl = f >= 281 && f < 300; A('aksA', { expr: f < 282 ? 'shock' : 'angry', ...(f < 282 ? { L: 'wave', R: 'hold' } : sl ? { L: { a: 'up', b: 'hold', t: r1(ramp(f, 283, 288)) }, R: { a: 'up', b: 'hold', t: r1(ramp(f, 283, 288)) } } : { L: 'point', R: 'wave' }), talk: talk(f, 289, 312), headTilt: tilt(f, 7, 0.35) }, [-1.5, 0, -0.35]); A('aksB', { expr: f < 286 ? 'shock' : 'panic', ...(f < 286 ? { L: 'hang', R: 'mouth' } : flap(f, 1)), headTilt: tilt(f, 7, 0.4, 1) }, [-0.4, 0, -0.4]); A('yurA', { expr: f < 303 ? 'shock' : 'angry', L: 'hip', R: f < 303 ? 'hold' : 'holdUp', propR: 'gavel', talk: talk(f, 304, 312), headTilt: tilt(f, 6, 0.4, 2) }, [0.88, 0, -0.35]); A('yurB', { expr: 'panic', L: 'wave', R: 'hold', propR: 'briefcase', headTilt: tilt(f, 7, 0.45, 3) }, [1.95, 0, -0.4]); break; }
    case 'mad': { A('boss', { expr: f < 345 ? 'smile' : 'smugsmile', L: 'hip', R: 'hip', headTilt: tilt(f, 3, 0.12) }, [0, 0.12, -0.95]); const y = (k) => 0.12 * Math.abs(Math.sin(f * 0.42 + k)); A('aksB', { expr: 'panic', ...flap(f), headTilt: tilt(f, 8, 0.4) }, [-0.78, 0.1 + y(1), -0.45]); A('yurB', { expr: 'angry', L: 'point', R: { a: 'wave', b: 'up', t: osc(0.6) }, talk: talk(f, 318, 378), headTilt: tilt(f, 8, 0.45, 2) }, [0.8, 0.1 + y(2), -0.45]); A('aksA', { expr: 'angry', R: { a: 'point', b: 'wave', t: osc(0.5) }, L: 'wave', talk: talk(f, 313, 378), headTilt: tilt(f, 8, 0.4, 1) }, [-1.25, y(0), 1.55]); A('yurA', { expr: f < 356 ? 'angry' : 'laugh', L: { a: 'point', b: 'wave', t: osc(0.55) }, R: { a: 'holdUp', b: 'up', t: osc(0.7) }, propR: 'gavel', talk: f < 356 ? 1 - talk(f, 313, 378) : 0, headTilt: tilt(f, 8, 0.42, 3) }, [1.25, y(2.6), 1.55]); break; }
    case 'lab': A('muh', { expr: f < 398 ? 'grin' : 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 6, 0.3) }, [-0.35, 0.06 * bob(), 1.1]); break;
    case 'three': { const p = [424, 434, 444].map((q) => Math.max(0, Math.min(2.2, r1((f - q) / 9)))), lp = r1(smooth(ramp(f, 446, 453))), dg = r1(smooth(ramp(f, 450, 458))); A('muh', { pose: 'sit', expr: f < 424 ? 'smile' : f < 452 ? 'grin' : f < 466 ? 'proud' : 'wink', L: f > 460 ? 'thumb' : 'hang', R: f > 460 ? 'thumb' : 'hang', belt: [dg, lp, p], headTilt: tilt(f, 5, 0.2) }, [0, 0.16, 0.92], { cy: SEAT, blob: false }); break; }
    case 'none': [['malik', 'n0'], ['gulnor', 'n1'], ['rustam', 'n2']].forEach(([w, id], i) => { const s = mo('Shrugging', Math.max(0, f - 490 - i * 5) * 1.1, { legs: false }); const t0 = [497, 505, 513][i]; sit(w, { expr: f < t0 ? 'smile' : i === 1 ? 'nervous' : 'sad', ...(f < t0 - 4 ? {} : { L: s.L, R: s.R }), look: f < t0 ? tilt(f, 0.8, 0.2, i) : 0, headTilt: tilt(f, 7, 0.24, i) }, id, 1); }); break;
    case 'sell': { A('aksA', { expr: f < 552 ? 'hungry' : 'laugh', L: 'up', R: 'holdUp', propR: 'cash', headTilt: tilt(f, 7, 0.35) }, [-1.0, 0.07 * bob(), 0.95]); break; }
    case 'rich': { A('aksA', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 6, 0.4) }, [-1.35, 0.2 * bob(), 4.6]); A('aksB', { expr: 'laugh', ...flap(f, 1), headTilt: tilt(f, 6, 0.4, 1) }, [1.35, 0.2 * bob(1.5), 4.6]); break; }
    case 'laugh': { A('raqC', { expr: 'laugh', L: 'hold', R: 'hold', headTilt: tilt(f, 9, 0.5, 2) }, [-0.42, 0.06 * bob(2), 0.75]); A('raqA', { expr: 'laugh', R: { a: 'point', b: 'wave', t: osc(0.35) }, L: 'hold', headTilt: tilt(f, 9, 0.45) }, [-1.02, 0.07 * bob(), 1.75]); A('raqB', { expr: f < 704 ? 'laugh' : 'beam', R: 'point', L: 'hip', headTilt: tilt(f, 9, 0.48, 1) }, [0.08, 0.07 * bob(1), 1.95]); A('boss', { expr: f < 700 ? 'smile' : 'smugsmile', L: 'up', R: 'up', look: -0.5, headTilt: tilt(f, 3, 0.12) }, [0.98, 0, 0.7]); break; }
    case 'grab': { A('boss', { expr: f < 762 ? 'smile' : 'bliss', L: 'hip', R: f < 762 ? 'point' : { a: 'wave', b: 'up', t: osc(0.4) }, headTilt: tilt(f, 5, 0.2) }, [0, 0.42, -0.3]); ['raqA', 'raqB', 'raqC'].forEach((w, i) => { const g = grabPos(w, f), has = f > g.t0; if (g.z > 5.9 || Math.abs(g.x) > 3.2) return; A(w, { expr: has ? (i === 2 ? 'sly' : 'laugh') : 'hungry', ...(g.inn < 1 || g.go ? run(f, g.go && i < 2 ? [-1, 1][i] : 0, i) : {}), L: has ? 'up' : 'wave', R: has ? 'up' : 'wave', headTilt: tilt(f, 6, 0.45, i) }, [g.x, 0.05 * bob(i), g.z]); }); break; }
    case 'choose': A('boss', { expr: f < 816 ? 'think' : 'stern', ...(f < 816 ? { L: 'hip', R: 'chin' } : { L: 'hip', R: { a: 'wave', b: 'holdUp', t: osc(0.7) } }), look: f < 816 ? tilt(f, 1, 0.2) : 0, headTilt: f < 816 ? tilt(f, 6, 0.15) : r1(8 * Math.sin(f * 0.5)) }, [0, 0, 1.7]); break;
    case 'scale': { const q = scaleAt(f), y = 3.75 + 1.36 * Math.sin(q.a) - 2.25 + 0.12, px = 1.36 * Math.cos(q.a) * 0.98; A('boss', { expr: f < 850 ? 'think' : f < 876 ? 'smile' : 'proud', L: f < 850 ? 'chin' : 'hip', R: f < 850 ? 'hip' : f < 878 ? 'point' : 'up', look: f < 850 ? -0.8 : 0.8, headTilt: tilt(f, 5, 0.2) }, [-0.1, 0, 2.3], { s: 0.9 }); [['ona', 850, -0.42, -0.05], ['bola', 855, 0.12, 0.3], ['anor', 860, 0.5, -0.1]].forEach(([w, t0, dx, dz], i) => { const t = f - t0; if (t < -9) return; const d = t < 0 ? t * t * 0.045 : 0; A(w, { expr: f < 872 ? 'smile' : 'laugh', L: f < 872 ? 'hang' : 'up', R: f < 872 ? 'wave' : 'up', headTilt: tilt(f, 6, 0.3, i) }, [px + dx, y + d + (f > 880 ? 0.05 * bob(i) : 0), 0.02 + dz], { s: 0.66, blob: false }); }); break; }
    case 'one': { sit('davron', { expr: 'proud', L: 'thumb', belt: ON, headTilt: tilt(f, 4, 0.2) }, 'one', 1); sit('zuhra', { expr: 'beam', belt: ON, L: 'wave', headTilt: tilt(f, 5, 0.22, 1) }, 'one', -1); ONE.forEach((q, i) => sit(DRV[(i * 3 + 2) % 8], { expr: ['sad', 'nervous', 'sad', 'nervous', 'sad', 'sad'][i], headTilt: tilt(f, 5, 0.18, i) }, 'o' + i, 1, 0, { tint: '#8f93ab' })); break; }
    case 'fear': { const p = f >= 1002; sit('anor', { expr: p ? 'panic' : f < 990 ? 'grin' : 'think', ...(p ? { L: 'hold', R: 'hold' } : {}), look: p ? 0 : -0.4, headTilt: p ? tilt(f, 9, 0.7) : tilt(f, 5, 0.25) }, 'orange', 1); sit('gulnor', { expr: p ? 'panic' : 'smile', ...(p ? flap(f) : { L: 'wave', R: 'hold' }), look: p ? 0 : 0.5, headTilt: p ? tilt(f, 9, 0.8, 1) : tilt(f, 5, 0.25, 1) }, 'orange', -1); break; }
    case 'crash': if (f < X2) { sit('anor', { expr: 'panic', L: 'up', R: 'up' }, 'orange', 0.2); sit('rustam', { expr: 'panic', L: 'up', R: 'up' }, 'blue', 0.2); } break;
    case 'patent': { const op = f >= 1106; A('boss', { expr: f < 1086 ? 'think' : !op ? 'stern' : f < 1122 ? 'beam' : 'proud', ...(f < 1086 ? { L: 'hip', R: 'chin' } : !op ? { L: 'hip', R: 'point' } : { L: { a: 'wave', b: 'up', t: osc(0.4) }, R: { a: 'wave', b: 'up', t: osc(0.4, 2) } }), look: f < 1106 ? 0.7 : 0, headTilt: tilt(f, 5, 0.22) }, [-1.02, op ? 0.06 * bob() : 0, 0.75]); break; }
    case 'every': GRID.forEach((g, i) => { const t0 = 1168 + g.r * 7 + g.k * 3, q = Math.max(0, Math.min(2.2, r1((f - t0) / 9))), b = [1, 1, g.r < 2 && q > 0 && q < 2.2 ? [q, q, q] : null]; sit(DRV[(i * 3) % 8], { expr: ['proud', 'smile', 'grin', 'bliss'][i % 4], belt: b, ...(i % 3 === 0 ? { L: 'thumb' } : {}), headTilt: tilt(f, 5, 0.22, i) }, g.id, 1); if (g.r < 3) sit(DRV[(i * 3 + 5) % 8], { expr: ['laugh', 'beam', 'smile'][i % 3], belt: b, ...(i % 2 ? { R: 'wave' } : {}), headTilt: tilt(f, 5, 0.25, i + 2) }, g.id, -1); }); break;
    case 'crowd': [['bola', -0.62, 10.0], ['ona', 0.62, 9.7], ['davron', -1.45, 9.1], ['bobo', 1.5, 9.0], ['zuhra', -0.1, 8.9], ['anor', -2.3, 8.2], ['malik', 2.35, 8.2], ['qiz', 0.75, 8.2], ['rustam', -0.9, 8.0]].forEach(([w, x, z], i) => A(w, { expr: ['laugh', 'proud', 'beam', 'bliss'][i % 4], ...flap(f, i), headTilt: tilt(f, 7, 0.35, i) }, [x, 0.22 * bob(i * 1.3), z])); break;
    case 'end': { const w = f >= 1304; sit('bola', { expr: 'laugh', belt: ON, L: 'up', R: 'up', headTilt: tilt(f, 6, 0.32, 1) }, 'red', -0.05, 1, { up: 0.42 }); sit('boss', { expr: w ? 'wink' : 'proud', L: w ? 'thumb' : 'hold', R: 'hold', belt: [1, 1, f > 1296 ? [0, 3, 6].map((d) => Math.max(0, Math.min(2.2, r1((f - 1296 - d) / 9)))) : null], headTilt: tilt(f, 5, 0.2) }, 'red', 1); sit('ona', { expr: 'bliss', belt: ON, L: { a: 'wave', b: 'up', t: osc(0.35) }, headTilt: tilt(f, 5, 0.22, 1) }, 'red', -1); break; }
  }
  return out; };

// ---------- 2D effects ----------
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], o0 = OX[S.set];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x + o0, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t + c, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, c, 12, 60, 240); }, [x + o0, y, z], s)); };
  const shape = (g, c) => { g.fillStyle = c; g.strokeStyle = '#2b1f1c'; g.lineWidth = 9; g.lineJoin = 'round'; };
  const heart = (a, x, y, z, s, n = 30) => { if (f < a || f >= a + n) return; const t = (f - a) / n, k = q2(back(t * 4)); out.push(FX('h' + k, (p) => { const g = p.g; g.translate(300, 500); g.scale(k, k); shape(g, '#ff3f5e'); g.beginPath(); g.moveTo(0, 90); g.bezierCurveTo(-40, 50, -120, 0, -105, -55); g.bezierCurveTo(-90, -115, -20, -110, 0, -50); g.bezierCurveTo(20, -110, 90, -115, 105, -55); g.bezierCurveTo(120, 0, 40, 50, 0, 90); g.fill(); g.stroke(); g.fillStyle = '#ffc0cc'; g.beginPath(); g.ellipse(-52, -56, 20, 13, -0.6, 0, 7); g.fill(); }, [x + o0 + 0.1 * Math.sin(f * 0.2 + a), y + t * 0.9, z], s, { alpha: Math.min(1, (1 - t) * 4) })); };
  if (S.id === 'open') { burst(HIT, 0.1, 0.35, 2.75, 1.5, 9); for (let i = 0; i < 5; i++) puff(HIT + i * 2, [-0.9, 0.9, -0.3, 0.5, -1.2][i], 2.6, 0.9, 18, 0.1); }
  if (S.id === 'reveal') for (let i = 0; i < 7; i++) burst(127 + i * 8, [-0.7, 0.7, -0.3, 0.6, -0.7, 0.3, 0.0][i], [1.6, 1.7, 0.6, 0.7, 0.9, 1.7, 1.2][i], 0.5, 0.42, 10, '#fff6b0');
  if (S.id === 'give') [0, 1, 2].forEach((i) => { const [x, z] = GIVE[['raqA', 'raqB', 'raqC'][i]]; burst(209 + i * 9, x, 1.0, z + 0.3, 0.7, 9); });
  if (S.id === 'free') burst(239, 0, 0.35, 0.8, 1.2, 12);
  if (S.id === 'mad') { const a = 322; if (f >= a) { const t = q2(back(ramp(f, a, a + 9))), w = q2(0.12 * Math.sin(f * 0.35)), sp = f; out.push(FX('mad' + sp, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); shape(g, '#ffffff'); const c = [[-150, 10, 105], [-70, -105, 115], [80, -110, 120], [160, 0, 105], [70, 100, 115], [-70, 105, 110]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 175, 125, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[0, 255, 28], [6, 315, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); g.save(); g.beginPath(); g.ellipse(0, 0, 215, 175, 0, 0, 7); g.clip(); g.translate(0, 560); g.scale(1.05, 1.05); globalThis.SPIN = -f * 0.35; T.rick(g, CAST.boss, { expr: 'dizzy', L: 'hang', R: 'hang' }); g.restore(); for (let i = 0; i < 4; i++) { const an = f * 0.16 + i * 1.57; g.fillStyle = '#ffd21e'; g.lineWidth = 6; g.beginPath(); for (let k = 0; k < 10; k++) { const rr = k % 2 ? 12 : 27, aa = k * 0.628 - 1.57; g.lineTo(Math.cos(an) * 150 + Math.cos(aa) * rr, -110 + Math.sin(an) * 40 + Math.sin(aa) * rr); } g.closePath(); g.fill(); g.stroke(); } }, [0.0 + o0, 1.5, -0.9], 1.15)); } }
  if (S.id === 'lab') burst(380, -0.32, 1.35, 1.3, 1.0, 10);
  if (S.id === 'sell') [545, 558, 571].forEach((a, i) => burst(a, 1.35, 0.6, 0.9, 0.7, 9));
  if (S.id === 'rich') { puff(594, -2.4, 3.4, 1.8, 20); puff(596, 2.4, 3.4, 1.8, 20); puff(600, 0, 3.8, 1.8, 20); [628, 640, 652, 663].forEach((a, i) => burst(a, [-1.6, 1.7, -1.2, 1.3][i], [4.0, 4.8, 5.4, 3.6][i], 2.0, 1.4, 11, '#fff6b0')); }
  if (S.id === 'grab') [744, 750, 757].forEach((a, i) => { puff(a + 11, [-1.1, 1.1, 0.1][i], 1.4, 0.9); });
  if (S.id === 'scale') { puff(836, -1.6, 0.6, 0.9, 14, 0.8); burst(877, 1.6, 0.3, 0.7, 1.4, 11); heart(880, 0.95, 2.3, 0.9, 0.3); heart(890, 2.2, 2.2, 0.9, 0.26); }
  if (S.id === 'one') burst(935, 0.4, 0.75, 1.0, 1.0, 12, '#fff27a');
  if (S.id === 'fear') { for (let i = 0; i < 9; i++) { const a = 1004 + i * 3.0; puff(Math.round(a), i % 2 ? 0.85 : -0.85, fearZ(a) + 1.4, 0.7, 14); } }
  if (S.id === 'crash') { burst(X2, 0, 0.25, 1.2, 2.2, 10); for (let i = 0; i < 14; i++) puff(X2 + (i * 5) % 16, [-0.9, 0.8, 0, -1.7, 1.7, -0.4, 0.5, 1.2, -1.2, 0, 0.9, -0.8, 1.6, -1.6][i], 0.9 + (i % 3) * 0.2, 1.3 + (i % 3) * 0.3, 22, (i % 4) * 0.35); }
  if (S.id === 'patent') { burst(1106, 0, 0.85, 0.0, 1.8, 12); burst(1097, 0, 1.45, -0.2, 0.7, 8); }
  if (S.id === 'end') { const z = endZ(f); [1280, 1288, 1297, 1306, 1313].forEach((a, i) => heart(a, [-1.0, 1.1, -0.6, 0.9, -1.1][i], 1.35, z + 0.3, 0.24 + (i % 2) * 0.06)); }
  return out; };
