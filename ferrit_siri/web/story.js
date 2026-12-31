// "Ferrit siri": the ugly cylinder on a laptop cable. 39.36 s, 1181 frames. Shots follow the word starts of the voice-over (transcribe.py)
export const FPS = 30, TOTAL = 1181;
export const SHOTS = [
  { id: 'hook', a: 0, b: 60, set: 'lab' }, { id: 'smooth', a: 61, b: 121, set: 'lab' }, { id: 'slam', a: 122, b: 189, set: 'lab' }, { id: 'order', a: 190, b: 231, set: 'lab' },
  { id: 'laugh', a: 232, b: 297, set: 'gate' }, { id: 'heavy', a: 298, b: 343, set: 'gate' }, { id: 'junk', a: 344, b: 373, set: 'gate' }, { id: 'decor', a: 374, b: 435, set: 'gate' },
  { id: 'awkward', a: 436, b: 509, set: 'gate' }, { id: 'snip', a: 510, b: 566, set: 'gate' }, { id: 'but', a: 567, b: 608, set: 'lab' }, { id: 'crack', a: 609, b: 676, set: 'core' }, { id: 'ring', a: 677, b: 719, set: 'core' },
  { id: 'speed', a: 720, b: 802, set: 'wire' }, { id: 'noise', a: 803, b: 877, set: 'studio' }, { id: 'antenna', a: 878, b: 915, set: 'roof' }, { id: 'hero', a: 916, b: 975, set: 'studio' }, { id: 'absorb', a: 976, b: 1064, set: 'studio' },
  { id: 'av', a: 1065, b: 1128, set: 'studio' }, { id: 'end', a: 1129, b: 1180, set: 'lab' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

const BASE = { az: 62, el: 52, sky: '#e6ecff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#ffe9c4', fogNear: 24, fogFar: 90, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 6, bloom: 0.5, ao: 0.5, rim: 0.12 };
const LIGHT = { gate: { sky: '#e9f0ff', az: 118, fog: '#e4f2ff', sunI: 1.85 }, core: { sky: '#b9b4ff', ground: '#4a3a9a', hemi: 1.55, sunI: 1.9, fogNear: 60, fogFar: 200, bloom: 0.8 }, wire: { sky: '#ffe2c0', ground: '#c06a4a', hemi: 1.9, sunI: 1.6, fog: '#ffd890', fogNear: 14, fogFar: 46, bloom: 0.8 },
  studio: { sky: '#cfc8ff', ground: '#7a4a7a', hemi: 1.6, sunI: 1.6, fog: '#8f7ae0', vig: 0.5, bloom: 0.7 }, roof: { sky: '#a49cff', ground: '#6a3a7a', hemi: 1.45, sun: '#ffd0e0', sunI: 1.4, fogNear: 100, fogFar: 300, bloom: 0.8, vig: 0.5 } };
export const lightFor = (S, f) => ({ ...BASE, ...(LIGHT[S.set] || {}), ...(S.id === 'hook' && f < 12 ? { hemi: 1.45, vig: 0.6, sunI: 1.5 } : {}), ...(S.id === 'noise' ? { gain: '#ffe4ec', hemi: 1.35 } : {}), ...(S.id === 'awkward' || S.id === 'snip' ? { vig: 0.55 } : {}) });
export const worldAt = () => ({});
const CAMS = {
  hook: [ { f: 0, pos: [1.12, 1.45, 3.3], look: [0.62, 1.36, 0.5], fov: 52, roll: -8 }, { f: 12, pos: [0.62, 1.5, 3.3], look: [0.12, 1.42, 0], fov: 50, roll: -3 }, { f: 60, pos: [0.15, 1.65, 3.75], look: [0.0, 1.55, -0.2], fov: 49, roll: 1 } ],
  smooth: [ { f: 61, pos: [-1.3, 1.5, 2.7], look: [-0.95, 1.4, 0], fov: 46, roll: 5 }, { f: 100, pos: [0.0, 1.5, 2.8], look: [0.35, 1.38, 0], fov: 46, roll: 0 }, { f: 121, pos: [0.35, 1.5, 2.6], look: [0.5, 1.36, 0], fov: 45, roll: -2 } ],
  slam: [ { f: 122, pos: [0.35, 0.95, 3.6], look: [0.12, 1.85, 0], fov: 52, roll: 4 }, { f: 136, pos: [0.25, 0.98, 3.5], look: [0.12, 1.5, 0], fov: 52, roll: 3 }, { f: 160, pos: [0.0, 1.35, 4.1], look: [0.06, 1.42, 0], fov: 48, roll: -1 }, { f: 189, pos: [-0.2, 1.45, 3.6], look: [0.06, 1.42, 0], fov: 48, roll: -3 } ],
  order: [ { f: 190, pos: [0.7, 1.5, 3.6], look: [0.16, 1.5, 0], fov: 50, roll: 4 }, { f: 231, pos: [0.1, 1.5, 4.0], look: [0.15, 1.46, 0], fov: 49, roll: -1 } ],
  laugh: [ { f: 232, pos: [99.6, 1.0, 4.1], look: [100, 1.35, 0.6], fov: 50, roll: -5 }, { f: 297, pos: [100.3, 1.25, 4.4], look: [100, 1.32, 0.6], fov: 49, roll: 2 } ],
  heavy: [ { f: 298, pos: [100.4, 0.85, 5.4], look: [99.95, 1.12, 0.8], fov: 50, roll: 4 }, { f: 343, pos: [99.7, 1.0, 5.0], look: [99.68, 1.12, 0.8], fov: 50, roll: -2 } ],
  junk: [ { f: 344, pos: [99.7, 1.35, 4.5], look: [99.95, 1.2, 0.8], fov: 49, roll: -4 }, { f: 373, pos: [99.8, 1.45, 3.9], look: [99.9, 1.2, 0.8], fov: 49, roll: 1 } ],
  decor: [ { f: 374, pos: [99.75, 1.2, 3.2], look: [99.62, 1.25, 0.8], fov: 46, roll: 4 }, { f: 392, pos: [99.9, 1.3, 3.8], look: [99.8, 1.3, 0.6], fov: 48, roll: 1 }, { f: 435, pos: [100.2, 1.4, 5.1], look: [100.12, 1.32, 0.2], fov: 49, roll: -2 } ],
  awkward: [ { f: 436, pos: [100.4, 1.2, 4.2], look: [100.12, 1.35, 0.6], fov: 49, roll: -3 }, { f: 470, pos: [100.15, 1.3, 3.8], look: [100.08, 1.35, 0.6], fov: 48, roll: 1 }, { f: 509, pos: [99.9, 1.35, 3.5], look: [100.05, 1.36, 0.6], fov: 47, roll: 4 } ],
  snip: [ { f: 510, pos: [100.35, 1.15, 4.9], look: [100.08, 1.15, 0.9], fov: 48, roll: 4 }, { f: 566, pos: [100.0, 1.2, 4.4], look: [100.06, 1.15, 0.9], fov: 48, roll: -3 } ],
  but: [ { f: 567, pos: [0.1, 1.3, 5.0], look: [0, 1.35, 1.6], fov: 50, roll: -8 }, { f: 577, pos: [0.05, 1.35, 4.5], look: [0.05, 1.3, 1.6], fov: 48, roll: 2 }, { f: 608, pos: [-0.02, 1.35, 4.5], look: [0.02, 1.3, 1.6], fov: 47, roll: -1 } ],
  crack: [ { f: 609, pos: [200.3, 1.9, 5.7], look: [199.88, 1.5, 0], fov: 46, roll: 4 }, { f: 638, pos: [200.0, 1.7, 5.3], look: [199.88, 1.5, 0], fov: 45, roll: -1 }, { f: 652, pos: [199.9, 1.6, 5.4], look: [199.88, 1.5, 0], fov: 50, roll: -2 }, { f: 676, pos: [199.7, 1.6, 5.0], look: [199.88, 1.5, 0], fov: 49, roll: 1 } ],
  ring: [ { f: 677, pos: [200.4, 1.75, 4.9], look: [199.88, 1.45, 0], fov: 50, roll: -4 }, { f: 719, pos: [199.95, 1.5, 5.2], look: [199.86, 1.4, 0], fov: 49, roll: 1 } ],
  speed: [ { f: 720, pos: [300.35, 1.1, 4.4], look: [300, 1.35, 0], fov: 52, roll: -5 }, { f: 758, pos: [300.0, 1.2, 4.3], look: [300, 1.4, -1], fov: 54, roll: 2 }, { f: 772, pos: [299.9, 1.0, 4.0], look: [300, 1.5, -2], fov: 64, roll: -4 }, { f: 802, pos: [300.2, 1.1, 3.8], look: [300, 1.5, -2], fov: 67, roll: 6 } ],
  noise: [ { f: 803, pos: [400.4, 1.2, 4.4], look: [400, 1.4, 0], fov: 50, roll: 4 }, { f: 877, pos: [399.75, 1.45, 4.9], look: [400, 1.4, 0], fov: 50, roll: -3 } ],
  antenna: [ { f: 878, pos: [500.4, 0.5, 4.4], look: [500, 0.6, 0], fov: 54, roll: 4 }, { f: 892, pos: [500.1, 0.6, 5.4], look: [500, 1.7, 0], fov: 57, roll: 0 }, { f: 915, pos: [499.8, 0.9, 6.5], look: [500, 1.75, 0], fov: 56, roll: -3 } ],
  hero: [ { f: 916, pos: [400.35, 0.8, 3.7], look: [400, 1.75, 0.6], fov: 52, roll: -4 }, { f: 938, pos: [400.1, 0.85, 4.1], look: [400, 1.42, 0.7], fov: 50, roll: 2 }, { f: 975, pos: [399.85, 1.05, 3.9], look: [400, 1.36, 0.8], fov: 47, roll: -2 } ],
  absorb: [ { f: 976, pos: [399.7, 1.2, 4.0], look: [400, 1.2, 0.8], fov: 49, roll: -4 }, { f: 1064, pos: [400.25, 1.25, 4.5], look: [400, 1.25, 0.8], fov: 50, roll: 4 } ],
  av: [ { f: 1065, pos: [400.35, 1.45, 4.6], look: [400, 1.8, -1.2], fov: 52, roll: 4 }, { f: 1092, pos: [400.0, 1.5, 4.5], look: [400, 1.78, -1.2], fov: 52, roll: 0 }, { f: 1128, pos: [399.85, 1.5, 4.9], look: [400, 1.65, -1.2], fov: 51, roll: -2 } ],
  end: [ { f: 1129, pos: [0.25, 1.65, 3.9], look: [0, 1.68, 0], fov: 46, roll: 4 }, { f: 1155, pos: [0, 1.55, 4.5], look: [0, 1.58, 0], fov: 48, roll: 0 }, { f: 1180, pos: [-0.05, 1.55, 4.2], look: [0, 1.58, 0], fov: 47, roll: -2 } ] };
const FOCUS = { lab: [0, 1.1, 0], gate: [100, 1, 0.8], core: [200, 1.5, 0], wire: [300, 1, 0], studio: [400, 1.2, 0.6], roof: [500, 1, 0.3] };
const KICKS = [{ f: 12, a: 0.035 }, { f: 137, a: 0.06 }, { f: 209, a: 0.03 }, { f: 362, a: 0.02 }, { f: 472, a: 0.045 }, { f: 497, a: 0.03 }, { f: 525, a: 0.025 }, { f: 540, a: 0.03 }, { f: 553, a: 0.035 }, { f: 570, a: 0.03 }, { f: 615, a: 0.04 }, { f: 626, a: 0.04 }, { f: 640, a: 0.04 }, { f: 707, a: 0.03 }, { f: 880, a: 0.045 }, { f: 938, a: 0.05 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) { const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) }; }
};
export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2] - 0.0012 * (f - S.a)]; c.roll = c.roll || 0;
  if (S.id === 'speed' || S.id === 'noise') { const k = S.id === 'speed' ? 0.012 * ramp(f, 758, 775) : 0.005; c.look = [c.look[0] + k * Math.sin(f * 2.7), c.look[1] + k * Math.sin(f * 3.3), c.look[2]]; }
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f >= 12 && f < 15 ? 0.16 * (1 - (f - 12) / 3) : 0, f >= 640 && f < 645 ? 0.3 * (1 - (f - 640) / 5) : 0, f >= 938 && f < 942 ? 0.25 * (1 - (f - 938) / 4) : 0, f >= 1087 && f < 1091 ? 0.2 * (1 - (f - 1087) / 4) : 0);
  const F = FOCUS[S.set]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { lab: 7, gate: 9, core: 4, wire: 0, studio: 7, roof: 3 }[S.set], near: 0.12 }; };
const CAST = {
  eng: { outfit: 'lab', shirt: '#ff8a1f', tie: '#2f6fe0', hat: 'hardhat', hatCol: '#ffc21e', moustache: '#8a4a24', glasses: 'round' },
  gul: { outfit: 'overalls', top: '#8fe0d0', pants: '#7a3fc0', hairStyle: 'bun', hair: '#c2451e' }, sar: { outfit: 'apron', top: '#ff6a4a', pants: '#2f4a8a', hat: 'flatcap', hatCol: '#2f8f6a' },
  zuhra: { outfit: 'dress', top: '#ff4f9a', hairStyle: 'pigtails', hair: '#5a2a1a' }, timur: { outfit: 'hoodie', top: '#ff9a1f', hat: 'beanie', hatCol: '#2fa8e0' }, anvar: { outfit: 'trench', top: '#c9a05a', shirt: '#e8f2ff', tie: '#c23b30', hat: 'fedora', hatCol: '#5a3a2a' },
  laylo: { outfit: 'dress', top: '#ffc21e', hairStyle: 'curly', hair: '#3a1a14' }, norbek: { outfit: 'tee', top: '#e8362e', pants: '#2b3566', hairStyle: 'bald', hair: '#4a2a1a', goatee: '#4a2a1a' }, dj: { outfit: 'vest', top: '#23c0b8', hairStyle: 'spiky', hair: '#e8407a' },
  el1: { outfit: 'tee', top: '#2fd0ff', pants: '#1f5ae0', hairStyle: 'spiky', hair: '#ffe92e', shoes: '#ffe92e' }, el2: { outfit: 'tee', top: '#ffe92e', pants: '#ff8a1f', hairStyle: 'spiky', hair: '#2fd0ff', shoes: '#2fd0ff' },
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

const run = (f, dir, k = 0, sp = 2.3) => { const w = mo('Walking', f * sp + k * 9, { amp: 1.7 }); w.mo.lean = 11 * dir; return w; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: f < 14 ? 0 : blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0, w = 0.4) => Math.abs(Math.sin(f * w + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'hook': { const z = f >= 12, j = z ? 0.2 * Math.exp(-(f - 12) / 9) * bob(0, 0.6) : 0; A('eng', { expr: z ? (f < 34 ? 'laugh' : 'proud') : 'hungry', ...(z ? (f < 34 ? flap(f) : { L: 'hip', R: { a: 'thumb', b: 'wave', t: osc(0.3) } }) : { L: 'up', R: 'up' }), headTilt: tilt(f, 6, 0.4), look: z ? 0 : 0.5 }, [0.52, j + 0.12, -0.95]);
      if (f >= 0) { A('sar', { expr: z ? 'beam' : 'shock', ...(z ? { L: { a: 'wave', b: 'up', t: osc(0.5) }, R: 'hang' } : { L: 'hang', R: 'mouth' }), headTilt: tilt(f, 5, 0.3, 1) }, [-1.05, 0.05 + (z ? 0.06 * bob(1) : 0), -1.3]); } break; }
    case 'smooth': { const x = lerp(-0.75, 0.62, smooth(ramp(f, 61, 108))); A('eng', { expr: f < 78 ? 'smile' : f < 104 ? 'bliss' : 'sly', ...(f < 110 ? mo('Walking', f * 1.1, { arms: false }) : {}), L: f < 104 ? 'hip' : 'chin', R: 'point', look: 0.6, headTilt: tilt(f, 5, 0.18) }, [x - 0.35, 0.1, -0.7]); break; }
    case 'slam': { const h = f >= 137, j = h ? 0.34 * Math.exp(-(f - 137) / 7) * bob(0, 0.5) : 0, ug = f >= 161;
      A('gul', { expr: !h ? 'smile' : ug ? 'pain' : 'shock', L: h && !ug ? 'up' : 'hang', R: h ? (ug ? { a: 'mouth', b: 'chin', t: osc(0.3) } : 'up') : 'hang', look: ug ? -0.7 : 0.5, headTilt: ug ? tilt(f, 9, 0.25) : tilt(f, 4, 0.3) }, [-0.74, 0.1 + j, -0.8]);
      A('sar', { expr: !h ? 'neutral' : ug ? 'nervous' : 'panic', L: h ? (ug ? 'point' : 'up') : 'hang', R: h && !ug ? 'up' : 'hip', look: ug ? 0.4 : -0.4, headTilt: tilt(f, 6, 0.28, 2) }, [0.86, 0.1 + j * 0.8, -0.85]); break; }
    case 'order': { const c = f >= 209; A('eng', { expr: c ? 'proud' : 'stern', L: 'hip', R: c ? 'thumb' : { a: 'point', b: 'wave', t: osc(0.6) }, look: c ? 0 : 0.6, talk: c ? 0 : talk(f, 190, 208), headTilt: tilt(f, 6, 0.35) }, [-0.55, 0.2 + (c ? 0.1 * Math.exp(-(f - 209) / 6) : 0), -0.9]);
      A('gul', { expr: c ? 'beam' : 'nervous', L: c ? 'up' : 'point', R: 'hang', look: -0.6, headTilt: tilt(f, 5, 0.3) }, [0.95, 0.06, -0.72]); break; }
    case 'laugh': { [['timur', -0.78, 0.55, 'R'], ['zuhra', 0.8, 0.6, 'L'], ['anvar', 0.02, -0.55, '']].forEach(([w, x, z, s], k) => { const m = mo(k === 2 ? 'Laughing' : 'Laughing', (f - 232) * 1.6 + k * 40, { arms: false }); A(w, { expr: f < 262 && k === 2 ? 'think' : 'laugh', ...m, ...(s === 'R' ? { R: 'point', L: 'hip' } : s === 'L' ? { L: 'point', R: { a: 'mouth', b: 'wave', t: osc(0.35) } } : f < 262 ? { L: 'hip', R: 'chin' } : { L: 'up', R: 'wave' }), headTilt: tilt(f, 8, 0.55, k) }, [100 + x, 0.05 * bob(k, 0.55) + (k === 2 ? 0.12 : 0), z]); }); break; }
    case 'heavy': { const x = lerp(0.6, 0.15, ramp(f, 298, 343)) - 1.05; const w = mo('Walking', f * 1.5, { amp: 1.5, arms: false }); w.mo.lean = -17 + 3 * Math.sin(f * 0.4); A('timur', { expr: f < 322 ? 'pain' : 'panic', ...w, L: 'hold', R: 'mouth', look: -0.4, headTilt: tilt(f, 5, 0.4) }, [100 + x + 0.12, 0, 0.75]); A('laylo', { expr: 'shock', L: 'mouth', R: 'point', look: -0.5, headTilt: tilt(f, 5, 0.3) }, [100.45, 0.03, -0.95]); break; }
    case 'junk': { const t = f >= 348; A('anvar', { expr: f < 362 ? 'bored' : 'smirk', L: t ? 'wave' : 'point', R: f < 362 ? 'hip' : { a: 'hip', b: 'wave', t: osc(0.4) }, look: -0.7, headTilt: tilt(f, 6, 0.3) }, [100.5, 0, 0.85]); break; }
    case 'decor': { A('zuhra', { expr: f < 402 ? 'bliss' : 'beam', L: 'hip', R: { a: 'wave', b: 'up', t: osc(0.25) }, headTilt: tilt(f, 7, 0.2), look: tilt(f, 1, 0.15) }, [99.58, 0, 0.98]); break; }
    case 'awkward': { const h1 = f >= 472, sway = h1 ? -14 * Math.exp(-((f - 472) % 25) / 7) : 0; A('norbek', { expr: f < 455 ? 'think' : !h1 ? 'neutral' : f < 480 ? 'pain' : 'dizzy', L: h1 ? 'mouth' : 'hold', R: h1 ? (f < 484 ? 'up' : 'chin') : 'hold', look: h1 ? 0 : -0.1, headTilt: r1(sway + (h1 ? 5 * Math.sin(f * 0.4) : 0)), mo: { root: [0, 0], lean: r1(sway * 0.5), legs: null } }, [99.88, 0, 0.62]); globalThis.SPIN = -f * 0.35; if (f >= 480) out[out.length - 1].key += f; break; }
    case 'snip': { const near = [525, 540, 553].some((c) => f >= c - 3 && f < c + 5); A('norbek', { expr: near ? 'pain' : 'angry', L: 'wave', R: 'point', look: 0.3, headTilt: tilt(f, 8, 0.5), mo: { root: [0, 0], lean: r1(near ? 5 : -2), legs: null } }, [99.92, 0, 0.45]); break; }
    case 'but': { const t = back(ramp(f, 564, 574)); A('eng', { expr: f < 588 ? 'stern' : 'sly', L: { a: 'wave', b: 'up', t: f < 588 ? osc(0.6) : 0 }, R: 'holdUp', talk: talk(f, 570, 588), look: f < 588 ? 0 : 0.7, headTilt: tilt(f, 6, 0.3) }, [-0.24, -1.5 + 1.5 * t, 2.1]); break; }
    case 'crack': if (f < 640) A('eng', { expr: f < 636 ? 'think' : 'shock', L: 'hip', R: 'chin', look: 0.7, headTilt: tilt(f, 5, 0.2) }, [199.12, 0, 0.75]); else A('eng', { expr: f < 655 ? 'shock' : 'hungry', L: 'up', R: f < 655 ? 'up' : 'point', look: 0.7, headTilt: tilt(f, 6, 0.3) }, [198.98, 0.05 * bob(), 0.6]); break;
    case 'ring': { const s = f >= 700; A('eng', { expr: s ? 'wink' : 'proud', L: s ? 'hip' : { a: 'wave', b: 'up', t: osc(0.3) }, R: s ? 'mouth' : 'point', look: 0.6, headTilt: tilt(f, 6, 0.22) }, [199.12, 0, 1.0]); break; }
    case 'speed': { const fast = f >= 762, sp = fast ? 5 : 2.6; [['el1', -0.55, 0.2], ['el2', 0.55, -0.35], ['el2', -0.15, -2.6], ['el1', 0.75, -4.4], ['el1', -0.8, -6.2], ['el2', 0.3, -8.2]].forEach(([w, x, z], k) => A(w, { expr: fast ? (k % 2 ? 'panic' : 'laugh') : k % 2 ? 'grin' : 'beam', ...run(f, k % 2 ? 0.3 : -0.3, k, sp), ...(fast ? (k % 2 ? flap(f, k) : {}) : {}), headTilt: tilt(f, 6, 0.5, k) }, [300 + x + 0.1 * Math.sin(f * 0.14 + k), 0.1 * bob(k, fast ? 0.8 : 0.5), z + (fast ? 0.25 * Math.sin(f * 0.2 + k * 2) : 0)], { pk: 'k' + k })); break; }
    case 'noise': { const lk = f >= 833 && f < 856; A('laylo', { expr: lk ? 'nervous' : 'pain', L: lk ? 'chin' : 'up', R: lk ? 'wave' : 'mouth', look: lk ? tilt(f, 1, 0.5) : 0, headTilt: tilt(f, 9, 0.7) }, [399.2, 0, 0.1]); A('dj', { expr: lk ? 'think' : 'panic', L: lk ? 'hip' : 'mouth', R: lk ? 'chin' : 'up', look: lk ? tilt(f, 1, 0.5, 2) : 0, headTilt: tilt(f, 9, 0.75, 2) }, [400.82, 0.05 * bob(1, 0.7), 0.05]); break; }
    case 'antenna': A('norbek', { expr: 'panic', ...run(f, -1, 0, 2.6), ...flap(f), headTilt: tilt(f, 8, 0.5) }, [500.85 + 0.006 * (f - 878), 0.0, 0.6], { s: 0.72, g0: -9 }); break;
    case 'hero': { const h = f >= 938; A('laylo', { expr: h ? 'beam' : 'shock', L: h ? { a: 'wave', b: 'up', t: osc(0.5) } : 'hang', R: h ? 'point' : 'wave', look: 0.6, headTilt: tilt(f, 5, 0.3) }, [399.12, h ? 0.07 * bob() : 0, -0.1]); A('dj', { expr: h ? 'laugh' : 'hungry', R: h ? { a: 'wave', b: 'up', t: osc(0.5, 1) } : 'wave', L: h ? 'point' : 'hang', look: -0.6, headTilt: tilt(f, 5, 0.3, 2) }, [400.88, h ? 0.07 * bob(1) : 0, -0.1]); break; }
    case 'absorb': { const g = f >= 1020; A('laylo', { expr: g ? 'beam' : 'shock', L: { a: 'wave', b: 'up', t: osc(0.35) }, R: 'point', look: 0.7, headTilt: r1(5 + 4 * Math.sin(f * 0.4)) }, [399.14, 0.03 * bob(), -0.25]); A('dj', { expr: g ? 'laugh' : 'hungry', R: { a: 'wave', b: 'up', t: osc(0.35, 2) }, L: 'point', look: -0.7, headTilt: r1(-5 + 4 * Math.sin(f * 0.4)) }, [400.86, 0.03 * bob(1), -0.25]); break; }
    case 'av': { const c = f >= 1087; [['laylo', -0.62, 1.0], ['dj', 0.66, 0.95]].forEach(([w, x, z], k) => A(w, { expr: c ? (k ? 'laugh' : 'beam') : 'bliss', ...mo(k ? 'Victory' : 'Cheering', (f - 1065) * 1.5 + k * 30, { legs: true, amp: 1.5 }), headTilt: tilt(f, 9, 0.42, k) }, [400 + x, 0.09 * bob(k, 0.42), z - 0.2])); break; }
    case 'end': { const w = f >= 1152; A('eng', { expr: w ? 'wink' : 'proud', L: { a: 'wave', b: 'up', t: osc(0.4) }, R: w ? 'thumb' : { a: 'wave', b: 'up', t: osc(0.4, 1) }, headTilt: tilt(f, 5, 0.25) }, [0.0, 0.9 + 0.05 * bob(), -1.1]);
      [['timur', -0.92, -0.55], ['zuhra', 0.95, -0.6]].forEach(([n, x, z], k) => A(n, { expr: k ? 'beam' : 'laugh', ...flap(Math.floor(f / 2), k), headTilt: tilt(f, 7, 0.4, k) }, [x, 0.06 + 0.13 * bob(k, 0.42), z])); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  // card centre sits ~1.07*s above y, so effects are placed by their centre here
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y - 0.3 * s, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2(0.24 + 0.76 * (f - a) / n); out.push(FX('b' + t + c, (p) => { p.g.translate(50, 250); T.fxBurst(p, t, c, 12, 60, 240); }, [x, y - 1.07 * s, z], s)); };
  const star = (a, b, x, y, z, s) => { if (f < a || f > b) return; const t = q2(((f - a) % 14) / 14), k = Math.sin(t * Math.PI); out.push(FX('st' + t, (p) => { const g = p.g; g.translate(300, 500); g.rotate(t * 0.8); g.scale(k + 0.01, k + 0.01); g.beginPath(); for (let i = 0; i < 8; i++) { const r = i % 2 ? 34 : 150, q = i * Math.PI / 4; g.lineTo(Math.cos(q) * r, Math.sin(q) * r); } g.closePath(); g.fillStyle = '#fffbe0'; g.fill(); g.lineWidth = 12; g.lineJoin = 'round'; g.strokeStyle = '#2b1f1c'; g.stroke(); }, [x, y - 1.07 * s, z], s)); };
  if (S.id === 'hook') { burst(12, 0.42, 1.12, 0.75, 0.9, 12); burst(14, -0.1, 1.5, 0.5, 1.1, 12, '#7fe8ff'); if (f < 12) burst(Math.floor(f / 4) * 4, 0.12 + 0.81 * (1 - (f / 12) ** 2), 1.03 + 0.21 * (1 - (f / 12) ** 2), 0.5 + 0.5 * (1 - (f / 12) ** 2), 0.42, 4, '#9fefff'); star(26, 60, -0.75, 1.75, 0.4, 0.2); star(33, 60, 0.05, 1.95, 0.3, 0.16); }
  if (S.id === 'smooth') { star(70, 121, lerp(-1.5, 0.95, smooth(ramp(f, 66, 112))), 1.13, 0.45, 0.17); }
  if (S.id === 'slam') { burst(137, 0.12, 1.05, 0.7, 1.3, 9); puff(138, -0.45, 0.95, 0.6, 0.8); puff(138, 0.7, 0.95, 0.6, 0.8); puff(141, 0.1, 0.9, 0.75, 0.7); }
  if (S.id === 'order') { burst(209, 0.12, 1.1, 0.75, 1.1, 10); puff(210, -0.4, 1.0, 0.6, 0.55); puff(210, 0.65, 1.0, 0.6, 0.55); }
  if (S.id === 'heavy') { for (let i = 0; i < 6; i++) puff(300 + i * 7, 100 + lerp(0.6, 0.15, i * 7 / 45) + 0.6, 0.12, 1.1, 0.6, 14); }
  if (S.id === 'junk') { burst(362, 99.45, 1.1, 1.4, 0.8, 9); puff(362, 99.3, 0.95, 1.4, 0.5); }
  if (S.id === 'decor') { star(376, 435, 99.75, 1.08, 1.3, 0.16); star(383, 435, 99.35, 0.95, 1.3, 0.13); star(400, 435, 100.95, 1.5, 0.2, 0.16); star(407, 435, 100.5, 1.1, 0.25, 0.15); star(412, 435, 100.8, 2.3, 0.0, 0.22); }
  if (S.id === 'awkward') { burst(472, 100.2, 1.6, 0.95, 0.85, 9); burst(497, 100.2, 1.6, 0.95, 0.65, 8); }
  if (S.id === 'snip') for (const c of [525, 540, 553]) burst(c, 100.27, 1.05, 1.4, c === 553 ? 0.95 : 0.7, 8);
  if (S.id === 'crack') { burst(615, 200.2, 2.05, 0.7, 0.9, 8); burst(626, 200.2, 2.05, 0.7, 1.0, 8); burst(640, 200, 1.5, 0.9, 1.9, 12, '#9ff4ff'); }
  if (S.id === 'ring') { burst(707, 200, 1.5, 0.9, 1.3, 9); }
  if (S.id === 'antenna') { puff(879, 499.7, 0.0, 0.9, 1.0); puff(880, 500.4, 0.0, 0.9, 1.0); }
  if (S.id === 'hero') { burst(938, 400, 1.12, 1.35, 1.6, 12); star(950, 975, 400.36, 1.38, 1.3, 0.2); star(957, 975, 399.7, 1.0, 1.3, 0.15); }
  if (S.id === 'av') { burst(1087, 400, 1.82, -1.4, 1.8, 11, '#fff3a0'); }
  if (S.id === 'end') { star(1130, 1180, -0.55, 1.95, 0.0, 0.24); star(1137, 1180, 0.55, 1.55, 0.05, 0.18); star(1160, 1180, 0.42, 0.9, 1.3, 0.16); }
  return out; };
