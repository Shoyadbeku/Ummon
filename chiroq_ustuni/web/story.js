// "Chiroq ustuni": why an engineer made lamp posts that snap off. 41.32 s, 1240 frames.
export const FPS = 30, TOTAL = 1240;
export const SHOTS = [
  { id: 'open', a: 0, b: 28, gold: 1, lamps: 1 }, { id: 'row', a: 29, b: 84, gold: 1 }, { id: 'eng', a: 85, b: 116 }, { id: 'thick', a: 117, b: 148, set: 'macro' }, { id: 'tap', a: 149, b: 216, set: 'macro' },
  { id: 'order', a: 217, b: 277 }, { id: 'laugh', a: 278, b: 325 }, { id: 'alone', a: 326, b: 356 }, { id: 'wind', a: 357, b: 410 }, { id: 'touch', a: 411, b: 480 }, { id: 'mind', a: 481, b: 534, set: 'mind' },
  { id: 'steel', a: 535, b: 600 }, { id: 'board', a: 601, b: 670, set: 'shop' }, { id: 'cause', a: 671, b: 756, set: 'shop' }, { id: 'bolts', a: 757, b: 789, set: 'macro', night: 1 }, { id: 'hard', a: 790, b: 836, night: 1 }, { id: 'wall', a: 837, b: 885, night: 1 },
  { id: 'split', a: 886, b: 915, night: 1 }, { id: 'soul', a: 916, b: 981, night: 1 }, { id: 'slip', a: 982, b: 1036, set: 'macro' }, { id: 'hit', a: 1037, b: 1069, gold: 1, lamps: 1 }, { id: 'shear', a: 1070, b: 1128, set: 'macro' },
  { id: 'over', a: 1129, b: 1173, gold: 1, lamps: 1 }, { id: 'safe', a: 1174, b: 1239, gold: 1, lamps: 1 } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 62, el: 48, sky: '#e6ecff', ground: '#b08a8a', hemi: 1.7, sun: '#fff0d2', sunI: 1.85, fog: '#d8ecff', fogNear: 45, fogFar: 190, skyTop: '#2f86e8', skyHor: '#c9ecff', sat: 1.24, vig: 0.36, shadowExt: 11, bloom: 0.5, ao: 0.5, rim: 0.14 };
export const lightFor = (S, f) => ({ ...BASE,
  ...(S.gold ? { sky: '#ffe4e8', ground: '#a0709a', hemi: 1.6, sun: '#ffd9a0', sunI: 2.0, fog: '#ffcfa0', skyTop: '#5a5fd8', skyHor: '#ffc48a', el: 34, az: 50 } : {}),
  ...(S.night ? { sky: '#8f9cff', ground: '#4a3f8a', hemi: 1.3, sun: '#b9c6ff', sunI: 1.15, fog: '#3a3f8f', fogNear: 25, fogFar: 130, skyTop: '#141a4a', skyHor: '#4a4fb0', vig: 0.5, bloom: 0.9 } : {}),
  ...(S.id === 'wind' ? { sky: '#a9b8d8', ground: '#6a6a88', hemi: 1.5, sun: '#dfe8ff', sunI: 0.9, fog: '#8fa0c0', fogNear: 22, fogFar: 90, skyTop: '#56648c', skyHor: '#a9b8d0', sat: 1.1, vig: 0.5 } : {}),
  ...(S.set === 'macro' ? { shadowExt: 10, az: 55, el: 46, fogNear: 60, fogFar: 200, ...(S.night ? {} : { skyTop: '#4aa3ee', skyHor: '#ffd9a0' }) } : {}),
  ...(S.set === 'shop' ? { sky: '#cfc4ff', ground: '#8a5a6a', hemi: 1.35, sun: '#ffdca0', sunI: 1.7, az: 70, el: 40, shadowExt: 7, vig: 0.55, bloom: 0.7, fogNear: 60, fogFar: 200 } : {}),
  ...(S.set === 'mind' ? { shadowExt: 6, az: 75 } : {}) });
export const worldAt = (f) => ({ });
// ---------- what the cars and the hero post do ----------
const accel = (f, a, b, x0, x1) => lerp(x0, x1, ramp(f, a, b));
const fly = (t) => ({ th: 0.075 * t, com: [0.03 * t, 2.9 + 0.1 * t, 0] });
export const carsAt = (f) => { const S = shotAt(f), r = (x) => x / 0.4;
  const C = (c, x, o = {}) => [{ c, x, roll: r(x), ...o }];
  switch (S.id) {
    case 'open': { const x = f < 3 ? -2.1 - (3 - f) * 0.32 : -2.1 + 0.11 * (f - 3); return C('aqua', x, { rz: f >= 3 && f < 14 ? -0.05 * Math.sin((f - 3) * 0.55) : 0, crush: 0.12 * ramp(f, 3, 5) }); }
    case 'touch': { const x = -2.15 - 4.6 * Math.pow(1 - ramp(f, 411, 428), 1.6), sq = f > 447 && f < 456 ? 0.05 * Math.sin((f - 447) * 1.1) : 0; return C('lime', x, { y: -Math.abs(sq) }); }
    case 'hard': { const x = f < 812 ? -2.45 - 0.31 * (812 - f) : lerp(-2.45, -1.6, easeOut(ramp(f, 812, 818))); return C('red', x, { crush: easeOut(ramp(f, 812, 818)), rz: f < 812 ? 0 : -0.2 * Math.sin(ramp(f, 812, 832) * Math.PI) }); }
    case 'wall': { const x = f < 870 ? -2.1 - 0.27 * (870 - f) : lerp(-2.1, -1.25, easeOut(ramp(f, 870, 875))); return C('red', x, { crush: easeOut(ramp(f, 870, 875)), rz: f < 870 ? 0 : -0.24 * Math.sin(ramp(f, 870, 886) * Math.PI) }); }
    case 'split': return C('red', -1.25, { crush: 1, split: back(ramp(f, 886, 903), 1.2) });
    case 'soul': return C('red', -1.25, { crush: 1, split: 1 });
    case 'hit': { const x = f < 1058 ? -2.15 - 0.42 * (1058 - f) : -2.15 + 0.03 * (f - 1058); return C('aqua', x, { crush: 0.12 * ramp(f, 1058, 1061) }); }
    case 'over': return C('aqua', lerp(-2.4, 4.6, ramp(f, 1129, 1173)), { crush: 0.12, rz: 0.015 * Math.sin(f * 0.9) });
    case 'safe': return C('aqua', lerp(3.4, 5.0, easeOut(ramp(f, 1174, 1192))), { crush: 0.12, rz: f < 1200 ? -0.04 * Math.sin(ramp(f, 1180, 1198) * Math.PI) : 0.02 * Math.sin(f * 0.5) });
  } return []; };
export const poleAt = (f) => { const S = shotAt(f);
  switch (S.id) {
    case 'open': return f < 3 ? {} : { ...fly((f - 3) * 1.05) };
    case 'row': return { drop: f < 40 ? 7 * (1 - ramp(f, 33, 40) ** 2) : 0, sq: f >= 40 && f < 48 ? 0.12 * Math.sin((f - 40) * 1.2) * Math.exp(-(f - 40) * 0.4) : 0 };
    case 'wind': { const sway = 0.1 * Math.sin(f * 0.45) - 0.07, t = ramp(f, 385, 396); return { th: f < 385 ? sway : lerp(-0.12, -1.42, t * t) + (f > 396 ? 0.07 * Math.sin((f - 396) * 0.8) * Math.exp(-(f - 396) * 0.25) : 0) }; }
    case 'touch': { const t = ramp(f, 429, 447); return { th: f < 429 ? 0 : 0.86 * t * t + (f > 447 ? -0.09 * Math.abs(Math.sin((f - 447) * 0.5)) * Math.exp(-(f - 447) * 0.16) : 0) }; }
    case 'steel': return { thick: 1, drop: f < 556 ? 8 * (1 - ramp(f, 545, 556) ** 2) : 0, sq: f >= 556 && f < 566 ? 0.1 * Math.sin((f - 556) * 1.1) * Math.exp(-(f - 556) * 0.35) : 0 };
    case 'hard': return { thick: 1, th: f >= 812 ? -0.025 * Math.sin((f - 812) * 1.3) * Math.exp(-(f - 812) * 0.12) : 0 };
    case 'wall': case 'split': case 'soul': return null;
    case 'hit': return { th: f < 1058 ? 0 : 0.006 * (f - 1058) };
    case 'over': { const u = ramp(f, 1129, 1173); return { th: lerp(0.95, 3.0, u), com: [lerp(0.6, 0.2, u), 3.9 + 1.7 * Math.sin(Math.min(1, u * 1.15) * Math.PI * 0.85) - 0.5 * u, 0] }; }
    case 'safe': return { th: Math.PI / 2 + 0.05, com: [-3.4, 0.42, -0.2] };
  } return {}; };
export const rowAt = (i, f) => { const S = shotAt(f); if (S.id === 'row') { const n = i < 9 ? i + 1 : -(i - 8), t0 = 40 + n * 4.2, t = f - t0; if (n < 0) return -99; return t < -8 ? 9 : t < 0 ? 9 * (1 - (1 + t / 8) ** 2) : -Math.min(8, t); } return 0; };
// giant post base: bolts being driven, tapped, sheared
export const macroAt = (f) => { const S = shotAt(f);
  if (S.id === 'thick') { const o = Math.max(0, f - 142); return { thick: 1, drive: (i) => { const t0 = 117 + i * 2.2; return clamp((f - t0) / 4) ** 2; }, out: o, turn: 0, wrench: f < 142 ? { a: -0.5 + 0.35 * Math.sin((f - 117) * 0.55), y: 0 } : { a: -0.5, y: (f - 142) * 0.5 } }; }
  if (S.id === 'tap') { const hit = 190, sw = f < 176 ? 0.25 * Math.sin((f - 149) * 0.12) : f < hit ? lerp(0.25, 0.6, ramp(f, 176, 183)) - 0.6 * ramp(f, 184, hit) : 0, t = Math.max(0, f - 197); return { th: -0.0011 * t * t - 0.004 * t + (f >= hit && f < 197 ? 0.012 * Math.sin((f - hit) * 2.2) : 0), x: 0.03 * t, y: t ? 0.02 * t : 0, bend: 0, hammer: { x: f < hit ? lerp(-3.4, -1.45, ramp(f, 149, 168)) - 0.75 * Math.sin(Math.PI * clamp((f - 176) / 14)) : -1.45 - 0.05 * (f - hit), y: 2.35, a: sw } }; }
  if (S.id === 'bolts') return { thick: 1, drive: () => 1 };
  if (S.id === 'slip') return { spin: (i) => clamp((f - 984 - i * 3.6) / 9) };
  if (S.id === 'shear') { const p = ramp(f, 1070, 1098), t = Math.max(0, f - 1099); return { x: 0.16 * p + 0.055 * t, y: 0.05 * t - 0.0002 * t * t, th: 0.012 * p + 0.0125 * t, bend: t ? 0 : -0.5 * p, car: { x: lerp(-8.75, -8.15, p) + 0.045 * t } }; }
  return {}; };

const CAMS = {
  open: [ { f: 0, pos: [4.6, 0.75, 4.2], look: [-0.9, 1.75, 0], fov: 50, roll: -9 }, { f: 28, pos: [5.6, 0.7, 5.0], look: [-0.1, 2.9, 0], fov: 56, roll: -3 } ],
  row: [ { f: 29, pos: [7.4, 0.9, 2.9], look: [-6, 3.0, -0.4], fov: 56, roll: 4 }, { f: 84, pos: [8.6, 3.0, 3.5], look: [-8, 2.3, -0.6], fov: 56, roll: -1 } ],
  eng: [ { f: 85, pos: [1.6, 1.2, 6.4], look: [0.45, 1.5, 0.8], fov: 46, roll: -3 }, { f: 116, pos: [0.7, 1.35, 5.6], look: [0.45, 1.45, 0.8], fov: 45, roll: 1 } ],
  thick: [ { f: 117, pos: [3.2, 3.1, 8.6], look: [0.1, 1.5, 0], fov: 46, roll: 5 }, { f: 148, pos: [1.2, 2.5, 7.8], look: [0.1, 1.9, 0], fov: 48, roll: -3 } ],
  bolts: [ { f: 757, pos: [502.8, 2.7, 6.6], look: [500, 1.5, 0], fov: 46, roll: 4 }, { f: 789, pos: [499.0, 1.6, 6.0], look: [500, 1.35, 0], fov: 46, roll: -2 } ],
  tap: [ { f: 149, pos: [-1.6, 2.2, 9.8], look: [-1.0, 1.9, 0], fov: 46, roll: -3 }, { f: 190, pos: [-0.6, 1.8, 8.0], look: [-0.7, 1.6, 0], fov: 45, roll: 0 }, { f: 216, pos: [0.4, 1.5, 8.2], look: [0.2, 2.2, 0], fov: 50, roll: 3 } ],
  order: [ { f: 217, pos: [-0.9, 1.2, 6.9], look: [-0.05, 1.35, 1.2], fov: 46, roll: 3 }, { f: 277, pos: [0.5, 1.4, 6.3], look: [0.05, 1.35, 1.2], fov: 45, roll: -2 } ],
  laugh: [ { f: 278, pos: [0.9, 0.8, 7.9], look: [0, 1.6, 1], fov: 50, roll: -4 }, { f: 325, pos: [-0.4, 1.1, 7.5], look: [0, 1.5, 1], fov: 49, roll: 3 } ],
  alone: [ { f: 326, pos: [0.3, 1.3, 7.2], look: [0, 1.4, 3], fov: 44, roll: 2 }, { f: 356, pos: [0, 1.4, 6.3], look: [0, 1.45, 3], fov: 44, roll: -3 } ],
  wind: [ { f: 357, pos: [6.4, 1.1, 6.6], look: [1.3, 2.5, 0], fov: 50, roll: -5 }, { f: 410, pos: [6.9, 1.4, 6.6], look: [1.9, 1.7, 0], fov: 50, roll: 3 } ],
  touch: [ { f: 411, pos: [2.3, 1.1, 8.6], look: [-1.3, 1.9, 0], fov: 46, roll: 3 }, { f: 480, pos: [0.6, 1.4, 7.8], look: [-1.5, 1.8, 0], fov: 45, roll: -2 } ],
  mind: [ { f: 481, pos: [700.3, 1.3, 5.4], look: [700, 1.85, 0], fov: 50, roll: -5 }, { f: 534, pos: [699.8, 1.5, 4.7], look: [700, 1.8, 0], fov: 50, roll: 5 } ],
  steel: [ { f: 535, pos: [1.1, 0.8, 7.0], look: [0, 2.2, 0.6], fov: 50, roll: -3 }, { f: 556, pos: [0.7, 0.8, 7.2], look: [0, 2.0, 0.6], fov: 50, roll: 0 }, { f: 600, pos: [-0.5, 1.2, 7.0], look: [0, 1.7, 0.6], fov: 49, roll: 3 } ],
  board: [ { f: 601, pos: [301.0, 1.5, 5.6], look: [300.2, 1.75, -1], fov: 50, roll: 3 }, { f: 670, pos: [299.8, 1.6, 4.3], look: [300.0, 1.8, -1], fov: 48, roll: -2 } ],
  cause: [ { f: 671, pos: [300.5, 2.1, 2.3], look: [300.1, 2.35, -2.3], fov: 50, roll: -3 }, { f: 722, pos: [299.7, 2.0, 3.2], look: [299.95, 2.1, -2.3], fov: 50, roll: 2 }, { f: 756, pos: [299.5, 1.75, 3.6], look: [299.6, 1.95, 0.6], fov: 46, roll: -2 } ],
  hard: [ { f: 790, pos: [3.6, 0.8, 4.8], look: [-3.6, 1.8, -0.2], fov: 50, roll: 4 }, { f: 812, pos: [3.0, 1.0, 6.4], look: [-1.0, 1.7, 0], fov: 50, roll: -2 }, { f: 836, pos: [2.0, 1.2, 7.4], look: [-1.0, 1.7, 0], fov: 48, roll: 2 } ],
  wall: [ { f: 837, pos: [-3.6, 1.0, 9.6], look: [-0.9, 1.8, 0], fov: 46, roll: 3 }, { f: 885, pos: [-3.0, 1.3, 8.8], look: [-1.0, 1.6, 0], fov: 46, roll: -2 } ],
  split: [ { f: 886, pos: [-2.6, 1.0, 9.0], look: [-1.8, 1.4, 0], fov: 46, roll: -3 }, { f: 915, pos: [-2.2, 1.2, 9.8], look: [-2.0, 1.5, 0], fov: 47, roll: 2 } ],
  soul: [ { f: 916, pos: [-2.9, 1.1, 8.8], look: [-2.3, 1.7, 0], fov: 46, roll: 2 }, { f: 981, pos: [-1.9, 1.2, 8.8], look: [-2.3, 3.3, 0], fov: 49, roll: -2 } ],
  slip: [ { f: 982, pos: [502.6, 2.9, 7.4], look: [500, 1.7, 0], fov: 46, roll: 4 }, { f: 1036, pos: [498.4, 1.7, 6.0], look: [499.95, 1.45, 0], fov: 44, roll: -2 } ],
  hit: [ { f: 1037, pos: [3.6, 0.9, 5.4], look: [-2.6, 1.7, 0], fov: 52, roll: -4 }, { f: 1069, pos: [2.0, 0.8, 6.2], look: [-0.9, 1.6, 0], fov: 50, roll: 2 } ],
  shear: [ { f: 1070, pos: [500.9, 1.5, 7.2], look: [499.8, 1.35, 0], fov: 46, roll: -3 }, { f: 1098, pos: [500.6, 1.2, 6.2], look: [499.9, 1.3, 0], fov: 46, roll: 0 }, { f: 1128, pos: [501.4, 1.2, 8.6], look: [500.4, 2.5, 0], fov: 52, roll: 4 } ],
  over: [ { f: 1129, pos: [1.6, 0.9, 10.2], look: [-0.8, 2.9, 0], fov: 48, roll: -4 }, { f: 1173, pos: [4.4, 1.1, 10.6], look: [2.6, 2.8, 0], fov: 48, roll: 3 } ],
  safe: [ { f: 1174, pos: [8.4, 1.0, 7.4], look: [4.7, 1.6, 0.2], fov: 48, roll: -3 }, { f: 1205, pos: [6.4, 1.3, 8.6], look: [5.1, 1.6, 0.8], fov: 46, roll: 0 }, { f: 1239, pos: [5.0, 1.4, 9.1], look: [5.2, 1.6, 0.8], fov: 45, roll: 2 } ] };
for (const k of ['thick', 'tap']) CAMS[k].forEach((c) => { c.pos[0] += 500; c.look[0] += 500; });
const FOCUS = { open: [-0.5, 1.5, 0], row: [-1, 1, 0], eng: [0.8, 1, 1.4], thick: [500, 1, 1], tap: [500, 1, 1], bolts: [500, 1, 1], order: [0, 1, 1.4], laugh: [0, 1, 1.2], alone: [0, 1, 3.4], wind: [2, 1, 1], touch: [-1.8, 1, 0], mind: [700, 1, 0], steel: [0, 1, 0.8], board: [300, 1, 0], cause: [300, 1.5, -1.4], hard: [-1.5, 1, 0], wall: [-1.5, 1, 0], split: [-1.8, 1, 0], soul: [-1.8, 1, 0], slip: [500, 1, 1], hit: [-1.5, 1, 0], shear: [500, 1, 1], over: [1, 1, 0], safe: [5.2, 1, 0.8] };
const KICKS = [{ f: 3, a: 0.05 }, { f: 40, a: 0.02 }, { f: 119, a: 0.02 }, { f: 125, a: 0.02 }, { f: 131, a: 0.02 }, { f: 197, a: 0.02 }, { f: 396, a: 0.045 }, { f: 447, a: 0.02 }, { f: 556, a: 0.05 }, { f: 812, a: 0.07 }, { f: 870, a: 0.08 }, { f: 887, a: 0.04 }, { f: 1058, a: 0.03 }, { f: 1099, a: 0.05 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), ...[3, 812, 870, 1058, 1099].map((k) => (f >= k && f < k + 3 ? 0.2 * (1 - (f - k) / 3) : 0)));
  c.F = FOCUS[S.id]; c.shadowAt = [c.F[0], 0, c.F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.id === 'row' ? 0 : S.set === 'macro' ? 12 : S.set ? 5 : 9, near: 0.12 }; };
const CAST = {
  eng: { outfit: 'trench', top: '#f0a62a', shirt: '#ffffff', tie: '#d8483a', hat: 'hardhat', hatCol: '#ffffff', glasses: 'round' },
  usta: { outfit: 'overalls', top: '#ffe9c4', pants: '#ff7a2a', hat: 'hardhat', hatCol: '#ffd21f', beard: '#7a3a1c' },
  shogird: { outfit: 'vest', top: '#3a7fd0', hat: 'hardhat', hatCol: '#ff5a3c' },
  hokim: { outfit: 'suit', top: '#6a35a8', tie: '#ffc81e', hat: 'tophat', moustache: '#2b2330' },
  maslahat: { outfit: 'suit', top: '#c23a62', tie: '#2b2f5a', hairStyle: 'bald', hair: '#c9c4bc', beard: '#e8e4dc' },
  yolovchi: { outfit: 'tee', top: '#ff5fa0', pants: '#4a3fa8', hairStyle: 'curly', hair: '#d9622a' },
  haydovchi: { outfit: 'hoodie', top: '#ffcf2e', hat: 'beanie', hatCol: '#ff5a3c' },
  bobo: { outfit: 'tee', top: '#8a5cff', hat: 'straw', moustache: '#e8e4dc' },
  yigit: { outfit: 'hoodie', top: '#5fd0ff', hairStyle: 'spiky', hair: '#ffcf5a' },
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


export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); if (extra.pre) extra.pre(g); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0.02, ...extra }); };
  const osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k));
  const drive = (who, opts, dx = 0) => { const c = carsAt(f)[0]; A(who, { pose: 'sit', L: 'hold', R: 'hold', ...opts }, [c.x - 0.32 + dx, 0.74 + (c.y || 0), 0], { s: 0.95, blob: false, roll: c.rz || 0 }); };
  const wreck = (opts) => { const s = carsAt(f)[0].split, a = 0.36 * s, lx = -0.34, ly = 0.74; A('yigit', { pose: 'sit', L: 'hang', R: 'hang', headTilt: 16, ...opts }, [-1.25 - 1.25 * s + lx * Math.cos(a) - ly * Math.sin(a), lx * Math.sin(a) + ly * Math.cos(a), 0], { s: 0.95, blob: false, roll: a }); };
  switch (S.id) {
    case 'open': drive('haydovchi', { expr: f < 3 ? 'shock' : 'panic', ...(f < 4 ? {} : { L: 'up', R: 'up' }), look: f > 12 ? 0.4 : 0, headTilt: tilt(f, 6, 0.7) }); break;
    case 'row': A('usta', { expr: 'grin', L: 'hip', R: { a: 'wave', b: 'up', t: osc(0.4) }, headTilt: tilt(f, 5, 0.3) }, [-1.2, 0, 2.7]); A('shogird', { expr: f < 60 ? 'shock' : 'beam', ...flap(f), headTilt: tilt(f, 5, 0.35, 1) }, [1.2, 0, 1.75]); break;
    case 'eng': A('eng', { expr: 'smile', L: 'point', R: 'holdUp', propR: 'plan', talk: talk(f, 86, 114), headTilt: tilt(f, 5, 0.25), look: -0.4 }, [1.0, 0, 1.6]); break;
    case 'order': { A('eng', { expr: f < 262 ? 'sly' : 'stern', L: f < 262 ? 'hip' : 'point', R: 'holdUp', propR: 'bolt', talk: talk(f, 222, 274), headTilt: tilt(f, 5, 0.22), look: -0.5 }, [0.68, 0, 1.7]); A('usta', { expr: f < 248 ? 'think' : 'shock', ...(f < 248 ? { L: 'hip', R: 'chin' } : mo('Shrugging', (f - 248) * 1.6)), look: 0.6, headTilt: tilt(f, 6, 0.24, 2) }, [-0.72, 0, 1.5]); break; }
    case 'laugh': { const pop = (k) => 1 - back(ramp(f, k, k + 9)); [['usta', -0.95, 1.7, 270], ['shogird', -0.32, 0.9, 276], ['hokim', 0.98, 1.6, 300], ['maslahat', 0.36, 0.8, 305]].forEach(([w, x, z, t0], k) => { const s = x < 0 ? -1 : 1, i = f > t0 + 9 ? 1 : 0; A(w, { expr: 'laugh', ...(k % 2 ? { L: 'hold', R: 'hold' } : s < 0 ? { L: 'hip', R: 'point' } : { L: 'point', R: 'hip' }), headTilt: tilt(f, 8, 0.55, k), squash: r1(3 * Math.sin(f * 0.75 + k)) / 100 }, [x + s * 1.9 * pop(t0), 0.05 * bob(k) * i, z]); }); break; }
    case 'alone': { A('eng', { expr: f < 343 ? 'sad' : 'stern', L: 'hang', R: 'holdUp', propR: 'bolt', headTilt: r1(lerp(9, 0, ramp(f, 338, 346))) }, [0, 0, 3.4]); [['usta', -1.15, 1.0], ['hokim', 1.2, 1.0], ['shogird', -0.6, -0.4], ['maslahat', 0.72, -0.4]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...(x < 0 ? { L: 'hip', R: 'point' } : { L: 'point', R: 'hip' }), headTilt: tilt(f, 8, 0.55, k) }, [x, 0.06 * bob(k), z])); break; }
    case 'wind': { const t = ramp(f, 384, 404); A('yolovchi', { expr: f < 384 ? 'pain' : 'panic', ...(f < 384 ? { L: 'mouth' } : { ...run(f, 1), L: 'up' }), R: 'up', propR: 'umbrella', headTilt: tilt(f, 7, 0.5) }, [lerp(2.5, 3.9, t), 0.02 + 0.08 * bob(), 2.1 + 0.8 * t], { roll: f < 384 ? 0.16 + 0.05 * Math.sin(f * 0.5) : 0 }); break; }
    case 'touch': drive('bobo', { expr: f < 429 ? 'smile' : f < 447 ? 'shock' : 'dizzy', headTilt: tilt(f, 4, 0.3), ...(f > 429 ? { L: 'up', R: 'up' } : {}), look: f > 429 && f < 447 ? 0.5 : 0 }); break;
    case 'mind': { const h = (f - 481) % 18; A('maslahat', { expr: h >= 11 && h < 16 ? 'pain' : f < 510 ? 'think' : 'dizzy', ...mo('Shrugging', (f - 481) * 1.2), headTilt: tilt(f, 6, 0.35), squash: h >= 11 && h < 15 ? 0.06 : 0 }, [700, 0, 0.2]); break; }
    case 'steel': { const sw = f > 562 ? osc(0.55) : 0.9; A('usta', { expr: f < 556 ? 'shock' : 'proud', L: 'hip', R: { a: 'up', b: 'hold', t: sw }, propR: 'mallet', headTilt: tilt(f, 5, 0.3) }, [-0.95, 0, 1.4]); A('hokim', { expr: f < 556 ? 'smile' : 'proud', L: f < 556 ? 'wave' : 'thumb', R: 'hip', talk: talk(f, 575, 598), headTilt: tilt(f, 5, 0.25, 1) }, [0.95, 0, 1.4]); break; }
    case 'board': { const t = f < 648; A('eng', { expr: t ? 'think' : 'stern', L: 'hip', R: t ? 'chin' : 'point', look: t ? r1(0.8 * Math.sin(f * 0.1)) : 0, headTilt: tilt(f, 5, 0.12) }, [299.75, 0, 0.5]); break; }
    case 'cause': { A('eng', { expr: f < 722 ? 'stern' : 'sly', ...(f < 722 ? { L: 'hip', R: 'holdUp', propR: 'pointer' } : { L: 'hip', R: f < 734 ? 'chin' : 'up' }), look: f < 722 ? 0.6 : 0, headTilt: tilt(f, 4, 0.18) }, [f < 722 ? 299.2 : lerp(299.2, 299.45, smooth(ramp(f, 722, 736))), 0, f < 722 ? -0.9 : lerp(-0.9, 0.7, smooth(ramp(f, 722, 736)))]); break; }
    case 'hard': drive('yigit', { expr: f < 790 ? 'smile' : f < 812 ? 'shock' : 'dizzy', ...(f >= 790 && f < 818 ? { L: 'up', R: 'up' } : {}), headTilt: f >= 812 ? 14 : tilt(f, 4, 0.3) }, f >= 812 ? 0.08 : 0); break;
    case 'wall': drive('yigit', { expr: f < 850 ? 'nervous' : f < 870 ? 'panic' : 'dizzy', L: f < 870 ? 'up' : 'hold', R: f < 870 ? 'up' : 'hold', headTilt: f >= 870 ? 16 : tilt(f, 6, 0.7) }, f >= 870 ? 0.08 : 0); break;
    case 'split': wreck({ expr: 'dizzy' }); break;
    case 'soul': { wreck({ expr: 'sleepy', blink: 1 }); const u = ramp(f, 922, 981), fl = r1(9 * Math.sin(f * 0.35)); if (f >= 922) A('yigit', { expr: f < 950 ? 'shock' : 'sad', L: 'wave', R: { a: 'wave', b: 'up', t: osc(0.25) }, headTilt: tilt(f, 5, 0.15) }, [lerp(-3.0, -2.5, u) + 0.18 * Math.sin(f * 0.09), lerp(0.9, 3.9, smooth(u * 0.95)), 1.0], { alpha: 0.95, tint: '#dcebff', blob: false, shadow: false, s: lerp(0.35, 1.15, easeOut(u * 4)), order: 6, pk: 'gh' + fl,
        pre: (g) => { g.save(); g.lineWidth = 7; g.strokeStyle = '#2e211d'; g.fillStyle = '#ffffff'; for (const s of [-1, 1]) { g.save(); g.scale(s, 1); g.translate(40, -390); g.rotate(fl / 40); g.beginPath(); g.moveTo(0, 20); g.bezierCurveTo(50, -120, 170, -110, 175, -60); g.quadraticCurveTo(170, -20, 140, -12); g.quadraticCurveTo(130, 30, 100, 32); g.quadraticCurveTo(80, 70, 0, 60); g.closePath(); g.fill(); g.stroke(); g.restore(); } g.restore(); },
        post: (g) => { g.lineWidth = 24; g.strokeStyle = '#2e211d'; g.beginPath(); g.ellipse(0, -716, 74, 19, 0, 0, 7); g.stroke(); g.lineWidth = 13; g.strokeStyle = '#ffd84a'; g.stroke(); } }); break; }
    case 'hit': drive('haydovchi', { expr: f < 1050 ? 'smile' : 'panic', ...(f < 1050 ? {} : { L: 'up', R: 'up' }), headTilt: tilt(f, 4, 0.4) }); break;
    case 'over': drive('haydovchi', { expr: 'shock', L: 'up', R: 'up', headTilt: tilt(f, 5, 0.5) }); break;
    case 'safe': { const u = back(ramp(f, 1196, 1208)); if (f < 1196) drive('haydovchi', { expr: 'nervous', L: 'mouth', headTilt: tilt(f, 6, 0.6) }); else A('haydovchi', { expr: f < 1206 ? 'shock' : 'laugh', ...(f < 1206 ? { L: 'up', R: 'up' } : flap(f)), headTilt: tilt(f, 7, 0.35) }, [lerp(4.65, 4.75, ramp(f, 1196, 1208)), 0.02 + 1.1 * Math.sin(Math.PI * ramp(f, 1196, 1208)) + (f > 1208 ? 0.16 * bob() : 0), lerp(0, 2.3, ramp(f, 1196, 1208))]);
      A('eng', { expr: f < 1206 ? 'smile' : 'proud', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.22) }, [5.72, 0, 2.2]); A('hokim', { expr: 'shock', L: 'up', R: 'up', headTilt: tilt(f, 5, 0.3) }, [3.95, 0, 1.45]); A('usta', { expr: 'shock', L: 'hang', R: 'mouth', headTilt: tilt(f, 5, 0.3, 2) }, [6.45, 0, 1.4]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y - 0.62 * s, z], s)); };
  const gust = (a, x, z, n, s, y = 0) => { for (let i = 0; i < n; i++) puff(a + i * 2, x + 0.5 * Math.sin(i * 2.4), z + 0.5 * Math.cos(i * 2.4), s * (0.8 + 0.12 * (i % 4)), 18, y); };
  if (S.id === 'open') { burst(2, 0.0, 0.8, 0.9, 1.5, 9); gust(3, 0.1, 0.9, 4, 0.8, 0.1); }
  if (S.id === 'row') { gust(40, 0, 0.7, 3, 0.8); for (let i = 0; i < 9; i++) puff(Math.round(44 + i * 4.2), -8 - i * 7, 0.6, 1.1); }
  if (S.id === 'tap') { burst(190, 499.1, 2.4, 1.2, 1.2, 8); burst(197, 500, 0.95, 1.9, 2.0, 9); }
  if (S.id === 'thick') [119, 125, 131].forEach((k, i) => burst(k, 499.4 + i * 0.7, 1.2, 1.9, 1.1, 6));
  if (S.id === 'wind') { gust(396, 3.7, 1.0, 6, 1.1); burst(396, 3.7, 1.1, 1.2, 1.4, 9); }
  if (S.id === 'touch') { puff(428, 0.1, 0.8, 0.5); burst(447, -2.0, 2.2, 1.0, 1.1, 9); }
  if (S.id === 'mind') for (let k = 492; k < 535; k += 18) burst(k, 700, 1.85, 0.5, 0.9, 7);
  if (S.id === 'steel') { gust(556, 0, 1.0, 6, 1.1); for (let k = 568; k < 600; k += 11) burst(k, -0.35, 1.45, 1.3, 0.6, 5); }
  if (S.id === 'hard') { burst(812, -0.3, 0.9, 1.1, 2.0, 10); gust(813, -0.4, 1.0, 8, 1.2, 0.2); }
  if (S.id === 'wall') { gust(846, 0.5, 2.5, 4, 0.9); burst(870, 0.0, 0.9, 1.2, 2.1, 10); gust(871, -0.4, 1.1, 7, 1.3, 0.2); }
  if (S.id === 'split') { burst(886, -1.7, 1.0, 1.1, 1.8, 9); gust(887, -1.4, 1.1, 8, 1.2, 0.1); }
  if (S.id === 'soul') for (let i = 0; i < 8; i++) puff(912 + i * 9, -0.6 + 0.2 * (i % 2), 0.9, 0.7, 18, 0.7);
  if (S.id === 'hit') { burst(1058, -0.1, 0.7, 0.9, 1.4, 8); }
  if (S.id === 'shear') { burst(1099, 499.6, 1.0, 1.9, 2.2, 9); burst(1101, 500.9, 1.0, 1.7, 1.2, 8); }
  if (S.id === 'safe') { gust(1176, 3.4, 1.0, 4, 0.8); puff(1208, 4.75, 2.4, 0.8); }
  return out; };
