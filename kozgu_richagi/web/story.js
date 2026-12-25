// "Ko'zgu richagi": why the rear-view mirror has a little lever. 45.06 s, 1352 frames. Word starts (frames): transcribe.py output
export const FPS = 30, TOTAL = 1352;
export const OX = { studio: 0, drive: 300, traffic: 600, mech: 900, ray: 1200 };
const D = { set: 'drive' }, DC = { set: 'drive', cab: 1 }, N = { set: 'drive', night: 1 }, NC = { set: 'drive', night: 1, cab: 1 }, ST = { set: 'studio' };
export const SHOTS = [
  { id: 'hook', a: 0, b: 74, ...ST }, { id: 'swap', a: 75, b: 129, ...DC }, { id: 'cut', a: 130, b: 187, ...ST }, { id: 'lever', a: 188, b: 247, ...ST }, { id: 'demand', a: 248, b: 283, ...ST },
  { id: 'stun', a: 284, b: 325, ...ST }, { id: 'look', a: 326, b: 375, ...DC }, { id: 'flat', a: 376, b: 429, ...ST }, { id: 'mech', a: 430, b: 489, set: 'mech' }, { id: 'who', a: 490, b: 518, ...ST }, { id: 'laugh', a: 519, b: 552, ...ST },
  { id: 'million', a: 553, b: 621, set: 'traffic' }, { id: 'why', a: 622, b: 675, ...DC }, { id: 'web', a: 676, b: 709, ...DC },
  { id: 'night', a: 710, b: 754, ...N }, { id: 'rear', a: 755, b: 805, ...N }, { id: 'beam', a: 806, b: 841, ...N }, { id: 'glare', a: 842, b: 877, ...NC }, { id: 'blind', a: 878, b: 929, ...NC }, { id: 'crash', a: 930, b: 973, ...N },
  { id: 'lvr', a: 974, b: 1014, ...NC }, { id: 'press', a: 1015, b: 1045, ...NC }, { id: 'tilt', a: 1046, b: 1126, set: 'ray' }, { id: 'dim', a: 1127, b: 1158, ...NC },
  { id: 'clear', a: 1159, b: 1203, ...NC }, { id: 'see', a: 1204, b: 1245, ...NC }, { id: 'cool', a: 1246, b: 1300, ...N }, { id: 'end', a: 1301, b: 1351, ...ST } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); }, easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; }, lerp = (a, b, t) => a + (b - a) * t, lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t)), ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- light ----------
const BASE = { az: 60, el: 54, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.85, fog: '#cfeaff', fogNear: 60, fogFar: 330, skyTop: '#2f8be8', skyHor: '#c9ecff', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.4, ao: 0.45, rim: 0.12 };
const NIGHT = { sky: '#8f9cff', ground: '#4a3f86', hemi: 1.35, sun: '#b9c6ff', sunI: 1.0, fog: '#2c3580', fogNear: 30, fogFar: 260, skyTop: '#0e1350', skyHor: '#3c479f', vig: 0.5, bloom: 0.5, rim: 0.2 };
export const lightFor = (S) => ({ ...BASE, ...(S.night ? NIGHT : {}), ...(S.set === 'studio' ? { fogNear: 40, fogFar: 200, shadowExt: 8 } : {}), ...(S.set === 'drive' && !S.cab ? { shadowExt: 16, az: S.id === 'crash' ? -110 : -140 } : {}), ...(S.cab ? { az: ['swap', 'look', 'glare', 'dim', 'see', 'lvr', 'web'].includes(S.id) ? 70 : -80, el: 32, shadowExt: 6 } : {}), ...(S.set === 'traffic' ? { inkN: 22, inkX: 95, fogNear: 30, fogFar: 190, shadowExt: 46, az: -60, el: 50 } : {}), ...(S.set === 'mech' || S.set === 'ray' ? { az: 70, el: 48, shadowExt: 7 } : {}) });

// ---------- world motion ----------
export const speedAt = (f) => { const S = shotAt(f); return ['swap', 'why', 'web'].includes(S.id) ? 12 : S.id === 'crash' ? 700 + 0.7 * f - 0.7 * Math.max(0, f - 930) : f * 0.62; };
export const TR = { nx: 9, nz: 30, dx: 3, dz: 5.5, at: (f, c, r) => [(c - 4) * 3 + 0.12 * Math.sin(c * 5 + r * 3), 0.012 * Math.abs(Math.sin(f * 0.8 + c * 2 + r)), r * 5.5 + 0.5 * Math.sin(c * 9 + r * 4) - 0.35 * smooth(((f * 0.02 + c * 0.37 + r * 0.21) % 1) * 1.5)] };
const vib = (f, k = 0) => 0.02 * Math.abs(Math.sin(f * 0.8 + k));
export const heroPose = (f) => { const S = shotAt(f), roll = f * 1.6; if (S.id === 'crash') { const t = ramp(f, 930, 946), d = Math.max(0, f - 946), q = Math.exp(-d / 6); return { x: lerp(0.2, 4.25, t * t), z: lerp(5.5, -7.2, t), y: d > 0 ? 0.35 * Math.abs(Math.sin(d * 0.33)) * q : 0, ry: lerp(0.12, -0.42, smooth(t)) + (d > 0 ? 0.12 * q * Math.sin(d * 0.7) : 0), rx: d > 0 ? -0.12 - 0.2 * q * Math.cos(d * 0.5) : 0, rz: d > 0 ? 0.1 : 0.1 * Math.sin(f * 0.9), roll: f < 946 ? roll : 0 }; }
  return { x: 0.12 * Math.sin(f * 0.07), z: 0, bob: vib(f), lean: 0.012 * Math.sin(f * 0.3), roll }; };
export const rigPose = (f) => { const S = shotAt(f), roll = f * 1.2, P = (z, hi, x = 0) => ({ x, z, hi, bob: vib(f, 2) * 1.5, lean: 0.015 * Math.sin(f * 0.35), roll });
  switch (S.id) { case 'rear': return P(lerp(22, 8.2, easeOut(ramp(f, 755, 800))), 0); case 'beam': return P(lerp(10.5, 8.0, ramp(f, 806, 841)), f < 811 ? 0 : f < 815 ? 0.9 : f < 819 ? 0.1 : ramp(f, 819, 823)); case 'blind': return P(8.0, 1, 0.1); case 'clear': return P(8.6, 1, 0.1); case 'cool': return P(lerp(9.5, 8.2, ramp(f, 1246, 1300)), 1); case 'why': return null; } return null; };
// mirror state inside the cabin
export const mirAt = (f) => { const S = shotAt(f), id = S.id, r = { night: !!S.night, big: !!S.night, t: f, s: 0.9, glare: 0, dim: 0, lamp: 0 }, wob = 0.02 * Math.sin(f * 0.5); const steer = 0.12 * Math.sin(f * 0.13);
  switch (id) {
    case 'swap': { r.t = 0; r.s = 0.5; if (f < 105) { const t = Math.max(0, f - 86), w = f < 86 ? 0.16 * ramp(f, 77, 86) * Math.sin(f * 1.6) : 0; return { r, noRoof: 0, pos: [-0.035 * t, 2.0 + 0.045 * t - 0.0035 * t * t, -0.78 + 0.075 * t], rx: 0.04 + t * 0.22, ry: -0.05 + w, rz: w + t * 0.12, gone: t > 17 }; } const t = f - 112; return { r, thick: 1, pos: t < 0 ? [0.9 * (-t / 7) ** 2, 2.0 - 0.5 * (-t / 7), -0.78 + 0.9 * (-t / 7)] : [0, 2.0 + 0.03 * Math.exp(-t / 4) * Math.cos(t), -0.78], rz: t < 0 ? -t * 0.12 : 0.1 * Math.exp(-t / 5) * Math.sin(t * 0.9), rx: 0.04, ry: -0.05, flip: t > 6 ? 0.5 - 0.5 * Math.cos((t - 6) * 0.5) : 0 }; }
    case 'look': r.s = lerp(0.7, 1.0, ramp(f, 326, 375)); r.wave = 1; return { r, steer, ry: -0.16 + 0.03 * Math.sin(f * 0.1) };
    case 'why': r.t = 0; r.s = 0.5; return { r, thick: 1, web: 1 };
    case 'web': r.t = 0; r.s = 0.5; return { r, thick: 1, web: 1, ry: -0.1, hand: [lerp(0.5, 0.13, smooth(ramp(f, 678, 692)) - 1.4 * smooth(ramp(f, 696, 706))), lerp(1.1, 1.45, smooth(ramp(f, 678, 692)) - 1.4 * smooth(ramp(f, 696, 706))), -0.62], handR: 0.5 };
    case 'glare': r.lamp = 1; r.glare = lerp(0.25, 1, ramp(f, 842, 852)) - 0.1 * Math.abs(Math.sin(f)); r.s = 0.95; return { r, steer: 0.3 * Math.sin(f * 0.5), ry: -0.16 + wob, fl: lerp(0.5, 1.7, smooth(ramp(f, 842, 858))) + 0.25 * Math.sin(f * 1.4) };
    case 'blind': return { r, steer: 0.5 * Math.sin(f * 0.6), eye: [-0.62 + 0.02 * Math.sin(f * 0.7), 1.625, 0.2, 0.5 + 0.14 * Math.sin(f * 1.3)] };
    case 'lvr': r.lamp = 1; r.glare = 0.55; return { r, thick: 1, ry: -0.14, fl: 0.3, lf: 0.11 + 0.05 * Math.sin((f - 974) * 0.32), hand: [lerp(-0.5, -0.12, smooth(ramp(f, 992, 1014))), lerp(1.1, 1.46, smooth(ramp(f, 992, 1014))), -0.72], handR: -0.5 };
    case 'press': { const d = f - 1030, near = smooth(ramp(f, 1015, 1029)), p = d < 0 ? 0 : 1, off = smooth(ramp(f, 1037, 1045)); r.lamp = 1; r.glare = 0.9 * (1 - p); return { r, thick: 1, flip: p ? back(d / 5) : 0,  hand: [lerp(-0.14, -0.09, near) - 0.3 * off, lerp(1.05, 1.545, near) + (d >= 0 && d < 5 ? 0.04 : 0) - 0.35 * off, -0.86], handR: -0.55, eye: p ? null : [-0.62, 1.625, 0.2, 0.5] }; }
    case 'dim': { const q = smooth(ramp(f, 1129, 1141)); r.lamp = 1; r.glare = 1 - q; r.dim = q; r.s = 0.95; return { r, thick: 1, flip: 1, steer, ry: -0.16, fl: 1.7 * (1 - q) }; }
    case 'clear': return { r, thick: 1, flip: 1, steer };
    case 'see': r.lamp = 1; r.dim = 0.9; r.wave = 1; r.s = lerp(0.95, 1.12, ramp(f, 1204, 1245)); return { r, thick: 1, flip: 1, steer, ry: -0.14 };
  } return { r }; };

// ---------- camera (coordinates local to each set) ----------
const CAMS = {
  hook: [ { f: 0, pos: [0.12, 1.5, 3.0], look: [0, 1.56, 1.2], fov: 48, roll: -6 }, { f: 11, pos: [0.0, 1.5, 3.25], look: [0, 1.56, 1.2], fov: 48, roll: -2 }, { f: 32, pos: [0.45, 1.25, 4.9], look: [0.05, 1.35, 1.1], fov: 48, roll: 5 }, { f: 74, pos: [-0.35, 1.4, 4.3], look: [0.05, 1.4, 1.1], fov: 46, roll: -3 } ],
  swap: [ { f: 75, pos: [-0.05, 1.72, 1.15], look: [0.3, 1.74, -0.9], fov: 68, roll: -4 }, { f: 129, pos: [0.02, 1.68, 0.8], look: [0.3, 1.78, -0.9], fov: 70, roll: 3 } ],
  cut: [ { f: 130, pos: [0.8, 2.1, 5.0], look: [0, 1.6, 0.8], fov: 46, roll: 4 }, { f: 187, pos: [-0.5, 1.85, 4.6], look: [0.05, 1.6, 0.8], fov: 45, roll: -3 } ],
  lever: [ { f: 188, pos: [0.7, 1.2, 5.3], look: [0, 1.72, 1.2], fov: 46, roll: -4 }, { f: 247, pos: [-0.3, 1.35, 4.8], look: [0, 1.75, 1.2], fov: 45, roll: 3 } ],
  demand: [ { f: 248, pos: [-0.6, 1.35, 5.2], look: [0.2, 1.55, 0.5], fov: 46, roll: 4 }, { f: 283, pos: [0.2, 1.6, 4.5], look: [0.2, 1.6, 0.5], fov: 45, roll: -3 } ],
  stun: [ { f: 284, pos: [0.5, 1.5, 5.9], look: [0, 1.75, 0.3], fov: 47, roll: -4 }, { f: 325, pos: [-0.2, 1.7, 5.1], look: [0, 1.75, 0.3], fov: 46, roll: 3 } ],
  look: [ { f: 326, pos: [-0.5, 1.7, 0.75], look: [0.0, 1.86, -0.9], fov: 68, roll: 4 }, { f: 375, pos: [-0.24, 1.86, 0.3], look: [0, 1.96, -0.9], fov: 62, roll: -2 } ],
  flat: [ { f: 376, pos: [0.6, 1.0, 5.3], look: [0, 1.45, 0], fov: 48, roll: 4 }, { f: 429, pos: [-0.3, 1.3, 4.7], look: [0, 1.45, 0], fov: 46, roll: -3 } ],
  mech: [ { f: 430, pos: [0.9, 1.7, 7.6], look: [0, 2.7, 0], fov: 50, roll: -4 }, { f: 489, pos: [-0.5, 2.3, 6.8], look: [0, 2.65, 0], fov: 50, roll: 3 } ],
  who: [ { f: 490, pos: [-0.5, 1.5, 5.0], look: [0, 1.45, 0.2], fov: 47, roll: -3 }, { f: 518, pos: [0.1, 1.45, 4.5], look: [0, 1.45, 0.2], fov: 46, roll: 2 } ],
  laugh: [ { f: 519, pos: [0.6, 1.95, 5.4], look: [0, 1.4, 0.4], fov: 48, roll: 5 }, { f: 552, pos: [-0.4, 2.1, 5.2], look: [0, 1.4, 0.4], fov: 48, roll: -4 } ],
  million: [ { f: 553, pos: [0.7, 2.5, -5.6], look: [0, 1.9, 3], fov: 54, roll: -3 }, { f: 570, pos: [0.4, 3.2, -6.6], look: [0, 1.9, 4], fov: 54, roll: -2 }, { f: 621, pos: [-1.5, 17, -15], look: [0, 0, 22], fov: 58, roll: 4 } ],
  why: [ { f: 622, pos: [0.45, 1.42, -2.6], look: [-0.26, 1.7, 0.1], fov: 50, roll: 3 }, { f: 675, pos: [0.1, 1.44, -2.35], look: [-0.3, 1.72, 0.1], fov: 50, roll: -3 } ],
  web: [ { f: 676, pos: [-0.3, 1.58, 0.15], look: [0.03, 1.72, -0.9], fov: 52, roll: 4 }, { f: 709, pos: [-0.12, 1.6, -0.02], look: [0.04, 1.71, -0.9], fov: 50, roll: -2 } ],
  night: [ { f: 710, pos: [-4.0, 1.0, -6.0], look: [0.1, 1.5, 0], fov: 50, roll: -5 }, { f: 754, pos: [-2.4, 1.4, -6.9], look: [0, 1.6, 0], fov: 50, roll: 2 } ],
  rear: [ { f: 755, pos: [-1.9, 1.1, 0.7], look: [-0.1, 1.5, 9], fov: 48, roll: 4 }, { f: 805, pos: [-1.6, 1.0, 1.9], look: [0, 1.55, 9], fov: 50, roll: -3 } ],
  beam: [ { f: 806, pos: [-3.6, 2.5, -5.2], look: [0, 1.3, 3.5], fov: 48, roll: -3 }, { f: 841, pos: [-3.0, 2.1, -4.7], look: [0, 1.4, 3.5], fov: 48, roll: 3 } ],
  glare: [ { f: 842, pos: [-0.5, 1.7, 0.7], look: [0.0, 1.86, -0.9], fov: 66, roll: -3 }, { f: 877, pos: [-0.2, 1.84, 0.3], look: [0, 1.95, -0.9], fov: 64, roll: 5 } ],
  blind: [ { f: 878, pos: [0.1, 1.44, -2.5], look: [-0.42, 1.68, 0.1], fov: 48, roll: -5 }, { f: 929, pos: [-0.5, 1.5, -1.75], look: [-0.6, 1.62, 0.1], fov: 48, roll: 7 } ],
  crash: [ { f: 930, pos: [-4.6, 1.6, -11.5], look: [0.8, 1.0, 0], fov: 50, roll: -5 }, { f: 946, pos: [-4.6, 1.9, -12.0], look: [3.9, 1.3, -8.0], fov: 48, roll: 0 }, { f: 973, pos: [-3.6, 2.5, -11.6], look: [4.1, 1.35, -7.9], fov: 44, roll: 4 } ],
  lvr: [ { f: 974, pos: [-0.36, 1.58, 0.16], look: [0.0, 1.76, -0.9], fov: 50, roll: -3 }, { f: 1014, pos: [-0.16, 1.62, -0.12], look: [0, 1.74, -0.9], fov: 44, roll: 3 } ],
  press: [ { f: 1015, pos: [0.5, 1.42, -2.55], look: [-0.24, 1.72, -0.1], fov: 50, roll: 3 }, { f: 1045, pos: [0.25, 1.44, -2.35], look: [-0.26, 1.74, -0.1], fov: 50, roll: -2 } ],
  tilt: [ { f: 1046, pos: [0.4, 3.3, 8.6], look: [0, 3.55, 0], fov: 48, roll: -3 }, { f: 1126, pos: [-0.2, 3.5, 7.7], look: [-0.02, 3.6, 0], fov: 48, roll: 2 } ],
  dim: [ { f: 1127, pos: [-0.35, 1.78, 0.5], look: [0.0, 1.9, -0.9], fov: 66, roll: 3 }, { f: 1158, pos: [-0.22, 1.84, 0.28], look: [0, 1.95, -0.9], fov: 63, roll: -2 } ],
  clear: [ { f: 1159, pos: [0.35, 1.44, -2.6], look: [-0.3, 1.7, 0.1], fov: 50, roll: -3 }, { f: 1203, pos: [0.0, 1.46, -2.2], look: [-0.4, 1.7, 0.1], fov: 49, roll: 3 } ],
  see: [ { f: 1204, pos: [-0.3, 1.86, 0.3], look: [0, 1.95, -0.9], fov: 62, roll: -3 }, { f: 1245, pos: [-0.18, 1.92, 0.08], look: [0, 1.98, -0.9], fov: 58, roll: 1 } ],
  cool: [ { f: 1246, pos: [-1.9, 1.4, -5.1], look: [0, 1.5, 1], fov: 45, roll: 4 }, { f: 1300, pos: [-0.9, 1.6, -4.7], look: [0, 1.6, 1], fov: 45, roll: -3 } ],
  end: [ { f: 1301, pos: [0.6, 1.3, 5.9], look: [0.08, 1.65, 0], fov: 48, roll: 4 }, { f: 1351, pos: [0.0, 1.5, 4.9], look: [0.08, 1.7, 0], fov: 46, roll: -2 } ] };
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
const KICKS = [{ f: 13, a: 0.05 }, { f: 112, a: 0.03 }, { f: 220, a: 0.03 }, { f: 257, a: 0.05 }, { f: 471, a: 0.05 }, { f: 823, a: 0.04 }, { f: 946, a: 0.07 }, { f: 1030, a: 0.02 }];
const FOC = { hook: [0, 1.5, 1.3], swap: [0, 1.8, -0.8], cut: [0, 1.5, 1.1], lever: [0, 1.8, 1.6], look: [0, 2, -0.8], web: [0, 1.7, -0.9], lvr: [0, 1.7, -0.9], glare: [0, 2, -0.8], dim: [0, 2, -0.8], see: [0, 2, -0.8], why: [-0.5, 1.7, 0.1], press: [-0.1, 1.7, -0.6], blind: [-0.6, 1.6, 0.3], clear: [-0.6, 1.6, 0.3], crash: [4, 1, -7.5] };
export const camAt = (f) => { const S = shotAt(f), ox = OX[S.set], c = keyed(CAMS[S.id], f), F = FOC[S.id] || [0, 1.4, 0.4];
  const sh = { blind: 0.014, glare: 0.01, rear: 0.012, beam: 0.012, night: 0.01, cool: 0.006 }[S.id] || 0; c.pos = [c.pos[0] + 0.01 * Math.sin(f * 0.13) + sh * Math.sin(f * 2.3), c.pos[1] + 0.008 * Math.sin(f * 0.17 + 1) + sh * Math.cos(f * 2.9), c.pos[2]];
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(f >= 819 && f < 825 ? 0.18 * (1 - (f - 819) / 6) : 0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.pos = [c.pos[0] + ox, c.pos[1], c.pos[2]]; c.look = [c.look[0] + ox, c.look[1], c.look[2]]; c.F = [F[0] + ox, F[1], F[2]]; c.shadowAt = S.set === 'traffic' ? [ox, 0, 24] : [c.F[0], 0, S.set === 'studio' ? 0.6 : S.cab ? 0 : S.set === 'drive' && S.id !== 'crash' ? 3 : F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['traffic', 'ray', 'mech'].includes(S.set) || (S.set === 'drive' && !S.cab) ? 0 : 6, near: 0.1 }; };

// ---------- cast ----------
const CAST = {
  eng: { outfit: 'lab', shirt: '#28b5a8', tie: '#ff7a3a', hairStyle: 'tufts', hair: '#cfd6e6', glasses: 'round', moustache: '#cfd6e6' },
  tall: { outfit: 'susp', top: '#ffd45a', strap: '#c23b30', pants: '#3a4a78', hairStyle: 'pomp', hair: '#4a2a1c', moustache: '#4a2a1c' },
  lady: { outfit: 'dress', top: '#2f8fe0', hairStyle: 'bun', hair: '#d8552a' },
  young: { outfit: 'argyle', top: '#7a5ae0', hairStyle: 'bowl', hair: '#e8b848' },
  dri: { outfit: 'jacket', top: '#ff5f7a', hairStyle: 'pony', hair: '#4a2a5a' },
  truck: { outfit: 'plaid', top: '#d8402e', hat: 'cap', hatCol: '#2f9a5a', beard: '#8a5230' },
  t1: { outfit: 'hoodie', top: '#ff8a2a', hairStyle: 'spiky', hair: '#3a2a22' }, t2: { outfit: 'argyle', top: '#20a878', hairStyle: 'pigtails', hair: '#e0a030' }, t3: { outfit: 'susp', top: '#ffffff', strap: '#2f8bff', bow: '#2f8bff', hairStyle: 'bald', hair: '#c9c4bc' }, t4: { outfit: 'jacket', top: '#8a4fe0', hairStyle: 'curly', hair: '#2a1d1a' }, t5: { outfit: 'plaid', top: '#2f8bff', hat: 'flatcap', hatCol: '#8a6a48' }, t6: { outfit: 'tee', top: '#ff5fa0', hairStyle: 'pony', hair: '#e8b848' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25;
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
export const actorsAt = (f, T) => { const S = shotAt(f), out = [], ox = OX[S.set], id = S.id;
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + (extra.k || 0)), ...opts }, cy = 975;
    out.push({ key: who + JSON.stringify(o) + (extra.cut || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); if (extra.cut) g.clearRect(0, extra.cut, 600, 1000 - extra.cut); }, ground: 0, tint: S.night ? '#b4bdf4' : undefined, ...extra, x: pos[0] + ox, y: pos[1], z: pos[2] }); };
  const osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), sit = (y, s) => y - 0.74 * s;
  // people inside cars seen from outside
  const inCar = (who, o, P, dx, y, z, s, extra = {}) => { if (!P) return; const a = P.ry || 0, yy = y + (P.y || 0) + (P.bob || 0); A(who, o, [P.x + dx * Math.cos(a) + z * Math.sin(a), sit(yy, s) - z * Math.sin(P.rx || 0), P.z - dx * Math.sin(a) + z * Math.cos(a)], { cut: 660, s, blob: false, ...extra }); };
  if (S.set === 'drive') { const rp = rigPose(f), hp = S.cab ? null : heroPose(f);
    inCar('truck', { expr: id === 'rear' ? (f < 785 ? 'bored' : 'sly') : id === 'beam' ? 'grin' : id === 'blind' ? 'sly' : 'smile', L: 'hold', R: ['clear', 'cool'].includes(id) ? { a: 'wave', b: 'up', t: osc(0.4) } : 'hold', headTilt: tilt(f, 5, 0.3) }, rp, -0.3, 1.46, 0.1, 0.62);
    if (hp) inCar('dri', id === 'crash' ? { expr: f < 946 ? 'panic' : 'dizzy', ...(f < 946 ? flap(f) : { L: 'up', R: 'hang' }), headTilt: tilt(f, 12, 0.35) } : id === 'cool' ? { expr: f < 1272 ? 'bliss' : 'smugsmile', L: 'hold', R: 'hold', headTilt: tilt(f, 9, 0.42) } : { expr: id === 'beam' && f > 820 ? 'shock' : 'smile', L: 'hold', R: 'hold', headTilt: tilt(f, 4, 0.25) }, hp, id === 'crash' ? -0.2 : -0.36, 1.0, 0.1, 0.58, id === 'beam' && f > 820 || id === 'cool' ? { tint: '#dfe2ff' } : {}); }
  const cab = (o, extra = {}) => A('dri', o, [-0.62, sit(0.95, 0.84), 0.3], { cut: 660, s: 0.84, blob: false, ...extra });
  switch (id) {
    case 'hook': { const sw = f < 7 ? { a: 'wave', b: 'up', t: r1(ramp(f, 0, 6)) } : f < 14 ? { a: 'up', b: 'hold', t: r1(ramp(f, 7, 12)) } : { a: 'hold', b: 'up', t: r1(easeOut(ramp(f, 18, 26))) }; A('eng', { blink: f < 26 ? 0 : blinkAt(f, 3), expr: f < 14 ? 'angry' : f < 24 ? 'laugh' : f < 52 ? 'proud' : 'grin', L: f < 24 ? 'hip' : f < 52 ? 'hip' : 'point', R: sw, propR: 'sledge', headTilt: f < 14 ? r1(-4 + 8 * ramp(f, 6, 12)) : tilt(f, 6, 0.3) }, [0, 0.03 * bob(), 1.05]); break; }
    case 'swap': A('eng', { expr: f < 105 ? 'stern' : f < 114 ? 'grin' : 'beam', L: f < 88 ? 'point' : f < 104 ? { a: 'point', b: 'up', t: osc(0.8) } : f < 114 ? 'up' : 'thumb', R: f > 104 && f < 114 ? 'up' : 'hip', headTilt: tilt(f, 6, 0.35) }, [0.7, sit(1.12, 0.84), -0.62], { cut: 660, s: 0.84, blob: false }); break;
    case 'cut': A('eng', { expr: f < 166 ? 'grin' : f < 176 ? 'shock' : 'beam', L: f < 166 ? 'wave' : 'up', R: f < 166 ? { a: 'wave', b: 'up', t: osc(0.5) } : 'up', headTilt: r1(lerp(-7, 7, ramp(f, 134, 166)) + 2 * Math.sin(f * 0.8)) }, [0, 0.82, 0.05], { blob: false }); break;
    case 'lever': A('eng', { expr: f < 219 ? 'think' : 'beam', look: 0.8, L: 'hip', R: f < 219 ? 'hold' : 'point', headTilt: r1(6 + 3 * Math.sin(f * 0.2)) }, [-0.62, 0, 0.7]); break;
    case 'demand': { const up = f < 252 ? r1(ramp(f, 248, 252)) : r1(1 - ramp(f, 254, 257)), a = { a: 'hold', b: 'up', t: up }; A('eng', { expr: f < 270 ? 'angry' : 'stern', L: a, R: f < 266 ? a : { a: 'point', b: 'holdUp', t: osc(0.7) }, headTilt: r1(f < 257 ? -5 : 6 * Math.sin(f * 0.5)), talk: f > 266 && Math.floor(f / 3) % 2 ? 1 : 0 }, [-0.3, 0.35 + (f >= 257 ? 0.05 * Math.exp(-(f - 257) / 4) : 0), 0.1], { blob: false }); break; }
    case 'stun': [['tall', -0.86, 0.05, 0], ['lady', 0, -0.2, 1], ['young', 0.86, 0.05, 2]].forEach(([w, x, z, k]) => A(w, { expr: ['shock', 'nervous', 'shock'][k], ...(f < 300 + k * 4 ? { L: 'hang', R: 'hang' } : k === 1 ? { L: 'mouth', R: 'hip' } : { L: 'up', R: 'up' }), look: [0.8, 0, -0.8][k], headTilt: r1([8, 0, -8][k] + 4 * Math.sin(f * 0.35 + k)) }, [x, 0.5 + (f < 296 ? 0.12 * Math.sin(ramp(f, 285 + k * 2, 295 + k * 2) * Math.PI) : 0), z], { blob: false })); break;
    case 'flat': A('tall', { expr: f < 402 ? 'grin' : 'wink', L: 'hip', R: { a: 'point', b: 'wave', t: r1(0.65 + 0.2 * Math.sin(f * 0.35)) }, headTilt: tilt(f, 7, 0.3), talk: f < 402 && Math.floor(f / 3) % 2 ? 1 : 0 }, [-0.25, 0, 0.7]); A('lady', { expr: 'smugsmile', L: 'hip', R: 'thumb', headTilt: tilt(f, 6, 0.35, 1) }, [-0.95, 0, -0.5]); A('young', { expr: 'beam', L: 'point', R: 'hip', headTilt: tilt(f, 8, 0.35, 2) }, [0.92, 0, -0.3], { s: 0.76 }); break;
    case 'mech': A('young', { expr: f < 471 ? 'pain' : 'dizzy', L: 'hip', R: { a: 'point', b: 'holdUp', t: osc(0.3, 1) }, headTilt: tilt(f, 9, 0.3) }, [-1.5, 0, 0.55], { s: 0.92 }); A('lady', { expr: f < 471 ? 'think' : 'shock', L: f < 471 ? 'point' : 'up', R: f < 471 ? 'chin' : 'up', headTilt: tilt(f, 6, 0.25) }, [0.35, 0, 0.75], { s: 0.92 }); break;
    case 'who': [['young', -0.9, 0, 0], ['lady', 0.9, 0, 1]].forEach(([w, x, z, k]) => A(w, { expr: k ? 'bored' : 'think', ...mo('Shrugging', (f - 490) * 1.6 + k * 6), headTilt: tilt(f, 8, 0.25, k) }, [x, 0, z])); A('tall', { expr: 'sly', ...mo('Shrugging', (f - 488) * 1.7), headTilt: tilt(f, 10, 0.3), talk: Math.floor(f / 3) % 2 ? 1 : 0 }, [0, 0, 0.5]); break;
    case 'laugh': [['tall', 0, -0.35, 0], ['lady', -0.95, 0.1, 1], ['young', 0.95, 0.1, 2]].forEach(([w, x, z, k]) => A(w, { expr: 'laugh', L: k === 2 ? 'point' : 'hip', R: k === 1 ? 'point' : { a: 'wave', b: 'up', t: osc(0.6, k) }, headTilt: tilt(f, 11, 0.45, k * 2), squash: r1(0.4 * Math.sin(f * 0.8 + k)) / 10 }, [x, 0.09 * bob(k) + (k ? 0 : 0.42), z])); A('eng', { expr: 'sad', L: 'hang', R: 'hang', headTilt: r1(-8 + 2 * Math.sin(f * 0.15)) }, [0, 0, 1.6], { s: 0.74 }); break;
    case 'million': [['t1', 4, 0], ['t2', 3, 1], ['t3', 5, 1], ['t4', 4, 2], ['t5', 2, 2], ['t6', 6, 2], ['t2', 5, 3], ['t1', 3, 3], ['t5', 6, 4], ['t3', 4, 4], ['t4', 2, 4]].forEach(([w, c, r], k) => { const [x, y, z] = TR.at(f, c, r); A(w, { expr: ['think', 'smile', 'bored', 'grin', 'neutral', 'think'][k % 6], ...(k % 2 ? { L: 'wave', R: 'wave' } : { L: 'hip', R: { a: 'wave', b: 'up', t: osc(0.3, k) } }), headTilt: tilt(f, 8, 0.22, k) }, [x, sit(y + 1.92, 0.84), z + 0.3], { cut: 660, s: 0.84, blob: false, k }); }); break;
    case 'why': cab({ expr: f < 648 ? 'think' : f < 664 ? 'nervous' : 'bored', look: 0.9, L: f < 648 ? 'hold' : 'wave', R: f < 648 ? 'chin' : 'wave', headTilt: r1(10 * Math.sin((f - 622) * 0.11)) }); break;
    case 'blind': cab({ expr: f < 884 ? 'shock' : 'pain', L: 'hold', R: f < 896 ? 'hold' : { a: 'mouth', b: 'up', t: osc(0.45) }, headTilt: tilt(f, 11, 0.42) }, { tint: '#f4f0ff' }); break;
    case 'press': cab({ expr: f < 1030 ? 'pain' : f < 1036 ? 'shock' : 'smile', L: 'hold', R: 'hold', look: f < 1030 ? 0 : 0.8, headTilt: tilt(f, 5, 0.3) }, { tint: f < 1030 ? '#ece9ff' : '#b4bdf4' }); break;
    case 'tilt': A('dri', { expr: f < 1066 ? 'pain' : f < 1080 ? 'shock' : 'bliss', look: -0.9, L: f < 1066 ? 'mouth' : 'hold', R: 'hold', headTilt: r1(-5 + 3 * Math.sin(f * (f < 1066 ? 0.7 : 0.2))) }, [1.0, 1.28, -0.1], { cut: 660, s: 1.3, blob: false }); break;
    case 'clear': cab({ expr: f < 1180 ? 'smile' : 'bliss', look: f < 1180 ? 0.8 : 0, L: 'hold', R: 'hold', headTilt: tilt(f, 8, 0.24) }, { tint: '#c8cffa' }); break;
    case 'end': A('eng', { expr: f < 1330 ? 'proud' : 'wink', L: { a: 'wave', b: 'up', t: osc(0.35) }, R: { a: 'thumb', b: 'wave', t: 0.6 }, headTilt: tilt(f, 6, 0.28) }, [-0.35, 0.27, 0.2], { ground: 0.27 }); [['tall', -1.2, 0], ['young', 1.3, 1], ['lady', 0.42, 2]].forEach(([w, x, k]) => A(w, { expr: ['shock', 'beam', 'grin'][k], ...(k === 2 ? { L: 'up', R: 'up' } : mo('Standing_Clap', f * 1.5 + k * 9, { legs: false })), headTilt: tilt(f, 7, 0.4, k) }, [x, 0.12 * bob(k), k === 2 ? -1.0 : -0.75])); break;
  }
  return out; };

// ---------- effects ----------
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 8, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = OX[S.set];
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x + ox, y, z], s, S.night ? { tint: '#c4caf4' } : {})); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t + c, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, c, 12, 60, 240); }, [x + ox, y, z], s)); };
  const streaks = (a = 0.8) => { const C = camAt(f), F = C.look, d = [F[0] - C.pos[0], F[1] - C.pos[1], F[2] - C.pos[2]], l = Math.hypot(...d), k = 1.2 / l, th = 2 * 1.2 * Math.tan(C.fov * Math.PI / 360) * 1.25; out.push(FX('st' + (f >> 1), (p) => { const g = p.g; let s = (f >> 1) * 7919 % 2147483647 || 1; const r = () => (s = s * 16807 % 2147483647) / 2147483647; g.lineCap = 'round'; for (let i = 0; i < 26; i++) { const an = r() * 6.283, q0 = 0.8 + r() * 0.25, q1 = q0 + 0.25 + r() * 0.3; g.strokeStyle = `rgba(255,255,255,${a * (0.5 + r() * 0.5)})`; g.lineWidth = 3 + r() * 6; g.beginPath(); g.moveTo(300 + Math.cos(an) * 300 * q0, 500 + Math.sin(an) * 500 * q0); g.lineTo(300 + Math.cos(an) * 300 * q1, 500 + Math.sin(an) * 500 * q1); g.stroke(); } }, [C.pos[0] + d[0] * k, C.pos[1] + d[1] * k - th * 0.475, C.pos[2] + d[2] * k], th / 2.25, { order: 9 })); };
  switch (S.id) {
    case 'hook': burst(13, 0, 0.35, 1.95, 1.3, 9, '#ffffff'); if (f >= 13 && f < 22) streaks(0.9); break;
    case 'swap': burst(86, 0, 1.55, -0.6, 0.4, 8); burst(112, 0, 1.5, -0.55, 0.5, 10); break;
    case 'cut': for (let i = 0; i < 6; i++) { const a = 138 + i * 4; const u = smooth(ramp(a + 2, 134, 166)); burst(a, lerp(-1.05, 1.05, u), 0.95 + 0.44 - lerp(-1.05, 1.05, u) * 0.373 - 0.25, 1.5, 0.28, 6); } puff(182, 0.9, 0.0, 1.0, 0.8); break;
    case 'lever': burst(220, 0, 1.0, 1.75, 0.6, 9); break;
    case 'demand': burst(257, -0.3, 0.7, 1.5, 0.6, 9); puff(257, -0.95, 0.85, 1.4, 0.5); puff(257, 0.3, 0.85, 1.45, 0.5); break;
    case 'mech': burst(471, 0.2, 2.5, 0.5, 1.6, 10); for (let i = 0; i < 4; i++) puff(471 + i * 3, -0.9 + i * 0.6, 2.8 + (i % 2) * 0.4, 0.3, 1.0); break;
    case 'crash': burst(946, 4.0, 0.2, -10.2, 2.2, 10); for (let i = 0; i < 8; i++) puff(944 + i * 3, 3.0 + (i * 1.7) % 3, 0.4 + (i % 3) * 0.6, -9.6 + (i % 3) * 0.8, 1.2, 18); if (f > 952) out.push(FX('stars' + q2((f % 20) / 20), (p) => { p.g.translate(100, 480); T.fxStars(p, q2((f % 20) / 20)); }, [4.15 + ox, 1.45, -8.0], 0.75)); break;
    case 'press': burst(1030, -0.02, 1.3, -1.05, 0.35, 9); break;
    case 'rear': case 'beam': if (S.id === 'beam' && f > 818 && f < 830) streaks(0.6); break;
  }
  return out; };
