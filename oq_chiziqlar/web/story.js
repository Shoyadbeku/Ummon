// "Oq chiziqlar": painted bars that slow drivers at a deadly bend. 45 s, 1350 frames. Word starts (frames): transcribe.py output
export const FPS = 30, TOTAL = 1350;
export const SHOTS = [
  { id: 'open', a: 0, b: 61 }, { id: 'speed', a: 62, b: 111 }, { id: 'crash', a: 112, b: 150 }, { id: 'police', a: 151, b: 205 }, { id: 'paint', a: 206, b: 283 },
  { id: 'laughD', a: 284, b: 318, flip: 1 }, { id: 'laughO', a: 319, b: 378 }, { id: 'fine', a: 379, b: 428, flip: 1 }, { id: 'signs', a: 429, b: 498, flip: 1 }, { id: 'bucket', a: 499, b: 546 }, { id: 'ask', a: 547, b: 598 },
  { id: 'space', a: 599, b: 691 }, { id: 'closer', a: 692, b: 798 }, { id: 'drive', a: 799, b: 871, flip: 1 }, { id: 'pov', a: 872, b: 954 }, { id: 'face', a: 955, b: 1007, flip: 1 }, { id: 'warp', a: 1008, b: 1057, set: 'tunnel' }, { id: 'dial', a: 1058, b: 1103, set: 'dial' },
  { id: 'panic', a: 1104, b: 1157, flip: 1 }, { id: 'pedal', a: 1158, b: 1201, set: 'pedal' }, { id: 'calm', a: 1202, b: 1276 }, { id: 'chart', a: 1277, b: 1322, set: 'chart' }, { id: 'end', a: 1323, b: 1349 } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };


const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#ffe3b8', fogNear: 14, fogFar: 60,
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };


export const lightFor = (S, f) => ({ ...BASE, fog: '#cfeaff', fogNear: 70, fogFar: 420, skyTop: '#2f8be8', skyHor: '#c9ecff', shadowExt: 15, sunI: 1.95, az: S.flip ? -50 : 60, el: 52,
  ...(['space', 'closer'].includes(S.id) ? { shadowExt: 24 } : {}), ...(S.id === 'calm' ? { shadowExt: 24, sun: '#ffe9c4' } : {}), ...(S.id === 'crash' ? { az: 20 } : {}), ...(S.id === 'open' ? { az: -70 } : {}),
  ...(S.set === 'tunnel' ? { az: -60, el: 40, vig: 0.6, bloom: 0.8, fogNear: 200, fogFar: 600, gain: '#f4ecff' } : {}), ...(S.set === 'dial' || S.set === 'pedal' || S.set === 'chart' ? { shadowExt: 7, az: 60, vig: 0.5 } : {}) });
// ---- road path: straight along -z until s=0, then a right-hand bend of radius 16 (90 deg), then straight along +x
const R0 = 16, SQ = R0 * Math.PI / 2;
export const RP = (s, o = 0) => { if (s <= 0) return [o, -s]; if (s <= SQ) { const t = s / R0, r = R0 - o; return [R0 - r * Math.cos(t), -r * Math.sin(t)]; } return [R0 + (s - SQ), -R0 + o]; };
export const RY = (s) => (s <= 0 ? 0 : s <= SQ ? -s / R0 : -Math.PI / 2);
const LS = (() => { const a = []; let s = -62, g = 6.2; while (s < 1.5) { a.push(s); g = Math.max(0.95, 0.95 + 5.2 * Math.pow(clamp((-s - 4) / 58), 1.15)); s += g; } return a; })();
export const NL = LS.length;
const EQ = (i) => -46 + i * 3.4, eqT = (f) => smooth(ramp(f, 646, 688)), SPN = 12, PR = [-46, -39.2, -33.2, -27.9, -23.3, -19.3, -15.9, -13.1, -10.8, -9.0, -7.6, -6.4];
const spaceLine = (f, i) => lerp(EQ(i), PR[i] - 0.4, eqT(f));
const flyS = (f) => lerp(-72, -9.5, smooth(ramp(f, 684, 800)) * 0.75 + ramp(f, 692, 798) * 0.25), povS = (f) => lerp(-70, -4, ramp(f, 872, 954));
const PZ = (f) => lerp(12, 25.5, ramp(f, 208, 283));
export const linesAt = (f) => { const S = shotAt(f);
  if (['open', 'speed', 'crash', 'police', 'signs', 'fine'].includes(S.id)) return [];
  if (S.id === 'paint') return Array.from({ length: 11 }, (_, i) => { const z = 11 + i * 1.32; return { s: -z, w: easeOut(ramp(f, 208 + (z - 12) / 13.5 * 75, 208 + (z - 12) / 13.5 * 75 + 9)) }; });
  if (S.id === 'space') return Array.from({ length: SPN }, (_, i) => ({ s: spaceLine(f, i), w: back(ramp(f, 600 + i * 2, 609 + i * 2)) }));
  if (S.id === 'closer') return LS.map((s) => { const d = flyS(f) + 8 - s, t = clamp(d / 1.4 + 1); return { s, w: 1, y: d > 0 && d < 5 ? 0.35 * Math.sin(d / 5 * Math.PI) : 0, k: d > 0 && d < 5 ? 0.35 * Math.sin(d / 5 * Math.PI) : 0 }; });
  return LS.map((s) => ({ s, w: 1 })); };
export const worldAt = (f) => ({});
export const rulerAt = (f) => { const S = shotAt(f); if (S.id !== 'space' || f < 626) return []; const n = clamp((f - 626) / 14) * (SPN - 1); return Array.from({ length: SPN - 1 }, (_, i) => (i < n ? [spaceLine(f, i), spaceLine(f, i + 1)] : null)); };
export const signsAt = (f) => { const S = shotAt(f), out = [];
  if (S.id === 'fine') return [{ x: 3.1, z: 21.5, ry: 0.3 + Math.PI }, { x: -3.6, z: 23, ry: -0.2 + Math.PI }];
  if (S.id !== 'signs') return out; for (let i = 0; i < 9; i++) { const row = i % 3, z = 18 + Math.floor(i / 3) * 4.4, x = (row - 1) * 1.55 + (Math.floor(i / 3) % 2 ? 0.4 : 0), hit = 470 - Math.floor(i / 3) * 5 + (row === 1 ? 0 : 1.5), t = f - hit; const pop = back(ramp(f, 430 + i * 2.4, 438 + i * 2.4)); out.push(t < 0 ? { x, z, y: (pop - 1) * 2.8, ry: Math.PI } : { x: x + (row - 1 || 0.35) * t * 0.16, y: t * 0.26 - 0.0052 * t * t, z: z - t * (0.34 + row * 0.05), rx: -t * 0.24, ry: Math.PI + t * 0.1, rz: t * 0.12 * (row - 1 || 1) }); } return out; };
// ---- cars. Everything a car carries (driver, passenger) is derived from this list
const onRoad = (s, o) => { const [x, z] = RP(s, o); return { x, z, ry: RY(s), roll: s / 0.39 }; };
const WR = Array.from({ length: 10 }, (_, i) => ({ col: i % 2, row: Math.floor(i / 2), c: ['red', 'blue', 'yellow', 'purple', 'green', 'orange', 'pink', 'teal', 'white', 'red'][i] }));
export const carsAt = (f) => { const S = shotAt(f), out = [], C = (id, c, p, o = {}) => out.push({ id, c, ...p, ...o }); const bump = (k) => 0.03 * Math.abs(Math.sin(f * 0.7 + k));
  switch (S.id) {
    case 'open': { const t = Math.max(0, f - 12) * 0.62, z = f < 12 ? lerp(-9.6, -15.4, f / 12) : -15.4 - t * 0.36; C('red', 'red', { x: 2, z, y: f < 12 ? 0 : 0.17 * t - 0.0042 * t * t, ry: f < 12 ? 0.06 * Math.sin(f) : -t * 0.012, rx: f < 12 ? 0 : lerp(0.16, -0.32, ramp(f, 12, 61)), rz: f < 12 ? 0 : 0.012 * t, roll: f * 0.9 }, { who: 'jasur', o: { expr: f < 6 ? 'shock' : 'panic', ...(f < 9 ? { L: 'hold', R: 'hold' } : flap(f)), headTilt: tilt(f, 7, 0.6) }, w2: 'lola', o2: { expr: 'panic', ...flap(f, 1), headTilt: tilt(f, 8, 0.55, 2) } }); break; }
    case 'speed': { const s = -104 + (f - 62) * 1.05; [['blue', 0, 0, 'bek', 'laugh'], ['yellow', 2.3, -4.6, 'aziz', 'grin'], ['purple', -2.3, -5.6, 'nodira', 'laugh'], ['green', 0.2, -10.5, 'doston', 'sly']].forEach(([c, o, d, w, e], k) => C(c, c, onRoad(s + d + 1.2 * Math.sin(f * 0.09 + k), o + 0.25 * Math.sin(f * 0.13 + k * 2)), { y: bump(k), lean: 0.05 * Math.sin(f * 0.3 + k), who: w, o: { expr: e, ...(k % 2 ? { L: 'up', R: 'hold' } : flap(f, k)), headTilt: tilt(f, 6, 0.4, k) } })); break; }
    case 'crash': { const h = (a) => f - a, bx = 4.4, bz = -11.8; C('yellow', 'yellow', { x: bx - 0.4, z: bz + 1.4, ry: 0.9, rz: 0.12, rx: 0.05 }, { wreck: 1, who: 'aziz', o: { expr: 'dizzy', L: 'hang', R: 'hang', headTilt: tilt(f, 14, 0.25) } }); C('blue', 'blue', { x: bx + 2.3, z: bz - 1.5, ry: -0.7, rz: -0.12, rx: -0.12, y: 0.05 }, { wreck: 1, who: 'bek', o: { expr: 'dizzy', L: 'up', R: 'hang', headTilt: tilt(f, 14, 0.22, 2) } });
      const t = ramp(f, 112, 119), q = f >= 119 ? 0.12 * Math.exp(-h(119) / 5) * Math.cos(h(119) * 0.9) : 0; C('green', 'green', { x: lerp(bx + 1.5, bx + 0.75, t), z: lerp(bz + 9, bz - 0.1, t), y: lerp(4.4, 1.32, t * t) + q, ry: 0.35 + (1 - t) * 0.6, rx: lerp(0.5, -0.16, t), rz: lerp(0.4, 0.16, t) + q }, { wreck: 1, who: 'doston', o: { expr: f < 119 ? 'panic' : 'dizzy', L: 'up', R: f < 119 ? 'up' : 'hang', headTilt: tilt(f, 14, 0.24, 1) } }); break; }
    case 'laughD': [['blue', -1.35, 'bek', 0], ['yellow', 1.45, 'aziz', 1]].forEach(([c, x, w, k]) => C(c, c, { x, z: 19 + k * 0.7, ry: k ? -0.12 : 0.12, y: 0.05 * Math.abs(Math.sin(f * 0.55 + k)) }, { who: w, o: { expr: 'laugh', L: k ? 'point' : 'up', R: k ? 'up' : 'point', headTilt: tilt(f, 9, 0.5, k) } })); break;
    case 'fine': { const go = Math.max(0, f - 419), z = 19.4 - 0.09 * go * go; C('red', 'red', { x: 0, z, ry: 0, y: f > 405 ? 0.03 * Math.abs(Math.sin(f)) : 0, roll: -z / 0.39 }, { who: 'karim', o: { expr: f < 400 ? 'dash' && 'grin' : 'laugh', L: 'hip', R: f < 400 ? 'holdUp' : { a: 'wave', b: 'up', t: r1(0.5 + 0.5 * Math.sin(f * 0.6)) }, propR: 'cash', headTilt: tilt(f, 7, 0.3) } }); break; }
    case 'signs': { const z = 18 + (470 - f) * 0.78; if (f > 440) [['orange', 0, 0, 'otabek'], ['blue', -2.3, 5, 'bek'], ['pink', 2.3, 7, 'nodira'], ['yellow', 0.7, 14.5, 'aziz'], ['green', -1.9, 20.5, 'doston'], ['purple', 1.9, 24, 'salim']].forEach(([c, o, d, w], k) => C(c, c, { x: o, z: z + d, ry: 0.03 * Math.sin(f * 0.4 + k), y: bump(k), roll: -z / 0.39 }, { who: w, o: { expr: 'laugh', ...flap(f, k), headTilt: tilt(f, 7, 0.45, k) } })); break; }
    case 'drive': { const s = lerp(-118, -50, ramp(f, 799, 871)); C('red', 'red', onRoad(s, 0.1 + 0.3 * Math.sin(f * 0.08)), { y: bump(0), lean: 0.03 * Math.sin(f * 0.3), who: 'jasur', o: { expr: f < 838 ? 'proud' : 'sly', L: 'up', R: 'hold', headTilt: tilt(f, 6, 0.25) } }); break; }
    case 'pov': { const s = povS(f), k = ramp(f, 872, 954); C('red', 'red', onRoad(s, 0.42), { pov: 1, steer: (0.08 + 0.1 * k) * Math.sin(f * 0.6), y: bump(0) * (0.4 + k) }); break; }
    case 'face': { const s = lerp(-60, -22, ramp(f, 955, 1007)); C('red', 'red', onRoad(s, 0), { y: bump(0), who: 'jasur', o: { expr: f < 968 ? 'nervous' : f < 986 ? 'shock' : 'panic', L: 'hold', R: 'hold', headTilt: tilt(f, 5, 0.9) } }); break; }
    case 'warp': C('red', 'red', { x: 300 + 0.12 * Math.sin(f * 0.9), z: -0.6, y: 0.12 * Math.sin(f * 0.5), rz: 0.09 * Math.sin(f * 0.35), rx: 0.05 * Math.sin(f * 0.6), roll: f * 1.3 }, { sy: 0.94, who: 'jasur', o: { expr: f < 1034 ? 'panic' : 'dizzy', ...flap(f), headTilt: tilt(f, 9, 0.6) } }); break;
    case 'panic': { const s = lerp(-44, -16, ramp(f, 1104, 1157)); [['red', 0.1, 0, 'jasur'], ['yellow', -2.55, -5.2, 'aziz'], ['purple', 2.5, -7.5, 'nodira']].forEach(([c, o, d, w], k) => C(c, c, onRoad(s + d, o), { y: bump(k), who: w, o: { expr: f < 1128 && k ? 'shock' : 'panic', L: 'hold', R: 'hold', headTilt: tilt(f, 7, 0.7, k) } })); break; }
    case 'calm': [['red', 0, 'jasur'], ['yellow', 5.6, 'aziz'], ['purple', 11.2, 'nodira'], ['blue', 16.8, 'bek']].forEach(([c, d, w, w2], k) => { const s = 11 + (f - 1202) * 0.2 - d; C(c, c, onRoad(s, 0.6), { y: 0.015 * Math.sin(f * 0.3 + k), lean: 0.02, who: w, o: { expr: k % 2 ? 'smile' : 'bliss', L: 'hold', R: k === 0 ? { a: 'wave', b: 'up', t: r1(0.5 + 0.5 * Math.sin(f * 0.3)) } : 'hold', headTilt: tilt(f, 5, 0.15, k) }, ...(w2 ? { w2, o2: { expr: 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 5, 0.18) } } : {}) }); }); break;
    case 'chart': WR.forEach((q, i) => { const k = [9, 8, 7, 6].indexOf(i), t0 = 1296 + k * 6, t = k < 0 ? 0 : ramp(f, t0, t0 + 7), sc = 0.4 * (1 + 0.35 * Math.sin(Math.min(1, t * 2) * Math.PI / 2) * (t < 0.5 ? 1 : 0)) * (t > 0.5 ? 1 - (t - 0.5) * 2 : 1); if (t < 1) C('w' + i, q.c, { x: 600 + (q.col - 0.5) * 1.45, z: -0.35, y: 0.2 + q.row * 0.95 + t * 0.15, ry: 0.75 + 0.12 * Math.sin(i * 3), rz: 0.2 * Math.sin(i * 5 + 1), sy: 0.86, sc }, { wreck: 1 }); }); break;
  }
  return out; };
const CAMS = {
  police: [ { f: 151, pos: [0.7, 1.2, 24.6], look: [0, 1.25, 20], fov: 48, roll: 4 }, { f: 205, pos: [-0.3, 1.4, 24.8], look: [0, 1.3, 20], fov: 48, roll: -2 } ],
  laughD: [ { f: 284, pos: [0.4, 1.8, 11.9], look: [0, 1.2, 19], fov: 48, roll: -4 }, { f: 318, pos: [-0.2, 2.0, 11.3], look: [0, 1.25, 19], fov: 50, roll: 3 } ],
  laughO: [ { f: 319, pos: [-0.7, 1.0, 25.2], look: [0, 1.25, 20.4], fov: 50, roll: 4 }, { f: 378, pos: [0.4, 1.5, 25.8], look: [0, 1.25, 20.4], fov: 49, roll: -2 } ],
  fine: [ { f: 379, pos: [0.6, 2.0, 12.0], look: [-0.35, 1.25, 18.6], fov: 52, roll: 3 }, { f: 418, pos: [-0.4, 2.3, 12.4], look: [-0.35, 1.2, 18.6], fov: 51, roll: -2 }, { f: 428, pos: [-0.7, 3.2, 12.0], look: [-0.2, 1.0, 17.6], fov: 58, roll: -5 } ],
  signs: [ { f: 429, pos: [-0.5, 1.0, 9.6], look: [0.1, 1.7, 18], fov: 56, roll: -4 }, { f: 456, pos: [-0.6, 1.2, 9.4], look: [0.1, 1.5, 18], fov: 58, roll: 2 }, { f: 471, pos: [-0.5, 3.5, 8.0], look: [0, 0.8, 17], fov: 64, roll: 5 }, { f: 498, pos: [0.3, 4.6, 3.4], look: [0, 0.6, 12], fov: 66, roll: -3 } ],
  bucket: [ { f: 499, pos: [-0.1, 0.42, 23.5], look: [0, 1.0, 20], fov: 60, roll: -4 }, { f: 546, pos: [0.25, 0.75, 24.0], look: [0, 1.05, 20], fov: 56, roll: 3 } ],
  ask: [ { f: 547, pos: [0.6, 1.4, 25.0], look: [0, 1.15, 20], fov: 48, roll: 3 }, { f: 598, pos: [-0.3, 1.5, 24.4], look: [0, 1.2, 20], fov: 47, roll: -2 } ],
  space: [ { f: 599, pos: [2.2, 9, 47], look: [0, 0, 28], fov: 48, roll: -5 }, { f: 632, pos: [0.4, 19, 57], look: [0.3, 0, 28.5], fov: 48, roll: 0 }, { f: 691, pos: [0.3, 18, 53], look: [0.3, 0, 27], fov: 48, roll: 2 } ],
  warp: [ { f: 1008, pos: [300.4, 1.5, -6.6], look: [300, 1.25, -0.8], fov: 56, roll: -8 }, { f: 1057, pos: [299.7, 1.4, -5.4], look: [300, 1.25, -0.8], fov: 66, roll: 12 } ],
  dial: [ { f: 1058, pos: [399.5, 1.5, 7.4], look: [400, 1.7, 0], fov: 50, roll: -5 }, { f: 1103, pos: [400.1, 1.7, 6.3], look: [400, 1.7, 0], fov: 50, roll: 5 } ],
  pedal: [ { f: 1158, pos: [500.35, 1.7, 4.4], look: [499.85, 0.95, -0.3], fov: 44, roll: 3 }, { f: 1201, pos: [500.2, 1.5, 3.5], look: [499.78, 0.8, -0.3], fov: 43, roll: -2 } ],
  calm: [ { f: 1202, pos: [9.4, 2.4, -3.0], look: [2.2, 0.9, -8.5], fov: 56, roll: 2 }, { f: 1276, pos: [15, 3.4, -6.2], look: [11.0, 0.6, -16], fov: 60, roll: -1 } ],
  chart: [ { f: 1277, pos: [599.4, 2.2, 7.4], look: [600, 2.35, -0.4], fov: 49, roll: -3 }, { f: 1322, pos: [600.2, 2.5, 6.9], look: [600, 2.35, -0.4], fov: 49, roll: 1 } ],
  end: [ { f: 1323, pos: [0.5, 1.3, 25.4], look: [0, 1.2, 20.4], fov: 46, roll: 3 }, { f: 1349, pos: [0.1, 1.45, 23.9], look: [0, 1.32, 20.4], fov: 43, roll: -2 } ] };
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



const KICKS = [{ f: 12, a: 0.05 }, { f: 119, a: 0.05 }, { f: 192, a: 0.03 }, { f: 460, a: 0.04 }, { f: 465, a: 0.04 }, { f: 470, a: 0.05 }, { f: 1086, a: 0.04 }, { f: 1177, a: 0.05 }];
const at = (s, o, y) => { const [x, z] = RP(s, o); return [x, y, z]; };
export const camAt = (f) => { const S = shotAt(f), u = (f - S.a) / (S.b - S.a); let c, F;
  const sh = (a) => a * Math.sin(f * 2.3), sh2 = (a) => a * Math.cos(f * 2.9);
  if (S.id === 'open') { const K = carsAt(f)[0], t = easeOut(ramp(f, 5, 24)); c = { pos: [lerp(2.35, 5.4, t), lerp(1.75, 0.9, t), lerp(-13.6, -27.5, t) - 5.5 * ramp(f, 24, 61)], look: [lerp(2.0, K.x, 0.9), lerp(1.35, K.y + 1.1, t), K.z], fov: lerp(44, 52, t), roll: lerp(-7, 6, u) }; F = [K.x, K.y + 1, K.z]; }
  else if (S.id === 'speed') { const s = -104 + (f - 62) * 1.05; c = { pos: at(s + lerp(5.8, 6.8, u), lerp(-0.9, 0.7, u), 1.5 + sh(0.02)), look: at(s - 2, 0, 1.2), fov: 56, roll: lerp(-6, 5, u) }; F = at(s, 0, 1); }
  else if (S.id === 'crash') { c = { pos: [lerp(10.4, 9.8, u), lerp(1.5, 2.2, u), lerp(-5.4, -4.4, u)], look: [5.2, 1.3, -11.8], fov: 61, roll: lerp(5, -3, u) }; F = [5, 1, -11.8]; }
  else if (S.id === 'paint') { const z = PZ(f); c = { pos: [lerp(1.8, -0.8, smooth(u)), lerp(2.2, 4.6, smooth(u)), z + lerp(5.0, 6.6, u)], look: [0, lerp(1.0, 0.7, u), z - 0.6], fov: 54, roll: lerp(4, -3, u) }; F = [0, 0.8, z]; }
  else if (S.id === 'closer') { const s = flyS(f); c = { pos: at(s, 0.8 * Math.sin(f * 0.035), lerp(2.6, 3.0, u)), look: at(s + 9, 0, lerp(-0.2, 0.3, u)), fov: 62, roll: 5 * Math.sin(f * 0.05) }; F = at(s + 9, 0, 0); }
  else if (S.id === 'drive') { const K = carsAt(f)[0]; c = { pos: [K.x + lerp(3.2, -2.6, smooth(u)), lerp(0.75, 1.5, u) + sh(0.012), K.z - lerp(5.4, 5.8, u)], look: [K.x, 1.0, K.z - 0.3], fov: 56, roll: lerp(-6, 4, u) }; F = [K.x, 1, K.z]; }
  else if (S.id === 'pov') { const s = povS(f), k = u * u; c = { pos: at(s - 0.95, 0, 1.92), look: at(s + 6, 0.0, 0.5), fov: lerp(62, 78, k), roll: 3 * k * Math.sin(f * 0.5) }; c.pos[0] += sh(0.018 * k); c.pos[1] += sh2(0.02 * k); F = at(s + 8, 0, 0); }
  else if (S.id === 'face') { const K = carsAt(f)[0]; c = { pos: [K.x + lerp(-0.9, -0.35, u) + sh(0.012), lerp(1.7, 1.62, u) + sh2(0.012), K.z - lerp(3.9, 2.55, smooth(u))], look: [K.x - 0.3, 1.5, K.z + 0.3], fov: lerp(42, 56, u), roll: lerp(-3, 8, u) }; F = [K.x, 1.4, K.z + 0.3]; }
  else if (S.id === 'panic') { const K = carsAt(f)[0]; c = { pos: [K.x + lerp(0.8, -0.5, u), lerp(1.3, 1.9, u), K.z - lerp(5.6, 6.6, u)], look: [K.x, 1.2, K.z + 1.5], fov: 54, roll: lerp(5, -4, u) }; F = [K.x, 1, K.z]; }
  else if (S.id === 'calm') { const K = carsAt(f)[0]; c = { pos: [lerp(12.2, 14.5, u), lerp(3.0, 3.8, u), lerp(-2.4, -4.2, u)], look: [K.x - 1.5, 0.9, K.z * 0.9], fov: 60, roll: lerp(2, -1, u) }; F = [K.x, 0.8, K.z]; }
  else { c = keyed(CAMS[S.id], f); F = { signs: [0, 1, 18], space: [0, 0, 26], calm: [6, 0, -11], end: [0, 1, 20.4], fine: [0, 1, 18.5], laughD: [0, 1, 18.5] }[S.id] || (S.set === 'tunnel' ? [300, 1, -0.6] : S.set === 'dial' ? [400, 1.7, 0] : S.set === 'pedal' ? [500, 0.8, 0] : S.set === 'chart' ? [600, 2.4, 0] : [0, 1, 20.4]); if (S.id === 'warp') { c.pos[0] += sh(0.02); c.pos[1] += sh2(0.02); } }
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]];
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['space', 'closer', 'pov', 'calm', 'speed'].includes(S.id) || S.set === 'tunnel' ? 0 : 7, near: 0.1 }; };
const CAST = {
  owner: { outfit: 'suit', top: '#2b3566', tie: '#ffcf30', hairStyle: 'hair', hair: '#4a4550', moustache: '#3a3038' },
  jasur: { outfit: 'hoodie', top: '#2f9be8', hairStyle: 'hair', hair: '#2a1f24' },
  lola: { outfit: 'hoodie', top: '#8a4fe0', hairStyle: 'pigtails', hair: '#7a3d20', print: '#ffd23f' },
  bek: { outfit: 'tee', top: '#3fae5a', hairStyle: 'curly', hair: '#2a1d1a' },
  karim: { outfit: 'suit', top: '#6b7280', tie: '#3f8bf0', hairStyle: 'bald', hair: '#8a8a92', glasses: 'round' },
  salim: { outfit: 'suit', top: '#7a4a2e', tie: '#3fae5a', hairStyle: 'hair', hair: '#2b1d18', goatee: '#2b1d18' },
  nodira: { outfit: 'suit', top: '#a0327a', shirt: '#ffe9f4', hairStyle: 'bun', hair: '#2b211c' },
  dizA: { outfit: 'tee', top: '#2b2933', pants: '#5a4fa0', hairStyle: 'curly', hair: '#e0762a' },
  dizB: { outfit: 'hoodie', top: '#28b5a8', hairStyle: 'bun', hair: '#d14f9a' },
  otabek: { outfit: 'hoodie', top: '#3fae5a', hairStyle: 'spiky', hair: '#5a3420' }, sevara: { outfit: 'school', top: '#ff9ac0', pants: '#4a3fa8', hairStyle: 'pigtails', hair: '#1f1a20' },
  doston: { outfit: 'vest', top: '#3a5a9a', hat: 'cap', hatCol: '#3a6fe0' }, umid: { outfit: 'overalls', top: '#f2e2c0', hairStyle: 'hair', hair: '#a8622a' },
  aziz: { outfit: 'school', top: '#ffd9a0', tie: '#e8402e', hairStyle: 'spiky', hair: '#c98a3c' },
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


Object.assign(CAST, { muh: { outfit: 'vest', top: '#ff8a1f', hat: 'helmet', hatCol: '#ffd21e', glasses: 'round', hairStyle: 'hair', hair: '#6a3f22' }, pol: { outfit: 'uniform', hat: 'gendarme', hairStyle: 'hair', hair: '#2a1f24', moustache: '#2a1f24' } });
export const actorsAt = (f, T) => { const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); if (extra.cut) g.clearRect(0, extra.cut, 600, 1000 - extra.cut); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  // people riding in cars: a card cut at the waist, parented to the car pose
  for (const c of carsAt(f)) for (const [w, o, lx] of [[c.who, c.o, c.w2 ? -0.42 : 0], [c.w2, c.o2, 0.42]]) { if (!w) continue; const s = c.w2 ? 0.74 : 0.84, lz = 0.42, ly = 1.0, a = c.ry || 0, rx = c.rx || 0, rz = c.rz || 0; const y1 = lx * Math.sin(rz) + ly * Math.cos(rz), x1 = lx * Math.cos(rz) - ly * Math.sin(rz), y2 = y1 * Math.cos(rx) - lz * Math.sin(rx), z2 = y1 * Math.sin(rx) + lz * Math.cos(rx); const x3 = x1 * Math.cos(a) + z2 * Math.sin(a), z3 = -x1 * Math.sin(a) + z2 * Math.cos(a);
    A(w, o, [c.x + x3, (c.y || 0) + y2 - 0.74 * s, c.z + z3], { cut: 660, s, blob: false, pk: 'car' }); }
  const osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k));
  switch (S.id) {
    case 'police': { const t = ramp(f, 192, 205), e = t * t; A('muh', { expr: f < 190 ? 'think' : 'grin', look: f < 170 ? 0.8 : 0.3, L: 'hip', R: f < 184 ? 'chin' : f < 200 ? 'point' : 'thumb', headTilt: tilt(f, 5, 0.2) }, [-0.62, 0, 20.3]); A('pol', { expr: f < 190 ? 'proud' : 'shock', ...(f < 190 ? { L: 'hip', R: { a: 'holdUp', b: 'wave', t: osc(0.35) }, propR: 'stop' } : { ...flap(f) }), headTilt: tilt(f, 4, 0.25, 1) }, [0.68 + 3.4 * e, 0.5 * Math.sin(t * Math.PI) , 20.1], { roll: -e * 1.6 }); break; }
    case 'paint': { const z = PZ(f), w = mo('Walking', f * 1.8, { arms: false }); A('muh', { expr: f < 250 ? 'beam' : 'proud', ...w, L: { a: 'holdUp', b: 'wave', t: osc(0.42) }, R: { a: 'wave', b: 'point', t: osc(0.42) }, propR: 'roller', headTilt: tilt(f, 7, 0.42) }, [1.0 * Math.sin((f - 206) * 0.21), 0.04 * bob(), z + 0.5]); break; }
    case 'laughO': [['karim', 0, 20.9, 0], ['salim', -0.95, 20.2, 1], ['owner', 0.95, 20.2, 2]].forEach(([w, x, z, k]) => A(w, { expr: 'laugh', L: k === 1 ? 'hip' : 'up', R: k === 0 ? { a: 'wave', b: 'up', t: osc(0.6) } : 'point', headTilt: tilt(f, 10, 0.42, k * 2), squash: r1(0.4 * Math.sin(f * 0.8 + k)) / 10 }, [x, 0.09 * bob(k), z])); A('muh', { expr: 'sad', L: 'hang', R: 'hold', propR: 'roller', headTilt: 8 }, [0.5, 0, 14.5]); break;
    case 'fine': { A('pol', { expr: f < 419 ? 'stern' : 'shock', L: f < 419 ? { a: 'holdUp', b: 'wave', t: osc(0.9) } : 'up', R: f < 419 ? 'point' : 'up', headTilt: tilt(f, 6, 0.5) }, [-1.6, 0, 18.0]); break; }
    case 'signs': break;
    case 'bucket': [['karim', 0.15, 20.0, 0], ['salim', -0.95, 19.7, 1], ['owner', 1.1, 19.8, 2]].forEach(([w, x, z, k]) => A(w, { expr: k === 1 ? 'shock' : 'think', L: k === 1 ? 'point' : 'hip', R: k === 0 ? 'chin' : 'hip', headTilt: r1([-6, 9, -9][k] + 3 * Math.sin(f * 0.2 + k)) }, [x, 0, z])); break;
    case 'ask': [['salim', -0.92, 20.2, 1], ['owner', 0.92, 20.2, 2]].forEach(([w, x, z, k]) => A(w, { expr: k === 1 ? 'grin' : 'think', ...mo('Shrugging', (f - 547) * 1.2 + k * 6), talk: k === 1 ? talk(f, 549, 590) : 0, headTilt: tilt(f, 8, 0.25, k) }, [x, 0, z])); A('karim', { expr: f < 572 ? 'shock' : 'laugh', L: 'wave', R: 'wave', headTilt: tilt(f, 8, 0.4) }, [0, 0, 19.5]); break;
    case 'space': A('muh', { expr: f < 640 ? 'think' : 'proud', L: 'hip', R: f < 640 ? 'chin' : { a: 'point', b: 'up', t: osc(0.3) }, headTilt: tilt(f, 6, 0.2) }, [-1.3, 0.05, 41.6], { s: 2.5 }); break;
    case 'closer': { const [x, z] = RP(3.6, 0); A('muh', { expr: 'beam', L: { a: 'wave', b: 'up', t: osc(0.4) }, R: 'holdUp', propR: 'roller', headTilt: tilt(f, 6, 0.3) }, [x, 0.04, z], { s: 1.25 }); break; }
    case 'chart': break;
    case 'end': A('muh', { expr: f < 1333 ? 'proud' : 'wink', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.25) }, [0, 0, 20.4]); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const streaks = (F, a = 0.8) => { const C = camAt(f), d = [F[0] - C.pos[0], F[1] - C.pos[1], F[2] - C.pos[2]], l = Math.hypot(...d), k = 1.2 / l, th = 2 * 1.2 * Math.tan(C.fov * Math.PI / 360) * 1.25; out.push(FX('st' + (f >> 1), (p) => { const g = p.g; let s = (f >> 1) * 7919 % 2147483647 || 1; const r = () => (s = s * 16807 % 2147483647) / 2147483647; g.lineCap = 'round'; for (let i = 0; i < 26; i++) { const an = r() * 6.283, q0 = 0.8 + r() * 0.25, q1 = q0 + 0.25 + r() * 0.3; g.strokeStyle = `rgba(255,255,255,${a * (0.5 + r() * 0.5)})`; g.lineWidth = 3 + r() * 6; g.beginPath(); g.moveTo(300 + Math.cos(an) * 300 * q0, 500 + Math.sin(an) * 500 * q0); g.lineTo(300 + Math.cos(an) * 300 * q1, 500 + Math.sin(an) * 500 * q1); g.stroke(); } }, [C.pos[0] + d[0] * k, C.pos[1] + d[1] * k - th * 0.475, C.pos[2] + d[2] * k], th / 2.25, { order: 9 })); };
  if (S.id === 'open') { burst(12, 2, 0.2, -15.0, 1.6); for (let i = 0; i < 4; i++) puff(i * 3, 2 + (i % 2 ? 0.9 : -0.9), 0, -10 - i * 1.3, 0.8); puff(13, 1.2, 0, -15.6, 1.4, 20); puff(14, 2.9, 0, -15.6, 1.4, 20); }
  if (S.id === 'speed' || S.id === 'drive') streaks(camAt(f).look, S.id === 'speed' ? 0.75 : 0.5);
  if (S.id === 'face' && f > 975 || S.id === 'warp') streaks(camAt(f).look, 0.8);
  if (S.id === 'crash') { burst(118, 5.6, 0.6, -10.4, 2.4, 11); for (let i = 0; i < 12; i++) puff(114 + (i * 5) % 34, 5 + ((i * 1.7) % 4) - 1.6, 0.6 + (i % 3) * 0.7, -12 + (i % 4) * 0.7, 1.2, 20); out.push(FX('stars' + q2((f % 20) / 20), (p) => { p.g.translate(100, 480); T.fxStars(p, q2((f % 20) / 20)); }, [5.4, 2.6, -11.2], 0.9)); }
  if (S.id === 'police') { puff(192, 0.8, 0, 20.3, 1.0); burst(191, 0.35, 0.6, 20.7, 0.7, 8); }
  if (S.id === 'fine' && f > 419) for (let i = 0; i < 4; i++) puff(420 + i * 2, i % 2 ? 0.9 : -0.9, 0, 21, 1.0);
  if (S.id === 'signs') [460, 465, 470].forEach((a, i) => { burst(a, 0, 0.9, 26.4 - i * 4.4 - 0.6, 1.3, 7); puff(a, -1, 0, 26 - i * 4.4, 1); });
  if (S.id === 'chart') [9, 8, 7, 6].forEach((i, k) => { const q = WR[i]; puff(1299 + k * 6, 600 + (q.col - 0.5) * 1.45, 0.05 + q.row * 0.95, 0.3, 0.8, 14); burst(1299 + k * 6, 600 + (q.col - 0.5) * 1.45, -0.05 + q.row * 0.95, 0.25, 0.5, 8); });
  if (S.id === 'pedal') burst(1177, 499.75, -0.05, 0.1, 1.0, 8);
  return out; };
