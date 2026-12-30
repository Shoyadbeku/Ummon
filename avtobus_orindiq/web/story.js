// "Avtobus o'rindig'i": why bus and metro seats have a crazy pattern. 39.85 s, 1196 frames.
export const FPS = 30, TOTAL = 1196;
export const SHOTS = [
  { id: 'open', a: 0, b: 58, set: 'street' }, { id: 'metro', a: 59, b: 91, set: 'metro' }, { id: 'pretty', a: 92, b: 150 }, { id: 'pick', a: 151, b: 186, set: 'shop' }, { id: 'hyp', a: 187, b: 213, set: 'hyp' },
  { id: 'unroll', a: 214, b: 275 }, { id: 'laugh', a: 276, b: 306 }, { id: 'dizayn', a: 307, b: 368, set: 'shop' }, { id: 'ugly', a: 369, b: 428 }, { id: 'jury', a: 429, b: 476, set: 'stage' },
  { id: 'gossip', a: 477, b: 519 }, { id: 'carpet', a: 520, b: 587 }, { id: 'but', a: 588, b: 631 }, { id: 'secret', a: 632, b: 713, set: 'secret' },
  { id: 'one', a: 714, b: 764, set: 'hero' }, { id: 'spots', a: 765, b: 835, set: 'hero' }, { id: 'stare', a: 836, b: 871, flip: 1 }, { id: 'swap', a: 872, b: 932, set: 'depot' },
  { id: 'geo', a: 933, b: 999, set: 'hero' }, { id: 'years', a: 1000, b: 1043, set: 'hero' }, { id: 'hide', a: 1044, b: 1095, set: 'hero' }, { id: 'clean', a: 1096, b: 1153 }, { id: 'end', a: 1154, b: 1195, set: 'hero' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 22, fogFar: 90,
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.flip ? { az: -62 } : {}),
  ...(S.set === 'street' ? { fogNear: 60, fogFar: 260, fog: '#cfe4ff', shadowExt: 12, az: 62, el: 48, sunI: 1.9, skyTop: '#2f8bf0', skyHor: '#cfeaff' } : {}),
  ...(S.set === 'hero' ? { az: 70, el: 48, shadowExt: 5 } : {}), ...(S.set === 'depot' ? { az: 60, shadowExt: 7 } : {}), ...(S.set === 'shop' ? { gain: '#fff6e6' } : {}),
  ...(S.id === 'but' ? { sky: '#8f9af0', hemi: 1.05, sunI: 0.9, vig: 0.75, gain: '#e6e8ff' } : {}), ...(S.set === 'secret' ? { sky: '#c0b4ff', hemi: 1.35, sunI: 1.5, vig: 0.62, bloom: 0.8 } : {}),
  ...(S.set === 'stage' ? { vig: 0.55, shadowExt: 6 } : {}), ...(S.id === 'carpet' ? { gain: '#fff0dc', sun: '#ffdca8' } : {}), ...(S.id === 'clean' || S.id === 'end' ? { hemi: 1.9, bloom: 0.7 } : {}) });
export const worldAt = () => ({});
export const busZ = (f) => lerp(1.8, 3.5, 1 - Math.pow(1 - ramp(f, 0, 24), 2.4)) + 0.05 * ramp(f, 24, 58);
export const rollZ = (f) => lerp(-3.6, 5.3, Math.pow(ramp(f, 214, 273), 1.1));
const CAMS = {
  open: [ { f: 0, pos: [101.0, 0.7, 7.2], look: [100, 2.75, 1], fov: 62, roll: -8 }, { f: 22, pos: [100.7, 0.8, 8.0], look: [100, 3.0, 2], fov: 62, roll: -2 }, { f: 58, pos: [99.7, 1.6, 9.0], look: [100.05, 3.35, 2], fov: 52, roll: 2 } ],
  metro: [ { f: 59, pos: [300.5, 1.35, 5.2], look: [300, 1.5, 0], fov: 50, roll: 3 }, { f: 72, pos: [300.1, 1.35, 4.8], look: [300, 1.4, 0], fov: 50, roll: 0 }, { f: 91, pos: [299.95, 1.25, 4.0], look: [300, 1.15, -1], fov: 50, roll: -2 } ],
  pretty: [ { f: 92, pos: [0.3, 1.3, 6.2], look: [0, 1.2, 0], fov: 52, roll: -3 }, { f: 150, pos: [-0.1, 1.5, 5.8], look: [0, 1.1, 0], fov: 54, roll: 2 } ],
  pick: [ { f: 151, pos: [200.4, 1.6, 5.6], look: [200, 1.45, 1], fov: 48, roll: 3 }, { f: 172, pos: [200, 1.55, 5.2], look: [200, 1.4, 1], fov: 48, roll: 0 }, { f: 186, pos: [199.95, 1.5, 4.2], look: [200, 1.32, 1], fov: 48, roll: -3 } ],
  hyp: [ { f: 187, pos: [600, 1.55, 3.6], look: [600, 1.5, 0], fov: 46, roll: -8 }, { f: 213, pos: [600, 1.6, 2.7], look: [600, 1.55, 0], fov: 46, roll: 9 } ],
  unroll: [ { f: 214, pos: [0.3, 1.0, 5.6], look: [0, 1.05, -3], fov: 50, roll: -3 }, { f: 250, pos: [0.1, 1.2, 6.3], look: [0, 1.05, -2], fov: 54, roll: 1 }, { f: 275, pos: [0, 1.35, 6.4], look: [0, 1.0, -1], fov: 56, roll: 3 } ],
  laugh: [ { f: 276, pos: [0.4, 1.15, 6.3], look: [0, 1.15, 1], fov: 50, roll: 4 }, { f: 306, pos: [-0.2, 1.25, 5.9], look: [0, 1.2, 1], fov: 50, roll: -3 } ],
  dizayn: [ { f: 307, pos: [200.6, 1.35, 6.7], look: [200, 1.25, 1], fov: 48, roll: -4 }, { f: 349, pos: [200, 1.4, 6.5], look: [200, 1.2, 1], fov: 48, roll: 0 }, { f: 368, pos: [199.7, 1.2, 6.3], look: [200, 1.15, 1], fov: 48, roll: 4 } ],
  ugly: [ { f: 369, pos: [-0.4, 1.2, 6.4], look: [0, 1.2, 1.6], fov: 50, roll: -3 }, { f: 394, pos: [-0.2, 1.25, 6.1], look: [0, 1.2, 1.6], fov: 48, roll: 0 }, { f: 428, pos: [0.25, 1.3, 5.8], look: [0, 1.25, 1.6], fov: 48, roll: 3 } ],
  jury: [ { f: 429, pos: [500.6, 1.45, 6.0], look: [500, 1.35, 0], fov: 48, roll: 3 }, { f: 476, pos: [499.95, 1.6, 6.0], look: [500, 1.5, 0], fov: 48, roll: -2 } ],
  gossip: [ { f: 477, pos: [0.4, 1.35, 6.3], look: [0, 1.25, 1.4], fov: 48, roll: -3 }, { f: 519, pos: [0, 1.45, 6.0], look: [0, 1.25, 0.5], fov: 54, roll: 1 } ],
  carpet: [ { f: 520, pos: [0, 1.5, 5.6], look: [0, 1.25, 0], fov: 58, roll: 1 }, { f: 541, pos: [0.1, 1.5, 6.3], look: [0, 1.2, 0], fov: 58, roll: -2 }, { f: 587, pos: [-0.12, 1.35, 6.2], look: [0, 1.15, 0], fov: 53, roll: 2 } ],
  but: [ { f: 588, pos: [0.5, 1.3, 5.3], look: [0, 1.3, 1.6], fov: 46, roll: 3 }, { f: 631, pos: [0.05, 1.5, 3.8], look: [0, 1.5, 1.6], fov: 44, roll: -3 } ],
  secret: [ { f: 632, pos: [700.3, 1.5, 6.6], look: [700, 1.75, 0], fov: 46, roll: -2 }, { f: 668, pos: [700, 1.6, 6.2], look: [700, 1.8, 0], fov: 46, roll: 0 }, { f: 713, pos: [699.9, 1.75, 5.9], look: [700, 1.85, -1], fov: 48, roll: 3 } ],
  one: [ { f: 714, pos: [800.6, 1.35, 5.0], look: [800, 1.15, 0], fov: 44, roll: 3 }, { f: 764, pos: [800.0, 1.2, 4.5], look: [800, 1.1, 0], fov: 44, roll: 0 } ],
  spots: [ { f: 765, pos: [800.1, 1.2, 3.0], look: [800, 1.02, 0], fov: 42, roll: 0 }, { f: 790, pos: [799.9, 1.2, 2.5], look: [800, 1.0, 0], fov: 42, roll: -3 }, { f: 822, pos: [800.1, 1.15, 2.3], look: [800, 0.95, 0], fov: 42, roll: 3 }, { f: 835, pos: [800, 1.1, 2.0], look: [800, 0.95, 0], fov: 42, roll: 0 } ],
  stare: [ { f: 836, pos: [0.15, 0.85, -1.0], look: [0, 1.4, 2.4], fov: 58, roll: -4 }, { f: 871, pos: [-0.1, 0.9, -0.5], look: [0, 1.42, 2.4], fov: 58, roll: 4 } ],
  swap: [ { f: 872, pos: [900.5, 1.4, 6.9], look: [900, 1.6, 0], fov: 50, roll: -3 }, { f: 932, pos: [899.9, 1.6, 7.2], look: [900, 1.8, 0], fov: 50, roll: 2 } ],
  geo: [ { f: 933, pos: [800.5, 1.2, 4.6], look: [800, 1.1, 0], fov: 46, roll: -4 }, { f: 966, pos: [799.9, 1.2, 4.0], look: [800, 1.1, 0], fov: 46, roll: 3 }, { f: 999, pos: [800, 1.2, 3.0], look: [800, 1.0, 0], fov: 46, roll: -1 } ],
  years: [ { f: 1000, pos: [800.3, 1.35, 4.5], look: [800, 1.35, 0], fov: 46, roll: 2 }, { f: 1043, pos: [799.8, 1.3, 4.0], look: [800, 1.3, 0], fov: 46, roll: -2 } ],
  hide: [ { f: 1044, pos: [800.4, 1.1, 2.5], look: [800, 0.98, 0], fov: 42, roll: -4 }, { f: 1068, pos: [800, 1.1, 2.1], look: [800, 0.98, 0], fov: 42, roll: 0 }, { f: 1080, pos: [800, 1.1, 2.25], look: [800, 0.98, 0], fov: 42, roll: 1 }, { f: 1095, pos: [800.2, 1.2, 4.2], look: [800.2, 1.1, 0], fov: 42, roll: -1 } ],
  clean: [ { f: 1096, pos: [-0.3, 1.3, 6.4], look: [0, 1.2, 0], fov: 52, roll: 3 }, { f: 1153, pos: [0.1, 1.4, 6.0], look: [0, 1.15, 0], fov: 50, roll: -2 } ],
  end: [ { f: 1154, pos: [800.4, 1.35, 4.8], look: [799.9, 1.25, 0], fov: 44, roll: 3 }, { f: 1172, pos: [800, 1.4, 4.5], look: [799.85, 1.3, 0], fov: 44, roll: 0 }, { f: 1195, pos: [799.75, 1.45, 4.1], look: [799.72, 1.4, 0], fov: 42, roll: -2 } ] };
const FOCUS = { open: [100, 1.5, 3.4], metro: [300, 1.2, 0], pretty: [0, 1.2, 1.5], pick: [200, 1.2, 1], hyp: [600, 1.5, 0], unroll: [0, 1, 1], laugh: [0, 1.2, 1.8], dizayn: [200, 1.2, 1.4], ugly: [0, 1.2, 2.2], jury: [500, 1.2, 0.6], gossip: [0, 1.2, 2], carpet: [0, 1.1, 2.6], but: [0, 1.4, 1.7], secret: [700, 1.6, 0],
  one: [800, 1, 0], spots: [800, 1, 0], stare: [0, 1.4, 1.9], swap: [900, 1.2, 1.2], geo: [800, 1, 0], years: [800, 1.1, 0], hide: [800, 1, 0], clean: [0, 1.1, 1.6], end: [800, 1.1, 0.2] };
const KICKS = [{ f: 21, a: 0.05 }, { f: 100, a: 0.015 }, { f: 118, a: 0.015 }, { f: 137, a: 0.015 }, { f: 175, a: 0.03 }, { f: 350, a: 0.02 }, { f: 442, a: 0.02 }, { f: 452, a: 0.02 }, { f: 462, a: 0.03 }, { f: 532, a: 0.03 }, { f: 676, a: 0.04 }, { f: 782, a: 0.03 }, { f: 796, a: 0.02 }, { f: 823, a: 0.02 }, { f: 978, a: 0.04 }, { f: 1168, a: 0.05 }];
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
  c.F = FOCUS[S.id]; c.shadowAt = [c.F[0], 0, c.F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['hyp', 'unroll', 'carpet', 'clean'].includes(S.id) || S.set === 'secret' ? 0 : S.set ? 6 : 9, near: 0.12 }; };
const CAST = {
  boss: { outfit: 'transit', top: '#6a35c8', hat: 'transit', hatCol: '#6a35c8', hair: '#d9622a', moustache: '#d9622a' },
  buvi: { outfit: 'dress', top: '#d1477f', hairStyle: 'bun', hair: '#cfc9d6', glasses: 'round' },
  talaba: { outfit: 'hoodie', top: '#ff8a1f', hairStyle: 'spiky', hair: '#2f6fe0', backpack: '#3fae5a' },
  ona: { outfit: 'suit', top: '#20a8a0', shirt: '#fff4dc', hairStyle: 'long', hair: '#a8323a' },
  bobo: { outfit: 'vest', top: '#4a6fa8', hat: 'flatcap', hatCol: '#8a6a48', beard: '#f2eee6' },
  usta: { outfit: 'overalls', top: '#ff7a1f', pants: '#34508f', hat: 'hardhat', hatCol: '#ffd21f' },
  bola: { kid: true, outfit: 'tee', top: '#ffd42e', hat: 'cap', hatCol: '#e2362c' },
  qiz: { outfit: 'tee', top: '#e8402e', pants: '#3a3f8a', hairStyle: 'pigtails', hair: '#ff6fae' },
  yigit: { outfit: 'hoodie', top: '#3f8bf0', hairStyle: 'curly', hair: '#2a1d1a' },
  dizA: { outfit: 'stripe', hat: 'beret', hatCol: '#e2362c', goatee: '#2b1d18', hair: '#2b1d18' },
  dizB: { outfit: 'suit', top: '#ffb71a', shirt: '#2a2a38', hairStyle: 'long', hair: '#f2e6c0', glasses: 'round' },
  dizC: { outfit: 'stripe', top: '#ffe9f4', band: '#8a4fe0', scarf: '#35c9b8', hairStyle: 'bald', hair: '#8a5a3a', glasses: 'round' },
  hakA: { outfit: 'suit', top: '#23233a', tie: '#e2362c', hat: 'tophat', moustache: '#2a2430' },
  hakB: { outfit: 'dress', top: '#1f8a5a', hairStyle: 'bun', hair: '#5a2a6a', glasses: 'round' },
  hakC: { outfit: 'trench', hat: 'fedora', goatee: '#6a5a50' },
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


const LAST = (o) => o[o.length - 1];
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(1)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const sit = (who, opts, x, z, ex = {}) => A(who, { pose: 'sit', ...opts }, [x, 0.03, z + 0.4], { cy: SEAT, blob: false, ...ex });
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), W2 = (w, k) => ({ a: 'wave', b: 'up', t: osc(w, k) });
  switch (S.id) {
    case 'open': { const z = busZ(f), sk = Math.exp(-Math.max(0, f - 20) / 8) * Math.sin(f * 0.8) * (f > 18 ? 1 : 0.25); A('boss', { expr: f < 20 ? 'hungry' : f < 34 ? 'panic' : 'proud', L: f < 34 ? W2(0.9) : 'hip', R: f < 34 ? W2(0.9, 2) : { a: 'point', b: 'thumb', t: 1 }, headTilt: r1(12 * sk + 4 * Math.sin(f * 0.3)), talk: talk(f, 2, 30) && 0 }, [100 - 0.2, 3.3, z - 0.8], { g0: 3.3, s: 1.45, roll: r1(sk * 100) / 100 * -0.2 }); break; }
    case 'metro': { const on = f > 62; if (on) { sit('buvi', { expr: 'smile', L: 'hold', R: 'hold', headTilt: tilt(f, 4, 0.3) }, 300 - 0.86, -1.2); sit('yigit', { expr: 'bliss', L: 'hold', R: W2(0.5), headTilt: tilt(f, 5, 0.35, 1) }, 300.86, -1.2); } break; }
    case 'pretty': { const no = f >= 141; A('boss', { expr: no ? 'stern' : 'think', L: 'hip', R: no ? { a: 'wave', b: 'holdUp', t: osc(0.9) } : 'chin', look: no ? 0 : tilt(f, 1, 0.16), headTilt: no ? r1(8 * Math.sin(f * 0.8)) : tilt(f, 5, 0.16) }, [0, 0, 2.0]);
      sit('ona', { expr: 'smile', L: 'hold', R: 'hold', headTilt: tilt(f, 4, 0.2) }, -1.0, 1.4); sit('talaba', { expr: 'beam', L: 'hold', R: W2(0.4), headTilt: tilt(f, 4, 0.26) }, 1.0, 1.4); break; }
    case 'pick': { const t = f < 175; A('boss', { expr: t ? 'bored' : 'sly', L: t ? { a: 'up', b: 'point', t: osc(0.52) } : 'up', R: t ? { a: 'point', b: 'up', t: osc(0.52) } : 'up', look: t ? tilt(f, 1, 0.5) : 0, headTilt: tilt(f, 7, 0.4) }, [200, 0.16 + (t ? 0 : 0.05 * bob()), 0.85]); break; }
    case 'hyp': globalThis.SPIN = -f * 0.4; A('talaba', { expr: 'dizzy', L: 'up', R: 'up', headTilt: tilt(f, 12, 0.3) }, [600, 0.02 + 0.03 * Math.sin(f * 0.5), 0], { pk: f }); break;
    case 'unroll': A('boss', { expr: f < 232 ? 'hungry' : 'proud', ...(f < 222 ? { L: 'wave', R: 'wave' } : flap(f)), headTilt: tilt(f, 6, 0.35) }, [0, 0.08 * bob(), Math.min(0.4, rollZ(f) - 1.2)]);
      ['ona', 'yigit', 'buvi', 'talaba'].forEach((w, k) => { const x = k % 2 ? 1.0 : -1.0, r = k < 2 ? 0 : 1, z = 1.4 - r * 1.4, h = rollZ(f) > z - 0.6, j = h ? Math.max(0, 0.34 * Math.sin(ramp(f, 214, 275) * 40 - k)) * Math.exp(-(rollZ(f) - z) / 3) : 0; sit(w, { expr: h ? 'shock' : 'smile', L: h ? 'up' : 'hold', R: h ? 'wave' : 'hold', headTilt: tilt(f, h ? 8 : 3, 0.5, k) }, x, z, { }); LAST(out).y += j; }); break;
    case 'laugh': [['ona', -0.44, 2.2], ['bobo', 0.46, 2.1]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...(k ? { L: 'hold', R: W2(0.6) } : { R: 'point', L: 'hold' }), headTilt: tilt(f, 9, 0.55, k) }, [x, 0.06 * bob(k), z])); sit('yigit', { expr: 'laugh', L: 'hold', R: W2(0.7), headTilt: tilt(f, 8, 0.6) }, -1.0, 0); sit('qiz', { expr: 'laugh', L: W2(0.6), R: 'hold', headTilt: tilt(f, 8, 0.6, 2) }, 1.0, 0); break;
    case 'dizayn': { const d = f >= 350; sit('boss', { expr: d ? 'pain' : 'nervous', L: 'chin', R: 'hold', look: tilt(f, 1, 0.3), headTilt: tilt(f, 4, 0.3) }, 200, 1.0); LAST(out).y = 0.42;
      A('dizA', { expr: d ? 'laugh' : 'beam', R: 'point', L: d ? 'hold' : 'hip', talk: f < 340 ? talk(f, 309, 338) : 0, headTilt: tilt(f, d ? 10 : 6, 0.5) }, [199.24, 0.07 * bob() * (d ? 1 : 0.4), 1.9]); A('dizB', { expr: f < 330 ? 'shock' : 'laugh', L: 'point', R: d ? 'hold' : 'mouth', headTilt: tilt(f, d ? 10 : 5, 0.5, 2) }, [200.76, 0.07 * bob(1) * (d ? 1 : 0.4), 1.9]); break; }
    case 'ugly': { globalThis.SPIN = -f * 0.35; A('qiz', { expr: f < 392 ? 'pain' : 'dizzy', L: 'hold', R: f < 392 ? 'mouth' : 'up', headTilt: tilt(f, 8, 0.35) }, [-0.44, 0, 2.2], { pk: f > 391 ? f : 0 }); A('yigit', { expr: f < 392 ? 'stern' : 'pain', L: 'point', R: { a: 'wave', b: 'holdUp', t: osc(0.6) }, headTilt: tilt(f, 6, 0.4, 2) }, [0.46, 0, 2.1]); sit('bobo', { expr: 'angry', L: 'hold', R: 'hold', headTilt: tilt(f, 6, 0.5) }, -1.0, 0); sit('ona', { expr: 'sad', L: 'chin', R: 'hold', headTilt: tilt(f, 5, 0.3) }, 1.0, 0); break; }
    case 'jury': [['hakA', -1.08, 442, 'stern'], ['hakB', 0, 452, 'angry'], ['hakC', 1.08, 463, 'stern']].forEach(([w, x, t, e], k) => { const on = f >= t; A(w, { expr: on ? e : 'think', L: on ? 'hip' : 'chin', R: on ? 'up' : 'hold', ...(on ? { propR: 'xpad' } : {}), headTilt: on ? r1(7 * Math.sin(f * 0.5 + k)) : tilt(f, 4, 0.2, k) }, [500 + x * 0.93, 0.5 + (on ? 0.12 * Math.exp(-(f - t) / 4) : 0), -0.65], { s: 1.25, blob: false }); }); break;
    case 'gossip': A('ona', { expr: 'nervous', R: 'point', L: 'chin', talk: talk(f, 480, 516), headTilt: tilt(f, 6, 0.3) }, [-0.46, 0, 2.2]); A('talaba', { expr: f < 500 ? 'shock' : 'pain', L: 'up', R: 'up', headTilt: tilt(f, 8, 0.4, 1) }, [0.46, 0, 2.1]); sit('bobo', { expr: 'angry', L: 'hold', R: 'point', headTilt: tilt(f, 5, 0.4) }, -1.0, 0); sit('bola', { expr: 'dizzy', L: 'hold', R: 'hold' }, 1.0, 0); break;
    case 'carpet': { if (f < 540) A('boss', { expr: f < 530 ? 'shock' : 'panic', ...flap(f), look: tilt(f, 1, 0.5), headTilt: tilt(f, 8, 0.6) }, [0, 0.05 * bob(), 1.6]);
      else { const q = back(ramp(f, 540, 549)), lg = f >= 572; A('buvi', { expr: lg ? 'laugh' : 'bliss', L: 'hold', R: { a: 'holdUp', b: 'mouth', t: lg ? 0 : osc(0.18) }, propR: 'piala', headTilt: tilt(f, 5, 0.25), squash: r1((q - 1) * 4) / 10 }, [0, 0, 2.2]); sit('bobo', { expr: lg ? 'laugh' : 'bliss', L: 'hold', R: 'holdUp', propR: 'piala', headTilt: tilt(f, 5, 0.3) }, -1.0, 1.4); sit('boss', { expr: 'nervous', L: 'chin', R: 'hold', look: tilt(f, 1, 0.3), headTilt: tilt(f, 5, 0.3) }, 1.0, 1.4); } break; }
    case 'but': { const c = f >= 610; A('boss', { expr: 'sly', L: 'hip', R: c ? { a: 'thumb', b: 'holdUp', t: osc(0.3) } : 'chin', look: tilt(f, 1, 0.12), talk: 0, headTilt: tilt(f, 6, 0.16) }, [0, 0, 1.7]); break; }
    case 'secret': { const p = ramp(f, 646, 680); A('boss', { expr: f < 662 ? 'sly' : f < 694 ? 'proud' : 'wink', L: f < 640 ? 'mouth' : 'hip', R: f < 640 ? 'hip' : f < 690 ? 'up' : W2(0.4), look: 0.6, headTilt: tilt(f, 6, 0.24) }, [lerp(700, 699.3, smooth(p)), 0, 1.5]); break; }
    case 'one': { if (f < 748) A('boss', { expr: 'proud', L: 'hip', R: { a: 'point', b: 'hold', t: osc(0.7) }, propR: 'rag', headTilt: tilt(f, 5, 0.35) }, [lerp(799.38, 798.4, smooth(ramp(f, 738, 748))), 0, 0.7]); if (f > 740) { const t = smooth(ramp(f, 741, 756)); A('talaba', { expr: f < 756 ? 'smile' : 'panic', ...(t < 1 ? run(f, -1) : {}), L: 'holdUp', propL: 'coffee', R: f < 756 ? 'hang' : 'up', headTilt: f < 756 ? 0 : -10 }, [lerp(801.7, 800.62, t), 0, 0.7], { roll: 0.22 * smooth(ramp(f, 756, 764)) }); } break; }
    case 'spots': break;
    case 'stare': [['talaba', -0.98, 2.5, 0.05], ['bobo', 0.95, 2.5, -0.05], ['ona', -0.42, 2.0, 0.06], ['yigit', 0.45, 2.05, -0.06], ['bola', 0.0, 1.55, 0]].forEach(([w, x, z, r], k) => { const t = back(ramp(f, 836 + k * 2, 845 + k * 2)), s = x > 0 ? 1 : -1; A(w, { expr: ['shock', 'panic', 'shock', 'hungry', 'shock'][k], ...(k === 4 ? { L: 'up', R: 'wave' } : s < 0 ? { R: 'point', L: 'mouth' } : { L: 'point', R: 'mouth' }), headTilt: r1(-s * 4 + 4 * Math.sin(f * 0.35 + k)) }, [x * (2 - t), 0, z], { roll: r }); }); break;
    case 'swap': { const d = Math.sin(f * 0.63); A('usta', { expr: f < 900 ? 'pain' : 'dizzy', L: { a: 'up', b: 'hold', t: osc(0.63) }, R: { a: 'up', b: 'hold', t: osc(0.63) }, headTilt: r1(8 * d) }, [900.5, 0.04 * bob(), 1.5], { pk: f > 899 ? f : 0 }); globalThis.SPIN = -f * 0.35; A('boss', { expr: f < 916 ? 'panic' : 'sad', L: 'up', R: 'holdUp', propR: 'wallet', headTilt: tilt(f, 8, 0.5) }, [899.5, 0, 2.3]); break; }
    case 'geo': break;
    case 'years': { const W = ['buvi', 'talaba', 'bobo', 'qiz', 'usta', 'ona', 'yigit'], k = Math.min(6, Math.floor((f - 1000) / 6.3)), t = (f - 1000) % 6.3; sit(W[k], { expr: ['smile', 'beam', 'sleepy', 'laugh', 'bored', 'smile', 'bliss'][k], L: 'hold', R: 'hold', headTilt: r1(6 * Math.sin(f * 0.5)), squash: r1(1.4 * Math.exp(-t / 1.5)) / 10 }, 800, 0); break; }
    case 'hide': { if (f >= 1076) { const t = smooth(ramp(f, 1076, 1085)); A('yigit', { expr: f < 1090 ? 'think' : 'smile', L: 'holdUp', propL: 'magnifier', R: 'hip', look: -1, headTilt: r1(-9 + 4 * Math.sin(f * 0.4)) }, [lerp(801.7, 800.62, t), 0, 0.4]); } break; }
    case 'clean': { A('boss', { expr: 'proud', L: 'hip', R: f < 1129 ? { a: 'point', b: 'wave', t: osc(0.5) } : 'thumb', headTilt: tilt(f, 5, 0.3) }, [0, 0, 0.3]); const t = smooth(ramp(f, 1096, 1124)); for (const [w, s, k] of [['ona', -1, 0], ['talaba', 1, 1]]) { if (t < 1) A(w, { expr: 'hungry', ...run(f, -s * 0.3, k), headTilt: tilt(f, 5, 0.4, k) }, [s * lerp(0.5, 1.0, t), 0.03 * bob(k), lerp(3.2, 2.2, t)]); else { sit(w, { expr: k ? 'beam' : 'bliss', L: 'hold', R: k ? W2(0.5) : 'hold', headTilt: tilt(f, 5, 0.3, k), squash: r1(1.6 * Math.exp(-(f - 1124) / 2)) / 10 }, s * 1.0, 1.4); } } sit('buvi', { expr: 'smile', L: 'hold', R: 'hold', headTilt: tilt(f, 4, 0.3) }, -1.0, 0); sit('bola', { expr: 'laugh', L: 'hold', R: W2(0.5) }, 1.0, 0); break; }
    case 'end': { const hit = f >= 1168; A('boss', { expr: f < 1160 ? 'proud' : f < 1168 ? 'sly' : f < 1179 ? 'panic' : 'wink', L: f < 1179 ? 'hip' : 'mouth', R: f < 1158 ? W2(0.5) : f < 1166 ? 'up' : f < 1179 ? 'point' : 'thumb', look: f < 1168 ? 0.6 : 0, headTilt: tilt(f, hit && f < 1179 ? 9 : 5, 0.4) }, [799.4, 0, 0.75]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const card = (key, s, pos, fn, ex = {}) => out.push(FX(key, (p) => { const g = p.g; g.translate(300, 500); fn(g); }, pos, s, ex));
  if (S.id === 'open') for (let i = 0; i < 8; i++) for (const s of [-1, 1]) puff(2 + i * 3, 100 + s * (1.45 + 0.1 * (i % 3)), busZ(2 + i * 3) - 0.4, 1.0, 15);
  if (S.id === 'pick') burst(175, 200, 0.35, 1.7, 1.3, 11);
  if (S.id === 'unroll') for (let i = 0; i < 9; i++) puff(220 + i * 6, i % 2 ? 0.55 : -0.55, rollZ(220 + i * 6) - 0.2, 0.55);
  if (S.id === 'jury') [[442, -1.08], [452, 0], [463, 1.08]].forEach(([t, x]) => burst(t, 500 + x * 0.93 + 0.33, 2.3, -0.7, 0.55, 9));
  if (S.id === 'carpet') { puff(541, -0.4, 2.7, 0.9, 18); puff(541, 0.4, 2.7, 0.9, 18); }
  if (S.id === 'spots') { burst(782, 800, 0.62, 0.15, 0.62, 9); puff(796, 799.83, 0.35, 0.6, 16, 0.35); burst(809, 800.2, 0.4, 0.2, 0.4, 8); }
  if (S.id === 'swap') for (let i = 0; i < 6; i++) puff(885 + i * 10, 899.7 + (i % 3) * 0.3, -0.4, 0.9, 14, 0.4 + i * 0.2);
  if (S.id === 'geo') { burst(978, 800, 0.55, 0.3, 1.0, 9); }
  if (S.id === 'hide') [[-0.2, 1.25], [0.05, 1.3], [0.23, 1.12], [-0.1, 1.0], [0.12, 0.86], [-0.22, 0.8], [0.24, 0.74]].forEach(([x, y], k) => { const a = 1044 + k * 2, t0 = 1068 + k * 1.7, on = back(ramp(f, a, a + 7)), t = q2(clamp(back(ramp(f, t0, t0 + 6)), 0, 1.15)), c = q2(ramp(f, t0 + 9, t0 + 12)); if (on <= 0) return; const run_ = f < t0 ? 1 : 0, sx = x + run_ * 0.05 * Math.sin(f * 0.35 + k * 2), s = 0.31 - 0.13 * clamp(t); card('cr' + k + f, s * on, [800 + sx, y - 0.5 * 2.25 * s * on, 0.02 + 0.1 * (1.3 - y) + 0.06], (g) => { g.rotate(run_ * 0.18 * Math.sin(f * 0.8 + k)); T.critter(g, k, t, Math.sin(f * 0.25 + k), c, f); }); });
  if (S.id === 'end' && f >= 1168) { const n = f - 1168; for (let i = 0; i < 16; i++) { const a = i * 2.4, d = (0.15 + 0.75 * (i / 16)) * (1 - Math.exp(-n / 5)), t = clamp((n - i * 0.25) / (26 + (i % 4) * 2)); if (t <= 0 || t >= 1) continue; const s = (0.22 + 0.32 * ((i * 7) % 5) / 5) * (0.5 + 1.0 * Math.min(1, t * 3)) * (t > 0.7 ? (1 - t) / 0.3 : 1); card('d' + i, s, [Math.max(799.95, 800.2 + Math.cos(a) * d * 0.85), 0.95 + Math.sin(a) * d * 0.7 + 0.35 * t - 1.12 * s, 0.45 + 0.02 * i], (g) => { const pts = [[0, 0, 130], [-110, 20, 90], [110, 25, 95], [-50, -80, 90], [60, -75, 95], [0, 80, 90]]; g.lineWidth = 16; g.strokeStyle = '#2b1f1c'; g.fillStyle = ['#c2ab8a', '#b0987a', '#d2bfa0'][i % 3]; for (const ps of [0, 1]) for (const [x, y, r] of pts) { g.beginPath(); g.arc(x, y, r, 0, 7); if (ps) g.fill(); else { g.stroke(); } } }, {}); } }
  return out; };
