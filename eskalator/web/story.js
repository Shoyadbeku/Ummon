// "Eskalator cho'tkalari": why escalators have black brushes. 40.97 s, 1230 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1230;
export const SHOTS = [
  { id: 'open', a: 0, b: 49 }, { id: 'sides', a: 50, b: 108 }, { id: 'brush', a: 109, b: 150 }, { id: 'order', a: 151, b: 178 }, { id: 'laugh', a: 179, b: 226 }, { id: 'think', a: 227, b: 288 },
  { id: 'free', a: 289, b: 342 }, { id: 'wipe', a: 343, b: 394, set: 'macro' }, { id: 'owners', a: 395, b: 466, set: 'shop' }, { id: 'why', a: 467, b: 534 }, { id: 'lekin', a: 535, b: 573 }, { id: 'notshoe', a: 574, b: 621, set: 'studio' },
  { id: 'save', a: 622, b: 711, set: 'studio' }, { id: 'gapA', a: 712, b: 803, set: 'macro' }, { id: 'gapB', a: 804, b: 849, set: 'macro' }, { id: 'lace', a: 850, b: 900, set: 'macro' }, { id: 'dress', a: 901, b: 957 }, { id: 'mech', a: 958, b: 1023, set: 'mech' },
  { id: 'touch', a: 1024, b: 1098, set: 'macro' }, { id: 'jump', a: 1099, b: 1156 }, { id: 'safe', a: 1157, b: 1196 }, { id: 'end', a: 1197, b: 1229, flip: 1 } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- the escalator: d = distance along the floor from the bottom, H(d) = height of the step there ----------
export const esc = { hw: 0.7, sd: 0.4, D: 9.2, n: 23, m: 0.5774 }, V = 0.042;
const knee = (d, a, b) => (d < a ? 0 : d < b ? (d - a) ** 2 / (2 * (b - a)) : (b - a) / 2 + d - b);
export const H = (d) => esc.m * (knee(d, 0.8, 1.4) - knee(d, 7.728, 8.328));
export const rideD = (d0, fa, f) => (Math.round(d0 / esc.sd - fa * V) + f * V) * esc.sd;            // going up
const downD = (d0, fa, f) => (Math.round(d0 / esc.sd + fa * V) - f * V) * esc.sd;                   // the other escalator, going down

const BASE = { az: 118, el: 56, sky: '#e6e4ff', ground: '#b08a9a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#ffe8f0', fogNear: 24, fogFar: 90,
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.flip ? { az: -62 } : {}),
  ...(S.set === 'macro' ? { shadowExt: 5, az: 150, el: 58, fogNear: 100, fogFar: 300 } : {}), ...(['gapB', 'lace'].includes(S.id) ? { sky: '#d8c4f0', hemi: 1.3, sunI: 1.5, vig: 0.62, gain: '#ffeae6' } : {}),
  ...(S.id === 'dress' ? { gain: '#fff0ea', vig: 0.56 } : {}), ...(S.id === 'lekin' ? { vig: 0.62 } : {}), ...(S.set === 'shop' ? { shadowExt: 6 } : {}),
  ...(S.set === 'studio' ? { shadowExt: 5, fogNear: 100, fogFar: 300, vig: 0.4 } : {}), ...(S.set === 'mech' ? { sky: '#b0a0ff', ground: '#a04a3a', hemi: 1.25, sun: '#ffd9a0', sunI: 2.1, el: 48, az: 70, shadowExt: 5, bloom: 0.9, vig: 0.6, fogNear: 100, fogFar: 300 } : {}) });

const RIDE = { open: [1.2, 0], think: [2.4, 227], wipe: [3.2, 343], gapA: [1.6, 712], gapB: [3.2, 804], lace: [3.2, 850], dress: [2.0, 901], touch: [3.2, 1024], jump: [2.0, 1099], brush: [1.0, 109] };
const FOLLOW = new Set(['think', 'wipe', 'gapB', 'lace', 'dress', 'touch', 'jump']);
const rideAt = (id, f) => { const r = RIDE[id]; if (!r) return { d: 0, y: 0 }; const d = rideD(r[0], r[1], f); return { d, y: H(d) }; };
// shoes in the close-ups: [x, y, z, turn, pitch, roll] in escalator units
export const worldAt = (f) => { const S = shotAt(f), R = rideAt(S.id, f), W = { ride: R }, { d, y } = R, id = S.id;
  if (id === 'wipe') { const q = f * 0.62, x = 0.50 + 0.035 * Math.sin(q), z = -d + 0.05 * Math.cos(q * 0.5); W.dr = [[x, y + 0.03 + 0.02 * Math.sin(q * 0.5), z, 1.05, 0.06 * Math.sin(q), -0.12], [-0.1, y, -d + 0.02, 0.35]]; W.foot = [x + 0.145, y, z + 0.09]; }
  if (id === 'gapA') { W.sn = [0, 1].map((i) => { const dd = d; return [-0.28 + i * 0.27, H(dd), -dd + 0.01, Math.PI + (i ? -0.12 : 0.12)]; }); }
  if (id === 'lace' || id === 'gapB') { const t = f - 881, pull = id === 'lace' ? smooth((f - 881) / 6) : 0, jerk = t > 0 ? 0.018 * Math.sin(t * 1.9) * Math.exp(-t * 0.02) : 0, x = 0.42 + 0.06 * pull + jerk, r = 0.55 + 0.25 * pull; if (id === 'lace') { W.sn = [[x, y, -d - 0.01, r, 0.10 * pull, -0.08 * pull], [0.02, y, -d + 0.0, 0.1]];
      const k = [x - 0.0, y + 0.142, -d + 0.02], drop = smooth((f - 852) / 14), gx = 0.742, inn = smooth((f - 866) / 12), sw = 0.03 * Math.sin(f * 0.3) * (1 - pull), zz = -d + 0.13; 
      W.lace = [k, [lerp(x + 0.09, x + 0.12, pull), y + lerp(0.2, 0.15, pull) - 0.03 * drop, -d + 0.07], [lerp(0.6, 0.66, inn) + sw, y + lerp(lerp(0.24, 0.05, drop), 0.075, pull), zz - 0.02], [lerp(0.655, gx, Math.max(inn, drop * 0.7)), y + lerp(lerp(0.2, 0.02, drop), 0.0, inn), zz], [gx, y - lerp(-0.05, 0.12, inn), zz + 0.01], [gx, y - lerp(0.0, 0.62, inn), zz]];
      W.lace2 = [k, [x - 0.06, y + 0.15, -d + 0.08], [x - 0.12, y + 0.07 + sw * 0.4, -d + 0.13], [x - 0.13, y + 0.02, -d + 0.18]]; } }
  if (id === 'touch') { const a = smooth((f - 1030) / 20), hit = f >= 1052, b = smooth((f - 1086) / 9), tick = hit && f < 1086 ? 0.012 * Math.sin(f * 1.4) : 0, x = lerp(lerp(0.18, 0.5, a), 0.02, b) + tick, z = -d + 0.0, yy = y + 0.05 * Math.sin(Math.PI * clamp((f - 1086) / 9)); W.sn = [[x, yy, z, lerp(1.0, 0.75, a), 0, tick * 3], [lerp(-0.18, -0.3, b), y, -d + 0.01, 0.2]]; W.foot = [x + 0.145, y, z + 0.1]; W.lace2 = null; }
  return W; };

const CAMS = {
  open: [ { f: 0, pos: [-0.25, 1.25, 0.95], look: [0.24, 0.98, -1.2], fov: 56, roll: -9 }, { f: 13, pos: [-0.2, 1.3, 1.15], look: [0.26, 1.05, -1.3], fov: 56, roll: -5 }, { f: 49, pos: [1.0, 2.0, 7.4], look: [0.9, 2.5, -3], fov: 57, roll: 1 } ],
  sides: [ { f: 50, pos: [0.5, 1.15, 5.2], look: [0, 1.35, 0], fov: 50, roll: 4 }, { f: 108, pos: [-0.2, 1.5, 4.5], look: [0, 1.4, 0], fov: 50, roll: -2 } ],
  brush: [ { f: 109, pos: [0.0, 1.0, 1.7], look: [0, 1.25, -2.2], fov: 60, roll: -4 }, { f: 150, pos: [0.05, 1.9, 0.0], look: [0, 1.9, -4.2], fov: 60, roll: 3 } ],
  order: [ { f: 151, pos: [-0.6, 1.2, 5.6], look: [0.05, 1.3, 1], fov: 48, roll: -3 }, { f: 178, pos: [-0.1, 1.4, 5.0], look: [0.05, 1.3, 1], fov: 48, roll: 2 } ],
  laugh: [ { f: 179, pos: [0.35, 1.25, 1.6], look: [0.05, 1.75, -2.4], fov: 58, roll: 4 }, { f: 226, pos: [-0.15, 1.6, 1.5], look: [0.05, 2.1, -2.8], fov: 57, roll: -2 } ],
  think: [ { f: 227, pos: [-0.5, 1.1, 3.0], look: [0.18, 1.35, 0], fov: 52, roll: -3 }, { f: 288, pos: [0.2, 1.35, 3.0], look: [0.2, 1.42, 0], fov: 53, roll: 2 } ],
  free: [ { f: 289, pos: [0.4, 0.95, 5.5], look: [0, 1.5, 0.6], fov: 53, roll: 3 }, { f: 342, pos: [-0.25, 1.3, 5.1], look: [0, 1.45, 0.6], fov: 53, roll: -2 } ],
  wipe: [ { f: 343, pos: [0.22, 0.62, 0.72], look: [0.53, 0.06, 0.0], fov: 47, roll: -4 }, { f: 394, pos: [0.32, 0.54, 0.62], look: [0.56, 0.07, 0.02], fov: 44, roll: 3 } ],
  owners: [ { f: 395, pos: [-0.5, 1.4, 4.7], look: [0, 1.4, 0], fov: 50, roll: -3 }, { f: 430, pos: [0.0, 1.5, 4.2], look: [0, 1.4, 0], fov: 50, roll: 0 }, { f: 466, pos: [0.35, 1.6, 4.6], look: [0, 1.45, 0], fov: 52, roll: 3 } ],
  why: [ { f: 467, pos: [0.45, 1.15, 6.4], look: [0, 1.4, 0], fov: 49, roll: 3 }, { f: 534, pos: [-0.25, 1.4, 5.9], look: [0, 1.4, 0], fov: 49, roll: -2 } ],
  lekin: [ { f: 535, pos: [0.3, 1.45, 4.6], look: [0, 1.4, 1], fov: 46, roll: 5 }, { f: 548, pos: [0.05, 1.5, 3.6], look: [0, 1.42, 1], fov: 43, roll: 0 }, { f: 573, pos: [-0.05, 1.5, 3.35], look: [0, 1.42, 1], fov: 43, roll: -2 } ],
  notshoe: [ { f: 574, pos: [299.2, 1.9, 5.0], look: [300, 1.1, 0], fov: 46, roll: -4 }, { f: 604, pos: [300.1, 2.0, 4.9], look: [300, 1.15, 0], fov: 46, roll: 0 }, { f: 621, pos: [300.2, 1.9, 5.2], look: [300, 1.2, 0], fov: 47, roll: 2 } ],
  save: [ { f: 622, pos: [300.5, 1.15, 3.4], look: [300, 0.95, 0], fov: 50, roll: 3 }, { f: 652, pos: [300.1, 1.2, 3.9], look: [300, 1.0, 0], fov: 52, roll: 0 }, { f: 711, pos: [299.7, 1.6, 5.6], look: [300, 1.5, 0], fov: 50, roll: -3 } ],
  gapA: [ { f: 712, pos: [-0.35, 1.0, 0.7], look: [0.25, 0.5, -2.3], fov: 52, roll: -4 }, { f: 760, pos: [-0.25, 1.05, 0.0], look: [0.35, 0.75, -2.6], fov: 50, roll: 0 }, { f: 803, pos: [-0.05, 1.15, -0.75], look: [0.62, 0.95, -2.75], fov: 46, roll: 3 } ],
  gapB: [ { f: 804, pos: [0.45, 0.62, 0.72], look: [0.66, 0.0, -0.05], fov: 44, roll: -3 }, { f: 849, pos: [0.68, 0.36, 0.42], look: [0.735, -0.02, 0.0], fov: 38, roll: 3 } ],
  lace: [ { f: 850, pos: [0.3, 0.6, 0.82], look: [0.58, 0.06, 0.05], fov: 46, roll: 3 }, { f: 880, pos: [0.46, 0.56, 0.72], look: [0.63, 0.04, 0.08], fov: 43, roll: 0 }, { f: 900, pos: [0.52, 0.54, 0.66], look: [0.65, 0.03, 0.08], fov: 41, roll: -4 } ],
  dress: [ { f: 901, pos: [-0.5, 1.35, 3.0], look: [0.12, 1.1, 0], fov: 50, roll: -3 }, { f: 930, pos: [-0.35, 1.2, 2.7], look: [0.2, 0.95, 0], fov: 50, roll: 0 }, { f: 957, pos: [-0.3, 1.0, 2.35], look: [0.25, 0.8, 0], fov: 50, roll: 5 } ],
  mech: [ { f: 958, pos: [400.7, 1.6, 5.2], look: [400.4, 1.5, 0], fov: 50, roll: -5 }, { f: 990, pos: [400.3, 0.6, 5.0], look: [400.2, 0.75, 0], fov: 52, roll: 0 }, { f: 1023, pos: [399.9, 0.3, 4.3], look: [400.1, 0.4, 0], fov: 50, roll: 5 } ],
  touch: [ { f: 1024, pos: [0.1, 0.62, 0.9], look: [0.4, 0.07, 0.0], fov: 48, roll: 3 }, { f: 1056, pos: [0.32, 0.54, 0.7], look: [0.55, 0.07, 0.03], fov: 45, roll: -2 }, { f: 1084, pos: [0.34, 0.54, 0.68], look: [0.54, 0.07, 0.03], fov: 45, roll: -2 }, { f: 1098, pos: [0.15, 0.64, 0.92], look: [0.32, 0.07, 0.0], fov: 50, roll: 1 } ],
  jump: [ { f: 1099, pos: [-0.4, 1.35, 3.1], look: [0.1, 0.95, 0], fov: 50, roll: -4 }, { f: 1156, pos: [0.15, 1.6, 2.9], look: [0, 0.95, 0], fov: 49, roll: 2 } ],
  safe: [ { f: 1157, pos: [0.4, 2.9, 2.6], look: [0, 1.6, -3], fov: 58, roll: 3 }, { f: 1196, pos: [-0.1, 3.8, 1.7], look: [0, 1.75, -3.6], fov: 60, roll: -2 } ],
  end: [ { f: 1197, pos: [0.5, 5.3, -13.4], look: [0.05, 5.0, -9.4], fov: 52, roll: -3 }, { f: 1229, pos: [-0.15, 5.6, -13.0], look: [0.05, 5.05, -9.4], fov: 50, roll: 2 } ] };
const FOCUS = { open: [0.35, 1, -1.4], sides: [0, 1, 0.6], brush: [0, 1, -2.4], order: [0, 1, 1.2], laugh: [0, 1.4, -1.8], free: [0, 1.2, 1.4], owners: [100, 1.2, 0.6], why: [0, 1.2, 1.2], lekin: [0, 1.4, 1], notshoe: [300, 1, 0.4], save: [300, 1, 0.1], mech: [400, 0.6, 0.5], safe: [0, 1.6, -2.4], end: [0, 5, -10] };
const KICKS = [{ f: 4, a: 0.03 }, { f: 611, a: 0.05 }, { f: 665, a: 0.03 }, { f: 881, a: 0.03 }, { f: 935, a: 0.03 }, { f: 973, a: 0.03 }, { f: 1122, a: 0.03 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



const shiftCam = (id, c, f) => { const S = shotAt(f), R = rideAt(id, FOLLOW.has(id) ? f : RIDE[id]?.[1] ?? f);
  if (S.set === 'macro') { const y0 = FOLLOW.has(id) ? R.y : 0, z0 = FOLLOW.has(id) ? -R.d : 0, t = (p) => [200 + 4 * p[0], 4 * (p[1] + y0), 4 * (p[2] + z0)]; return { ...c, pos: t(c.pos), look: t(c.look) }; }
  if (S.set === 'shop') return { ...c, pos: [c.pos[0] + 100, c.pos[1], c.pos[2]], look: [c.look[0] + 100, c.look[1], c.look[2]] };
  if (!FOLLOW.has(id)) return c; const t = (p) => [p[0], p[1] + R.y, p[2] - R.d]; return { ...c, pos: t(c.pos), look: t(c.look) }; };
const memo = {};
export const camAt = (f) => { if (memo[f]) return memo[f]; const S = shotAt(f), c = shiftCam(S.id, keyed(CAMS[S.id], f), f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  let F = FOCUS[S.id]; if (!F) { const R = rideAt(S.id, f); F = S.set === 'macro' ? [200 + 4 * 0.45, 4 * R.y, -4 * R.d] : [0.1, R.y + 1, -R.d]; }
  c.F = F; c.shadowAt = S.set === 'macro' ? F : [F[0], S.id === 'end' ? 4 : 0, F[2]]; return (memo[f] = c); };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.set === 'macro' ? 5 : S.set ? 6 : S.id === 'open' ? 6 : 12, near: 0.12 }; };
const CAST = {
  eldor: { outfit: 'engineer', hat: 'hardhat', hatCol: '#ffd21e', glasses: 'round', beard: '#d8702e' },
  ustaA: { outfit: 'overalls', top: '#fff4dc', pants: '#ff7a1f', hat: 'beanie', hatCol: '#20b5c8' }, ustaB: { outfit: 'overalls', top: '#d8f4ff', pants: '#ff7a1f', hat: 'hardhat', hatCol: '#ff8a3a' },
  timur: { outfit: 'hoodie', top: '#ffcf1e', hairStyle: 'headphones', hair: '#3a241a', hatCol: '#20c0e8', shoes: '#ff3f5a' },
  madina: { outfit: 'atlas', hairStyle: 'long', hair: '#2a1d24' }, buvi: { outfit: 'cardigan', top: '#a78bfa', hairStyle: 'granny', glasses: 'round' },
  hoji: { outfit: 'suit', top: '#2f8f78', shirt: '#fff4dc', hat: 'doppi', moustache: '#e9e9f0' }, jan: { outfit: 'striped', stripe: '#3f5bd8', hairStyle: 'beret', hair: '#c8642a', hatCol: '#e8402e' },
  pank: { outfit: 'tee', top: '#33303f', pants: '#c23b8a', hairStyle: 'mohawk', hair: '#4fe06a' }, bola: { kid: true, outfit: 'striped', stripe: '#ff8a1f', hat: 'cap', hatCol: '#8a4fe0', pants: '#20a5b0' },
  gent: { outfit: 'trench', top: '#c98f4e', hat: 'fedora', hatCol: '#7a4a34', band: '#ffcf2e', moustache: '#3a241a', shoes: '#a34a22' },
  egaA: { outfit: 'suit', top: '#ff4f8a', shirt: '#fff4dc', hairStyle: 'bun', hair: '#e08a2a', glasses: 'round' }, egaB: { outfit: 'suit', top: '#3f5bd8', tie: '#ffcf2e', hairStyle: 'spiky', hair: '#8f95a8', moustache: '#6f7488' }, egaC: { outfit: 'apron', top: '#35c0a0', hairStyle: 'curly', hair: '#7a3d20' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25;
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
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? pos[1], ...extra }); };
  const skirt = (pull = 0, px, py) => { const sw = r1(8 * Math.sin(f * 0.18)); return { pk: 'sk' + sw + r1(pull * 10) + px, post: (g) => T.longSkirt(g, sw, pull, px, py) }; };
  const up = (who, d0, x, opts, extra = {}) => { const d = rideD(d0, S.a, f); if (d < 0.1 || d > esc.D - 0.1) return; A(who, opts, [x, H(d) + (extra.dy || 0), -d], { g0: H(d), ...extra }); };
  const down = (who, d0, x, opts, extra = {}) => { const d = downD(d0, S.a, f); if (d < 0.1 || d > esc.D - 0.1) return; A(who, opts, [2.2 + x, H(d), -d], { g0: H(d), ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  // people far up / on the other escalator, so the mall always lives
  const crowd = (o = {}) => { if (!o.noUp) { up('jan', 5.6, -0.2, { expr: 'smile', R: 'hold', propR: 'shopbagB', headTilt: tilt(f, 4, 0.2) }); up('hoji', 7.2, 0.15, { expr: 'smugsmile', L: 'hip' }); } down('buvi', o.b ?? 4.4, 0.1, { expr: 'smile', L: 'hold', propL: 'shopbag', headTilt: tilt(f, 4, 0.2, 1) }); down('pank', (o.b ?? 4.4) + 2.4, -0.2, { expr: 'smirk', R: 'holdUp', headTilt: tilt(f, 6, 0.4) }); };
  switch (S.id) {
    case 'open': { const j = r1(4 * Math.sin(f * 1.9)); up('timur', 1.2, 0.2, { expr: f < 30 ? 'panic' : 'pain', L: { a: 'up', b: 'wave', t: osc(0.9) }, R: { a: 'wave', b: 'up', t: osc(0.9, 2) }, look: 0.8, headTilt: r1(-9 + j) }, { roll: 0.13 + 0.03 * Math.sin(f * 1.1) });
      up('madina', 3.6, -0.15, { expr: 'shock', L: 'mouth', R: 'wave', headTilt: tilt(f, 5, 0.4) }, skirt()); up('jan', 5.6, 0.1, { expr: 'smile', R: 'hold', propR: 'shopbagB' }); up('hoji', 7.2, -0.1, { expr: 'smugsmile', L: 'hip' }); down('buvi', 2.4, 0.05, { expr: 'shock', L: 'hold', propL: 'shopbag', R: 'mouth' }); down('bola', 4.0, 0.1, { expr: 'grin', R: 'holdUp', propR: 'balloon' }); down('pank', 6.0, -0.1, { expr: 'smirk', L: 'hip' }); break; }
    case 'sides': { crowd({ b: 5.2 }); A('eldor', { expr: f < 74 ? 'think' : 'stern', L: f < 58 ? 'hip' : { a: 'point', b: 'thumb', t: r1(0.25 + 0.25 * Math.sin(f * 0.5)) }, R: f < 65 ? 'chin' : { a: 'point', b: 'thumb', t: r1(0.25 + 0.25 * Math.sin(f * 0.5 + 1)) }, look: r1(Math.sin((f - 50) * 0.16)), headTilt: tilt(f, 6, 0.16), talk: talk(f, 74, 104) }, [0, 0, 1.0]); break; }
    case 'brush': { [['ustaA', 5.2, -0.3], ['ustaB', 5.2, 0.32]].forEach(([w, d, x], k) => up(w, d, x, { expr: 'chomp', ...(k ? { R: { a: 'point', b: 'holdUp', t: osc(0.9) }, propR: 'drill', L: 'hip' } : { L: { a: 'point', b: 'holdUp', t: osc(0.9, 1.5) }, propL: 'drill', R: 'hip' }), headTilt: tilt(f, 5, 0.5, k) })); break; }
    case 'order': { crowd(); A('eldor', { expr: 'chomp', L: 'point', R: { a: 'holdUp', b: 'mouth', t: 0.35 }, propR: 'megaphone', headTilt: tilt(f, 6, 0.4), talk: talk(f, 152, 176) }, [-0.5, 0, 1.4]); A('ustaA', { expr: 'beam', L: 'hip', R: 'up', headTilt: 5 }, [0.42, 0.06 * bob(), 0.75]); A('ustaB', { expr: 'beam', R: 'up', L: 'hold', propL: 'brush' }, [1.0, 0.06 * bob(2), 0.3]); break; }
    case 'laugh': { up('hoji', 1.6, 0.3, { expr: 'laugh', ...mo('Laughing', f - 160, { legs: false, amp: 1.3 }), L: 'hold', R: 'point', headTilt: tilt(f, 9, 0.55) }, { dy: 0.03 * bob() }); up('jan', 2.8, -0.28, { expr: 'laugh', L: 'point', R: 'hold', propR: 'shopbagB', headTilt: tilt(f, 9, 0.6, 1) }, { dy: 0.05 * bob(1) }); up('pank', 4.0, 0.25, { expr: 'laugh', R: 'point', L: 'up', headTilt: tilt(f, 9, 0.5, 2) }, { dy: 0.05 * bob(2) }); up('bola', 5.2, -0.2, { expr: 'laugh', L: 'up', R: 'holdUp', propR: 'balloon' }); down('buvi', 4.0, 0, { expr: 'laugh', L: 'mouth', R: 'point', headTilt: tilt(f, 7, 0.5) }); break; }
    case 'think': { up('gent', 2.4, 0.0, { expr: f < 256 ? 'think' : 'grin', L: f < 256 ? 'hip' : 'thumb', R: f < 262 ? 'chin' : 'point', look: f < 256 ? 0.9 : tilt(f, 1, 0.2), headTilt: tilt(f, 7, 0.16) }); up('buvi', 4.8, -0.25, { expr: 'smile', L: 'hold', propL: 'shopbag' }); down('madina', 6.0, 0, { expr: 'smile', L: 'hip' }, skirt()); break; }
    case 'free': { A('gent', { expr: 'beam', R: { a: 'wave', b: 'thumb', t: r1(0.2 + 0.2 * Math.sin(f * 0.4)) }, propR: 'giftbrush', L: { a: 'wave', b: 'up', t: osc(0.45) }, headTilt: tilt(f, 6, 0.35) }, [0, 0.1 * bob(), 1.3], { g0: 0, cy: 990 }); A('jan', { expr: 'laugh', L: 'up', R: 'point', headTilt: tilt(f, 7, 0.4, 1) }, [-0.82, 0.12 * bob(1), 0.7], { g0: 0 }); A('pank', { expr: 'laugh', L: 'point', R: 'up', headTilt: tilt(f, 7, 0.42, 2) }, [0.86, 0.12 * bob(2), 0.6], { g0: 0 }); up('buvi', 1.6, -0.05, { expr: 'beam', L: 'up', R: 'up' }); up('hoji', 2.8, 0.1, { expr: 'proud', L: 'up', R: 'wave' }); down('bola', 3.6, 0, { expr: 'grin', L: 'up', R: 'holdUp', propR: 'balloon' }); break; }
    case 'owners': { const h = f > 430; A('egaA', { expr: h ? 'panic' : 'think', ...(h ? flap(f) : { L: 'hip', R: 'chin' }), look: 0.7, headTilt: tilt(f, 7, h ? 0.5 : 0.2) }, [99.35, 0, -0.35]); A('egaB', { expr: h ? 'shock' : 'stern', ...(h ? { L: 'up', R: 'up' } : { L: 'point', R: 'hip' }), look: -0.7, talk: h ? 0 : talk(f, 398, 428), headTilt: tilt(f, 7, h ? 0.45 : 0.25, 2) }, [100.66, 0, -0.3]); break; }
    case 'why': { crowd({ b: 6.4 }); A('egaA', { expr: f < 497 ? 'think' : 'nervous', ...mo('Shrugging', (f - 467) * 1.0, { legs: false }), look: 0.8, headTilt: tilt(f, 9, 0.18) }, [-0.78, 0, 1.2]); A('egaB', { expr: f < 497 ? 'stern' : 'shock', ...(f < 497 ? { L: 'hip', R: 'chin' } : mo('Shrugging', (f - 497) * 1.2, { legs: false })), look: -0.6, headTilt: tilt(f, 9, 0.2, 2) }, [0.78, 0, 1.3]); A('egaC', { expr: 'think', L: 'hold', R: 'holdUp', propR: 'brush', look: 0.8, headTilt: tilt(f, 8, 0.22, 1), talk: 0 }, [0, 0, 0.75]); break; }
    case 'lekin': { crowd(); A('eldor', { expr: f < 556 ? 'stern' : 'sly', L: 'hip', R: f < 556 ? 'up' : 'holdUp', propR: f < 556 ? null : 'brush', headTilt: tilt(f, 5, 0.3), talk: talk(f, 536, 572) }, [0, 0, 1.0]); break; }
    case 'save': { const h = f > 644; A('timur', { expr: f < 640 ? 'shock' : f < 668 ? 'grin' : 'laugh', L: f < 668 ? 'hang' : { a: 'up', b: 'wave', t: osc(0.4) }, R: f < 640 ? 'hang' : f < 668 ? 'point' : { a: 'up', b: 'wave', t: osc(0.4, 1.4) }, look: 0, headTilt: tilt(f, 5, 0.22) }, [300, 0.36, 0.0]); break; }
    case 'dress': { const h = f > 934, p = smooth(ramp(f, 921, 935)); up('madina', 2.0, 0.08, { expr: f < 922 ? 'smile' : h ? 'panic' : 'shock', L: h ? 'up' : 'hold', R: h ? { a: 'wave', b: 'up', t: osc(1.0) } : 'hang', propL: h ? null : 'shopbag', look: 0.8, headTilt: r1(h ? 8 + 5 * Math.sin(f * 1.2) : 3) }, { ...skirt(p * (1 + (h ? 0.06 * Math.sin(f * 1.6) : 0)), 262, 62), roll: h ? -0.10 + 0.02 * Math.sin(f * 1.3) : 0 }); up('hoji', 4.0, -0.3, { expr: h ? 'shock' : 'smile', L: h ? 'up' : 'hip', R: h ? 'mouth' : 'hang' }); down('jan', 5.6, 0, { expr: h ? 'shock' : 'smile', L: h ? 'mouth' : 'hip' }); break; }
    case 'jump': { const t = smooth(ramp(f, 1106, 1120)), x = lerp(0.4, 0, t), hop = 0.32 * Math.sin(Math.PI * ramp(f, 1106, 1120)), land = f >= 1120 ? 0.1 * Math.exp(-(f - 1120) * 0.25) * Math.cos((f - 1120) * 0.9) : 0; up('timur', 2.0, x, { expr: f < 1122 ? 'shock' : f < 1136 ? 'smile' : 'laugh', ...(f < 1122 ? { L: 'up', R: 'wave' } : { L: 'thumb', R: 'hip' }), look: f < 1122 ? 0.9 : 0, headTilt: tilt(f, 6, 0.3), squash: r1(land * 100) / 100 }, { dy: hop, roll: 0.16 * Math.sin(Math.PI * ramp(f, 1104, 1120)) }); up('jan', 4.4, 0.0, { expr: 'smile', R: 'hold', propR: 'shopbagB' }); down('buvi', 6.0, 0, { expr: 'smile', L: 'hold', propL: 'shopbag' }); break; }
    case 'safe': { up('timur', 0.8, 0, { expr: 'laugh', L: 'thumb', R: 'hip', headTilt: tilt(f, 6, 0.3) }); up('madina', 2.8, 0, { expr: 'smile', L: 'hold', R: 'wave', headTilt: tilt(f, 5, 0.3, 1) }, skirt()); up('gent', 4.8, 0, { expr: 'beam', L: 'wave', R: 'hip', headTilt: tilt(f, 5, 0.3, 2) }); up('buvi', 6.8, 0, { expr: 'smile', R: 'wave', L: 'hold', propL: 'shopbag' }); down('bola', 4.4, 0, { expr: 'grin', L: 'up', R: 'holdUp', propR: 'balloon' }); down('pank', 6.0, 0, { expr: 'smirk', L: 'up' }); break; }
    case 'end': { A('eldor', { expr: f < 1210 ? 'proud' : 'wink', L: 'hip', R: f < 1204 ? { a: 'hip', b: 'thumb', t: r1(smooth(ramp(f, 1197, 1204))) } : 'thumb', headTilt: tilt(f, 6, 0.25) }, [0.33, 4.0, -10.2]); up('timur', 7.2, -0.3, { expr: 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 6, 0.4) }); up('madina', 5.2, -0.1, { expr: 'smile', L: 'wave' }, skirt()); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1] - 1.069 * s, z: pos[2], s, blob: false, shadow: false, order: 5, ...extra }); // pos = centre of the card
export const fxAt = (f, T) => { const S = shotAt(f), out = [], W = worldAt(f), R = W.ride;
  const M = (x, y, z) => [200 + 4 * x, 4 * (R.y + y), 4 * (z - R.d)];
  const puff = (a, x, z, s = 1, n = 16, y = 0.2) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(90, 320); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + c + t, (p) => { p.g.translate(50, 250); T.fxBurst(p, t, c, 12, 60, 240); }, [x, y, z], s)); };
  const spark = (a, n, x, y, z, s) => { if (f < a || f >= a + n) return; const t = (f - a) / n, k = q2(Math.sin(Math.PI * t)), r = q2(t * 1.2); out.push(FX('sp' + k + r, (p) => { const g = p.g; g.translate(300, 500); g.rotate(r); T.drawProp(g, 'spark', 0, 0, 0.1 + 4.5 * k); }, [x, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 1.15) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.05 * Math.sin(f * 0.25)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 450); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-150, 10, 105], [-70, -105, 120], [80, -110, 125], [160, 0, 105], [70, 100, 120], [-70, 105, 115]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 180, 130, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-110, 262, 28], [-150, 322, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, -25, k); }, [x, y, z], s)); };
  if (S.id === 'open') { const d = rideD(1.2, 0, f); for (let i = 0; i < 6; i++) burst(-3 + i * 9, 0.7, H(d) + 0.12, -d + 0.25, 0.42, 9, i % 2 ? '#ff7a2a' : '#ffe45c'); }
  if (S.id === 'brush') for (let k = 0; k < 9; k++) for (const s of [-1, 1]) { const d = 0.5 + k * 1.01, a = 118 + k * 4 + (s > 0 ? 2 : 0); burst(a, s * 0.66, H(d) + 0.2, -d + 0.1, 0.45, 9); }
  if (S.id === 'think') { const d = rideD(2.4, 227, f); bubble(240, 288, 0.46, H(d) + 2.05, -d + 0.15, 0.56, 'shoebrush'); }
  if (S.id === 'free') burst(290, 0.4, 1.5, 1.4, 0.9, 10);
  if (S.id === 'wipe') { [[366, 0.56, 0.17, 0.16], [373, 0.44, 0.2, 0.05], [380, 0.6, 0.12, 0.2], [385, 0.5, 0.22, 0.1]].forEach(([a, x, y, z]) => spark(a, 13, ...M(x, y, z), 0.5)); for (let i = 0; i < 6; i++) puff(347 + i * 6, ...[M(0.6, 0, 0.14)[0], M(0, 0, 0.14)[2]], 0.5, 10, M(0, 0.08, 0)[1]); }
  if (S.id === 'notshoe') { burst(611, 300, 1.35, 1.0, 1.9, 6, '#ffffff'); }
  if (S.id === 'save') { burst(649, 299.3, 0.62, 0.5, 0.9); burst(654, 300.7, 0.62, 0.5, 0.9); [[672, 299.0, 2.6], [682, 301.0, 2.3], [692, 299.2, 1.4], [698, 300.9, 3.0]].forEach(([a, x, y]) => spark(a, 14, x, y, 0.2, 0.5)); }
  if (S.id === 'gapB') { const o = f < 822 ? 0 : 1, b = [838, 839, 840].includes(f) || f < 826, lk = q2(Math.sin(f * 0.25)); if (o) { const p = M(0.742, -0.035, 0.03); out.push(FX('eyes' + b + lk, (g) => { g.g.translate(300, 500); g.g.scale(1.6, 1.6); T.gapEyes(g.g, b, lk); }, p, 0.31, { order: 6 })); } }
  if (S.id === 'lace') { burst(881, ...M(0.72, 0.03, 0.18), 0.8, 9, '#ff7a2a'); for (let i = 0; i < 2; i++) burst(890 + i * 6, ...M(0.738, -0.13, 0.17), 0.6, 6, i ? '#ff7a2a' : '#ffe45c'); burst(872, ...M(0.738, -0.1, 0.17), 0.45, 8); }
  if (S.id === 'dress') { const d = rideD(2.0, 901, f); burst(935, 0.68, H(d) + 0.1, -d + 0.25, 0.7, 10, '#ff7a2a'); burst(947, 0.68, H(d) + 0.1, -d + 0.25, 0.6, 9); }
  if (S.id === 'mech') for (let i = 0; i < 7; i++) burst(973 + i * 7, 400 + [0.4, -0.75, 0.55, -0.4, 0.75, 0.1, -0.7][i], [0.5, -0.4, -0.55, 0.7, 0.2, -0.75, 0.1][i], 0.95, 0.6, 7, i % 2 ? '#ff7a2a' : '#ffe45c');
  if (S.id === 'touch') { burst(1052, ...M(0.62, 0.1, 0.16), 0.7, 9); burst(1066, ...M(0.62, 0.1, 0.16), 0.55, 8); puff(1095, M(0.02, 0, 0)[0], M(0, 0, 0.2)[2], 0.6, 12, M(0, 0.05, 0)[1]); }
  if (S.id === 'jump') { const d = rideD(2.0, 1099, f); puff(1104, 0.42, -d + 0.2, 0.5, 12, H(d) + 0.1); puff(1120, 0, -d + 0.22, 0.7, 14, H(d) + 0.1); burst(1101, 0.62, H(d) + 0.2, -d + 0.2, 0.5, 8); }
  if (S.id === 'end') spark(1212, 14, 0.0, 5.75, -10.3, 0.4);
  return out; };
