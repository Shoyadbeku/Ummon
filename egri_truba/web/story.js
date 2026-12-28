// "Egri truba": why modern hotels use a curved shower rod. 40.05 s, 1202 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1202;
export const OX = { bath: 0, studio: 100, lobby: 200, store: 300, tiny: 400, bank: 500, cut: 600, sky: 700, house: 800 };
export const SHOTS = [
  { id: 'hook', a: 0, b: 51, set: 'bath' }, { id: 'rod', a: 52, b: 105, set: 'bath' }, { id: 'throw', a: 106, b: 140, set: 'bath' }, { id: 'bend', a: 141, b: 192, set: 'studio' }, { id: 'arc', a: 193, b: 225, set: 'bath' }, { id: 'offer', a: 226, b: 258, set: 'lobby' },
  { id: 'laugh', a: 259, b: 305, set: 'lobby' }, { id: 'sad', a: 306, b: 330, set: 'lobby' }, { id: 'cheap', a: 331, b: 390, set: 'store' }, { id: 'strong', a: 391, b: 414, set: 'store' }, { id: 'tiny', a: 415, b: 493, set: 'tiny' }, { id: 'cost', a: 494, b: 541, set: 'bank' },
  { id: 'hot', a: 542, b: 597, set: 'bath' }, { id: 'rise', a: 598, b: 668, set: 'cut' }, { id: 'cold', a: 669, b: 732, set: 'cut' }, { id: 'push', a: 733, b: 774, set: 'cut' }, { id: 'stick', a: 775, b: 856, set: 'bath' }, { id: 'curve', a: 857, b: 899, set: 'bath' },
  { id: 'gap', a: 900, b: 982, set: 'cut' }, { id: 'happy', a: 983, b: 1055, set: 'bath' }, { id: 'sky', a: 1056, b: 1118, set: 'sky' }, { id: 'house', a: 1119, b: 1165, set: 'house' }, { id: 'end', a: 1166, b: 1201, set: 'bath' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };

const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 24, fogFar: 90,
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 6, bloom: 0.5, ao: 0.5, rim: 0.12 };
const LS = { bath: { shadowExt: 5, az: 112, el: 54 }, studio: { az: 122, el: 52, sun: '#ffe0b0' }, lobby: { shadowExt: 7, az: 115, el: 52, sun: '#ffe6b8' }, store: { az: 120, el: 50, sun: '#ffe0b0' }, tiny: { shadowExt: 5, az: 105, el: 58 }, bank: { az: 120, el: 52 },
  cut: { shadowExt: 5, az: 28, el: 42, hemi: 1.85, sunI: 1.5 }, sky: { shadowExt: 26, az: 60, el: 50, sky: '#e4f0ff', ground: '#a9c8e8', sunI: 2.0, fogNear: 40, fogFar: 130, fog: '#c4ecff', skyTop: '#1f7fe8', skyHor: '#b4e6ff', vig: 0.35 },
  house: { shadowExt: 9, az: 75, el: 34, skyTop: '#ff8a5a', skyHor: '#ffe08a', fogNear: 60, fogFar: 200, hemi: 1.9 } };
export const lightFor = (S, f) => ({ ...BASE, ...LS[S.set], ...(S.id === 'rise' ? { gain: '#fff4e6' } : {}), ...(S.id === 'cold' || S.id === 'push' ? { gain: '#eef4ff', vig: 0.5 } : {}),
  ...(S.id === 'sad' ? { hemi: 1.35, sunI: 1.3, vig: 0.62 } : {}), ...(S.id === 'stick' && f >= 811 ? { gain: '#f0f4ff', vig: 0.55 } : {}), ...(S.id === 'happy' || S.id === 'end' ? { gain: '#fffaf0' } : {}) });
/** bow of the tube in the tiny bathroom, and when each doll-house room gets its rod */
const tinyBow = (f) => 0.2 + 0.12 * smooth(ramp(f, 444, 450)) + 0.75 * back(ramp(f, 454, 462), 1.2) + 0.85 * back(ramp(f, 466, 474), 1.2) + 1.05 * back(ramp(f, 478, 486), 1.1);
const ROOM_T = [1146, 1140, 1147, 1138, 1132, 1139, 1126, 1090, 1128, 1136, 1130, 1137, 1143, 1141, 1144];
export const worldAt = (f) => ({ tiny: tinyBow(f), room: (i) => ROOM_T[i] });
const TOP = 2.5, BOW = 0.6;
/** bathroom state: which rod, where both curtain halves are ([wall end, inner end]) */
export const bathAt = (f, S) => {
  const L = (a) => [-1.7, -a], R = (a) => [1.7, a];
  switch (S.id) {
    case 'hook': { const g = 0.62 + 0.42 * back(ramp(f, -3, 14)); return { rod: 1, L: L(g), R: R(g), amp: 0.085, wind: 3, dx: (x, v) => Math.sign(x) * 0.16 * v * Math.sin(f * 0.5) * Math.max(0, 1 - f / 24) }; }
    case 'rod': { const s = 0; return { rod: 1, L: L(s), R: R(s), wind: 1.5 }; }
    case 'throw': { const t = ramp(f, 111, 119), d = t * t; const o = { L: f < 119 ? L(0.02) : null, R: f < 119 ? R(0.02) : null, curTop: lerp(TOP, 0.36, d), curBot: lerp(0.66, 0.2, d), noRings: f >= 111, wind: 2 }; if (f < 111) return { ...o, rod: 1, rodY: TOP + (f > 107 ? 0.02 * Math.sin(f * 2.4) : 0) };
      let p, r; if (f < 118) { const q = smooth(ramp(f, 111, 117)); p = [0, lerp(TOP, 1.72, q), lerp(-0.1, 0.42, q)]; r = [0, 0, 0.05 * Math.sin(f)]; } else if (f < 128) { const q = smooth(ramp(f, 118, 126)); p = [0.1 * q, 1.72 + 0.1 * q, 0.42 - 0.06 * q]; r = [0, 0, 0.3 * q]; } else { const q = (f - 128) / 9; p = [0.1 + 0.5 * q, 1.8 + 0.55 * Math.sin(q * 2.6) - 0.2 * q, 0.62 + 5.6 * q]; r = [0, 0, 0.3 + 5.2 * q]; }
      return { ...o, free: f < 138 ? { p, r } : null }; }
    case 'arc': { const t = ramp(f, 196, 218), q = t * t, set = f >= 218, k = set ? Math.sin((f - 218) * 1.3) * Math.exp(-(f - 218) / 3.5) : 0, c = back(ramp(f, 218, 225), 1.2); return { top: 1, arc: 1, bow: 0.85 + 0.1 * k, curv: 0.85 + 0.1 * k, arcY: lerp(4.6, TOP, q), arcZ: lerp(2.6, -0.1, smooth(t)), arcR: (1 - smooth(t)) * 3.4, arcRX: 0, ...(set ? { L: L(0.95), R: R(0.95), curBot: lerp(2.2, 0.66, c) } : {}) }; }
    case 'hot': return { rod: 1, L: L(1.12), knob: -4.2 * smooth(ramp(f, 556, 578)), shower: f >= 580 ? ramp(f, 580, 584) : 0, steam: ramp(f, 584, 594) };
    case 'stick': { const blow = ramp(f, 780, 806), t = smooth(ramp(f, 803, 811)), w = 0.12 * blow * Math.sin(f * 0.42) * (1 - t), g = lerp(1.05, 0.24, 0.4 * blow + 0.6 * t) + w; const sh = f > 826 ? 0.02 * Math.sin(f * 1.6) : 0;
      return { rod: 1, L: L(g + sh), R: R(g - sh), amp: 0.07, wind: 3.5, shower: 1, steam: 0.7, push: (x, v) => -(0.16 * blow + 0.2 * t) * Math.exp(-Math.pow((Math.abs(x) - 0.3) / 0.75, 2)) * Math.sin(Math.PI * Math.min(1, v * 1.05)) }; }
    case 'curve': { const h = f >= 866, wide = 0.62, t = ramp(f, 858, 866), o = back(ramp(f, 866, 877), 1.4), k = h ? 0.12 * Math.sin((f - 866) * 1.1) * Math.exp(-(f - 866) / 4) : 0; return { rod: f < 860, arc: 1, bow: BOW + k, curv: h ? BOW + k : 0, arcY: TOP + 0.5 * (1 - t * t), arcZ: lerp(3.0, -0.1, t * t), arcR: 0.5 * (1 - t), L: L(lerp(0.24, wide, h ? o : 0)), R: R(lerp(0.24, wide, h ? o : 0)), amp: 0.08, wind: h ? 1 : 3, shower: 1, steam: 0.7, noRings: !h && f >= 860 }; }
    case 'happy': return { arc: 1, bow: BOW, curv: BOW, L: L(0.78 + 0.03 * Math.sin(f * 0.21)), R: R(0.78 + 0.03 * Math.sin(f * 0.21 + 1)), shower: 1, steam: 0.6 };
    default: { const t = back(ramp(f, 1168, 1178), 1.2), g = lerp(0.1, 1.1, t); return { arc: 1, bow: BOW, curv: BOW, L: L(g), R: R(g), wind: 1.5, steam: 0.5 }; } } };
/** cutaway state: how far the curtain is blown towards the bather */
export const cutAt = (f, S) => { const bodyish = (x, v) => Math.exp(-Math.pow((v - 0.52) / 0.34, 2));
  if (S.id === 'gap') { const b = BOW * (1 + 0.1 * Math.sin((f - 900) * 0.9) * Math.exp(-(f - 900) / 8)); return { bow: b, push: () => 0, shower: 1, steam: 0.6, hot: 0, cold: 0, gap: back(ramp(f, 934, 948), 1.4) * (1 + 0.05 * Math.sin(f * 0.35)) }; }
  const wob = f > 706 ? 0.018 * Math.sin(f * 0.5) : 0, p = 0.07 * smooth(ramp(f, 700, 726)) + 0.29 * smooth(ramp(f, 734, 757)) + 0.05 * back(ramp(f, 757, 764)), on = f >= 712;
  return { push: (x, v) => -(p + (on ? wob : 0)) * bodyish(x, v), shower: 1, steam: 1, hot: S.id === 'rise' ? 1 : S.id === 'cold' ? 0.75 : 0.55, cold: f >= 669 ? 1 : 0, reach: -0.06 - p * 0.7 }; };
const CAMS = {
  hook: [ { f: 0, pos: [0.25, 1.35, 3.0], look: [0, 1.38, 0.6], fov: 46, roll: -9 }, { f: 15, pos: [0.12, 1.45, 3.6], look: [0, 1.4, 0.5], fov: 48, roll: -3 }, { f: 51, pos: [-0.25, 1.6, 5.0], look: [0, 1.5, 0], fov: 50, roll: 2 } ],
  rod: [ { f: 52, pos: [-1.25, 2.55, 1.35], look: [-0.7, 2.42, -0.1], fov: 46, roll: 5 }, { f: 74, pos: [0.25, 2.35, 2.0], look: [0.35, 2.3, -0.1], fov: 48, roll: 1 }, { f: 105, pos: [0.15, 1.65, 4.5], look: [0.05, 1.6, 0], fov: 50, roll: -2 } ],
  throw: [ { f: 106, pos: [-0.3, 1.35, 4.8], look: [0, 1.5, 0.3], fov: 50, roll: -4 }, { f: 126, pos: [0.1, 1.45, 4.5], look: [0, 1.45, 0.3], fov: 50, roll: 0 }, { f: 140, pos: [0.15, 1.55, 4.2], look: [0, 1.4, 0.3], fov: 48, roll: 2 } ],
  bend: [ { f: 141, pos: [-0.55, 1.75, 4.2], look: [0, 1.3, 0], fov: 46, roll: -4 }, { f: 168, pos: [0.05, 2.0, 4.0], look: [0, 1.32, 0.1], fov: 46, roll: 0 }, { f: 192, pos: [0.3, 2.3, 3.9], look: [0, 1.28, 0.2], fov: 46, roll: 3 } ],
  arc: [ { f: 193, pos: [0.6, 5.0, 3.7], look: [0, 1.6, 0.1], fov: 50, roll: 5 }, { f: 218, pos: [0, 5.1, 3.0], look: [0, 1.7, 0.1], fov: 48, roll: 0 }, { f: 225, pos: [-0.1, 5.0, 2.9], look: [0, 1.75, 0.1], fov: 46, roll: -2 } ],
  offer: [ { f: 226, pos: [0.6, 1.3, 5.4], look: [0.02, 1.65, 0], fov: 50, roll: 4 }, { f: 258, pos: [-0.1, 1.6, 5.4], look: [0.1, 1.7, 0], fov: 50, roll: -2 } ],
  laugh: [ { f: 259, pos: [0.4, 1.5, 3.1], look: [0, 1.75, -1.5], fov: 50, roll: -5 }, { f: 283, pos: [0.0, 1.7, 2.8], look: [0, 1.8, -1.5], fov: 48, roll: 0 }, { f: 305, pos: [-0.3, 1.8, 2.55], look: [0, 1.85, -1.5], fov: 48, roll: 3 } ],
  sad: [ { f: 306, pos: [0.25, 1.25, 4.6], look: [0, 1.55, 0.8], fov: 46, roll: 3 }, { f: 330, pos: [-0.1, 1.2, 4.1], look: [0, 1.5, 0.8], fov: 46, roll: -2 } ],
  cheap: [ { f: 331, pos: [0.6, 1.2, 4.9], look: [0, 1.45, 0], fov: 48, roll: 4 }, { f: 362, pos: [0.0, 1.4, 4.4], look: [0, 1.4, 0.2], fov: 48, roll: 0 }, { f: 390, pos: [-0.2, 1.35, 3.9], look: [0, 1.15, 0.5], fov: 48, roll: -3 } ],
  strong: [ { f: 391, pos: [-0.5, 1.2, 4.7], look: [0.05, 1.6, 0.4], fov: 48, roll: -5 }, { f: 398, pos: [-0.1, 1.25, 4.5], look: [-0.12, 1.45, 0.4], fov: 48, roll: -1 }, { f: 414, pos: [0.2, 1.35, 4.1], look: [-0.14, 1.35, 0.4], fov: 48, roll: 2 } ],
  tiny: [ { f: 415, pos: [-0.35, 1.5, 4.9], look: [0, 1.4, 0], fov: 46, roll: -3 }, { f: 450, pos: [0.05, 1.5, 4.8], look: [0, 1.4, 0], fov: 46, roll: 0 }, { f: 493, pos: [0.1, 1.55, 4.75], look: [0, 1.42, 0], fov: 46, roll: 5 } ],
  cost: [ { f: 494, pos: [-0.3, 1.5, 5.0], look: [0.05, 1.45, 0.3], fov: 48, roll: 4 }, { f: 516, pos: [0.0, 1.5, 4.7], look: [0.05, 1.45, 0.3], fov: 48, roll: 0 }, { f: 541, pos: [0.25, 1.6, 5.1], look: [0.05, 1.4, 0.3], fov: 50, roll: -4 } ],
  hot: [ { f: 542, pos: [0.45, 1.6, 1.75], look: [0.18, 1.5, -1.05], fov: 48, roll: 5 }, { f: 572, pos: [0.3, 1.6, 2.0], look: [0.14, 1.52, -0.9], fov: 48, roll: 1 }, { f: 588, pos: [0, 1.6, 4.1], look: [0, 1.65, -0.4], fov: 50, roll: -1 }, { f: 597, pos: [-0.05, 1.6, 3.9], look: [0, 1.65, -0.4], fov: 50, roll: -2 } ],
  rise: [ { f: 598, pos: [3.6, 1.3, -0.1], look: [-0.4, 1.3, -0.32], fov: 48, roll: 3 }, { f: 634, pos: [3.75, 1.6, -0.05], look: [-0.4, 1.55, -0.2], fov: 48, roll: 0 }, { f: 668, pos: [3.9, 1.95, 0.0], look: [-0.4, 1.75, 0.0], fov: 48, roll: -3 } ],
  cold: [ { f: 669, pos: [4.0, 1.35, 1.0], look: [-0.4, 1.4, 0.95], fov: 50, roll: 4 }, { f: 700, pos: [4.1, 1.5, 0.6], look: [-0.4, 1.45, 0.45], fov: 50, roll: 0 }, { f: 732, pos: [3.8, 1.5, 0.1], look: [-0.4, 1.45, 0.05], fov: 49, roll: -2 } ],
  push: [ { f: 733, pos: [3.8, 1.5, 0.1], look: [-0.4, 1.45, 0.05], fov: 49, roll: -2 }, { f: 758, pos: [3.3, 1.45, -0.1], look: [-0.4, 1.42, -0.2], fov: 46, roll: 1 }, { f: 774, pos: [3.0, 1.45, -0.15], look: [-0.4, 1.42, -0.28], fov: 45, roll: 4 } ],
  stick: [ { f: 775, pos: [-0.35, 1.45, 4.1], look: [0, 1.55, -0.4], fov: 48, roll: -3 }, { f: 808, pos: [0, 1.5, 3.7], look: [0, 1.5, -0.4], fov: 47, roll: 1 }, { f: 822, pos: [0.05, 1.5, 3.0], look: [0, 1.42, -0.4], fov: 46, roll: -3 }, { f: 856, pos: [-0.1, 1.5, 2.75], look: [0, 1.42, -0.4], fov: 45, roll: 4 } ],
  curve: [ { f: 857, pos: [0.2, 1.7, 4.3], look: [0, 1.85, -0.2], fov: 50, roll: 4 }, { f: 868, pos: [0.1, 2.4, 4.4], look: [0, 1.9, 0], fov: 50, roll: 0 }, { f: 899, pos: [-0.2, 3.12, 4.2], look: [0, 1.65, 0.05], fov: 50, roll: -3 } ],
  gap: [ { f: 900, pos: [4.1, 1.7, 0.75], look: [-0.4, 1.5, 0.2], fov: 48, roll: -3 }, { f: 940, pos: [3.6, 1.5, 0.3], look: [-0.4, 1.4, 0.05], fov: 47, roll: 0 }, { f: 982, pos: [3.3, 1.45, 0.1], look: [-0.4, 1.4, 0.02], fov: 46, roll: 3 } ],
  happy: [ { f: 983, pos: [0.45, 1.4, 3.9], look: [0, 1.6, -0.3], fov: 48, roll: 5 }, { f: 1018, pos: [0.0, 1.6, 4.1], look: [0, 1.6, -0.3], fov: 48, roll: 0 }, { f: 1055, pos: [-0.4, 1.7, 4.4], look: [0, 1.6, -0.2], fov: 48, roll: -4 } ],
  sky: [ { f: 1056, pos: [1.5, 3.3, 4.9], look: [0.1, 1.9, 0], fov: 50, roll: -8 }, { f: 1088, pos: [0.1, 3.2, 5.6], look: [0, 1.7, -0.4], fov: 52, roll: 0 }, { f: 1118, pos: [-1.0, 3.5, 6.0], look: [0, 1.5, -0.6], fov: 54, roll: 6 } ],
  house: [ { f: 1119, pos: [0.15, 4.05, 2.9], look: [0, 4.0, 0], fov: 40, roll: 3 }, { f: 1128, pos: [0.1, 4.05, 3.4], look: [0, 4.0, 0], fov: 41, roll: 1 }, { f: 1152, pos: [-0.3, 4.4, 11.4], look: [0, 4.55, 0], fov: 50, roll: -1 }, { f: 1165, pos: [-0.5, 4.4, 11.9], look: [0, 4.6, 0], fov: 50, roll: -2 } ],
  end: [ { f: 1166, pos: [0.3, 1.9, 6.1], look: [0, 1.4, 0.2], fov: 48, roll: 3 }, { f: 1201, pos: [-0.05, 1.95, 6.4], look: [0, 1.4, 0.2], fov: 48, roll: -1 } ] };
const FOCUS = { hook: [0, 1.4, 0.6], rod: [0, 2, 0], throw: [0, 1.4, 0.4], bend: [0, 1.3, 0.2], arc: [0, 1.5, 0.3], offer: [0, 1.4, 0.4], laugh: [0, 1.6, -1.4], sad: [0, 1.4, 1.4], cheap: [0, 1.3, 0.2], strong: [0.1, 1.2, 0.5], tiny: [0, 1.2, 0.8], cost: [0.1, 1.2, 0.4], hot: [0.2, 1.4, -0.5], rise: [-0.3, 1.4, -0.4], cold: [-0.3, 1.4, 0.4], push: [-0.3, 1.4, -0.1], stick: [0, 1.4, -0.4], curve: [0, 1.6, 0], gap: [-0.3, 1.4, 0], happy: [0, 1.4, -0.4], sky: [0, 1.6, 0], house: [0, 4, 0], end: [0, 1.4, 0.5] };
const KICKS = [{ f: 0, a: 0.035 }, { f: 111, a: 0.04 }, { f: 128, a: 0.03 }, { f: 137, a: 0.05 }, { f: 180, a: 0.02 }, { f: 218, a: 0.05 }, { f: 374, a: 0.015 }, { f: 398, a: 0.06 }, { f: 458, a: 0.03 }, { f: 470, a: 0.035 }, { f: 482, a: 0.05 }, { f: 518, a: 0.06 }, { f: 580, a: 0.02 }, { f: 811, a: 0.05 }, { f: 826, a: 0.03 }, { f: 866, a: 0.055 }, { f: 940, a: 0.02 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => { const S = shotAt(f), ox = OX[S.set], c = keyed(CAMS[S.id], f);
  c.pos = [ox + c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [ox + c.look[0], c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).filter((s) => s.id !== 'push').map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = [ox + F[0], F[1], F[2]]; c.shadowAt = [ox + F[0], S.set === 'house' ? 4 : 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['sky', 'house', 'cut'].includes(S.set) || S.id === 'arc' || S.id === 'curve' ? 0 : ['lobby'].includes(S.set) ? 9 : 5, near: 0.12 }; };
const CAST = {
  diz: { outfit: 'jump', top: '#ff8a1f', shirt: '#ffffff', hairStyle: 'swoop', hair: '#12a8b8', glasses: 'round' },
  chom: { outfit: 'swim', top: '#2b55c8', hat: 'showercap', hatCol: '#ff6fa5' },
  own1: { outfit: 'fur', top: '#5a2f9a', tie: '#ffc62e', hat: 'tophat', moustache: '#8a8f9e' },
  own2: { outfit: 'gown', top: '#d81f5a', hairStyle: 'bun', hair: '#f0c84a' },
  own3: { outfit: 'suit', top: '#1f9a8a', tie: '#ff5f4a', hairStyle: 'bald', hair: '#a8622a', goatee: '#a8622a' },
  m1: { outfit: 'swim', top: '#e2362c', hat: 'showercap', hatCol: '#5fd0f0' }, m2: { outfit: 'swim', top: '#2fae5a', hairStyle: 'spiky', hair: '#ff8a1f' }, m3: { outfit: 'swim', top: '#8a4fe0', hairStyle: 'pigtails', hair: '#2a1f24' }, m4: { outfit: 'swim', top: '#ff8a1f', hairStyle: 'curly', hair: '#5a2f1a' }, m5: { outfit: 'swim', top: '#19b5b0', hat: 'showercap', hatCol: '#ffd42e', moustache: '#2a1f24' }, m6: { outfit: 'swim', top: '#d81f5a', hairStyle: 'hair', hair: '#7a3d20' },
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


const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });
const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.0 + k * 9, { amp: 1.7 }); w.mo.lean = 9 * dir; return w; };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], ox = OX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(who.length - 1)), ...opts }, cy = extra.cy ?? 975, wrap = extra.wrap;
    out.push({ key: who + JSON.stringify(o) + cy + (wrap || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); if (wrap) T.curtainWrap(g, wrap[0], wrap[1]); g.restore(); }, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra, x: ox + pos[0] }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), sq = (w, a = 0.4, k = 0) => r1(a * Math.sin(f * w + k)) / 10;
  const TUB = { blob: false }; // standing in the bath water
  switch (S.id) {
    case 'hook': { const j = Math.max(0, Math.sin(ramp(f, -6, 13) * Math.PI)); A('diz', { expr: f < 18 ? 'laugh' : f < 34 ? 'beam' : 'proud', ...(f < 26 ? { L: 'up', R: 'up' } : { L: 'hip', R: { a: 'thumb', b: 'wave', t: osc(0.3) } }), headTilt: tilt(f, 7, 0.32) }, [0, 0.34 * j, lerp(0.35, 0.75, smooth(ramp(f, -2, 13)))]); break; }
    case 'rod': { const t = smooth(ramp(f, 66, 82)); A('diz', { expr: f < 88 ? 'think' : 'bored', ...(t < 1 ? run(f, -1) : {}), L: f < 88 ? { a: 'up', b: 'wave', t: osc(0.45) } : { a: 'point', b: 'up', t: osc(0.4) }, R: f < 88 ? 'hip' : 'chin', look: -0.4, headTilt: tilt(f, 5, 0.25) }, [lerp(1.7, 0.45, t), 0.03 * bob(), 0.95]); break; }
    case 'throw': { const e = f < 111 ? 'chomp' : f < 128 ? 'angry' : 'proud'; A('diz', { expr: e, ...(f < 128 ? { L: 'up', R: 'up' } : f < 133 ? { L: 'point', R: 'point' } : { L: { a: 'hold', b: 'hip', t: osc(1.1) }, R: { a: 'hip', b: 'hold', t: osc(1.1) } }), headTilt: f < 128 ? tilt(f, 5, 0.7) : tilt(f, 6, 0.3), squash: f > 118 && f < 128 ? 0.05 : f >= 128 && f < 132 ? -0.05 : 0 }, [0, f < 111 ? 0.12 : 0, 0.5]); break; }
    case 'bend': { const w = f >= 150 && f < 181; A('diz', { expr: f < 150 ? 'sly' : w ? 'pain' : f < 186 ? 'shock' : 'beam', L: 'point', R: 'point', headTilt: w ? tilt(f, 6, 1.1) : tilt(f, 6, 0.3), squash: w ? r1(0.5 + 0.4 * Math.sin(f * 1.2)) / 10 : 0 }, [0, 0, 0]); break; }
    case 'arc': A('diz', { expr: f < 218 ? 'shock' : 'beam', L: f < 218 ? 'up' : 'thumb', R: 'up', headTilt: tilt(f, 6, 0.3) }, [-0.42, f > 218 ? 0.1 * bob() : 0, 1.25]); break;
    case 'offer': { A('diz', { expr: f < 240 ? 'beam' : 'proud', L: 'up', R: 'up', talk: talk(f, 238, 254), headTilt: tilt(f, 6, 0.35) }, [-0.5, 0.05 * bob(), 1.3]); ['own1', 'own2', 'own3'].forEach((w, k) => A(w, { expr: f < 246 ? ['think', 'nervous', 'stern'][k] : ['shock', 'shock', 'smirk'][k], L: k === 1 ? 'hip' : 'hang', R: ['chin', 'mouth', 'hip'][k], headTilt: tilt(f, 5, 0.2, k) }, [[0.12, 0.78, 1.42][k], 0.6, k === 1 ? -1.5 : -1.35], { g0: 0.62 })); break; }
    case 'laugh': ['own1', 'own2', 'own3'].forEach((w, k) => A(w, { expr: k === 1 && f % 40 < 14 ? 'proud' : 'laugh', ...[{ L: 'hold', R: { a: 'point', b: 'hold', t: osc(0.5) } }, { L: 'mouth', R: { a: 'wave', b: 'up', t: osc(0.6) } }, { L: { a: 'hold', b: 'hip', t: osc(0.8) }, R: 'hold' }][k], headTilt: tilt(f, 10, 0.55, k * 1.7), squash: sq(0.95, 0.45, k) }, [(k - 1) * 0.72, 0.6 + 0.07 * bob(k), k === 1 ? -1.5 : -1.3], { g0: 0.62 })); break;
    case 'sad': { A('diz', { expr: 'sad', L: f < 312 ? 'up' : 'hang', R: f < 312 ? 'up' : 'hang', headTilt: r1(-6 + 2 * Math.sin(f * 0.2)), look: 0 }, [0, 0, 1.4]); ['own1', 'own2', 'own3'].forEach((w, k) => A(w, { expr: 'laugh', ...flap(f, k), headTilt: tilt(f, 10, 0.55, k * 1.7) }, [[-1.0, 0.72, 1.35][k], 0.75 + 0.07 * bob(k), k === 1 ? -1.45 : -1.3], { g0: 0.62 })); break; }
    case 'cheap': A('own1', { expr: f < 356 ? 'smirk' : f < 374 ? 'hungry' : 'laugh', L: 'up', R: 'up', talk: talk(f, 331, 354), look: 0, headTilt: tilt(f, 6, 0.28) }, [0, 0.03 * bob(), 0]); break;
    case 'strong': A('own1', { expr: f < 398 ? 'sly' : 'proud', L: f < 398 ? 'hip' : 'thumb', R: f < 398 ? { a: 'point', b: 'up', t: osc(0.6) } : 'point', look: 0.6, headTilt: tilt(f, 6, 0.35) }, [-0.66, f >= 398 ? 0.16 * Math.max(0, Math.sin((f - 398) / 9 * Math.PI)) * (f < 407 ? 1 : 0) : 0, 0.5]); break;
    case 'tiny': { const b = tinyBow(f), z = f < 446 ? 0.1 : Math.max(0.1, -0.75 + b + 0.2), p = f >= 454, hard = f >= 478; const push = [454, 466, 478].some((a) => f >= a && f < a + 7); A('own2', { expr: f < 440 ? 'bored' : f < 454 ? 'shock' : hard ? 'pain' : 'panic', ...(p ? (push ? { L: 'up', R: 'up' } : flap(f)) : { L: 'hip', R: f < 440 ? { a: 'point', b: 'wave', t: osc(0.3) } : 'mouth' }), talk: f < 440 ? talk(f, 416, 438) : 0, look: 0, headTilt: tilt(f, p ? 8 : 5, p ? 0.6 : 0.25), squash: push ? -0.06 : hard ? 0.05 : 0 }, [0.02, 0, z]); break; }
    case 'cost': { const h = f >= 518; A('own3', { expr: f < 510 ? 'nervous' : h ? 'panic' : 'shock', ...(h ? { L: 'up', R: 'up' } : { L: f < 510 ? 'mouth' : 'up', R: 'point' }), look: h ? 0 : 0.7, headTilt: tilt(f, 8, 0.55) }, [-0.72, h ? 0.2 * Math.max(0, Math.sin((f - 518) / 11 * Math.PI)) * (f < 529 ? 1 : 0) : 0, 0.45]); break; }
    case 'hot': A('chom', { expr: f < 578 ? 'smile' : f < 588 ? 'beam' : 'bliss', L: f < 582 ? 'hip' : 'up', R: f < 580 ? { a: 'point', b: 'holdUp', t: r1(0.12 + 0.12 * Math.sin(f * 0.7)) } : 'up', look: f < 578 ? 0.8 : 0, headTilt: tilt(f, 6, 0.28) }, [-0.12, 0.2, -0.5], TUB); break;
    case 'rise': case 'cold': case 'push': { const c = f >= 745; A('chom', { expr: S.id === 'rise' ? 'bliss' : f < 706 ? 'smile' : c ? (f < 760 ? 'shock' : 'pain') : 'nervous', L: c ? 'up' : { a: 'hold', b: 'mouth', t: osc(0.3) }, R: c ? 'holdUp' : 'holdUp', ...(c ? {} : { propR: 'brush' }), look: S.id === 'rise' ? 0 : -0.8, headTilt: c ? tilt(f, 5, 0.9) : tilt(f, 6, 0.24), squash: c ? -0.03 : 0 }, [-0.32, 0.2, -0.53 - 0.05 * smooth(ramp(f, 748, 762))], TUB); break; }
    case 'stick': { const t = r1(10 * smooth(ramp(f, 803, 812))) / 10, w = f > 814 ? r1(Math.sin(f * 1.3)) : 0; A('chom', { expr: f < 790 ? 'smile' : f < 806 ? 'nervous' : f < 830 ? 'shock' : f < 842 ? 'pain' : 'panic', ...(t > 0.3 ? { L: 'hang', R: 'hang' } : f < 790 ? { L: 'hold', R: 'holdUp', propR: 'brush' } : { L: 'up', R: 'wave' }), look: f < 806 ? tilt(f, 1, 0.35) : 0, headTilt: f > 811 ? tilt(f, 8, 0.9) : tilt(f, 5, 0.3), squash: f >= 811 && f < 817 ? -0.06 : 0 }, [f > 826 ? 0.03 * Math.sin(f * 0.9) : 0, 0.2, -0.5], { ...TUB, wrap: t > 0 ? [t, w] : null }); break; }
    case 'curve': { const h = f >= 866, t = h ? r1(10 * (1 - ramp(f, 866, 873))) / 10 : 1; A('chom', { expr: f < 862 ? 'panic' : f < 876 ? 'shock' : 'beam', ...(t > 0.3 ? { L: 'hang', R: 'hang' } : { L: 'up', R: 'up' }), headTilt: tilt(f, 6, 0.4), squash: h && f < 872 ? -0.05 : 0 }, [0, 0.2 + (f > 876 ? 0.05 * bob() : 0), -0.5], { ...TUB, wrap: t > 0 ? [t, 0] : null }); break; }
    case 'gap': { const g = f >= 940; A('chom', { expr: g ? 'beam' : f < 918 ? 'shock' : 'smile', L: g ? 'hip' : { a: 'point', b: 'holdUp', t: osc(0.3) }, R: 'holdUp', propR: 'brush', look: -0.8, headTilt: tilt(f, 6, 0.3) }, [-0.32, 0.2, -0.55], TUB); break; }
    case 'happy': { const m = mo('Happy', (f - 983) * 1.4, { legs: false, amp: 1.5 }); A('chom', { expr: f % 36 < 20 ? 'laugh' : 'bliss', ...(f < 1015 ? { L: 'wave', R: 'mouth', propR: 'brush', talk: 0 } : { L: m.L, R: m.R }), headTilt: tilt(f, 11, 0.32), squash: sq(0.64, 0.4) }, [0.16 * Math.sin(f * 0.16), 0.2 + 0.06 * bob(), -0.5], TUB); break; }
    case 'sky': { const k = tilt(f, 1, 0.1); A('diz', { expr: f < 1080 ? 'laugh' : 'beam', L: 'up', R: 'up', ...(() => { const w = mo('Walking', f * 1.1, { arms: false }); return { mo: { ...w.mo, lean: 0 } }; })(), headTilt: tilt(f, 6, 0.2) }, [0, 0.92 + 0.1 * Math.sin(f * 0.12), 0.46], { blob: false, roll: 0.05 * k }); break; }
    case 'house': { const P = ['m1', 'm5', 'm2', 'm3', 'm4', 'm5', 'm6', 'chom', 'm1', 'm2', 'm3', 'm1', 'm4', 'm5', 'm6'], RW = 1.5, RH = 1.62; P.forEach((w, i) => { if (!w || (f < 1126 && i !== 7)) return; const x = (i % 3 - 1) * RW, y = Math.floor(i / 3) * RH, on = f >= ROOM_T[i] + 4, F = Math.floor(f / 2) * 2; A(w, { blink: 0, expr: on ? ['laugh', 'beam', 'bliss', 'proud'][i % 4] : 'smile', ...(on ? ((Math.floor(F / 4) + i) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' }) : { L: 'hang', R: 'hang' }), headTilt: r1(7 * Math.sin(F * 0.3 + i)) }, [x, y + 0.14 + (on ? 0.03 * bob(i) : 0), -0.36], { s: 0.6, blob: false, pk: i }); }); break; }
    case 'end': { const u = f - 1166; A('chom', { expr: 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 8, 0.3) }, [0.02, 0.5 + 0.08 * bob(), -0.5], TUB); A('own1', { expr: 'proud', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.25, 1) }, [-1.06, 0, 0.72]); A('own3', { expr: 'beam', ...mo('Standing_Clap', u, { legs: false }), headTilt: tilt(f, 6, 0.3, 2) }, [1.06, 0, 0.72]);
      A('diz', { expr: f < 1182 ? 'proud' : 'wink', L: 'hip', R: f < 1182 ? { a: 'wave', b: 'up', t: osc(0.45) } : 'thumb', talk: 0, headTilt: tilt(f, 5, 0.25) }, [-0.44, 0.03 * bob(), 1.15]); A('own2', { expr: 'laugh', L: { a: 'point', b: 'wave', t: osc(0.4) }, R: 'mouth', headTilt: tilt(f, 6, 0.3) }, [0.46, 0.03 * bob(2), 1.1]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = OX[S.set];
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [ox + x, y - 0.72 * s, z], s)); };
  if (S.id === 'throw') { burst(111, -1.55, 2.5, 0.05, 0.5, 8); burst(111, 1.55, 2.5, 0.05, 0.5, 8); }
  if (S.id === 'bend') burst(181, 0, 1.12, 0.98, 0.7, 7);
  if (S.id === 'arc') { burst(218, -1.5, 2.6, 0.1, 0.7, 7); burst(218, 1.5, 2.6, 0.1, 0.7, 7); }
  if (S.id === 'cheap') burst(374, 0, 0.75, 1.15, 0.45, 8);
  if (S.id === 'strong') burst(398, 0.42, 1.25, 1.0, 1.2, 8);
  if (S.id === 'cost') burst(518, 0.32, 1.2, 1.1, 1.4, 9);
  if (S.id === 'curve') { burst(866, -1.4, 2.5, 0.2, 0.7, 8); burst(866, 1.4, 2.5, 0.2, 0.7, 8); }
  return out; };
