// "Unutilgan karta": why the ATM gives your card back before the money. 39.93 s, 1198 frames. Word starts (frames) are in ../words.json
export const FPS = 30, TOTAL = 1198;
export const SHOTS = [
  { id: 'hook', a: 0, b: 33, set: 'lab' }, { id: 'angry', a: 34, b: 85 }, { id: 'nocash', a: 86, b: 137 }, { id: 'swap', a: 138, b: 183, set: 'lab' }, { id: 'cardout', a: 184, b: 263 },
  { id: 'pitch', a: 264, b: 321, set: 'vault' }, { id: 'laugh', a: 322, b: 356, set: 'vault' }, { id: 'come', a: 357, b: 429, flip: 1 }, { id: 'give', a: 430, b: 480 }, { id: 'step', a: 481, b: 527 }, { id: 'confuse', a: 528, b: 592 },
  { id: 'old', a: 593, b: 652, set: 'old' }, { id: 'crowd', a: 653, b: 701, set: 'old', flip: 1 }, { id: 'take', a: 702, b: 741, set: 'old' }, { id: 'goal', a: 742, b: 787, set: 'finish' }, { id: 'forget', a: 788, b: 823, set: 'old', flip: 1 }, { id: 'inside', a: 824, b: 849, set: 'inside' },
  { id: 'press', a: 850, b: 918, set: 'factory' }, { id: 'mount', a: 919, b: 970, set: 'factory' }, { id: 'locked', a: 971, b: 1024 }, { id: 'rule', a: 1025, b: 1055 }, { id: 'tank', a: 1056, b: 1147, set: 'tank' }, { id: 'zero', a: 1148, b: 1197, set: 'tank' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
export const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 112, el: 54, sky: '#e8e6ff', ground: '#b08a94', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#ffe9dc', fogNear: 40, fogFar: 160, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.24, vig: 0.42, shadowExt: 7, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.flip ? { az: -64 } : {}),
  ...(S.id === 'hook' ? { sky: '#b9d2ff', hemi: 1.45, sunI: 1.7, vig: 0.6, bloom: 0.8 } : {}), ...(S.id === 'swap' ? { vig: 0.5, hemi: 1.6 } : {}),
  ...(S.set === 'vault' ? { gain: '#fff6e4', vig: 0.55, hemi: 1.6 } : {}), ...(S.set === 'old' ? { gain: '#fff0d4', sat: 1.12, vig: 0.6, sun: '#ffe2ac' } : {}), ...(S.id === 'crowd' ? { sunI: 1.35 + 0.5 * Math.sin((f - 653) * 0.26) } : {}),
  ...(S.set === 'inside' ? { sky: '#c9a8ff', ground: '#5a3a70', hemi: 1.45, sunI: 1.3, el: 65, az: 90, vig: 0.7, bloom: 0.8 } : {}), ...(S.set === 'factory' ? { sunI: 1.8 } : {}),
  ...(S.set === 'finish' ? { sky: '#e4f2ff', fog: '#d8f0ff', fogNear: 60, fogFar: 220, skyTop: '#2f8ff0', skyHor: '#c9ecff', sunI: 1.95 } : {}), ...(S.set === 'tank' ? { vig: 0.4 } : {}) });
export const worldAt = (f) => ({ });
// what the hero machine does: card/cash 0..1 out
const out = (f, a, n = 9) => { const t = clamp((f - a) / n); return 1 - (1 - t) ** 3; };
export const stateAt = (f, id) => {
  if (id === 'nocash') { const o = f < 122 ? out(f, 98, 12) : 1 - clamp((f - 122) / 4); return { cash: o, scr: f < 122 ? 'cash' : 'no', cashR: f >= 122, sq: f >= 126 && f < 134 ? 0.05 * (1 - (f - 126) / 8) : 0 }; }
  if (id === 'cardout') return { card: f < 220 ? out(f, 190, 10) : 0, cash: f >= 236 && f < 256 ? out(f, 236, 9) : 0, scr: f < 220 ? 'card' : f < 232 ? 'smile' : 'cash', sq: f >= 188 && f < 196 ? 0.04 * Math.sin((f - 188) * 0.8) : 0 };
  if (id === 'give') return { scr: f < 450 ? 'smile' : 'cash', cash: f > 450 ? 1 : 0, jit: f > 450 ? 1 : 0 };
  if (id === 'step') return { scr: f < 494 ? 'smile' : 'card' };
  if (id === 'confuse') return { scr: 'card' };
  if (id === 'take') return { cash: f < 722 ? out(f, 704, 9) : 0, card: 0.9, scr: f < 722 ? 'cash' : 'sad', led: f > 722 ? 'r' : 'g' };
  if (id === 'locked') return { card: out(f, 975, 10), scr: 'card', lock: 1, lockR: f > 986 ? 0.16 * Math.sin(f * 1.5) : 0, cashR: 1, jit: f > 986 ? 1 : 0 };
  if (id === 'rule') { const t = Math.max(0, f - 1034); return { card: f < 1031 ? 1 : 0, scr: f < 1031 ? 'card' : f < 1038 ? 'smile' : 'cash', lock: t < 16 ? 1 : 0, lockY: -0.012 * t * t, lockR: t * 0.2, cash: f < 1050 ? out(f, 1038, 8) : 0 }; }
  return { scr: 'smile' }; };
const CAMS = {
  hook: [ { f: 0, pos: [100.05, 1.95, 2.75], look: [100.0, 1.72, 0], fov: 42, roll: -8 }, { f: 9, pos: [100.05, 1.9, 2.95], look: [100, 1.7, 0], fov: 43, roll: -4 }, { f: 33, pos: [99.8, 1.75, 4.5], look: [100, 1.5, 0], fov: 50, roll: 3 } ],
  angry: [ { f: 34, pos: [0.5, 1.75, 6.0], look: [0, 1.25, 0.9], fov: 50, roll: 4 }, { f: 85, pos: [-0.25, 2.0, 5.2], look: [0, 1.22, 0.9], fov: 49, roll: -3 } ],
  nocash: [ { f: 86, pos: [-0.9, 1.5, 3.4], look: [-0.38, 1.15, -1.6], fov: 47, roll: -4 }, { f: 121, pos: [-0.45, 1.35, 2.5], look: [-0.36, 1.1, -1.6], fov: 47, roll: 1 }, { f: 137, pos: [-0.5, 1.3, 2.9], look: [-0.38, 1.15, -1.6], fov: 47, roll: 3 } ],
  swap: [ { f: 138, pos: [100.5, 1.5, 4.9], look: [100.0, 1.95, -1.6], fov: 50, roll: 3 }, { f: 183, pos: [99.8, 1.7, 4.2], look: [100.0, 2.02, -1.6], fov: 50, roll: -2 } ],
  cardout: [ { f: 184, pos: [0.75, 1.65, 0.35], look: [0.22, 1.25, -1.8], fov: 46, roll: 5 }, { f: 212, pos: [0.55, 1.6, 0.75], look: [0.2, 1.22, -1.8], fov: 48, roll: 1 }, { f: 230, pos: [0.3, 1.4, 3.1], look: [0.38, 1.15, -1.6], fov: 47, roll: -2 }, { f: 263, pos: [0.6, 1.35, 2.7], look: [0.38, 1.12, -1.6], fov: 47, roll: 2 } ],
  pitch: [ { f: 264, pos: [200.6, 1.5, 6.6], look: [200.1, 1.35, 0], fov: 48, roll: 3 }, { f: 321, pos: [199.8, 1.6, 5.7], look: [200.12, 1.3, 0], fov: 47, roll: -2 } ],
  laugh: [ { f: 322, pos: [199.5, 0.9, 4.3], look: [200, 1.45, 0], fov: 50, roll: -7 }, { f: 356, pos: [200.35, 1.1, 3.8], look: [200, 1.45, 0], fov: 50, roll: 5 } ],
  come: [ { f: 357, pos: [0.6, 1.1, -1.0], look: [0, 1.5, 7], fov: 52, roll: -4 }, { f: 429, pos: [-0.3, 1.35, -1.4], look: [0, 1.55, 7], fov: 52, roll: 2 } ],
  give: [ { f: 430, pos: [0.8, 1.2, 3.0], look: [0.4, 1.15, -1.6], fov: 47, roll: 3 }, { f: 480, pos: [0.2, 1.4, 3.5], look: [0.38, 1.25, -1.6], fov: 48, roll: -3 } ],
  step: [ { f: 481, pos: [-0.8, 1.0, 3.5], look: [-0.38, 1.08, -1.4], fov: 49, roll: -3 }, { f: 527, pos: [-0.2, 1.4, 3.2], look: [-0.48, 1.0, -1.4], fov: 50, roll: 2 } ],
  confuse: [ { f: 528, pos: [0.4, 1.2, 6.6], look: [0, 1.3, 1.8], fov: 46, roll: 5 }, { f: 592, pos: [-0.3, 1.45, 5.7], look: [0, 1.3, 1.8], fov: 46, roll: -5 } ],
  old: [ { f: 593, pos: [697.3, 1.5, 3.2], look: [697.55, 1.2, -2], fov: 50, roll: -3 }, { f: 652, pos: [699.6, 1.6, 3.4], look: [699.75, 1.2, -2], fov: 50, roll: 2 } ],
  crowd: [ { f: 653, pos: [700.3, 1.7, -0.9], look: [700, 1.2, 5], fov: 56, roll: 3 }, { f: 701, pos: [699.9, 2.7, -1.5], look: [700, 0.95, 4], fov: 58, roll: -2 } ],
  take: [ { f: 702, pos: [699.5, 1.25, 2.3], look: [699.52, 1.05, -1.6], fov: 47, roll: -4 }, { f: 741, pos: [699.7, 1.4, 2.9], look: [699.52, 1.2, -1.6], fov: 47, roll: 3 } ],
  goal: [ { f: 742, pos: [600.7, 0.8, 5.6], look: [600, 1.5, 0], fov: 50, roll: 4 }, { f: 787, pos: [599.7, 1.1, 5.2], look: [600, 1.55, 0], fov: 50, roll: -3 } ],
  forget: [ { f: 788, pos: [700.35, 1.7, 0.9], look: [699.95, 1.25, 5], fov: 48, roll: -3 }, { f: 823, pos: [700.1, 1.6, 1.35], look: [699.85, 1.25, 5], fov: 46, roll: 2 } ],
  inside: [ { f: 824, pos: [300.3, 2.3, 4.6], look: [300, 1.9, 0], fov: 50, roll: 5 }, { f: 849, pos: [299.9, 1.75, 3.7], look: [300, 1.35, 0], fov: 50, roll: -3 } ],
  press: [ { f: 850, pos: [399.5, 1.6, 5.2], look: [400.1, 1.45, 0], fov: 51, roll: -4 }, { f: 918, pos: [400.5, 1.8, 4.9], look: [400.1, 1.42, 0], fov: 51, roll: 3 } ],
  mount: [ { f: 919, pos: [400.6, 1.5, 4.6], look: [400, 1.85, 0], fov: 50, roll: 4 }, { f: 970, pos: [399.8, 1.9, 5.9], look: [400, 1.65, 0], fov: 50, roll: -3 } ],
  locked: [ { f: 971, pos: [0.2, 1.5, 2.6], look: [-0.4, 1.12, -1.6], fov: 48, roll: 4 }, { f: 1024, pos: [-0.4, 1.35, 2.7], look: [-0.44, 1.1, -1.6], fov: 47, roll: -2 } ],
  rule: [ { f: 1025, pos: [-0.1, 1.45, 2.8], look: [-0.38, 1.12, -1.6], fov: 48, roll: -3 }, { f: 1055, pos: [-0.7, 1.2, 3.0], look: [-0.38, 1.12, -1.6], fov: 47, roll: 3 } ],
  tank: [ { f: 1056, pos: [500.6, 1.2, 7.2], look: [500, 1.6, 0], fov: 50, roll: 3 }, { f: 1100, pos: [499.9, 2.2, 8.0], look: [500, 2.6, 0], fov: 52, roll: 0 }, { f: 1114, pos: [499.8, 2.6, 7.9], look: [500, 2.9, 0], fov: 52, roll: -1 }, { f: 1138, pos: [500.0, 1.4, 6.6], look: [500, 1.25, 0], fov: 50, roll: 2 } ],
  zero: [ { f: 1148, pos: [500.3, 1.3, 6.5], look: [499.98, 1.12, 0.6], fov: 48, roll: -4 }, { f: 1197, pos: [499.95, 1.45, 6.0], look: [499.98, 1.15, 0.6], fov: 47, roll: 2 } ] };
const FOCUS = { hook: [100, 1.6, 0.3], angry: [0, 1, 1.8], swap: [100, 1.5, -0.6], pitch: [200, 1, 1.6], laugh: [200, 1, 0.8], come: [0, 1, 3], confuse: [0, 1, 2.2], old: [700, 1, -1], crowd: [700, 1, 2.5], goal: [600, 1, 0.8], forget: [699.4, 1.2, 3.7], inside: [300, 1, 0.5], press: [400, 1, 0], mount: [400, 1, 0], tank: [500, 1, 0], zero: [500, 1, 1.6], take: [700, 1, -1.5] };
const KICKS = [{ f: 5, a: 0.03 }, { f: 126, a: 0.03 }, { f: 171, a: 0.02 }, { f: 190, a: 0.02 }, { f: 452, a: 0.03 }, { f: 493, a: 0.05 }, { f: 755, a: 0.03 }, { f: 835, a: 0.03 }, ...[0, 1, 2, 3, 4, 5].map((i) => ({ f: 853 + i * 12, a: 0.012 })), { f: 1038, a: 0.02 }, { f: 1122, a: 0.03 }];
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
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id] || [0, 1.1, -1.5]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['inside', 'mount', 'tank', 'zero', 'crowd'].includes(S.id) ? 0 : 7, near: 0.12 }; };
const CAST = {
  dev: { outfit: 'hoodie', top: '#19c2b4', hairStyle: 'spiky', hair: '#f0702a', glasses: 'round', headphones: '#ffc72e', print: '#ff3f86' },
  dir: { outfit: 'suit', top: '#8c2148', tie: '#ffc72e', trim: '#ffc72e', hat: 'bowler', hatCol: '#5a1836', hair: '#c9c4bc', moustache: '#c9c4bc' },
  bibi: { outfit: 'suit', top: '#27408f', shirt: '#ffd6e6', hairStyle: 'bun', hair: '#b3402a', glasses: 'round' },
  hal: { outfit: 'suit', top: '#5b4a9c', tie: '#59e0a0', hairStyle: 'bald', hair: '#6a4a34', goatee: '#6a4a34' },
  fermer: { outfit: 'overalls', top: '#ff6a5a', pants: '#3f6fb8', hat: 'straw', hair: '#a8622a' },
  buvi: { outfit: 'dress', top: '#c03f9a', hairStyle: 'bun', hair: '#e6e2ec' },
  talaba: { outfit: 'hoodie', top: '#ff9430', hairStyle: 'curly', hair: '#3a2018', backpack: '#2f6ff0' },
  malika: { outfit: 'dress', top: '#ff4f6e', hairStyle: 'pigtails', hair: '#f2b32e' },
  usta: { outfit: 'vest', top: '#3a5a9a', hat: 'hardhat', hatCol: '#ffc72e', hair: '#3a2a22' },
  oshpaz: { outfit: 'apron', top: '#38a8e8', hairStyle: 'hair', hair: '#2a1f24', moustache: '#2a1f24' },
  sport: { outfit: 'tee', top: '#ffd42e', pants: '#e0245e', hairStyle: 'spiky', hair: '#4a2f8a' },
  bola: { outfit: 'tee', top: '#7ad04a', pants: '#27408f', hat: 'beanie', hatCol: '#e0245e', hair: '#2a1f24' },
  shofyor: { outfit: 'tee', top: '#b8562e', pants: '#3b3f52', hat: 'flatcap', hatCol: '#5a6a3a', hair: '#6a5a4a', moustache: '#6a5a4a' },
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
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0, w = 0.4) => Math.abs(Math.sin(f * w + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const fist = (k = 0, w = 0.7) => ({ a: 'wave', b: 'up', t: osc(w, k) });
  switch (S.id) {
    case 'hook': A('dev', { expr: f < 6 ? 'wow' : f < 20 ? 'laugh' : 'proud', L: f < 8 ? 'up' : fist(0, 0.5), R: f < 8 ? 'holdUp' : fist(1, 0.6), propR: 'driver', headTilt: tilt(f, 7, 0.4) }, [100 - 0.18, 0.28 + 0.05 * bob(0, 0.5), 0.08], { blob: false }); break;
    case 'angry': { [['oshpaz', -1.25, -0.75], ['talaba', 0.02, -1.0], ['shofyor', 1.25, -0.7], ['fermer', -0.62, 0.1], ['malika', 0.62, 0.05], ['usta', -1.02, 0.95], ['buvi', 1.02, 0.95]].forEach(([w, x, z], k) => A(w, { expr: (Math.floor(f / 7) + k) % 3 ? 'furious' : 'angry', L: fist(k), R: fist(k + 2), headTilt: tilt(f, 7, 0.5, k) }, [x, 0.12 * bob(k, 0.45), z]));
      A('dev', { expr: f < 62 ? 'smugsmile' : 'bliss', L: 'hold', R: 'hold', headTilt: tilt(f, 6, 0.42) }, [0, 0, 2.0], { pk: 'lap' + Math.floor(f / 2) % 2, post: (g) => T.drawProp(g, 'laptop', Math.floor(f / 2) % 2 ? 1.5 : -1.5, -330, 0.95) }); break; }
    case 'nocash': A('talaba', { expr: f < 98 ? 'smile' : f < 124 ? 'hungry' : 'shock', ...(f < 124 ? { L: 'hang', R: f < 98 ? 'point' : { a: 'point', b: 'hold', t: osc(0.5) } } : flap(f)), look: 0.9, headTilt: f < 124 ? tilt(f, 5, 0.25) : tilt(f, 8, 0.7) }, [-0.98, f >= 126 && f < 134 ? 0.02 * (134 - f) : 0, -1.0]); break;
    case 'swap': A('dev', { expr: f < 156 ? 'sly' : 'beam', L: f < 171 ? 'hip' : 'thumb', R: f < 171 ? { a: 'point', b: 'up', t: r1(ramp(f, 150, 160)) } : 'up', look: f < 171 ? 0.6 : 0, headTilt: tilt(f, 6, 0.25) }, [99.95, 0, -0.1]); break;
    case 'cardout': A('malika', { expr: f < 200 ? 'think' : f < 236 ? 'smile' : 'beam', L: f < 236 ? 'hang' : f < 254 ? 'hang' : 'holdUp', propL: f >= 256 ? 'notes' : null, R: 'holdUp', propR: f >= 220 ? 'card' : null, look: f < 236 ? -0.9 : -0.5, headTilt: tilt(f, 5, 0.22) }, [1.02, 0, -0.95]); if (f < 206) out.pop(); break;
    case 'pitch': { const L = f >= 304; [['bibi', 0.02, -0.4], ['dir', 0.52, 0.35], ['hal', 1.08, -0.3]].forEach(([w, x, z], k) => A(w, { expr: L ? 'laugh' : ['think', 'stern', 'bored'][k], ...(L ? { L: 'hold', R: k === 1 ? 'point' : 'hold' } : { L: 'cross', R: k === 1 ? 'chin' : 'cross' }), headTilt: tilt(f, L ? 9 : 3, L ? 0.8 : 0.15, k) }, [200 + x, L ? 0.07 * bob(k, 0.8) : 0, z]));
      A('dev', { expr: L ? 'nervous' : 'smile', L: L ? 'hang' : 'hip', R: 'holdUp', propR: 'card', talk: L ? 0 : talk(f, 268, 302), headTilt: tilt(f, 6, 0.3) }, [199.42, 0, 1.5], { s: 0.9 }); break; }
    case 'laugh': [['bibi', -0.78, 0.1], ['hal', 0.78, 0.05], ['dir', 0, 0.9]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', L: k === 0 ? 'hold' : { a: 'hold', b: 'mouth', t: osc(0.5, k) }, R: k === 2 ? 'point' : 'hold', headTilt: tilt(f, 11, 0.75, k) }, [200 + x, 0.08 * bob(k, 0.8), z])); break;
    case 'come': { const t = ramp(f, 350, 422), z = lerp(8.4, 2.5, 1 - (1 - t) ** 1.3); A('fermer', { expr: f < 395 ? 'smile' : 'hungry', ...(t < 1 ? run(f, 0) : { L: 'hold', R: 'hold' }), headTilt: tilt(f, 6, 0.4) }, [-0.05, 0.05 * bob(), z]); if (f > 372) { const t2 = ramp(f, 372, 440); A('buvi', { expr: 'hungry', ...run(f, 0, 3), headTilt: tilt(f, 6, 0.4, 2) }, [1.0, 0.04 * bob(2), lerp(9, 4.4, t2)]); A('bola', { expr: 'wow', ...run(f, 0, 6), headTilt: tilt(f, 6, 0.4, 3) }, [-1.35, 0.06 * bob(1), lerp(9.3, 5.4, t2)]); } break; }
    case 'give': A('bibi', { expr: f < 452 ? 'sly' : 'proud', L: f < 452 ? 'point' : fist(0, 0.5), R: f < 452 ? 'hip' : fist(2, 0.5), look: -0.8, talk: f < 452 ? talk(f, 432, 450) : 0, headTilt: tilt(f, 6, 0.28) }, [1.0, f > 452 ? 0.06 * bob() : 0, -0.8]); break;
    case 'step': { const j = f >= 493; A('shofyor', { expr: !j ? 'smile' : f < 510 ? 'shock' : 'pain', ...(j ? flap(f) : { L: 'hang', R: 'point' }), look: j ? 0.5 : 0.8, headTilt: tilt(f, j ? 9 : 4, j ? 0.6 : 0.2) }, [-0.98, j ? Math.max(0, 0.3 * Math.sin(clamp((f - 493) / 12) * Math.PI)) : 0, -0.5], { roll: f > 509 ? -0.16 * Math.sin(clamp((f - 509) / 9) * Math.PI * 0.5) : 0 }); break; }
    case 'confuse': { A('dir', { expr: f < 560 ? 'stern' : 'bored', ...mo('Shrugging', (f - 528) * 0.95), headTilt: tilt(f, 6, 0.2), talk: talk(f, 560, 588) }, [-0.92, 0, 1.1]); A('hal', { expr: 'think', ...mo('Shrugging', (f - 534) * 0.95), headTilt: tilt(f, 6, 0.2, 2) }, [0.95, 0, 1.0]);
      globalThis.SPIN = -f * 0.35; A('buvi', { expr: 'dizzy', L: 'hang', R: 'hang', headTilt: tilt(f, 11, 0.24) }, [0, 0, 2.2], { roll: 0.05 * Math.sin(f * 0.24), pk: 'sp' + f }); break; }
    case 'old': [['oshpaz', -2.35], ['malika', 0], ['bola', 2.35]].forEach(([w, x], k) => A(w, { back: 1, L: { a: 'hang', b: 'hold', t: osc(0.3, k) }, R: { a: 'point', b: 'holdUp', t: osc(0.35, k) }, headTilt: tilt(f, 6, 0.22, k) }, [700 + x - 0.42, 0, -0.75])); break;
    case 'crowd': ['sport', 'malika', 'usta', 'oshpaz', 'buvi', 'talaba', 'fermer', 'bola', 'shofyor', 'malika', 'sport', 'usta', 'talaba', 'oshpaz', 'buvi', 'fermer', 'bola', 'shofyor'].forEach((w, k) => { const row = Math.floor(k / 3), x = (k % 3 - 1) * 0.92 + (row % 2 ? 0.3 : -0.12); A(w, { expr: ['hungry', 'smile', 'wow', 'grin'][(k * 5 + row) % 4], ...run(f, 0, k), headTilt: tilt(f, 5, 0.4, k) }, [700 + x, 0.05 * bob(k), 1.35 + row * 1.15 - (f - 653) * 0.006]); }); break;
    case 'take': { const g = f >= 722; A('oshpaz', { expr: g ? 'beam' : 'hungry', L: g ? fist(0, 0.6) : 'hang', R: g ? 'up' : { a: 'point', b: 'hold', t: osc(0.4) }, propR: g ? 'notes' : null, propL: null, look: g ? 0 : 0.9, headTilt: tilt(f, 6, 0.35) }, [698.95, g ? 0.12 * bob() : 0, -0.9]); break; }
    case 'goal': A('oshpaz', { expr: f < 755 ? 'grin' : 'laugh', ...run(f, 0), L: 'up', R: 'up', propL: 'notes', propR: 'notes', headTilt: tilt(f, 7, 0.4) }, [600, 0.1 * bob(0, 0.45), lerp(-3.2, 1.7, ramp(f, 740, 772))]); break;
    case 'forget': { const t = ramp(f, 784, 830); A('oshpaz', { back: 1, ...run(f, 0), L: 'up', propL: 'notes', headTilt: tilt(f, 7, 0.4) }, [700.42 + 0.1 * t, 0.05 * bob(), lerp(4.6, 7.8, t)]); break; }
    case 'inside': break;
    case 'press': { A('usta', { expr: f < 885 ? 'panic' : 'pain', ...flap(f), headTilt: tilt(f, 9, 0.6) }, [399.42, 0.05 * bob(), -0.95]); break; }
    case 'mount': A('dir', { expr: f < 945 ? 'panic' : 'pain', L: fist(0, 0.8), R: fist(2, 0.8), headTilt: tilt(f, 10, 0.5) }, [400, 0.98 + 0.05 * bob(), 0.3], { blob: false }); break;
    case 'locked': A('sport', { expr: f < 986 ? 'hungry' : f < 1006 ? 'pain' : 'think', L: f < 1006 ? 'hang' : 'chin', R: f < 986 ? 'point' : f < 1006 ? { a: 'point', b: 'hold', t: osc(1.1) } : 'point', look: 0.9, headTilt: tilt(f, 6, f < 1006 && f > 985 ? 0.9 : 0.25) }, [-1.05, 0, -0.95]); break;
    case 'rule': A('sport', { expr: f < 1031 ? 'smile' : f < 1050 ? 'wow' : 'laugh', L: f < 1050 ? 'hang' : 'up', propL: f >= 1050 ? 'notes' : null, R: f < 1031 ? 'point' : 'holdUp', propR: f >= 1031 ? 'card' : null, look: f < 1050 ? 0.8 : 0, headTilt: tilt(f, 6, 0.35) }, [-1.05, f >= 1050 ? 0.08 * bob() : 0, -0.95]); break;
    case 'tank': { const d = f > 1118; [['dir', -1.02, 1.9], ['bibi', 1.02, 1.85]].forEach(([w, x, z], k) => A(w, { expr: d ? 'shock' : k ? 'nervous' : 'sad', ...(d ? flap(f, k) : { L: k ? 'hip' : 'chin', R: k ? 'mouth' : 'hip' }), look: -(k ? 1 : -1) * 0.7, headTilt: tilt(f, 6, d ? 0.6 : 0.2, k) }, [500 + x, d ? 0.08 * bob(k) : 0, z])); break; }
    case 'zero': { A('dir', { expr: f < 1178 ? 'shock' : 'wow', L: 'up', R: 'up', look: 0.6, headTilt: tilt(f, 6, 0.35) }, [499.3, 0.05 * bob(1, 0.6), 1.75]);
      A('dev', { expr: f < 1176 ? 'proud' : 'wink', L: f < 1176 ? fist(0, 0.5) : 'thumb', R: 'holdUp', propR: 'card', headTilt: tilt(f, 6, 0.3) }, [500.62, f < 1176 ? 0.1 * bob() : 0, 1.9]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x, y, z], s)); };

  const spark = (a, x, y, z, s) => { for (let i = 0; i < 3; i++) burst(a + i * 7, x + (i % 2 ? 0.25 : -0.2), y + i * 0.08, z, s, 6); };
  if (S.id === 'hook') { spark(0, 99.55, 0.7, 1.15, 0.8); spark(4, 100.6, 0.75, 1.1, 0.8); spark(18, 99.9, 0.8, 1.2, 0.7); }
  if (S.id === 'nocash') burst(126, 0, 0.22, -1.3, 0.8);
  if (S.id === 'swap') burst(171, 99.35, 2.05, -1.0, 0.95);
  if (S.id === 'cardout') { burst(220, 1.2, 0.95, -0.8, 0.5); burst(238, 0, 0.2, -1.3, 0.8); }
  if (S.id === 'come') bubble(366, 429, -0.62, 1.42, lerp(8.4, 2.5, 1 - (1 - ramp(f, 350, 422)) ** 1.3) - 0.15, 0.48, 'notes', 1.9);
  if (S.id === 'step') { puff(493, -0.55, -0.5, 0.9); puff(494, 0.65, -0.5, 0.9); burst(493, 0, -0.2, -0.4, 1.0); }
  if (S.id === 'goal') burst(755, 600, 0.6, 1.0, 1.1);
  if (S.id === 'press') for (let i = 0; i < 6; i++) { puff(853 + i * 12, 399.75, 0.5, 0.6, 10, 0.75); puff(853 + i * 12, 401.2, 0.5, 0.6, 10, 0.75); }
  if (S.id === 'rule') { burst(1031, -0.7, 0.95, -0.8, 0.5); burst(1040, 0, 0.2, -1.3, 0.8); }
  if (S.id === 'tank') { puff(1122, 499.0, 1.4, 1.1, 18); puff(1123, 501.0, 1.4, 1.1, 18); }
  return out; };
