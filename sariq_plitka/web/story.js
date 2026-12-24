// "Sariq plitka": how one man in Japan invented tactile paving. 40.9 s, 1227 frames. Word starts (frames) came from transcribe.py
export const FPS = 30, TOTAL = 1227;
export const OX = { street: 0, metro: 100, hall: 200, cross: 300, planet: 400, rail: 500, shop: 600, modern: 700 };
export const SHOTS = [
  { id: 'hook', a: 0, b: 30, set: 'street' }, { id: 'walk', a: 31, b: 67, set: 'street' }, { id: 'metro', a: 68, b: 96, set: 'metro' }, { id: 'asphalt', a: 97, b: 141, set: 'street' },
  { id: 'lay', a: 142, b: 189, set: 'street' }, { id: 'propose', a: 190, b: 224, set: 'hall' }, { id: 'officials', a: 225, b: 265, set: 'hall' }, { id: 'grumble', a: 266, b: 314, set: 'street' },
  { id: 'suitcase', a: 315, b: 363, set: 'street' }, { id: 'wheels', a: 364, b: 398, set: 'street' }, { id: 'complain', a: 399, b: 419, set: 'street' }, { id: 'gossip', a: 420, b: 462, set: 'street' },
  { id: 'stripe', a: 463, b: 506, set: 'street' }, { id: 'painter', a: 507, b: 543, set: 'street' }, { id: 'laugh', a: 544, b: 567, set: 'street' }, { id: 'lekin', a: 568, b: 597, set: 'shop' },
  { id: 'friend', a: 598, b: 639, set: 'cross' }, { id: 'safe', a: 640, b: 683, set: 'cross' }, { id: 'invent', a: 684, b: 717, set: 'shop' }, { id: 'bars', a: 718, b: 766, set: 'street' },
  { id: 'guide', a: 767, b: 822, set: 'street' }, { id: 'dots', a: 823, b: 863, set: 'street' }, { id: 'cross', a: 864, b: 907, set: 'cross' }, { id: 'rail', a: 908, b: 974, set: 'rail' },
  { id: 'today', a: 975, b: 1052, set: 'modern' }, { id: 'planet', a: 1053, b: 1113, set: 'planet' }, { id: 'free', a: 1114, b: 1157, set: 'modern' }, { id: 'solo', a: 1158, b: 1195, set: 'metro' }, { id: 'end', a: 1196, b: 1226, set: 'street' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.8, fog: '#d6ecff', fogNear: 60, fogFar: 420,
  skyTop: '#2f8cf0', skyHor: '#c9eaff', sat: 1.22, vig: 0.42, shadowExt: 10, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE,
  ...(S.set === 'metro' ? { fogNear: 14, fogFar: 70, fog: '#3a4478', hemi: 1.6, sunI: 1.35, az: 150, el: 70 } : {}), ...(S.set === 'hall' ? { hemi: 1.6, sunI: 1.5, shadowExt: 7, vig: 0.5 } : {}),
  ...(S.set === 'shop' ? { sky: '#a9b8ff', hemi: 1.2, sunI: 1.5, sun: '#ffd890', el: 62, az: 100, shadowExt: 6, vig: 0.6, gain: '#fff2e0' } : {}), ...(S.set === 'planet' ? { shadowExt: 7, az: 60, el: 42, fogNear: 200, fogFar: 600, bloom: 0.4 } : {}),
  ...(S.id === 'laugh' ? { gain: '#e6ecff', vig: 0.6 } : {}), ...(S.id === 'wheels' ? { shadowExt: 5 } : {}), ...(S.id === 'end' ? { skyTop: '#ff7a5a', skyHor: '#ffe0a0', sun: '#ffd08a', gain: '#fff0dc', fog: '#ffd9b0' } : {}) });
export const worldAt = () => ({});
// ---------- things that move in both the story and the sets ----------
export const bagZ = (f) => lerp(0.4, 5.4, ramp(f, 310, 402));
export const guideZ = (f) => lerp(-1.2, 3.0, ramp(f, 767, 822));
export const freeZ = (f) => lerp(-1.4, 1.9, ramp(f, 1114, 1157));
export const todayZ = (f) => lerp(-2.6, 3.0, ramp(f, 975, 1052));
export const soloZ = (f) => lerp(-0.6, 2.4, ramp(f, 1158, 1195));
export const trainZ = (f, S) => S.id === 'metro' ? lerp(-34, 18, ramp(f, 66, 98)) : S.id === 'solo' ? lerp(-9, -0.6, 1 - Math.pow(1 - ramp(f, 1158, 1190), 2)) : lerp(-92, 52, ramp(f, 908, 974));
export const carsAt = (f, S) => {
  if (S.id === 'friend') return [{ x: lerp(-9, 12, ramp(f, 594, 612)), z: 6.0, d: 1 }, { x: lerp(-13, 14, ramp(f, 614, 636)), z: 2.6, d: 1 }];
  if (S.id === 'safe') return [{ x: -2.95, z: 3.0, d: 1 }, null, null, null, { x: 2.95, z: 1.9, d: -1 }];
  return [{ x: lerp(-8, 11, ramp(f, 866, 880)), z: 3.0, d: 1 }, { x: lerp(-24, 16, ramp(f, 866, 902)), z: 5.0, d: 1 }, { x: lerp(9, -9, ramp(f, 872, 888)), z: 2.6, d: -1 }, null, { x: lerp(12, -10, ramp(f, 890, 910)), z: 2.6, d: -1 }]; };
const jolt = (f, k) => ({ y: 0.115 + 0.12 * Math.abs(Math.sin(f * 1.05 + k)), rz: 0.13 * Math.sin(f * 1.7 + k), rx: 0.1 * Math.sin(f * 1.3 + k) });
export const caseAt = (f, S) => { const z = bagZ(f);
  if (S.id === 'suitcase') return [{ x: -0.22, z: z - 0.05, ...jolt(f, 0), h: [-0.36, 1.02, 0.02] }, { x: 0.24, z: z - 1.75, ...jolt(f, 1.4), h: [0.36, 1.02, 0.02] }];
  if (S.id === 'wheels') return [{ x: 0.02, z, ...jolt(f, 0), h: [-0.36, 1.02, 0.02] }, null];
  if (S.id === 'complain') return [{ x: 0.5, z: 6.3, y: 0.42, rz: 1.35, rx: -0.15 }, null];
  return [null, null]; };
// ---------- cameras (set-local coordinates) ----------
const CAMS = {
  hook: [ { f: 0, pos: [0.05, 1.5, 4.5], look: [0, 1.05, 2.0], fov: 54, roll: -5 }, { f: 9, pos: [0.0, 1.35, 4.9], look: [0, 1.3, 2.0], fov: 56, roll: 2 }, { f: 30, pos: [0.35, 1.35, 6.4], look: [0, 1.0, 2.0], fov: 54, roll: 0 } ],
  walk: [ { f: 31, pos: [0.3, 1.0, 9.6], look: [0, 1.5, 0], fov: 60, roll: 5 }, { f: 67, pos: [-0.1, 1.5, 4.9], look: [0.1, 1.55, -8], fov: 60, roll: -2 } ],
  metro: [ { f: 68, pos: [-0.3, 1.2, 8.2], look: [1.3, 1.3, 0], fov: 60, roll: -5 }, { f: 96, pos: [0.1, 1.5, 7.3], look: [1.6, 1.25, 0], fov: 58, roll: 2 } ],
  asphalt: [ { f: 97, pos: [0.6, 2.3, 6.6], look: [0, 0.75, 2.2], fov: 50, roll: 4 }, { f: 118, pos: [0.25, 2.1, 6.6], look: [0, 0.8, 2.2], fov: 50, roll: 0 }, { f: 141, pos: [-0.3, 1.5, 7.4], look: [0, 1.4, 1.6], fov: 55, roll: -3 } ],
  lay: [ { f: 142, pos: [0.9, 1.0, 3.4], look: [0, 0.5, -5], fov: 56, roll: -4 }, { f: 175, pos: [0.4, 1.7, 9.0], look: [0, 0.6, 1.0], fov: 56, roll: 1 }, { f: 189, pos: [0.2, 1.8, 9.6], look: [0, 0.8, 2.5], fov: 54, roll: 0 } ],
  propose: [ { f: 190, pos: [-0.7, 1.5, 7.3], look: [0.05, 1.35, 1.5], fov: 48, roll: -3 }, { f: 224, pos: [0.35, 1.45, 6.5], look: [0.1, 1.35, 1.5], fov: 48, roll: 1 } ],
  officials: [ { f: 225, pos: [0.4, 1.5, 3.6], look: [0, 1.5, -1.6], fov: 54, roll: 4 }, { f: 265, pos: [-0.15, 1.55, 2.5], look: [0, 1.55, -1.6], fov: 54, roll: -2 } ],
  grumble: [ { f: 266, pos: [0.7, 1.15, 7.6], look: [0, 1.2, 2.4], fov: 52, roll: 4 }, { f: 314, pos: [-0.3, 1.4, 6.6], look: [0, 1.25, 2.4], fov: 52, roll: -2 } ],
  stripe: [ { f: 463, pos: [0.2, 0.7, 9.2], look: [0, 0.6, 0], fov: 58, roll: -5 }, { f: 506, pos: [0.4, 4.4, 10.6], look: [0, 0.9, -4], fov: 56, roll: 1 } ],
  complain: [ { f: 399, pos: [0.3, 1.2, 9.6], look: [0, 1.0, 6.2], fov: 54, roll: -5 }, { f: 419, pos: [0.0, 1.35, 9.2], look: [0, 1.15, 6.2], fov: 54, roll: 2 } ],
  gossip: [ { f: 420, pos: [-0.5, 1.4, 6.2], look: [0, 1.3, 2.6], fov: 48, roll: -3 }, { f: 462, pos: [0.4, 1.35, 6.9], look: [0, 1.15, 2.6], fov: 50, roll: 2 } ],
  painter: [ { f: 507, pos: [0.7, 1.35, 9.0], look: [0.1, 1.2, 5.2], fov: 50, roll: 4 }, { f: 543, pos: [0.05, 1.4, 8.9], look: [0.0, 1.25, 5.2], fov: 48, roll: -2 } ],
  laugh: [ { f: 544, pos: [0.3, 1.9, 7.6], look: [0, 1.05, 2.2], fov: 52, roll: -5 }, { f: 567, pos: [0, 1.45, 7.0], look: [0, 1.0, 2.2], fov: 52, roll: 3 } ],
  lekin: [ { f: 568, pos: [0.4, 1.6, 4.9], look: [0.05, 1.45, 1.0], fov: 48, roll: 3 }, { f: 597, pos: [0.05, 1.5, 4.6], look: [0.02, 1.45, 1.0], fov: 47, roll: -1 } ],
  friend: [ { f: 598, pos: [0.5, 1.35, 5.4], look: [0.1, 1.3, 0], fov: 46, roll: -3 }, { f: 614, pos: [0.2, 1.4, 5.0], look: [0.05, 1.3, 0], fov: 48, roll: 0 }, { f: 639, pos: [-0.3, 1.5, 7.6], look: [0, 1.3, 0], fov: 50, roll: 3 } ],
  safe: [ { f: 640, pos: [-0.8, 1.2, 9.0], look: [0, 1.2, 2.0], fov: 52, roll: 3 }, { f: 683, pos: [0.3, 1.5, 9.4], look: [0, 1.15, 3.6], fov: 50, roll: -1 } ],
  invent: [ { f: 684, pos: [-0.5, 1.75, 4.6], look: [0, 1.35, 1.2], fov: 48, roll: -3 }, { f: 717, pos: [0.25, 1.7, 4.4], look: [0, 1.6, 1.2], fov: 50, roll: 2 } ],
  bars: [ { f: 718, pos: [0.75, 0.62, 9.6], look: [0, 0.05, 7.0], fov: 46, roll: 8 }, { f: 766, pos: [0.0, 1.15, 9.3], look: [0, 0.2, 5.4], fov: 52, roll: 0 } ],
  dots: [ { f: 823, pos: [-0.8, 0.65, 9.5], look: [0, 0.08, 7.2], fov: 46, roll: -8 }, { f: 863, pos: [0.1, 1.45, 9.4], look: [0, 0.1, 6.4], fov: 50, roll: 0 } ],
  cross: [ { f: 864, pos: [0.6, 1.3, 8.6], look: [0, 1.25, 0], fov: 50, roll: 4 }, { f: 907, pos: [-0.2, 1.45, 7.0], look: [0.05, 1.3, 0], fov: 47, roll: -2 } ],
  rail: [ { f: 908, pos: [-1.5, 1.5, 6.0], look: [0.7, 1.45, -1], fov: 54, roll: -3 }, { f: 940, pos: [-1.1, 1.45, 5.2], look: [0.75, 1.4, -1], fov: 53, roll: 1 }, { f: 974, pos: [-0.8, 1.4, 4.3], look: [0.6, 1.35, -1], fov: 50, roll: -2 } ],
  planet: [ { f: 1053, pos: [0.8, 2.2, 8.4], look: [0, 1.9, 0], fov: 50, roll: -8 }, { f: 1080, pos: [0.2, 1.5, 13.8], look: [0, 0.7, 0], fov: 50, roll: 0 }, { f: 1113, pos: [-0.3, 1.2, 13.2], look: [0, 0.6, 0], fov: 50, roll: 5 } ],
  end: [ { f: 1196, pos: [0.6, 1.3, 9.7], look: [0, 1.2, 5.6], fov: 48, roll: 3 }, { f: 1212, pos: [0.1, 1.2, 9.6], look: [0, 1.2, 5.6], fov: 48, roll: 0 }, { f: 1226, pos: [0.0, 1.05, 9.2], look: [-0.05, 1.12, 5.6], fov: 47, roll: -3 } ] };
const FOCUS = { hook: [0, 1, 2.4], walk: [0, 1, 1], metro: [1, 1, 2], asphalt: [0, 1, 2.2], lay: [0, 0, 2], propose: [0, 1, 2.6], officials: [0, 1.4, -1.6], grumble: [0, 1, 2.6], stripe: [0, 0, 2], complain: [0, 1, 6.2], gossip: [0, 1, 2.6], painter: [0, 1, 5.4], laugh: [0, 1, 2.4], lekin: [0, 1.4, 1.2], friend: [0, 1, 0], safe: [0, 1, 2.6], invent: [0, 1.2, 1.4], bars: [0, 0, 7.4], dots: [0, 0, 7.4], cross: [0, 1, 0.1], rail: [0.4, 1, 0], planet: [0, 0, 2], end: [0, 1, 5.8] };
const KICKS = [{ f: 15, a: 0.06 }, { f: 121, a: 0.03 }, { f: 172, a: 0.02 }, { f: 228, a: 0.025 }, { f: 242, a: 0.025 }, { f: 256, a: 0.025 }, { f: 400, a: 0.04 }, { f: 624, a: 0.035 }, { f: 690, a: 0.025 }, { f: 697, a: 0.025 }, { f: 870, a: 0.02 }, { f: 938, a: 0.03 }, { f: 946, a: 0.02 }, { f: 954, a: 0.02 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), u = (f - S.a) / (S.b - S.a); let c, F = FOCUS[S.id];
  if (S.id === 'suitcase') { const z = bagZ(f); c = { pos: [lerp(0.8, -0.3, u), lerp(1.0, 1.3, u), z + lerp(4.6, 4.0, u)], look: [0, 1.1, z - 0.4], fov: 50, roll: lerp(4, -2, u) }; F = [0, 1, z]; }
  else if (S.id === 'wheels') { const z = bagZ(f); c = { pos: [lerp(1.15, 0.7, u), lerp(0.42, 0.6, u), z + lerp(1.25, 1.65, u)], look: [0, 0.34, z - 0.1], fov: 46, roll: lerp(-6, 4, u) }; F = [0, 0, z]; }
  else if (S.id === 'guide') { const z = guideZ(f); c = { pos: [lerp(0.9, -0.35, smooth(u)), lerp(0.65, 1.25, smooth(u)), z + lerp(4.0, 4.4, u)], look: [0, lerp(0.8, 1.05, u), z], fov: 51, roll: lerp(5, -2, u) }; F = [0, 1, z]; }
  else if (S.id === 'today') { const z = todayZ(f), q = smooth(ramp(f, 975, 1030)); c = { pos: [lerp(0.55, -0.35, q), lerp(0.38, 1.5, q), z + lerp(3.4, 5.2, q)], look: [0, lerp(0.35, 1.75, q), z - 0.4], fov: lerp(52, 58, q), roll: lerp(-7, 2, q) }; F = [0, 1, z]; }
  else if (S.id === 'free') { const z = freeZ(f); c = { pos: [lerp(-0.7, 0.5, u), lerp(1.0, 1.3, u), z + lerp(5.2, 4.7, u)], look: [0.12, 1.12, z], fov: 52, roll: lerp(-4, 2, u) }; F = [0, 1, z]; }
  else if (S.id === 'solo') { const z = soloZ(f); c = { pos: [lerp(-0.3, 0.5, u), lerp(1.1, 1.35, u), z + lerp(4.4, 3.7, u)], look: [1.05, 1.15, z], fov: 50, roll: lerp(4, -2, u) }; F = [1, 1, z]; }
  else c = keyed(CAMS[S.id], f);
  const ox = OX[S.set]; c.pos = [c.pos[0] + ox + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + ox, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look[1] += s * 2; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.F = [F[0] + ox, F[1], F[2]]; c.shadowAt = [c.F[0], 0, c.F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['stripe', 'planet', 'lay', 'walk', 'metro'].includes(S.id) ? 0 : ['bars', 'dots', 'wheels'].includes(S.id) ? 9 : 6, near: 0.12 }; };
// ---------- cast ----------
export const CAST = {
  miyake: { outfit: 'trench', top: '#1fa39a', tie: '#ff7a1f', hairStyle: 'hair', hair: '#1d1a26', glasses: 'round' },
  friend: { outfit: 'hoodie', top: '#ff5a3c', print: '#fff4d6', hat: 'fedora', hatCol: '#f2d9a0', band: '#2f55c8', glasses: 'dark' },
  salary: { outfit: 'suit', top: '#5a6680', tie: '#e8332a', hairStyle: 'hair', hair: '#15131c' },
  yuki: { outfit: 'kimono', top: '#e84a8f', pattern: '#ffd9ec', sash: '#ffcf2e', hairStyle: 'bun', hair: '#1d1722' },
  hana: { outfit: 'kimono', top: '#4a5fe0', pattern: '#d6e0ff', sash: '#ff9f1f', hairStyle: 'bob', hair: '#1d1722' },
  granny: { outfit: 'dress', top: '#8a5fc0', hairStyle: 'bun', hair: '#d9d6e2', glasses: 'round' },
  pupil: { outfit: 'school', top: '#ffffff', tie: '#2f55c8', pants: '#24356e', hat: 'cap', hatCol: '#24356e' },
  tourist: { outfit: 'hawaii', top: '#ffb02e', hat: 'straw', moustache: '#b06a2a' },
  punk: { outfit: 'tee', top: '#7ad03f', pants: '#33406e', hairStyle: 'spiky', hair: '#2b2130' },
  offA: { outfit: 'suit', top: '#5a2338', tie: '#ffcf2e', hairStyle: 'bald', hair: '#8f8f9c', moustache: '#8f8f9c' },
  offB: { outfit: 'suit', top: '#24356e', tie: '#e8332a', hairStyle: 'quiff', hair: '#eceef6', goatee: '#eceef6' },
  offC: { outfit: 'suit', top: '#2f6f4a', shirt: '#fff0c0', hairStyle: 'bun', hair: '#5a2a1c', glasses: 'round' },
  lady: { outfit: 'dress', top: '#ff7a3c', hat: 'fedora', hatCol: '#ffffff', band: '#e8332a', hairStyle: 'bob', hair: '#3a2018' },
  dandy: { outfit: 'suit', top: '#6a3fc0', tie: '#ffd23f', hat: 'tophat', moustache: '#1d1a26' },
  painter: { outfit: 'overalls', top: '#ffffff', pants: '#e84a6f', hat: 'beanie', hatCol: '#7a3fd0', goatee: '#5a3018' },
  aya: { outfit: 'hoodie', top: '#ff3f7f', print: '#ffffff', hairStyle: 'bob', hair: '#3a2440', glasses: 'dark' },
  sam: { outfit: 'tee', top: '#27a8ff', pants: '#24356e', hairStyle: 'curly', hair: '#2a1a14', glasses: 'dark' },
  olga: { outfit: 'dress', top: '#8a4fe0', hairStyle: 'hair', hair: '#ffc95a', glasses: 'dark' },
  ali: { outfit: 'vest', top: '#fff4d6', hairStyle: 'hair', hair: '#2a1d1a', moustache: '#2a1d1a', glasses: 'dark' },
  mina: { outfit: 'school', top: '#ffe07a', pants: '#e8407a', hairStyle: 'pigtails', hair: '#2a1a24', glasses: 'dark' },
  cityA: { outfit: 'suit', top: '#12958f', tie: '#ffffff', hairStyle: 'spiky', hair: '#e0762a' },
  cityB: { outfit: 'hoodie', top: '#ffcf2e', print: '#ff3f7f', hairStyle: 'bun', hair: '#27c8ff' },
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
  const S = shotAt(f), out = [], ox = OX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts };
    out.push({ key: who + JSON.stringify(o), draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0] + ox, y: pos[1], z: pos[2], ground: extra.g0 ?? pos[1], ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), Y = 0.06;
  const go = (k = 0, sp = 1.25) => mo('Walking', f * sp + k * 9, { amp: 1.4 }), legs = (k = 0, sp = 1.25) => mo('Walking', f * sp + k * 9, { arms: false, amp: 1.4 });
  const cane = (k = 0, sw = 30) => ({ R: 'holdUp', propR: 'cane', cane: r1(sw * Math.sin(f * 0.22 + k)), caneUp: r1(8 * Math.abs(Math.cos(f * 0.22 + k))) });
  const fist = (k = 0) => ({ a: 'holdUp', b: 'wave', t: osc(0.75, k) });
  switch (S.id) {
    case 'hook': { const up = f >= 6 && f < 12, dn = f >= 12; A('miyake', { expr: f < 6 ? 'grin' : f < 16 ? 'pain' : 'proud', L: f < 6 ? 'holdUp' : up ? 'up' : dn && f < 18 ? 'hang' : 'hip', R: f < 6 ? 'holdUp' : up ? 'up' : dn && f < 18 ? 'hang' : { a: 'wave', b: 'up', t: osc(0.5) }, squash: f >= 13 && f < 19 ? r1((19 - f) * 0.3) / 10 : 0, headTilt: tilt(f, 4, 0.4) }, [0, 0, 1.9]); break; }
    case 'walk': [['salary', -0.85, 3.2, 0], ['yuki', 0.8, 2.2, 1], ['pupil', -0.05, 0.2, 2], ['granny', 1.5, -2.6, 3], ['punk', -1.6, -4.2, 4], ['hana', 0.5, -6, 5]].forEach(([w, x, z, k]) => A(w, { expr: ['bored', 'smile', 'grin', 'neutral', 'smirk', 'smile'][k], ...go(k, 1.5), headTilt: tilt(f, 3, 0.3, k) }, [x, 0, z + (f - 31) * 0.035])); break;
    case 'metro': [['salary', 0.1, 3.8, 0], ['yuki', 0.98, 3.0, 1], ['pupil', -0.5, 1.4, 2]].forEach(([w, x, z, k]) => A(w, { expr: f < 78 ? ['bored', 'smile', 'neutral'][k] : 'shock', L: f < 80 ? 'hang' : 'wave', R: f < 80 ? 'hang' : 'up', headTilt: r1(f > 80 ? -6 + 3 * Math.sin(f * 0.6 + k) : 3 * Math.sin(f * 0.2 + k)), look: f > 74 ? 0.7 : 0 }, [x, 0, z])); break;
    case 'asphalt': A('miyake', { expr: f < 120 ? 'bored' : 'laugh', ...(f < 120 ? { L: 'hip', R: 'chin' } : flap(f)), look: f < 120 ? tilt(f, 1, 0.15) : 0, headTilt: f < 120 ? r1(9 + 3 * Math.sin(f * 0.2)) : tilt(f, 6, 0.5) }, [-0.95, f > 120 ? 0.14 * bob() : 0, 2.3], { g0: 0 }); break;
    case 'lay': { const z = lerp(-4.0, 5.2, smooth(ramp(f, 142, 176))); A('miyake', { expr: f < 172 ? 'beam' : 'proud', ...(f < 176 ? run(f, 0) : {}), ...(f < 176 ? { L: 'hip', R: 'point' } : { L: 'up', R: 'up' }), headTilt: tilt(f, 5, 0.4) }, [-0.78, f < 176 ? 0.05 * bob() : 0.12 * bob(), z], { g0: 0 }); break; }
    case 'propose': A('miyake', { expr: f < 208 ? 'grin' : 'beam', ...mo('Talking', f - 190, { noR: true }), R: 'point', talk: talk(f, 192, 222), headTilt: tilt(f, 5, 0.25) }, [-0.52, 0, 2.7]);
      ['offA', 'offB', 'offC'].forEach((w, k) => A(w, { expr: ['think', 'stern', 'neutral'][k], L: 'hang', R: k === 1 ? 'chin' : 'hang', look: 0.5, headTilt: tilt(f, 4, 0.15, k) }, [-1.37 + k * 1.37, 0.18, -1.6], { blob: false })); break;
    case 'officials': ['offA', 'offB', 'offC'].forEach((w, k) => A(w, { expr: f < 232 ? 'stern' : ['angry', 'pain', 'angry'][k], L: k === 1 ? fist(1) : 'hip', R: k === 1 ? { a: 'holdUp', b: 'up', t: osc(0.45) } : k ? 'point' : fist(0), headTilt: r1(9 * Math.sin(f * 0.55 + k * 1.3)), talk: talk(f + k * 2, 228, 262) }, [-0.92 + k * 0.92, 0.2 + 0.05 * bob(k), -1.6 + (k === 1 ? 0 : 0.12)], { blob: false })); break;
    case 'grumble': [['salary', -0.72, 3.0, 0], ['granny', 0.72, 2.9, 1], ['tourist', 0.02, 1.5, 2], ['punk', -1.35, 0.6, 3], ['hana', 1.35, 0.5, 4]].forEach(([w, x, z, k]) => A(w, { expr: f < 288 ? ['stern', 'nervous', 'think', 'stern', 'nervous'][k] : ['angry', 'pain', 'angry', 'pain', 'angry'][k], L: k % 2 ? fist(k) : 'hip', R: k % 2 ? 'hip' : fist(k), headTilt: r1(8 * Math.sin(f * 0.5 + k)), talk: talk(f + k, 290, 312) }, [x, (Math.abs(x) < 0.5 ? 0.12 : 0) + 0.07 * bob(k * 1.7), z], { g0: 0.03 })); break;
    case 'suitcase': { const z = bagZ(f); A('salary', { expr: f < 335 ? 'nervous' : 'pain', ...legs(0, 1.6), R: { a: 'hang', b: 'point', t: 0.5 }, L: 'wave', headTilt: tilt(f, 8, 1.1) }, [-0.95, 0.03 * bob(), z]); A('tourist', { expr: 'panic', ...legs(1, 1.6), L: { a: 'hang', b: 'point', t: 0.5 }, R: 'up', headTilt: tilt(f, 8, 1.2, 2) }, [0.97, 0.03 * bob(1), z - 1.7]); break; }
    case 'wheels': A('salary', { expr: 'pain', ...legs(0, 1.6), R: { a: 'hang', b: 'point', t: 0.5 }, L: 'up' }, [-0.72, 0, bagZ(f)]); break;
    case 'complain': A('salary', { expr: 'angry', L: fist(0), R: { a: 'point', b: 'up', t: osc(0.5) }, talk: talk(f, 400, 418), headTilt: r1(9 * Math.sin(f * 0.8)) }, [-0.42, 0.06 * bob(), 6.2], { g0: 0.03 }); break;
    case 'gossip': A('lady', { expr: f < 442 ? 'sly' : 'laugh', L: 'hip', R: f < 440 ? 'mouth' : { a: 'point', b: 'holdUp', t: osc(0.3) }, look: 0.6, talk: talk(f, 422, 440), headTilt: r1(6 + 3 * Math.sin(f * 0.3)) }, [-0.62, 0, 2.7]); A('dandy', { expr: f < 440 ? 'smirk' : 'stern', R: 'hip', L: f < 440 ? 'chin' : 'point', look: -0.6, talk: talk(f, 441, 461), headTilt: r1(-5 + 4 * Math.sin(f * 0.28)) }, [0.66, 0, 2.6]); break;
    case 'stripe': [['yuki', -1.35, 3.0, 0], ['tourist', 1.35, 1.6, 1], ['hana', -1.4, -1.0, 2], ['punk', 1.4, -3.4, 3]].forEach(([w, x, z, k]) => A(w, { expr: ['shock', 'stern', 'nervous', 'stern'][k], L: k % 2 ? 'point' : 'mouth', R: k % 2 ? 'hip' : 'point', headTilt: tilt(f, 6, 0.3, k) }, [x, 0, z])); break;
    case 'painter': A('painter', { expr: f < 518 ? 'shock' : 'pain', L: f < 518 ? 'mouth' : 'up', R: 'holdUp', propR: 'brush', look: 0.7, headTilt: tilt(f, 9, 0.45) }, [-0.55, 0, 5.5]); A('hana', { expr: 'nervous', L: 'mouth', R: 'hang', headTilt: tilt(f, 5, 0.3) }, [-1.15, 0, 3.0]); break;
    case 'laugh': A('miyake', { expr: 'sad', L: 'hang', R: 'hang', headTilt: r1(10 + 3 * Math.sin(f * 0.2)), squash: 0.06 }, [0, 0.12, 2.9]); [['lady', -0.98, 2.6], ['offA', 0.98, 2.6], ['dandy', -0.58, 1.3], ['punk', 0.6, 1.2], ['tourist', 0, 0.2]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', L: x > 0 ? 'point' : 'hip', R: x > 0 ? 'hip' : 'point', headTilt: r1(9 * Math.sin(f * 0.7 + k)) }, [x, 0.12 * bob(k * 1.3), z], { g0: 0.03 })); break;
    case 'lekin': A('miyake', { expr: f < 582 ? 'sad' : 'smile', L: 'hang', R: f < 584 ? 'chin' : 'point', look: 0.9, headTilt: r1(5 + 3 * Math.sin(f * 0.15)) }, [-0.42, 0, 1.05]); break;
    case 'friend': { const s = f > 621; A('friend', { expr: s ? 'panic' : f < 612 ? 'smile' : 'nervous', L: s ? 'up' : 'hang', ...cane(0, s ? 6 : 26), ...(s ? { caneUp: 40 } : {}), headTilt: s ? r1(-12 + 3 * Math.sin(f * 0.8)) : tilt(f, 6, 0.2) }, [0, 0, s ? -0.35 : 0.05], { roll: s ? 0.16 * Math.exp(-(f - 622) / 14) : 0 }); break; }
    case 'safe': { const z = lerp(0.4, 4.4, ramp(f, 640, 683)); A('friend', { expr: f < 660 ? 'smile' : 'beam', ...legs(0, 1.3), L: f < 660 ? 'hang' : 'wave', ...cane(1), headTilt: tilt(f, 5, 0.25) }, [0, -0.1, z]); break; }
    case 'invent': { const hit = [690, 697].some((k) => f >= k - 1 && f < k + 3), e = f >= 703; A('miyake', { expr: e ? 'laugh' : hit ? 'pain' : 'think', L: e ? 'up' : 'hip', R: e ? 'up' : hit ? 'point' : 'up', propR: e ? null : 'hammer', headTilt: tilt(f, 5, 0.4) }, [e ? 0 : -0.35, e ? 0.08 * bob() : 0, 0.75]); break; }
    case 'guide': { const z = guideZ(f); A('friend', { expr: f < 790 ? 'smile' : 'beam', ...legs(0, 1.45), L: f < 796 ? 'hang' : 'thumb', ...cane(0, 34), headTilt: tilt(f, 5, 0.22) }, [0, Y + 0.08, z]); [['yuki', -1.25, -2.6], ['granny', 1.3, -3.6]].forEach(([w, x, d], k) => A(w, { expr: 'smile', ...go(k), headTilt: tilt(f, 4, 0.2, k) }, [x, 0, z + d])); break; }
    case 'cross': { const s = f >= 872; A('friend', { expr: s ? 'shock' : 'smile', L: s ? 'wave' : 'hang', ...cane(0, s ? 8 : 24), headTilt: tilt(f, s ? 7 : 4, 0.4) }, [0, Y + 0.06, 0.1]); [['salary', -1.25, -1.9], ['hana', 1.2, -2.2]].forEach(([w, x, z], k) => A(w, { expr: 'nervous', L: 'mouth', R: 'hang', headTilt: tilt(f, 5, 0.3, k) }, [x, 0, z])); break; }
    case 'rail': { const t = ramp(f, 908, 924), s = f >= 930, w = f >= 952; A('friend', { expr: w ? 'smile' : s ? 'shock' : 'smile', ...(t < 1 ? legs(0, 1.4) : {}), L: w ? 'thumb' : s ? 'up' : 'hang', ...cane(0, t < 1 ? 28 : 6), headTilt: s ? r1(-7 + 4 * Math.sin(f * 0.9)) : tilt(f, 4, 0.25) }, [lerp(-0.9, 0.05, smooth(t)), Y + 0.05, 0.05]); break; }
    case 'today': { const z = todayZ(f); A('aya', { expr: f < 1010 ? 'smile' : 'beam', ...legs(0, 1.45), L: f < 1010 ? 'hang' : 'wave', ...cane(0, 32), headTilt: tilt(f, 5, 0.22) }, [0, Y + 0.08, z]); [['cityA', -1.35, -1.8], ['cityB', 1.35, -2.8], ['pupil', -1.5, -5.4]].forEach(([w, x, d], k) => A(w, { expr: 'smile', ...go(k, 1.4), headTilt: tilt(f, 4, 0.2, k) }, [x, 0, z + d])); break; }
    case 'planet': [['friend', 0], ['aya', 58], ['ali', -58], ['olga', 118], ['sam', -118], ['mina', 178]].forEach(([w, d], k) => { const a = (d + 21 - (f - 1053) * 0.16) * Math.PI / 180, r = Math.sqrt(2.6 * 2.6 - 1.75 * 1.75) + 0.05; A(w, { expr: k % 2 ? 'beam' : 'grin', ...legs(k, 1.7), L: { a: 'wave', b: 'up', t: osc(0.3, k) }, ...cane(k, 26), headTilt: tilt(f, 5, 0.3, k) }, [Math.sin(a) * r, Math.cos(a) * r, 1.95], { roll: -a, s: 0.98, blob: false }); }); break;
    case 'free': { const z = freeZ(f); A('sam', { expr: 'beam', ...legs(0, 1.45), L: { a: 'wave', b: 'up', t: osc(0.3) }, R: 'hang', headTilt: tilt(f, 5, 0.25) }, [0.46, Y, z]); A('olga', { expr: 'smile', ...legs(1, 1.45), L: 'hang', ...cane(1, 22), headTilt: tilt(f, 5, 0.24, 1) }, [-0.72, 0, z + 0.25]); A('ali', { expr: 'grin', ...legs(2, 1.45), L: 'wave', ...cane(2, 22), headTilt: tilt(f, 5, 0.26, 2) }, [-0.12, Y, z - 1.9]); A('friend', { expr: 'beam', ...legs(3, 1.45), L: 'thumb', ...cane(0.5, 22), headTilt: tilt(f, 5, 0.2, 3) }, [1.2, 0, z - 3.2]); break; }
    case 'solo': A('mina', { expr: f < 1175 ? 'smile' : 'laugh', ...legs(0, 1.5), L: f < 1172 ? 'hang' : { a: 'wave', b: 'up', t: osc(0.35) }, ...cane(0, 30), headTilt: tilt(f, 6, 0.24) }, [1.08, Y + 0.08, soloZ(f)]); A('cityA', { expr: 'smile', L: 'hang', R: 'hold', headTilt: tilt(f, 4, 0.2) }, [-0.1, 0, -2.4]); break;
    case 'end': { const u = f >= 1207; A('miyake', { expr: f < 1214 ? 'grin' : 'wink', L: u ? 'holdUp' : 'hip', R: u ? 'holdUp' : 'thumb', headTilt: tilt(f, 5, 0.3) }, [-0.45, Y, 5.6]); A('friend', { expr: 'laugh', L: f < 1210 ? { a: 'wave', b: 'up', t: osc(0.4) } : 'hip', ...cane(0, 6), headTilt: tilt(f, 6, 0.35) }, [0.52, 0.05 * bob(), 5.6], { g0: 0.03 }); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
let FXF = 0; const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0] + OX[shotAt(FXF).set], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { FXF = f; const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };

  if (S.id === 'hook') { burst(15, 0, -0.35, 3.6, 1.1, 9); for (const s of [-1, 1]) { puff(15, s * 0.7, 3.4, 0.9, 15); puff(17, s * 1.0, 3.0, 0.8, 15); } }
  if (S.id === 'asphalt') for (let i = 0; i < 7; i++) puff(121 + i * 1.6 | 0, (i % 2 ? 0.4 : -0.4), 3 - i, 0.9);
  if (S.id === 'lay') for (let i = 0; i < 15; i++) puff(147 + Math.round(i * 2.5), i % 2 ? 0.65 : -0.65, -4 + i * 1.0, 0.6, 12);
  if (S.id === 'officials') for (const a of [228, 242, 256]) burst(a, 0.42, 0.8, -0.5, 0.45, 8);
  if (S.id === 'suitcase' || S.id === 'wheels') for (let a = S.a; a < S.b; a += 5) { puff(a, (a % 2 ? 0.4 : -0.45), bagZ(a) - 0.2, 0.42, 10); if (S.id === 'wheels') burst(a + 2, a % 2 ? 0.24 : -0.2, -0.02, bagZ(f) + 0.2, 0.26, 5); }
  if (S.id === 'complain') { burst(400, 0.5, 0.2, 6.6, 1.0, 9); puff(400, 0.8, 6.7, 0.9); }
  if (S.id === 'friend') { for (let i = 0; i < 5; i++) puff(620 + i * 3, -1.2 + i * 0.6, 1.6, 0.9, 13); }
  if (S.id === 'invent') { burst(690, 0, 0.75, 1.9, 0.6, 8); burst(697, 0, 0.75, 1.9, 0.6, 8); burst(703, -0.05, 1.75, 0.9, 1.0, 10); }
  if (S.id === 'cross') for (let i = 0; i < 6; i++) puff(870 + i * 5, -1 + (i * 0.7) % 2, 1.8, 0.8, 13);
  if (S.id === 'end') burst(1207, -0.42, 0.2, 6.2, 0.9, 9);
  return out; };
