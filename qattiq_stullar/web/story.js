// "Qattiq stullar" test, 6.33 s. Words: restorani 23-40, egasi 40-56, zaldagi 56-70, yumshoq 70-86, divanlarni 86-104, olib 104-113, tashlab 113-124 |
// o'rniga 127-143, qattiq 143-161, stullar 161-176, qo'ydirdi 176-188.
export const FPS = 30, TOTAL = 190;
export const SHOTS = [
  { id: 'hook', a: 0, b: 39 }, { id: 'hall', a: 40, b: 69 }, { id: 'sofa', a: 70, b: 126 }, { id: 'slam', a: 127, b: 160 }, { id: 'wide', a: 161, b: 189 } ];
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
export const lightFor = (S, f) => ({ ...BASE, ...(S.id === 'sofa' && f < 104 ? { gain: '#fff4e0' } : {}), ...(S.id === 'slam' ? { gain: '#f4f4ff', hemi: 1.6 } : {}) });

const YANK = 105, C0 = 131, LAND = [144, 148];
const yx = (f) => { const t = ramp(f, YANK, YANK + 14); return 9 * t * t * (3 - 2 * t) ; };
export const worldAt = (f) => ({
  sofas: f < 127, sofaX: f < YANK ? (f > 97 ? -0.10 * smooth(ramp(f, 97, YANK)) : 0) : yx(f) - 0.10 * (1 - ramp(f, YANK, YANK + 3)), sofaTilt: f < YANK ? 0 : 0.10 * Math.sin(ramp(f, YANK, YANK + 14) * Math.PI),
  sink: f < YANK ? [1 + 0.7 * Math.sin(f * 0.16), 1 + 0.7 * Math.sin(f * 0.16 + 1.5)] : [0, 0], chair0: f < 127 ? 1e6 : C0, shake: f >= C0 ? Math.max(0, 1 - (f - LAND[0]) / 40) : 0,
  sq: 0.16 * Math.exp(-f / 9) * Math.cos(f * 0.75) });

const CAMS = {
  hook: [ { f: 0, pos: [0.25, 1.28, -1.45], look: [0.0, 1.32, -2.5], fov: 44, roll: -5 }, { f: 15, pos: [0.2, 1.85, -0.1], look: [0.0, 1.78, -3.4], fov: 47, roll: 0 }, { f: 39, pos: [0.05, 1.85, -0.35], look: [0.0, 1.82, -3.4], fov: 45, roll: 1 } ],
  hall: [ { f: 40, pos: [-2.6, 1.7, 5.0], look: [-1.2, 1.35, 0.4], fov: 56, roll: 2 }, { f: 69, pos: [-0.7, 1.6, 6.0], look: [-0.25, 1.15, 0.4], fov: 52, roll: -1 } ],
  sofa: [ { f: 70, pos: [1.5, 0.85, 4.6], look: [0, 0.98, 0.4], fov: 42, roll: 2 }, { f: 103, pos: [-0.8, 1.2, 5.9], look: [-0.45, 1.05, 0.4], fov: 48, roll: 0 }, { f: 110, pos: [0, 1.2, 5.6], look: [0.05, 1.15, 0.4], fov: 46, roll: -3 }, { f: 126, pos: [0, 1.2, 5.3], look: [0, 1.15, 0.4], fov: 45, roll: 0 } ],
  slam: [ { f: 127, pos: [0.9, 0.55, 4.4], look: [0, 1.25, 0.4], fov: 48, roll: 4 }, { f: 146, pos: [0.4, 0.75, 4.3], look: [0, 1.05, 0.4], fov: 46, roll: 1 }, { f: 160, pos: [0.0, 1.05, 4.5], look: [0, 1.05, 0.4], fov: 43, roll: -1 } ],
  wide: [ { f: 161, pos: [0.2, 1.4, 5.4], look: [0, 1.0, 0.2], fov: 52, roll: -2 }, { f: 189, pos: [-0.1, 1.65, 7.0], look: [0, 1.05, 0.2], fov: 58, roll: 0 } ] };
const KICKS = [{ f: 0, a: 0.03 }, { f: YANK, a: 0.025 }, { f: C0, a: 0.04 }, { f: C0 + 3, a: 0.03 }, { f: LAND[0], a: 0.045 }, { f: LAND[1], a: 0.045 }, { f: 168, a: 0.03 }, { f: 173, a: 0.025 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};

export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]];
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  const fl = (a, n, k) => (f >= a && f < a + n ? k * (1 - (f - a) / n) : 0);
  c.flash = Math.max(fl(40, 3, 0.22), fl(127, 3, 0.22), fl(161, 3, 0.22)); c.shadowAt = S.id === 'hook' ? [0, 0, -2] : [0, 0, 1]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f);
  if (S.id === 'hook') return { focus: lerp(dist(C.pos, [0, 1.3, -2.4]), dist(C.pos, [0, 1.6, -3.3]), smooth(ramp(f, 8, 20))), cinf: 26, near: 0.6 };
  return { focus: dist(C.pos, [0, 1, 0.9]), cinf: S.id === 'wide' ? 9 : 16 }; };

const CAST = {
  owner: { outfit: 'suit', top: '#2b3566', tie: '#ffcf30', hairStyle: 'hair', hair: '#4a4550', moustache: '#3a3038' },
  jasur: { outfit: 'hoodie', top: '#2f9be8', hairStyle: 'hair', hair: '#2a1f24' },
  lola: { outfit: 'hoodie', top: '#8a4fe0', hairStyle: 'pigtails', hair: '#7a3d20', print: '#ffd23f' },
  bek: { outfit: 'tee', top: '#3fae5a', hairStyle: 'curly', hair: '#2a1d1a' },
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

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const sit = opts.pose === 'sit', o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? (sit ? SEAT : 975);
    out.push({ key: who + JSON.stringify(o) + cy, draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: 0, ...extra }); };
  const bg = (who, x, z, k, expr) => A(who, { pose: 'sit', expr, L: 'hold', R: k % 2 ? 'hang' : 'holdUp', propR: k % 2 ? null : 'coffee', headTilt: r1(3 * Math.sin(f * 0.1 + k)) }, [x, 0.06, z]);
  const relax = (k) => ({ headTilt: r1((k ? 7 : -7) + 3 * Math.sin(f * 0.11 + k)), squash: Math.round((0.03 + 0.025 * Math.sin(f * 0.16 + k * 1.5)) * 200) / 200 });
  const loungers = () => { A('jasur', { pose: 'sit', expr: 'bliss', L: 'up', R: 'hold', ...relax(0) }, [-0.48, 0.02, 0.72]); A('lola', { pose: 'sit', expr: f < 88 ? 'sleepy' : 'bliss', L: 'hold', R: 'holdUp', propR: 'coffee', ...relax(1) }, [0.48, 0.02, 0.72]); };
  switch (S.id) {
    case 'hook': { const t = back(ramp(f, 5, 17), 1.9);
      A('owner', { expr: f < 24 ? 'proud' : 'sly', L: f < 26 ? { a: 'hip', b: 'up', t: r1(Math.max(0, Math.min(1, ramp(f, 8, 15) - ramp(f, 22, 27)))) } : 'hip', R: f < 26 ? { a: 'hip', b: 'up', t: r1(Math.max(0, Math.min(1, ramp(f, 8, 15) - ramp(f, 22, 27)))) } : 'chin', headTilt: r1(5 * Math.sin(f * 0.22)), look: f > 26 ? 0.8 : 0 }, [0, lerp(-1.0, 0.52, t), -3.5], { blob: false }); break; }
    case 'hall': { loungers(); bg('bek', -3.0, 0.3, 1, 'bliss'); bg('aziz', 3.0, 0.3, 2, 'smile');
      A('owner', { expr: f < 55 ? 'stern' : 'sly', ...mo('Walking', (f - 40) * 1.1, { noR: true }), R: f > 50 ? 'point' : 'hip', look: 0.8 }, [lerp(-2.2, -1.25, smooth(ramp(f, 40, 62))) + 0.1, 0, 2.2]); break; }
    case 'sofa': {
      if (f < YANK) { loungers(); if (f >= 86) A('owner', { expr: f < 96 ? 'sly' : 'proud', ...(f < 96 ? mo('Walking', f, { noR: true }) : {}), L: f < 96 ? 'hang' : 'hold', R: 'point', look: 0.6, headTilt: f > 96 ? -8 : 0 }, [lerp(-3.0, -1.62, smooth(ramp(f, 86, 98))) - 0.10 * smooth(ramp(f, 97, YANK)), 0, 0.95]); }
      else { const drop = ramp(f, 121, 127), dy = -0.35 * drop * drop, wob = (k) => r1(6 * Math.sin(f * 0.9 + k));
        A('jasur', { pose: 'sit', expr: f < 110 ? 'shock' : 'panic', L: f % 6 < 3 ? 'up' : 'wave', R: f % 6 < 3 ? 'wave' : 'up', headTilt: wob(0), look: f < 114 ? 0.8 : 0 }, [-0.48, 0.10 + 0.04 * Math.sin(f * 0.5) + dy, 0.72]);
        A('lola', { pose: 'sit', expr: f < 111 ? 'shock' : 'panic', L: f % 6 < 3 ? 'wave' : 'up', R: f % 6 < 3 ? 'up' : 'wave', headTilt: wob(2), look: f < 114 ? 0.8 : 0 }, [0.48, 0.10 + 0.04 * Math.sin(f * 0.5 + 1) + dy, 0.72]);
        if (f < YANK + 14) A('owner', { expr: 'proud', ...mo('Running' in MOC ? 'Running' : 'Walking', f * 1.8, { arms: false }), L: 'point', R: 'point', headTilt: 10 }, [-1.72 + yx(f), 0, 1.1]); }
      break; }
    case 'slam': ['jasur', 'lola'].forEach((w, k) => { const x = k ? 0.5 : -0.5, d = f - LAND[k], air = d < 0, q = Math.min(1, -d / 16);
        const y = air ? 2.3 * q * q + 0.1 * q : d < 9 ? 0.14 * Math.abs(Math.sin(d / 9 * Math.PI)) : 0;
        A(w, { pose: 'sit', expr: air ? 'panic' : 'pain', L: air ? (f % 4 < 2 ? 'up' : 'wave') : d < 9 ? 'wave' : 'hang', R: air ? (f % 4 < 2 ? 'wave' : 'up') : d < 9 ? 'wave' : 'hang', headTilt: air ? r1(8 * Math.sin(f)) : r1(10 * Math.exp(-d / 6) * Math.cos(d)), squash: air ? -0.05 : Math.round(0.2 * Math.exp(-d / 4) * Math.cos(d * 0.9) * 100) / 100 }, [x, y, 0.72]); }); break;
    case 'wide': { A('jasur', { pose: 'sit', expr: 'pain', L: 'hold', R: 'hang', headTilt: r1(4 * Math.sin(f * 0.8)) }, [-0.48, 0, 0.72]); A('lola', { pose: 'sit', expr: 'stern', L: 'hang', R: 'hold', headTilt: r1(-4 * Math.sin(f * 0.5)) }, [0.48, 0, 0.72]);
      const t = back(ramp(f, 163, 173), 1.6); A('owner', { expr: 'proud', L: 'hip', R: 'thumb', headTilt: r1(5 * Math.sin(f * 0.3)) }, [lerp(-2.6, -0.5, t), 0, 4.1]); A('bek', { pose: 'sit', expr: 'pain', L: 'hang', R: 'hip', headTilt: r1(5 * Math.sin(f * 0.7)) }, [1.2, f < 168 ? 2.2 * (1 - ramp(f, 161, 168)) ** 1 : 0, 2.25]); break; }
  }
  return out;
};
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, 0, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const stars = (a, x, y, z, s, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('s' + t, (p) => T.fxStars(p, t), [x, y, z], s)); };
  if (S.id === 'sofa') { puff(YANK, -1.3, 1.0, 0.8); puff(YANK + 3, -0.2, 0.9, 0.9); puff(YANK + 6, 1.0, 0.9, 1.0); }
  if (S.id === 'slam') { puff(C0, -0.9, 1.0, 0.7); puff(C0 + 3, 0.95, 1.0, 0.7); LAND.forEach((l, k) => { const x = k ? 0.5 : -0.5; burst(l, x, 0.0, 1.0, 0.8, 8); stars(l + 2, x + 0.05, 0.86, 1.0, 0.5, 13); }); }
  if (S.id === 'wide') { for (const [x, z, d] of [[-1.4, 2.4, 33], [1.4, 2.4, 36], [-1.55, -0.3, 31], [1.55, -0.3, 32]]) puff(C0 + d, x, z, 0.8); }
  return out; };
