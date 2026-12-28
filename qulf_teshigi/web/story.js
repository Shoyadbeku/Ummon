// "Qulf teshigi": why the strongest padlocks have a tiny hole underneath. 35.83 s, 1075 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1075;
const Z = 'zavod', Y = 'gate', N = 'ichi', D = 'shop';
export const SHOTS = [
  { id: 'hook', a: 0, b: 30, set: Z }, { id: 'wet', a: 31, b: 79, set: Z }, { id: 'strong', a: 80, b: 132, set: Z }, { id: 'under', a: 133, b: 180, set: Z }, { id: 'hole', a: 181, b: 216, set: Z },
  { id: 'crew', a: 217, b: 243, set: Z }, { id: 'buyers', a: 244, b: 286, set: D }, { id: 'rain', a: 287, b: 330, set: Y }, { id: 'snow', a: 331, b: 385, set: Y }, { id: 'fear', a: 386, b: 458, set: N },
  { id: 'rust', a: 459, b: 503, set: Z }, { id: 'but', a: 504, b: 540, set: Z }, { id: 'mag', a: 541, b: 576, set: Z }, { id: 'save', a: 577, b: 629, set: Z }, { id: 'keyin', a: 630, b: 680, set: Y },
  { id: 'inflow', a: 681, b: 715, set: N }, { id: 'fill', a: 716, b: 798, set: N }, { id: 'freeze', a: 799, b: 835, set: N }, { id: 'burst', a: 836, b: 873, set: Y }, { id: 'drain', a: 874, b: 934, set: N },
  { id: 'out', a: 935, b: 968, set: Y }, { id: 'stuck', a: 969, b: 1006, set: Y }, { id: 'oil', a: 1007, b: 1050, set: Y }, { id: 'end', a: 1051, b: 1074, set: Y } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
// inside view: x of the drain hole and the water level (m); it never rises above the keyway, where it could run back out
export const SIDE = 0.25;
export const WATER = (f) => f < 681 ? 0 : f < 716 ? lerp(0.78, 1.2, ramp(f, 696, 715)) : f < 799 ? lerp(1.2, 2.2, ramp(f, 716, 792)) : f < 836 ? lerp(2.2, 2.32, ramp(f, 799, 820)) : f < 888 ? 2.15 : lerp(2.15, 0.78, smooth(ramp(f, 888, 932)));

const BASE = { az: 62, el: 48, sky: '#e4e6ff', ground: '#a07a9a', hemi: 1.7, sun: '#fff0d2', sunI: 1.75, fog: '#ffe3c8', fogNear: 20, fogFar: 80,
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 7, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE,
  ...(S.set === Y ? { az: 70, el: 46, fog: '#cfe4ff', fogNear: 30, fogFar: 140, skyTop: '#3f8fe8', skyHor: '#cfeaff', shadowExt: 8, sunI: 1.9 } : {}),
  ...(['rain', 'keyin'].includes(S.id) ? { sky: '#b9c6f2', ground: '#6f6a92', hemi: 1.5, sunI: 0.95, sun: '#dfe8ff', skyTop: '#48578e', skyHor: '#93a6d2', fog: '#93a6d2', fogNear: 14, vig: 0.55, gain: '#eef2ff' } : {}),
  ...(['snow', 'burst', 'stuck'].includes(S.id) ? { sky: '#dbe6ff', ground: '#9fb0dc', hemi: 1.55, sunI: 1.3, sun: '#fff4e4', skyTop: '#6f9ce0', skyHor: '#dcebff', fog: '#dcebff', fogNear: 10, fogFar: 60 } : {}),
  ...(S.set === N ? { az: 66, el: 44, sky: '#d8dcff', ground: '#8a62a8', hemi: 1.55, sunI: 1.9, fogNear: 100, fogFar: 300, bloom: 0.7 } : {}), ...(S.id === 'freeze' ? { sky: '#c4dcff', gain: '#e6f0ff' } : {}),
  ...(S.id === 'rust' ? { gain: '#fff0dc', vig: 0.6 } : {}), ...(S.id === 'fear' && f > 436 ? { gain: '#fff0dc' } : {}) });
export const worldAt = () => ({});
const CAMS = {
  hook: [ { f: 0, pos: [0.45, 0.8, 3.3], look: [-0.2, 1.72, 0], fov: 54, roll: -7 }, { f: 10, pos: [0.42, 0.95, 3.5], look: [-0.18, 1.7, 0], fov: 54, roll: -4 }, { f: 30, pos: [0.1, 1.25, 5.4], look: [0, 1.75, 0], fov: 54, roll: 1 } ],
  wet: [ { f: 31, pos: [-0.8, 1.2, 5.4], look: [0, 1.95, 0.2], fov: 52, roll: 4 }, { f: 79, pos: [0.35, 1.5, 5.0], look: [0, 1.95, 0.2], fov: 52, roll: -1 } ],
  strong: [ { f: 80, pos: [0.7, 1.3, 5.2], look: [0.1, 1.75, 0.2], fov: 52, roll: -4 }, { f: 103, pos: [0.3, 1.45, 5.0], look: [0.1, 1.8, 0.2], fov: 52, roll: -1 }, { f: 132, pos: [-0.2, 1.4, 4.5], look: [0.05, 1.8, 0.2], fov: 52, roll: 2 } ],
  under: [ { f: 133, pos: [0.35, 0.75, 4.4], look: [0, 1.6, 0], fov: 52, roll: 4 }, { f: 180, pos: [-0.12, 0.62, 3.1], look: [0, 1.55, 0], fov: 52, roll: -2 } ],
  hole: [ { f: 181, pos: [-0.35, 0.72, 1.75], look: [0, 1.6, 0], fov: 50, roll: -5 }, { f: 199, pos: [-0.12, 0.6, 1.3], look: [0, 1.66, 0], fov: 50, roll: 1 }, { f: 216, pos: [0.06, 0.62, 1.05], look: [0, 1.62, 0], fov: 46, roll: 5 } ],
  crew: [ { f: 217, pos: [0.4, 1.25, 5.0], look: [0, 1.35, 1.4], fov: 46, roll: 4 }, { f: 243, pos: [-0.1, 1.35, 4.6], look: [0, 1.4, 1.4], fov: 46, roll: -2 } ],
  buyers: [ { f: 244, pos: [-0.6, 1.15, 6.6], look: [0, 1.4, 1.6], fov: 48, roll: -4 }, { f: 286, pos: [0.25, 1.35, 5.9], look: [0, 1.45, 1.6], fov: 48, roll: 2 } ],
  rain: [ { f: 287, pos: [100.7, 1.1, 5.9], look: [100, 1.75, 0], fov: 54, roll: 3 }, { f: 330, pos: [100.1, 1.3, 4.6], look: [100, 1.6, 0.2], fov: 52, roll: -2 } ],
  snow: [ { f: 331, pos: [99.4, 1.5, 4.3], look: [100, 1.45, 0.3], fov: 52, roll: -4 }, { f: 385, pos: [100.3, 1.3, 5.2], look: [100, 1.55, 0.2], fov: 52, roll: 2 } ],
  fear: [ { f: 386, pos: [200.9, -0.5, 4.2], look: [200.2, 0.75, 0], fov: 50, roll: 5 }, { f: 414, pos: [200.4, 0.5, 5.6], look: [200.05, 1.25, 0], fov: 50, roll: 1 }, { f: 458, pos: [199.9, 1.5, 6.3], look: [200, 1.75, 0], fov: 49, roll: -2 } ],
  rust: [ { f: 459, pos: [-0.5, 1.3, 5.2], look: [0, 1.7, 0.2], fov: 52, roll: -3 }, { f: 503, pos: [0.25, 1.35, 4.7], look: [0, 1.75, 0.2], fov: 52, roll: 3 } ],
  but: [ { f: 504, pos: [0.25, 1.4, 3.9], look: [0, 1.42, 1.2], fov: 44, roll: 3 }, { f: 540, pos: [0, 1.45, 3.5], look: [0, 1.46, 1.2], fov: 44, roll: -3 } ],
  mag: [ { f: 541, pos: [0.35, 0.85, 4.2], look: [-0.12, 1.5, 0.2], fov: 50, roll: -4 }, { f: 576, pos: [0.0, 0.66, 3.5], look: [-0.14, 1.55, 0.1], fov: 50, roll: 2 } ],
  save: [ { f: 577, pos: [0.35, 1.4, 4.9], look: [0.0, 1.9, 0.2], fov: 52, roll: 3 }, { f: 602, pos: [0.05, 1.4, 4.7], look: [0, 1.9, 0.2], fov: 52, roll: -1 }, { f: 629, pos: [-0.3, 1.25, 5.0], look: [0, 1.75, 0.2], fov: 52, roll: -3 } ],
  keyin: [ { f: 630, pos: [100.55, 1.7, 3.2], look: [100, 1.4, 0.4], fov: 46, roll: -4 }, { f: 680, pos: [100.12, 1.26, 1.75], look: [100, 1.24, 0.4], fov: 42, roll: 2 } ],
  inflow: [ { f: 681, pos: [198.7, 2.3, 4.0], look: [199.6, 1.95, 0], fov: 50, roll: 4 }, { f: 715, pos: [199.75, 1.9, 5.6], look: [200, 1.75, 0], fov: 50, roll: 0 } ],
  fill: [ { f: 716, pos: [200.2, 1.35, 4.7], look: [200.05, 1.5, 0], fov: 50, roll: -3 }, { f: 798, pos: [199.85, 2.0, 6.2], look: [200, 2.0, 0], fov: 50, roll: 2 } ],
  freeze: [ { f: 799, pos: [199.6, 2.1, 5.4], look: [200, 1.95, 0], fov: 50, roll: 3 }, { f: 835, pos: [200.1, 2.0, 6.5], look: [200, 2.05, 0], fov: 50, roll: -2 } ],
  burst: [ { f: 836, pos: [100.2, 1.2, 2.7], look: [100, 1.25, 0.4], fov: 48, roll: 3 }, { f: 849, pos: [100.05, 1.2, 2.4], look: [100, 1.25, 0.4], fov: 48, roll: -1 }, { f: 860, pos: [100, 1.35, 5.4], look: [100, 1.5, 0], fov: 54, roll: -3 }, { f: 873, pos: [99.9, 1.35, 5.7], look: [100, 1.45, 0], fov: 54, roll: 1 } ],
  drain: [ { f: 874, pos: [200.6, 1.0, 4.0], look: [200.22, 0.85, 0], fov: 50, roll: 4 }, { f: 895, pos: [200.3, 1.0, 5.2], look: [200.1, 1.0, 0], fov: 50, roll: 1 }, { f: 934, pos: [199.8, 1.3, 6.3], look: [200, 1.35, 0], fov: 50, roll: -2 } ],
  out: [ { f: 935, pos: [100.25, 0.9, 4.3], look: [100, 0.85, 0.4], fov: 50, roll: -5 }, { f: 968, pos: [100.02, 1.0, 4.6], look: [100, 1.1, 0.3], fov: 52, roll: 2 } ],
  stuck: [ { f: 969, pos: [99.4, 1.3, 4.8], look: [99.8, 1.3, 0.4], fov: 50, roll: 4 }, { f: 1006, pos: [99.85, 1.4, 4.4], look: [99.72, 1.35, 0.4], fov: 50, roll: -2 } ],
  oil: [ { f: 1007, pos: [100.3, 1.9, 5.4], look: [100, 1.85, 0.4], fov: 52, roll: -3 }, { f: 1026, pos: [100.15, 2.95, 5.3], look: [100.02, 2.35, 0.4], fov: 48, roll: 0 }, { f: 1050, pos: [100.03, 3.25, 4.95], look: [100, 2.42, 0.4], fov: 47, roll: 2 } ],
  end: [ { f: 1051, pos: [99.98, 1.5, 5.0], look: [99.95, 1.5, 0.4], fov: 50, roll: 3 }, { f: 1074, pos: [99.98, 1.35, 5.2], look: [100, 1.5, 0.4], fov: 50, roll: -2 } ] };
const FOCUS = { [Z]: [0, 1.9, 0.6], [Y]: [100, 1.3, 0.6], [N]: [200, 1.8, 0.3], [D]: [0, 1.2, 2.2] };
for (const id of ['wet', 'strong', 'under', 'crew', 'rain', 'snow', 'rust', 'save', 'out', 'stuck', 'end', 'buyers']) for (const k of CAMS[id]) { k.pos[2] = k.look[2] + (k.pos[2] - k.look[2]) * 1.13; k.fov += 3; }
CAMS.buyers.forEach((k) => { k.pos[0] += 300; k.look[0] += 300; }); FOCUS[D][0] = 300;
const KICKS = [{ f: 1, a: 0.02 }, { f: 104, a: 0.05 }, { f: 197, a: 0.03 }, { f: 474, a: 0.03 }, { f: 600, a: 0.04 }, { f: 849, a: 0.07 }, { f: 1057, a: 0.03 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const l = (f - K[i].f) / (K[i + 1].f - K[i].f), t = 0.45 * l + 0.55 * smooth(l), a = K[i], b = K[i + 1]; // part linear so the camera never stops
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [...c.look];
  if (S.id === 'hook' || (S.id === 'hole' && f > 183 && f < 197)) { c.look[1] += 0.008 * Math.sin(f * 2.6); c.look[0] += 0.006 * Math.sin(f * 3.1); }
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look[1] += s * 2; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f >= 849 && f < 852 ? 0.3 * (1 - (f - 849) / 3) : 0);
  const F = FOCUS[S.set]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.set === N ? 0 : 10, near: 0.1 }; };
const CAST = {
  muh: { outfit: 'lab', shirt: '#ffd23f', tie: '#e2362c', hat: 'hardhat', hatCol: '#ff7a1f', beard: '#d9622a', glasses: 'round' },
  tohir: { outfit: 'boiler', top: '#2f6fe0', hat: 'flatcap', hatCol: '#e2483a', moustache: '#3a2418' },
  zuhra: { outfit: 'boiler', top: '#20a898', belt: '#ff7fb0', hairStyle: 'bandana', hair: '#5a2f1c', hatCol: '#ff5d8a' },
  qodir: { outfit: 'boiler', top: '#7a4fe0', hairStyle: 'spiky', hair: '#2a1f24' },
  yomgir: { outfit: 'raincoat', top: '#ffd21f', hat: 'hood', hatCol: '#ffd21f' },
  bobo: { outfit: 'trench', top: '#b98a52', tie: '#7c2630', hat: 'bowler', hatCol: '#3a2f3c', moustache: '#e8e4dc' },
  xonim: { outfit: 'dress', top: '#e0457a', hairStyle: 'long', hair: '#f0b43c' },
  bola: { kid: 1, outfit: 'tee', top: '#ff8a2a', pants: '#2f5fc4', hairStyle: 'curly', hair: '#3a2018' },
  barzangi: { outfit: 'tee', top: '#3fae5a', pants: '#2b2933', hat: 'tophat' },
  ogri: { outfit: 'striped', top: '#2b2633', hat: 'thief', mask: '#a59bc8' },
  egasi: { outfit: 'puffer', top: '#e2483a', scarf: '#ffd23f', hat: 'beanie', hatCol: '#2f6fe0' },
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

const osc = (f, w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), W = (a, b, w, k = 0) => ({ a, b, t: osc(f, w, k) });
  switch (S.id) {
    case 'hook': A('muh', { expr: f < 14 ? 'laugh' : 'grin', L: W('up', 'wave', 0.6), R: 'point', headTilt: tilt(f, 6, 0.5) }, [-0.78, 0.03 * bob(), 0.4]);
      A('zuhra', { expr: 'panic', ...flap(f), headTilt: tilt(f, 7, 0.45) }, [0.95, 0.05 * bob(1), -0.5]); A('tohir', { expr: 'shock', L: 'mouth', R: 'wave', headTilt: tilt(f, 5, 0.4) }, [-1.75, 0, -1.2]); break;
    case 'wet': A('yomgir', { expr: f < 58 ? 'smile' : 'laugh', L: 'up', R: W('up', 'wave', 0.5), headTilt: tilt(f, 6, 0.3) }, [-0.9, 0.10 * bob(), 0.7]);
      A('muh', { expr: 'proud', L: 'hip', R: 'holdUp', headTilt: tilt(f, 4, 0.22) }, [0.86, 0, 0.75], { pk: 'umb', cs: 1.0, post: (g) => T.drawProp(g, 'umbrella', 98, -425, 0.98) }); break;
    case 'strong': { const h = f >= 104, sh = h && f < 126; A('qodir', { expr: h ? (f < 114 ? 'shock' : 'dizzy') : 'angry', L: h ? 'wave' : 'point', R: h ? 'wave' : 'point', headTilt: sh ? r1(9 * Math.sin(f * 2.2)) : tilt(f, 4, 0.3) }, [1.42 - 0.35 + (sh ? 0.03 * Math.sin(f * 2.6) : 0), 0, 0.75]); if (f >= 114) { globalThis.SPIN = -f * 0.35; out[out.length - 1].key += f; }
      A('muh', { expr: h ? 'laugh' : 'sly', L: h ? W('up', 'wave', 0.6) : 'hip', R: h ? 'thumb' : 'chin', headTilt: tilt(f, 5, 0.3) }, [-0.92, 0.05 * bob() * (h ? 1 : 0), 0.7]); break; }
    case 'under': A('muh', { expr: f < 160 ? 'sly' : 'grin', L: 'hip', R: 'point', look: 0.8, headTilt: tilt(f, 6, 0.24) }, [-0.8, 0, 0.3]); A('zuhra', { expr: f < 160 ? 'think' : 'shock', L: f < 160 ? 'chin' : 'mouth', R: 'hang', look: -0.8, headTilt: tilt(f, 6, 0.2, 1) }, [0.84, 0, 0.0]); break;
    case 'hole': break;
    case 'crew': A('tohir', { expr: 'laugh', L: 'hold', R: 'point', headTilt: tilt(f, 9, 0.5) }, [-0.7, 0.06 * bob(), 1.1]); A('zuhra', { expr: 'laugh', L: 'point', R: 'mouth', headTilt: tilt(f, 9, 0.5, 2) }, [0.7, 0.06 * bob(1.4), 1.0]); A('qodir', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 8, 0.45, 1) }, [0, 0.08 * bob(0.7), 0.35]); break;
    case 'buyers': A('bobo', { expr: 'laugh', L: 'hold', R: 'point', headTilt: tilt(f, 8, 0.42) }, [299.12, 0.05 * bob(), 1.7]); A('xonim', { expr: 'laugh', L: 'point', R: 'mouth', headTilt: tilt(f, 8, 0.46, 2) }, [300.92, 0.05 * bob(1), 1.7]); A('bola', { expr: 'laugh', L: W('up', 'wave', 0.6), R: W('up', 'wave', 0.6, 2), headTilt: tilt(f, 9, 0.5) }, [299.42, 0.12 * bob(2), 2.9], { s: 0.8 }); A('barzangi', { expr: f < 266 ? 'smirk' : 'laugh', L: 'hip', R: 'hold', headTilt: tilt(f, 6, 0.4, 3) }, [300.12, 0.3 + 0.04 * bob(2), 0.7]); break;
    case 'rain': { const p = Math.max(0, Math.sin(f * 0.62)); A('ogri', { expr: f < 310 ? 'panic' : 'pain', L: 'up', R: 'point', headTilt: r1(8 * Math.sin(f * 0.62)), look: 0.6 }, [99.12 - 0.10 * p, 0, 0.95]); break; }
    case 'snow': { const p = Math.sin(f * 0.62); A('ogri', { expr: f < 356 ? 'pain' : f < 372 ? 'nervous' : 'panic', L: f < 356 ? 'point' : 'hold', R: f < 356 ? 'point' : 'hold', headTilt: r1((f < 356 ? 8 : 4) * Math.sin(f * (f < 356 ? 0.62 : 1.9))), look: f < 356 ? -0.6 : 0 }, [100.92 + (f < 356 ? 0.10 * Math.max(0, p) : 0.015 * Math.sin(f * 2.2)), 0, 0.95]); break; }
    case 'rust': A('tohir', { expr: f < 482 ? 'panic' : 'angry', L: f < 482 ? 'wave' : 'hip', R: 'point', look: 0.8, headTilt: tilt(f, 8, 0.45), talk: f > 484 ? talk(f, 484, 500) : 0 }, [-0.93, 0.04 * bob(), 0.8]); A('zuhra', { expr: f < 482 ? 'shock' : 'pain', L: 'point', R: f < 482 ? 'mouth' : 'wave', look: -0.8, headTilt: tilt(f, 8, 0.45, 2) }, [0.93, 0.04 * bob(1), 0.8]); break;
    case 'but': A('muh', { expr: f < 524 ? 'smirk' : 'wink', L: 'hip', R: W('wave', 'holdUp', 0.7), headTilt: r1(8 * Math.sin(f * 0.35)), talk: talk(f, 506, 536) }, [0, 0, 1.2]); break;
    case 'mag': A('muh', { expr: f < 558 ? 'grin' : 'beam', L: 'hip', R: 'holdUp', look: 0.8, headTilt: tilt(f, 5, 0.25) }, [-0.5, 0, 0.7], { pk: 'lens', cs: 1.12, post: (g) => T.drawProp(g, 'lens', 98, -430, 1.25) }); break;
    case 'save': { const w = f >= 602; A('muh', { expr: w ? 'proud' : 'stern', L: w ? W('up', 'wave', 0.6) : 'hip', R: w ? W('wave', 'up', 0.6) : 'point', headTilt: tilt(f, 6, 0.35) }, [-0.92, (w ? 0.12 * bob() : 0), 0.7]); if (w) A('zuhra', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 7, 0.4, 1) }, [0.92, 0.12 * bob(1), 0.7]); else A('zuhra', { expr: 'panic', L: 'mouth', R: 'mouth', headTilt: tilt(f, 6, 0.8) }, [0.92, 0, 0.7]); break; }
    case 'burst': if (f >= 852) { const t = back(ramp(f, 852, 864)); A('ogri', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 9, 0.5) }, [100, 0.14 * bob(), lerp(-2.2, 0.9, clamp(t))]); } break;
    case 'out': A('yomgir', { expr: 'shock', L: 'mouth', R: f < 950 ? 'wave' : 'point', look: 0.7, headTilt: tilt(f, 6, 0.35) }, [99.08, 0, 0.6]); A('muh', { expr: 'proud', L: 'point', R: 'thumb', look: -0.6, headTilt: tilt(f, 5, 0.3) }, [100.92, 0.04 * bob(), 0.65]); break;
    case 'stuck': A('egasi', { expr: f < 990 ? 'pain' : 'panic', L: 'hip', R: 'point', look: 0.7, headTilt: r1(9 * Math.sin(f * 0.85)) }, [99.12 + 0.03 * Math.sin(f * 0.85), 0, 1.15]); break;
    case 'oil': A('egasi', { expr: f < 1030 ? 'shock' : 'smile', L: 'mouth', R: 'hang', look: 0.8, headTilt: tilt(f, 5, 0.3) }, [99.16, 0.9, 0.5], { g0: 0.9 }); A('muh', { expr: f < 1030 ? 'sly' : 'grin', L: 'up', R: 'hip', look: -0.8, headTilt: tilt(f, 5, 0.25) }, [100.88, 1.2, 0.35], { g0: 1.2 }); break;
    case 'end': { const j = f >= 1057; A('egasi', { expr: j ? 'laugh' : 'smile', ...(j ? flap(f) : { L: 'hip', R: 'point' }), headTilt: tilt(f, 8, 0.45) }, [99.08, j ? 0.16 * bob() : 0, 1.0]); A('muh', { expr: j ? 'proud' : 'grin', L: j ? W('up', 'wave', 0.6) : 'hip', R: 'thumb', headTilt: tilt(f, 6, 0.35, 1) }, [100.92, j ? 0.12 * bob(1.2) : 0, j ? 0.9 : 0.25]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  if (S.id === 'strong') burst(104, 0.62, 1.2, 0.95, 0.9);
  if (S.id === 'hole') burst(197, 0, 1.28, 0.3, 0.32, 9);
  if (S.id === 'save') { burst(600, 0, 1.2, 1.0, 1.2); }
  if (S.id === 'burst') { burst(849, 100, 0.1, 0.9, 1.4, 9); puff(849, 99.7, 0.8, 1.3, 20, 0.6); puff(850, 100.4, 0.7, 1.2, 20, 0.3); }
  if (S.id === 'end') burst(1057, 100, 1.0, 0.95, 0.7);
  return out; };
