// "Qora nuqtalar": why a windshield has a black band and dots around its edge. 40.43 s, 1213 frames, cut to the word starts of the voice-over
export const FPS = 30, TOTAL = 1213;
export const SHOTS = [
  { id: 'hook', a: 0, b: 41, set: 'fab' }, { id: 'eng', a: 42, b: 81, set: 'fab' }, { id: 'glass', a: 82, b: 125, set: 'fab' }, { id: 'dots', a: 126, b: 170, set: 'fab' }, { id: 'press', a: 171, b: 199, set: 'fab' }, { id: 'demand', a: 200, b: 223, set: 'fab' },
  { id: 'object', a: 224, b: 292, set: 'studio' }, { id: 'clean', a: 293, b: 346, set: 'studio' }, { id: 'ugly', a: 347, b: 394, set: 'studio' }, { id: 'years', a: 395, b: 451, set: 'road' },
  { id: 'decor', a: 452, b: 490, set: 'home' }, { id: 'scrape', a: 491, b: 528, set: 'home' }, { id: 'laugh', a: 529, b: 553, set: 'home' }, { id: 'but', a: 554, b: 590, set: 'fab' }, { id: 'line', a: 591, b: 656, set: 'fab' }, { id: 'fall', a: 657, b: 733, set: 'home' },
  { id: 'glue', a: 734, b: 807, set: 'cut' }, { id: 'sun', a: 808, b: 870, set: 'cut' }, { id: 'melt', a: 871, b: 926, set: 'cut' }, { id: 'fly', a: 927, b: 966, set: 'road' }, { id: 'heat', a: 967, b: 1060, set: 'heat' }, { id: 'cool', a: 1061, b: 1138, set: 'heat' },
  { id: 'crack', a: 1139, b: 1187, set: 'home' }, { id: 'end', a: 1188, b: 1212, set: 'home' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#e4ecff', fogNear: 24, fogFar: 110,
  skyTop: '#2f8fe8', skyHor: '#bfe8ff', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
const DAYS = [{}, { skyTop: '#ff7a5a', skyHor: '#ffd88a', gain: '#ffe9cf', sun: '#ffc890' }, { skyTop: '#241a6a', skyHor: '#6a5ad8', gain: '#cdd2ff', hemi: 1.35, sunI: 1.1, sky: '#b8bcff' }, { skyTop: '#22b0d8', skyHor: '#d8fff0' }];
export const lightFor = (S, f) => ({ ...BASE, ...(S.set === 'road' ? { fog: '#ffdcae', fogNear: 60, fogFar: 330, shadowExt: 12, skyTop: '#1f9cff', skyHor: '#c4f2ff', sunI: 1.95 } : {}), ...(S.set === 'home' ? { fogNear: 60, fogFar: 260, fog: '#d8f0ff', shadowExt: 10, sunI: 1.9 } : {}),
  ...(S.id === 'years' ? DAYS[Math.floor(clamp((f - 415) / 9, 0, 3.99))] : {}), ...(S.id === 'but' ? { sky: '#8f9ae8', hemi: 1.05, sunI: 1.35, vig: 0.75, gain: '#e8ecff' } : {}), ...(S.id === 'line' ? { vig: 0.55 } : {}),
  ...(S.set === 'studio' ? { shadowExt: 7, hemi: 1.8, sunI: 1.6 } : {}), ...(S.set === 'cut' ? { shadowExt: 6, fogNear: 60, fogFar: 300, skyTop: '#2a86e8', skyHor: '#c8ecff', ao: 0.35, ...(S.id === 'melt' ? { skyTop: '#ff6a3a', skyHor: '#ffd07a', gain: '#fff0dc' } : {}) } : {}), ...(S.set === 'heat' ? { shadowExt: 6, fogNear: 90, fogFar: 300, vig: 0.4 } : {}), ...(S.id === 'crack' ? { gain: f < 1175 ? '#ffeed8' : '#ffffff', skyTop: f < 1175 ? '#ff9a4a' : '#2f8fe8', skyHor: f < 1175 ? '#ffe0a0' : '#bfe8ff' } : {}) });
export const worldAt = (f) => ({ });
export const engZ = (f) => lerp(-2.6, 0.4, ramp(f, 42, 81));
const paneX = (f) => ((2 * 2.6 + f * 0.022) % 15.6) - 7.8; globalThis.PX = 0;
const CAMS = {
  hook: [ { f: 0, pos: [0.2,1.2,6.5], look: [0,1.25,0], fov: 54, roll: -6 }, { f: 14, pos: [0.1,1.25,6.7], look: [0,1.45,0], fov: 54, roll: 4 }, { f: 41, pos: [-0.3,1.45,6.0], look: [-0.05,1.3,0], fov: 50, roll: -1 } ],
  glass: [ { f: 82, pos: [-0.45,1.5,1.0], look: [-0.4,1.4,-4.4], fov: 50, roll: -3 }, { f: 125, pos: [-0.05,1.35,-0.9], look: [-0.05,1.45,-4.4], fov: 47, roll: 2 } ],
  dots: [ { f: 126, pos: [-1.0, 0.85, 0.35], look: [-0.7, 1.15, -1.6], fov: 48, roll: 7 }, { f: 148, pos: [0.3, 1.3, 1.6], look: [0.1, 1.55, -1.6], fov: 50, roll: 0 }, { f: 170, pos: [0.2, 1.7, 3.6], look: [0, 1.75, -1.6], fov: 52, roll: -3 } ],
  press: [ { f: 171, pos: [0.7,2.3,6.0], look: [0,1.55,-0.8], fov: 58, roll: 4 }, { f: 199, pos: [-0.35,2.7,5.1], look: [0,1.35,-0.8], fov: 58, roll: -2 } ],
  demand: [ { f: 200, pos: [0.3, 1.0, 4.4], look: [0, 1.25, 0], fov: 46, roll: -4 }, { f: 223, pos: [0, 1.1, 3.5], look: [0, 1.3, 0], fov: 46, roll: 2 } ],
  object: [ { f: 224, pos: [99.5,1.35,8.4], look: [100,1.35,1], fov: 46, roll: 4 }, { f: 292, pos: [100.4,1.4,7.7], look: [100,1.35,1], fov: 46, roll: -2 } ],
  clean: [ { f: 293, pos: [99.0,1.5,7.0], look: [100,1.3,0.3], fov: 50, roll: -3 }, { f: 346, pos: [100.7,1.65,6.4], look: [100,1.3,0.3], fov: 50, roll: 2 } ],
  ugly: [ { f: 347, pos: [100.1,1.95,3.4], look: [100,1.55,0], fov: 48, roll: 3 }, { f: 366, pos: [100,1.6,6.4], look: [100,1.35,0], fov: 50, roll: -3 }, { f: 394, pos: [99.8,1.5,6.9], look: [100,1.2,0], fov: 50, roll: 3 } ],
  years: [ { f: 395, pos: [201.2, 1.0, 6.2], look: [200.4, 1.35, -1.5], fov: 54, roll: 5 }, { f: 451, pos: [198.7, 1.5, 5.7], look: [200.2, 1.35, -1], fov: 54, roll: -3 } ],
  decor: [ { f: 452, pos: [500.3,1.5,7.6], look: [499.8,1.25,0.8], fov: 46, roll: -3 }, { f: 490, pos: [499.6,1.6,6.9], look: [499.82,1.35,0.8], fov: 46, roll: 2 } ],
  scrape: [ { f: 491, pos: [499.5,1.45,7.1], look: [499.8,1.3,0.8], fov: 46, roll: 3 }, { f: 528, pos: [500.0,1.6,6.6], look: [499.8,1.35,0.8], fov: 46, roll: -2 } ],
  laugh: [ { f: 529, pos: [500.3,1.0,7.8], look: [500,1.3,2.4], fov: 44, roll: -4 }, { f: 553, pos: [499.8,1.15,7.2], look: [500,1.3,2.4], fov: 44, roll: 4 } ],
  but: [ { f: 554, pos: [0.5, 1.2, 4.6], look: [0, 1.35, 0], fov: 46, roll: 5 }, { f: 568, pos: [0.1, 1.45, 2.9], look: [0, 1.45, 0], fov: 44, roll: -2 }, { f: 590, pos: [0, 1.5, 2.4], look: [0, 1.5, 0], fov: 43, roll: 1 } ],
  line: [ { f: 591, pos: [0.7, 1.6, 4.9], look: [0, 1.75, -1], fov: 44, roll: -3 }, { f: 630, pos: [0.1, 1.9, 3.9], look: [0, 1.95, -1], fov: 46, roll: 1 }, { f: 656, pos: [-0.3, 1.9, 4.2], look: [0, 1.85, -1], fov: 46, roll: 3 } ],
  fall: [ { f: 657, pos: [500.9, 1.35, 6.6], look: [500, 1.1, 0.6], fov: 46, roll: 3 }, { f: 692, pos: [500.5, 1.55, 5.7], look: [500, 1.25, 0.6], fov: 45, roll: 0 }, { f: 714, pos: [500.5, 1.7, 6.6], look: [500.15, 0.95, 1.0], fov: 50, roll: -4 }, { f: 733, pos: [500.2, 1.7, 6.2], look: [500.1, 1.05, 0.9], fov: 48, roll: -1 } ],
  glue: [ { f: 734, pos: [300.7, 0.95, 3.5], look: [300, 0.75, 0], fov: 46, roll: 5 }, { f: 770, pos: [299.8, 1.3, 4.3], look: [300, 0.9, 0], fov: 48, roll: -1 }, { f: 807, pos: [299.9, 1.7, 5.3], look: [300, 1.3, 0], fov: 50, roll: 1 } ],
  sun: [ { f: 808, pos: [300.1, 1.9, 6.2], look: [300, 2.1, 0], fov: 52, roll: -3 }, { f: 870, pos: [299.8, 1.7, 5.7], look: [300, 1.95, 0], fov: 53, roll: 3 } ],
  melt: [ { f: 871, pos: [300, 1.8, 6.0], look: [300, 2.0, 0], fov: 52, roll: 3 }, { f: 900, pos: [300.1, 1.6, 5.4], look: [300, 1.7, 0], fov: 52, roll: -2 }, { f: 926, pos: [300, 1.3, 4.4], look: [300, 1.15, 0], fov: 52, roll: 3 } ],
  fly: [ { f: 927, pos: [200.9, 1.2, 6.0], look: [200, 1.3, 0], fov: 48, roll: -4 }, { f: 940, pos: [201.1, 0.95, 6.8], look: [200.1, 2.3, 0], fov: 56, roll: 3 }, { f: 966, pos: [201.2, 0.9, 7.2], look: [200.2, 2.9, 0], fov: 60, roll: 7 } ],
  heat: [ { f: 967, pos: [400.1, 1.6, 4.5], look: [400, 1.7, 0], fov: 46, roll: -4 }, { f: 1010, pos: [399.9, 1.5, 4.9], look: [400, 1.35, 0], fov: 48, roll: 2 }, { f: 1060, pos: [400.1, 1.6, 4.7], look: [400, 1.4, 0], fov: 48, roll: -1 } ],
  cool: [ { f: 1061, pos: [400.0, 2.6, 5.6], look: [400, 2.4, 0], fov: 52, roll: 2 }, { f: 1138, pos: [399.9, 2.3, 6.0], look: [400, 2.15, 0], fov: 52, roll: -2 } ],
  crack: [ { f: 1139, pos: [500.5,1.8,5.0], look: [500,1.5,0.4], fov: 42, roll: -4 }, { f: 1172, pos: [500,1.75,4.0], look: [500,1.52,0.4], fov: 42, roll: 2 }, { f: 1187, pos: [499.9,1.75,4.4], look: [500,1.5,0.4], fov: 42, roll: 0 } ],
  end: [ { f: 1188, pos: [500.4,1.2,8.2], look: [500,1.35,1.5], fov: 46, roll: -4 }, { f: 1212, pos: [500,1.35,7.4], look: [500,1.35,1.5], fov: 46, roll: 1 } ] };
const FOCUS = { hook: [0, 1.2, 0.8], glass: [0, 1.4, -4.2], dots: [0, 1.5, -1.6], press: [0, 1.2, -0.8], demand: [0, 1.2, 0], object: [100, 1.2, 1.8], clean: [100, 1.2, 0.6], ugly: [100, 1.3, 0.8], years: [200, 1.2, 0.6], decor: [500, 1.2, 1], scrape: [500, 1.2, 1], laugh: [500, 1.2, 2.4], but: [0, 1.4, 0], line: [0, 1.9, -1.4], fall: [500, 1.2, 0.8], glue: [300, 0.8, 0.3], sun: [300, 1.5, 0.3], melt: [300, 1.2, 0.3], fly: [200, 1.4, 0.6], heat: [400, 1.4, 0.2], cool: [400, 2.2, 0.2], crack: [500, 1.4, 0.5], end: [500, 1.2, 1.6] };
const KICKS = [{ f: 2, a: 0.04 }, { f: 182, a: 0.05 }, { f: 207, a: 0.03 }, { f: 349, a: 0.03 }, { f: 556, a: 0.03 }, { f: 713, a: 0.05 }, { f: 849, a: 0.025 }, { f: 931, a: 0.04 }, { f: 1150, a: 0.03 }, { f: 1160, a: 0.03 }, { f: 1176, a: 0.03 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f); let c;
  if (S.id === 'eng') { const z = engZ(f), u = ramp(f, 42, 81); c = { pos: [lerp(0.7, -0.35, u), lerp(1.0, 1.35, u), z + lerp(3.9, 3.1, u)], look: [0, 1.25, z], fov: 48, roll: lerp(4, -2, u) }; }
  else c = keyed(CAMS[S.id], f);
  let dx = 0; if (S.id === 'glass') { dx = globalThis.PX = paneX(f); }
  c.pos = [c.pos[0] + dx + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + dx, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = S.id === 'eng' ? [0, 1.2, engZ(f)] : FOCUS[S.id]; c.F = [F[0] + dx, F[1], F[2]]; c.shadowAt = [F[0] + dx, 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.id === 'hook' ? 5 : ['fab', 'studio'].includes(S.set) ? 11 : S.set === 'home' ? 5 : 0, near: 0.12 }; };
const CAST = {
  eng: { outfit: 'lab', hat: 'hardhat', hatCol: '#ffcf2e', glasses: 'round', moustache: '#8a8f9c', tie: '#e8362e' },
  wrkA: { outfit: 'vest', top: '#3d5fc4', hat: 'hardhat', hatCol: '#ff7a1f' }, wrkB: { outfit: 'vest', top: '#2fb57a', hairStyle: 'bob', hair: '#6a2f8a' }, test: { outfit: 'vest', top: '#b05cf0', hairStyle: 'spiky', hair: '#e8a03a' },
  dA: { outfit: 'stripes', top: '#2b3a8a', hat: 'beret', hatCol: '#e2362c', hair: '#3a2320', goatee: '#3a2320' }, dB: { outfit: 'suit', top: '#ffc81e', shirt: '#ff5fa0', hairStyle: 'bob', hair: '#1f1a2a', glasses: 'round' }, dC: { outfit: 'hoodie', top: '#ff6a3a', hairStyle: 'mohawk', hair: '#28c7d8', print: '#ffe05a' },
  uncle: { outfit: 'hawaii', top: '#22a8c8', hat: 'straw', moustache: '#4a3020' }, granny: { outfit: 'dress', top: '#b05cf0', hairStyle: 'bun', hair: '#d8d8e2', glasses: 'round' }, surfer: { outfit: 'hawaii', top: '#ff5f8a', hairStyle: 'pigtails', hair: '#ffcf5a' }, grandpa: { outfit: 'overalls', top: '#ff8a5a', hat: 'flatcap', hatCol: '#7a8a4a', beard: '#f2efe8' }, biker: { outfit: 'tee', top: '#2f8f5a', pants: '#2b2f45', hat: 'beanie', hatCol: '#e8362e', beard: '#c86a2a' },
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


const DRV = 0.8;
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975, cs = extra.cs || CS;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.clip || '') + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); if (extra.clip) { g.beginPath(); g.rect(-50, -50, 700, extra.clip + 50); g.clip(); } g.translate(300, cy); g.scale(cs, cs); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  /** driver sitting in a car whose origin is [x, y, z]; only the part above the belt line is drawn */
  const D = (who, opts, c, x = -0.05, ry = 0) => A(who, opts, [c[0] + Math.cos(ry) * x - 0.12 * Math.sin(ry), c[1] + 0.13, c[2] - 0.12 * Math.cos(ry) - x * Math.sin(ry)], { s: DRV, clip: 575, blob: false });
  const B = (key, draw, pos, s = 1, extra = {}) => out.push({ key, draw: (p) => { const g = p.g; g.save(); g.translate(300, extra.cy ?? 975); g.scale(extra.cs ?? 1.6, extra.cs ?? 1.6); draw(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], s, ground: extra.g0 ?? pos[1], ...extra });
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'hook': { const c = [0, 0, -0.8]; D('test', { expr: f < 20 ? 'panic' : 'dizzy', L: 'up', R: 'up', headTilt: tilt(f, 9, 0.7) }, c); globalThis.SPIN = -f * 0.35; if (f >= 20) out[0].key += f;
      const dk = smooth(ramp(f, 0, 7)) * (1 - smooth(ramp(f, 16, 25))); A('eng', { expr: f < 24 ? 'shock' : f < 33 ? 'think' : 'stern', ...(f < 24 ? flap(f) : { L: 'hip', R: f < 33 ? 'chin' : 'point' }), squash: r1(dk * 3) / 10, headTilt: tilt(f, 6, 0.4) }, [-1.12, 0, 1.0]);
      A('wrkB', { expr: f < 26 ? 'panic' : 'nervous', ...flap(f, 1), headTilt: tilt(f, 7, 0.5, 2) }, [1.12 + 0.12 * smooth(ramp(f, 0, 10)), 0, 0.9]); break; }
    case 'eng': A('eng', { expr: f < 60 ? 'stern' : 'sly', ...mo('Walking', (f - 42) * 1.25, { noL: true, noR: true }), L: 'hold', propL: 'clipboard', R: f < 58 ? 'hang' : { a: 'holdUp', b: 'up', t: osc(0.35) }, headTilt: tilt(f, 4, 0.3), talk: talk(f, 58, 80) }, [0, 0.03 * bob(), engZ(f)]); A('wrkA', { expr: 'smile', L: 'wave', R: 'hang', headTilt: tilt(f, 5, 0.3) }, [-1.7, 0, -3.1]); A('wrkB', { expr: 'shock', L: 'hang', R: 'hip', headTilt: tilt(f, 5, 0.26, 1) }, [1.65, 0, -3.2]); break;
    case 'glass': { const x = paneX(f); A('eng', { expr: f < 106 ? 'think' : 'sly', L: 'hip', R: f < 104 ? 'chin' : { a: 'point', b: 'holdUp', t: r1(0.35 * osc(0.3)) }, look: 0.8, headTilt: tilt(f, 5, 0.2) }, [x - 0.92, 0, -3.35], { s: 0.9 }); break; }
    case 'dots': break;
    case 'press': A('wrkA', { expr: f < 182 ? 'grin' : 'shock', L: 'hang', R: f < 176 ? 'up' : 'point', squash: f >= 182 && f < 188 ? 0.12 : 0, headTilt: tilt(f, 6, 0.4) }, [-1.2, 0, 0.75], { s: 0.92 }); A('eng', { expr: f < 186 ? 'think' : 'proud', L: f < 186 ? 'chin' : 'thumb', R: 'hip', headTilt: tilt(f, 5, 0.3) }, [1.22, 0, 0.7], { s: 0.92 }); break;
    case 'demand': A('eng', { expr: 'angry', L: 'hip', R: { a: 'up', b: 'point', t: smooth(ramp(f, 201, 207)) }, talk: talk(f, 202, 222), headTilt: r1(6 * Math.sin(f * 0.5)) }, [0, 0, 0.3]); A('wrkA', { expr: 'panic', L: 'up', R: 'hang', headTilt: tilt(f, 5, 0.7) }, [-1.0, 0.03 * bob(), -0.9]); A('wrkB', { expr: 'panic', L: 'hang', R: 'up', headTilt: tilt(f, 5, 0.7, 2) }, [1.0, 0.03 * bob(1), -0.9]); break;
    case 'object': { const no = f >= 250, sh = (k) => ({ a: 'cross', b: 'wave', t: osc(0.42, k) }); A('dA', { expr: no ? 'pain' : 'shock', L: no ? sh(0) : 'hip', R: no ? sh(1) : 'chin', headTilt: r1((no ? 11 : 3) * Math.sin(f * 0.5)), talk: talk(f, 256, 290) }, [99.08, 0, 2.4]); A('dB', { expr: no ? 'angry' : 'think', L: 'hip', R: no ? { a: 'holdUp', b: 'point', t: osc(0.35) } : 'chin', headTilt: r1((no ? 9 : 3) * Math.sin(f * 0.46 + 1)) }, [100.02, 0, 2.7]); A('dC', { expr: no ? 'panic' : 'shock', ...(no ? flap(f) : { L: 'hang', R: 'hang' }), headTilt: r1((no ? 10 : 3) * Math.sin(f * 0.5 + 2)) }, [100.95, 0, 2.3]); break; }
    case 'clean': A('dA', { expr: f < 320 ? 'bliss' : 'proud', L: 'hip', R: { a: 'point', b: 'wave', t: osc(0.3) }, look: -0.4, headTilt: tilt(f, 7, 0.2) }, [101.2, 0.16, 1.55], { s: 0.9, g0: 0.16 }); A('dB', { expr: 'smugsmile', L: 'hold', R: 'hold', headTilt: tilt(f, 7, 0.22, 2) }, [98.75, 0.16, 1.4], { s: 0.9, g0: 0.16 }); break;
    case 'ugly': { const fa = smooth(ramp(f, 374, 386)); A('dC', { expr: f < 356 ? 'shock' : 'panic', ...(f < 356 ? { L: 'mouth', R: 'mouth' } : { L: 'up', R: 'up' }), headTilt: tilt(f, 9, 0.7) }, [98.98, 0, 2.3], { s: 0.95 }); globalThis.SPIN = -f * 0.3; A('dA', { expr: f < 366 ? 'shock' : 'dizzy', ...(f < 366 ? { L: 'up', R: 'up' } : { L: 'mouth', R: 'hang' }), headTilt: tilt(f, 8, 0.4) }, [100.95, r1(fa * 2.4) / 10, 2.4 + 0.75 * fa], { roll: 1.35 * fa * fa, order: 3 }); if (f >= 366) out[out.length - 1].key += f; break; }
    case 'years': { const y = Math.floor(clamp((f - 415) / 9, 0, 3.99)); D(['uncle', 'granny', 'biker', 'surfer'][y], { expr: f < 412 ? 'smile' : 'laugh', L: 'hold', R: { a: 'point', b: 'wave', t: osc(0.4) }, headTilt: tilt(f, 7, 0.35) }, [200, 0.02 * bob(), 0]); D('grandpa', { expr: 'laugh', L: 'wave', R: 'hold', headTilt: tilt(f, 7, 0.4, 1) }, [202.3, 0, -4.2 + 1.2 * Math.sin(f * 0.02)]); D('granny', { expr: 'beam', L: 'wave', R: 'hold', headTilt: tilt(f, 7, 0.4, 2) }, [197.4, 0, -9]); break; }
    case 'decor': A('surfer', { expr: f < 476 ? 'beam' : 'proud', L: 'hip', R: f < 476 ? { a: 'point', b: 'up', t: osc(0.5) } : { a: 'wave', b: 'up', t: osc(0.4) }, propR: f < 476 ? 'flower' : null, look: 0.7, headTilt: tilt(f, 7, 0.3) }, [499.18, 0, 2.4], { s: 0.95 }); break;
    case 'scrape': A('grandpa', { expr: f < 512 ? 'pain' : 'stern', L: 'hip', R: { a: 'point', b: 'wave', t: osc(0.75) }, propR: 'sponge', look: 0.5, headTilt: tilt(f, 6, 0.75) }, [499.2, 0, 2.35], { s: 0.95 }); D('biker', { expr: 'laugh', L: 'hold', R: 'point', headTilt: tilt(f, 7, 0.4) }, [500, 0, 0], 0.1, -0.3); break;
    case 'laugh': ['uncle', 'surfer', 'biker'].forEach((w, k) => A(w, { expr: 'laugh', ...(k === 1 ? { L: 'up', R: 'mouth' } : k ? { L: 'hold', R: 'up' } : { L: 'wave', R: 'hold' }), headTilt: r1((k - 1) * 4 + 9 * Math.sin(f * 0.55 + k * 1.4)), squash: r1(0.4 * Math.sin(f * 0.9 + k)) / 10 }, [500 + (k - 1) * 0.92, 0.06 * bob(k), k === 1 ? 2.9 : 2.5])); break;
    case 'but': { const t = smooth(ramp(f, 554, 562)); A('eng', { expr: f < 572 ? 'stern' : 'sly', L: 'hip', R: { a: 'hang', b: 'up', t }, headTilt: tilt(f, 5, 0.22), talk: talk(f, 574, 589), look: tilt(f, 0.6, 0.12) }, [0, 0, 0]); break; }
    case 'line': { const gone = f >= 647; A('eng', { expr: gone ? 'nervous' : 'stern', L: 'hip', R: gone ? 'hang' : 'up', propR: gone ? null : 'pointer', look: 0.6, headTilt: tilt(f, 5, 0.25), talk: gone ? 0 : talk(f, 592, 645) }, [-0.62, 0, 0.1], { s: 0.8 }); break; }
    case 'fall': { const c = [500, 0, 0], w = f < 678 ? 'proud' : f < 695 ? 'think' : f < 713 ? 'shock' : 'panic'; D('uncle', { expr: w, L: f < 695 ? 'hold' : 'up', R: f < 678 ? { a: 'wave', b: 'up', t: osc(0.4) } : f < 695 ? 'hold' : 'up', headTilt: tilt(f, f < 695 ? 5 : 9, f < 695 ? 0.25 : 0.7) }, c, -0.05, 0.28); if (f > 716) A('surfer', { expr: 'shock', L: 'mouth', R: 'mouth', headTilt: tilt(f, 6, 0.6) }, [lerp(497.8, 499.25, smooth(ramp(f, 716, 724))), 0, 2.2], { s: 0.92 }); break; }
    case 'glue': case 'sun': case 'melt': { const m = S.id === 'melt' ? Math.round(smooth(ramp(f, 890, 924)) * 25) / 25 : 0, wide = f; [-0.92, 0, 0.92].forEach((x, k) => { const pop = S.id === 'glue' ? back(ramp(f, 718 + k * 4, 730 + k * 4)) : 1, ex = S.id === 'glue' ? (f < 765 ? 'pain' : k === 1 ? 'beam' : 'proud') : S.id === 'sun' ? (f < 838 ? (k === 1 ? 'smile' : 'smugsmile') : k === 1 ? 'laugh' : 'beam') : f < 884 ? 'shock' : f < 902 ? 'panic' : 'dizzy'; const o = { col: m > 0 ? '#ffae1f' : '#ffc02e', expr: ex, melt: m, arms: 'up', look: r1(0.5 * Math.sin(f * 0.12 + k)), blink: blinkAt(f, k * 9 + 3), t: f }; globalThis.SPIN = -f * 0.3; B('gl' + k + f, (g) => T.blobGuy(g, o), [300 + x, 0.05, 0.25 + (k === 1 ? 0.25 : 0)], 0.93 * Math.max(0.05, pop), { cs: 1.42 }); });
      if (S.id !== 'glue') { const y = S.id === 'sun' ? lerp(5.4, 3.65, back(ramp(f, 808, 822), 1.2)) : 3.65, hit = f > 846 && f < 860; B('sun' + f, (g) => T.sunGuy(g, { expr: S.id === 'melt' ? 'laugh' : f < 840 ? 'angry' : 'pain', rot: f * 0.03, col: S.id === 'melt' ? '#ffb82e' : '#ffd42e' }), [300 + 0.06 * Math.sin(f * 0.3), y - 1.13, -0.3], 1 + 0.04 * Math.sin(f * 0.5), { cy: 500, cs: 1.0, blob: false, shadow: false }); } break; }
    case 'fly': D('biker', { expr: f < 931 ? 'nervous' : 'panic', L: 'up', R: 'up', headTilt: tilt(f, 10, 0.8) }, [200, 0, 0]); break;
    case 'heat': case 'cool': { const hot = ramp(f, 1003, 1030), eq = smooth(ramp(f, 1098, 1126)); const mixc = (a, b, t) => T.mix(a, b, t);
      const hc = eq > 0 ? mixc('#ff4a2a', '#ffb83a', r1(eq)) : mixc('#8a5a6a', '#ff4a2a', r1(hot)); if (f >= 978) B('hot' + f, (g) => T.blobGuy(g, { col: hc, expr: eq > 0.6 ? 'beam' : f < 1003 ? 'smile' : f < 1022 ? 'pain' : 'angry', arms: eq > 0.6 ? 'wave' : f < 1003 ? 'hang' : 'wave', t: f, blink: blinkAt(f, 4) }), [399.4, 0.72, 0.55], 0.9 * back(ramp(f, 978, 988)), { cs: 1.42, blob: false });
      if (S.id === 'heat' && f >= 1000) B('hs' + f, (g) => T.sunGuy(g, { expr: f < 1036 ? 'angry' : 'laugh', rot: f * 0.03 }), [400.45, lerp(4.6, 2.58, back(ramp(f, 1000, 1012), 1.2)) - 1.13, 0.5], 1.05 + 0.05 * Math.sin(f * 0.5), { cy: 500, cs: 1.0, blob: false, shadow: false });
      if (S.id === 'cool') B('cold' + f, (g) => { g.translate(4 * Math.sin(f * 2.4) * (1 - eq), 0); T.blobGuy(g, { col: mixc('#6fd0ff', '#ffd05a', r1(eq)), expr: eq > 0.6 ? 'laugh' : 'nervous', arms: eq > 0.6 ? 'wave' : 'hug', t: f, blink: blinkAt(f, 8) }); }, [399.4, 2.7, 0.55], 0.9 * back(ramp(f, 1061, 1071)), { cs: 1.42, blob: false }); break; }
    case 'crack': { D('granny', { expr: f < 1149 ? 'think' : f < 1176 ? 'panic' : 'proud', L: f < 1149 ? 'hold' : f < 1176 ? 'up' : 'hold', R: f < 1149 ? 'hold' : f < 1176 ? 'up' : 'thumb', headTilt: tilt(f, f < 1149 ? 3 : 8, f < 1176 ? 0.7 : 0.25) }, [500, 0, 0]); break; }
    case 'end': { D('granny', { expr: 'laugh', L: 'wave', R: 'hold', headTilt: tilt(f, 7, 0.4) }, [500, 0, 0], -0.05, -0.2); A('dA', { expr: 'proud', L: 'wave', R: 'hang', headTilt: tilt(f, 7, 0.4) }, [499.0, 0.08 * bob(), 2.3], { s: 0.92 }); A('eng', { expr: 'wink', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.25) }, [500.72, 0, 2.7], { s: 1 }); break; }
  }
  return out; };
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
const q2 = (x) => Math.round(x * 100) / 100;
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const spark = (a, x, y, z, s, n = 12) => { if (f < a || f >= a + n) return; const t = q2(Math.sin((f - a + 0.5) / n * Math.PI)); out.push(FX('sp' + t, (p) => { p.g.translate(300, 500); p.g.rotate((f - a) * 0.05); T.fxSpark(p.g, t * 2); }, [x, y - 1.13 * s, z], s)); };
  if (S.id === 'hook') { puff(24, 1.7, 1.0, 0.7); }
  if (S.id === 'press') { for (const x of [-1.3, 1.3]) puff(182, x, 0.4, 0.9, 14, 0.7); burst(182, 0, 0.1, 0.5, 1.4, 8); }
  if (S.id === 'demand') { puff(207, -0.4, 0.5, 0.6); puff(207, 0.4, 0.5, 0.6); }
  if (S.id === 'clean') [[298, -0.45, 1.65, 0.9], [309, 0.35, 1.35, 1.3], [320, -0.1, 1.95, 0.9], [330, 0.6, 1.75, 0.9], [338, -0.3, 1.3, 1.5]].forEach(([a, x, y, z]) => spark(a, 100 + x, y, z, 0.32, 14));
  if (S.id === 'ugly') { puff(386, 99.3, 2.2, 1); puff(387, 100.9, 2.2, 0.9); }
  if (S.id === 'years') [424, 433, 442].forEach((a) => { puff(a, 199.2, 1.4, 0.9, 9, 0.6); puff(a, 200.8, 1.4, 0.9, 9, 0.6); });
  if (S.id === 'fall') { puff(713, 500.6, 3.0, 1.1, 16); burst(713, 500.6, -0.5, 3.0, 1.0, 8); }
  if (S.id === 'sun') [849, 856, 863].forEach((a, i) => burst(a, 300 + [-0.6, 0.4, 0][i], 1.15, 1.1, 0.5, 7));
  if (S.id === 'melt') for (let i = 0; i < 5; i++) puff(896 + i * 6, 300 + [-0.9, 0.7, 0, 1.0, -0.4][i], 0.9, 0.55, 16, 0.5);
  if (S.id === 'crack') { burst(1149, 499.75, 0.3, 1.0, 0.7, 7); [[1177, -0.5, 1.6], [1180, 0.45, 1.75], [1183, 0, 1.2]].forEach(([a, x, y]) => spark(a, 500 + x, y, 1.0, 0.25, 9)); }
  if (S.id === 'end') spark(1194, 500.5, 1.95, 1.2, 0.3, 14);
  return out; };
