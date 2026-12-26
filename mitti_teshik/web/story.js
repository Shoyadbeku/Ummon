// "Mitti teshik": the tiny hole next to a phone camera is a secret second microphone. 41.98 s, 1260 frames.
export const FPS = 30, TOTAL = 1260;
export const SHOTS = [
  { id: 'open', a: 0, b: 57, set: 'studio' }, { id: 'shine', a: 58, b: 111, set: 'studio' }, { id: 'macro', a: 112, b: 198, set: 'studio' }, { id: 'demand', a: 199, b: 238, set: 'studio' }, { id: 'angry', a: 239, b: 291, set: 'studio' },
  { id: 'skate', a: 292, b: 341, set: 'rink' }, { id: 'trip', a: 342, b: 391, set: 'rink' }, { id: 'leak', a: 392, b: 480, set: 'inside' }, { id: 'crowd', a: 481, b: 535, set: 'plaza' }, { id: 'defect', a: 536, b: 581, set: 'factory' },
  { id: 'sim', a: 582, b: 628, set: 'home' }, { id: 'poke', a: 629, b: 664, set: 'home' }, { id: 'zoom', a: 665, b: 700, set: 'home' }, { id: 'tunnel', a: 701, b: 731, set: 'tunnel' }, { id: 'agent', a: 732, b: 807, set: 'inside' },
  { id: 'busy', a: 808, b: 867, set: 'street' }, { id: 'voice', a: 868, b: 930, set: 'link' }, { id: 'hole', a: 931, b: 987, set: 'street' }, { id: 'suck', a: 988, b: 1060, set: 'street' }, { id: 'erase', a: 1061, b: 1123, set: 'inside' },
  { id: 'friend', a: 1124, b: 1171, set: 'home2' }, { id: 'calm', a: 1172, b: 1207, set: 'street' }, { id: 'end', a: 1208, b: 1259, set: 'link' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
export const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
export const ramp = (f, a, b) => clamp((f - a) / (b - a));
// needle distance from the glass in the macro shot (0 = touching)
export const needleK = (f) => (f < 151 ? lerp(3.2, 0.4, back(ramp(f, 130, 151), 1.2)) : f < 180 ? 0.4 + 0.06 * Math.sin((f - 151) * 0.45) : f < 183 ? lerp(0.4, 0.7, ramp(f, 180, 183)) : f < 187 ? lerp(0.7, 0, ramp(f, 183, 187)) : 0);
// ice-skating path on the giant phone, ends in the hole
export const skateXZ = (k) => { const u = ramp(k, 286, 356); return [1.7 * Math.sin(u * 8.5) * (1 - u) + 0.27 * u, lerp(-7.5, 4.95, Math.pow(u, 0.9))]; };

const BASE = { az: 62, el: 54, sky: '#e6e9ff', ground: '#b08a94', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 22, fogFar: 90, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
const SETL = { rink: { fogNear: 60, fogFar: 300, shadowExt: 12, skyTop: '#2a1a7a', skyHor: '#ff8fb8', sky: '#d8d0ff' }, inside: { sky: '#cfd0ff', ground: '#4a6a80', hemi: 1.55, sunI: 1.9, el: 66, az: 74, vig: 0.6 }, plaza: { fog: '#cfeaff', fogNear: 26, fogFar: 80, shadowExt: 14, az: 110, skyTop: '#2f8ff0', skyHor: '#c8ecff' }, factory: { sky: '#dfeaff', az: 70 }, home2: { sky: '#d8ccff', ground: '#8a5a90', hemi: 1.55, sun: '#ffd8b0', sunI: 1.6 },
  street: { fog: '#d8f0ff', fogNear: 25, fogFar: 90, shadowExt: 13, az: 58, skyTop: '#3a9cf0', skyHor: '#d0f0ff' }, link: { fogNear: 60, fogFar: 200, sky: '#e8f4ff', ground: '#8fa8ff' }, tunnel: { bloom: 0.9, vig: 0.8 } };
export const lightFor = (S, f) => ({ ...BASE, ...(SETL[S.set] || {}), ...(S.id === 'agent' ? (() => { const t = ramp(f, 752, 764); return { hemi: lerp(0.75, 1.45, t), sunI: lerp(0.7, 2.1, t), vig: 0.75 }; })() : {}), ...(S.id === 'angry' ? { gain: '#ffeae4', vig: 0.6 } : {}), ...(S.id === 'macro' || S.id === 'poke' || S.id === 'zoom' ? { shadowExt: 4 } : {}) });
const CAMS = {
  open: [ { f: 0, pos: [0.42, 1.98, 3.05], look: [0.38, 2.02, 0], fov: 54, roll: -9 }, { f: 14, pos: [0.36, 1.98, 3.3], look: [0.32, 1.98, 0], fov: 54, roll: -4 }, { f: 57, pos: [0.45, 1.9, 5.3], look: [0.12, 1.65, 0], fov: 52, roll: 2 } ],
  shine: [ { f: 58, pos: [-1.2, 1.0, 5.7], look: [-0.28, 1.4, 0], fov: 50, roll: 4 }, { f: 111, pos: [0.4, 1.7, 5.2], look: [-0.25, 1.45, 0], fov: 53, roll: -2 } ],
  macro: [ { f: 112, pos: [-0.9, 1.75, 1.95], look: [-0.45, 2.02, 0], fov: 44, roll: -5 }, { f: 134, pos: [-0.2, 2.1, 1.45], look: [-0.34, 2.15, 0], fov: 42, roll: 2 }, { f: 178, pos: [-0.12, 2.14, 1.25], look: [-0.3, 2.18, 0], fov: 42, roll: 4 }, { f: 187, pos: [-0.16, 2.15, 1.05], look: [-0.31, 2.19, 0], fov: 42, roll: 3 }, { f: 198, pos: [-0.2, 2.16, 1.3], look: [-0.31, 2.18, 0], fov: 42, roll: -2 } ],
  demand: [ { f: 199, pos: [0.9, 1.7, 4.4], look: [0.35, 1.75, 0], fov: 50, roll: 4 }, { f: 238, pos: [0.4, 1.75, 3.9], look: [0.35, 1.8, 0], fov: 50, roll: -2 } ],
  angry: [ { f: 239, pos: [0.8, 1.25, 7.7], look: [0, 1.3, 2.4], fov: 47, roll: 5 }, { f: 291, pos: [-0.25, 1.35, 7.0], look: [0, 1.33, 2.4], fov: 47, roll: -3 } ],
  skate: [ { f: 292, pos: [-1.2, 1.3, 0.2], look: [1.0, 1.0, -7], fov: 58, roll: -5 }, { f: 341, pos: [-1.0, 1.8, 7.6], look: [0.2, 0.75, 0], fov: 55, roll: 3 } ],
  trip: [ { f: 342, pos: [-0.8, 1.2, 9.4], look: [0.1, 1.0, 4.4], fov: 56, roll: 4 }, { f: 391, pos: [-0.75, 2.0, 10.2], look: [-0.25, 0.6, 5.4], fov: 52, roll: -3 } ],
  leak: [ { f: 392, pos: [0.5, 0.9, 5.4], look: [0, 2.9, -1.4], fov: 58, roll: -4 }, { f: 420, pos: [0.1, 1.3, 5.7], look: [0, 2.2, -1.4], fov: 58, roll: 1 }, { f: 480, pos: [-0.4, 1.7, 5.3], look: [0, 1.7, -1.0], fov: 57, roll: 4 } ],
  crowd: [ { f: 481, pos: [0.4, 1.4, 3.2], look: [0, 1.3, -2], fov: 50, roll: -4 }, { f: 535, pos: [0, 6.6, 8.2], look: [0, 1.6, -8], fov: 56, roll: 2 } ],
  defect: [ { f: 536, pos: [-0.8, 1.7, 5.4], look: [0.05, 1.75, 0], fov: 52, roll: -3 }, { f: 581, pos: [0.4, 1.8, 4.7], look: [0.0, 1.8, 0], fov: 52, roll: 2 } ],
  sim: [ { f: 582, pos: [0.9, 1.6, 5.2], look: [0.12, 1.75, 1], fov: 47, roll: 4 }, { f: 628, pos: [0.1, 1.85, 4.6], look: [0.1, 1.82, 1], fov: 47, roll: -2 } ],
  poke: [ { f: 629, pos: [0.3, 2.2, 4.5], look: [0.08, 2.12, 1.35], fov: 46, roll: -4 }, { f: 664, pos: [0.0, 2.3, 4.0], look: [0.05, 2.15, 1.35], fov: 46, roll: 3 } ],
  zoom: [ { f: 665, pos: [0.25, 1.9, 3.6], look: [-0.38, 2.0, 1.4], fov: 46, roll: 6 }, { f: 682, pos: [-0.25, 2.3, 2.1], look: [-0.45, 2.37, 1.4], fov: 42, roll: 0 }, { f: 700, pos: [-0.449, 2.378, 1.475], look: [-0.449, 2.38, 1.38], fov: 40, roll: -14 } ],
  tunnel: [ { f: 701, pos: [0, 0, 1.4], look: [0, 0, -20], fov: 78, roll: -20 }, { f: 731, pos: [0, 0, -19.5], look: [0, 0, -40], fov: 88, roll: 60 } ],
  agent: [ { f: 732, pos: [-0.9, 1.0, 4.2], look: [0, 1.25, -1.2], fov: 46, roll: -5 }, { f: 752, pos: [-0.2, 1.3, 3.6], look: [0, 1.35, -1.2], fov: 46, roll: 0 }, { f: 766, pos: [0, 1.5, 2.9], look: [0, 1.5, -1.2], fov: 44, roll: 3 }, { f: 807, pos: [0.3, 1.6, 2.3], look: [0, 1.62, -1.2], fov: 44, roll: -2 } ],
  busy: [ { f: 808, pos: [0.9, 1.25, 6.2], look: [0, 1.75, 0.6], fov: 52, roll: 4 }, { f: 867, pos: [-0.3, 1.5, 5.1], look: [0, 1.72, 0.6], fov: 52, roll: -2 } ],
  voice: [ { f: 868, pos: [-0.4, 1.7, 5.9], look: [0, 1.95, 0], fov: 49, roll: -3 }, { f: 930, pos: [0.15, 1.8, 5.4], look: [0, 1.95, 0], fov: 49, roll: 2 } ],
  hole: [ { f: 931, pos: [1.1, 1.8, 6.6], look: [0, 2.2, 0], fov: 50, roll: 4 }, { f: 962, pos: [0.4, 2.7, 3.4], look: [-0.12, 2.8, 0], fov: 46, roll: 0 }, { f: 987, pos: [0.15, 2.95, 2.3], look: [-0.1, 2.98, 0], fov: 44, roll: -3 } ],
  suck: [ { f: 988, pos: [-0.7, 1.7, 7.4], look: [-0.1, 2.0, 0], fov: 54, roll: -4 }, { f: 1060, pos: [0.2, 2.1, 6.9], look: [-0.05, 2.1, 0], fov: 54, roll: 3 } ],
  erase: [ { f: 1061, pos: [-0.6, 1.3, 5.0], look: [0, 1.6, -0.4], fov: 52, roll: 4 }, { f: 1090, pos: [0.3, 1.5, 4.5], look: [0.05, 1.5, -0.2], fov: 51, roll: -1 }, { f: 1123, pos: [0.2, 1.55, 3.9], look: [0.12, 1.5, -0.2], fov: 48, roll: 1 } ],
  friend: [ { f: 1124, pos: [-0.9, 1.3, 4.0], look: [0, 1.25, -0.6], fov: 46, roll: -4 }, { f: 1171, pos: [0.3, 1.4, 3.4], look: [0, 1.3, -0.6], fov: 45, roll: 2 } ],
  calm: [ { f: 1172, pos: [0.7, 1.3, 7.2], look: [0, 1.55, 0.6], fov: 50, roll: 4 }, { f: 1207, pos: [-0.2, 1.5, 6.6], look: [0, 1.55, 0.6], fov: 50, roll: -2 } ],
  end: [ { f: 1208, pos: [-0.5, 1.9, 6.6], look: [0, 1.75, 0], fov: 48, roll: -3 }, { f: 1259, pos: [0.2, 1.8, 5.6], look: [0, 1.8, 0], fov: 47, roll: 1 } ] };
const FOCUS = { open: [0, 2, 0.1], shine: [-0.3, 1.5, 0], macro: [-0.34, 2.18, 0.1], demand: [0.5, 1.8, 0.3], angry: [0, 1.2, 2.5], trip: [0.3, 0.6, 5], leak: [0, 1, 0], defect: [0, 1.8, 0.4], sim: [0, 1.8, 1.3], poke: [-0.4, 2.3, 1.4], zoom: [-0.4, 2.3, 1.4], agent: [0, 1.4, -1.2], busy: [0, 1.3, 1.4], voice: [0, 1.8, 0.6], hole: [0, 2.6, 0], suck: [0.2, 2, 0.5], erase: [0, 1.3, 0], friend: [0, 1.2, -0.3], calm: [0, 1.3, 1.4], end: [0, 1.6, 0.4] };
const KICKS = [{ f: 0, a: 0.02 }, { f: 187, a: 0.02 }, { f: 212, a: 0.03 }, { f: 226, a: 0.03 }, { f: 262, a: 0.03 }, { f: 356, a: 0.04 }, { f: 374, a: 0.05 }, { f: 424, a: 0.03 }, { f: 656, a: 0.015 }, { f: 764, a: 0.03 }, { f: 1051, a: 0.03 }, { f: 1091, a: 0.05 }];
const keyed = (K, f) => { if (f <= K[0].f) return { ...K[0] }; if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) { const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) }; } };
export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f), k0 = S.id === 'zoom' || S.id === 'macro' ? 0.15 : 1;
  c.pos = [c.pos[0] + k0 * 0.012 * Math.sin(f * 0.13), c.pos[1] + k0 * 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]];
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && shotAt(k.f) === S) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * (S.id === 'macro' || S.id === 'poke' ? 0.5 : 2), c.look[2]]; c.roll += s * 22; } }
  if (S.id === 'open') c.roll += 0.35 * Math.sin(f * 2.2);
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f >= 1091 && f < 1097 ? 0.35 * (1 - (f - 1091) / 6) : 0, S.id === 'tunnel' ? 0.85 * ramp(f, 724, 731) : 0);
  let F = FOCUS[S.id]; if (S.id === 'skate') { const p = skateXZ(f); F = [p[0], 0.8, p[1]]; } if (!F) F = c.look; c.F = F; c.shadowAt = S.id === 'crowd' ? [0, 0, -4] : [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['crowd', 'tunnel', 'zoom'].includes(S.id) ? 0 : ['macro', 'poke'].includes(S.id) ? 9 : S.set === 'link' ? 4 : 10, near: 0.12 }; };
const CAST = {
  temur: { outfit: 'gearsuit', hairStyle: 'wild', hair: '#ff8a2a' },
  chief: { outfit: 'turtleneck', top: '#2b2933', pants: '#e9dcc4', chain: '#ffd23f', hat: 'beret', hatCol: '#e0304a', hair: '#2a1f24' },
  dilya: { outfit: 'scarfcoat', top: '#3fae8a', scarf: '#ff8ad0', hairStyle: 'bob', hair: '#1f9fb5' },
  anvar: { outfit: 'turtleneck', top: '#f2e6d0', pants: '#7a4fc0', hairStyle: 'topknot', hair: '#5a3a8a', glasses: 'round' },
  usta: { outfit: 'vest', top: '#3a5a9a', hat: 'hardcap', hatCol: '#ffcf1f', moustache: '#4a3020' },
  farrux: { outfit: 'puffer', top: '#8f6cf0', pants: '#2f3350', hairStyle: 'wavy', hair: '#c98a3c' },
  buvi: { outfit: 'shawl', top: '#2f7fb0', shawl: '#ffcf5a', hat: 'kerchief', hatCol: '#e8407a', glasses: 'round' },
  malik: { outfit: 'puffer', top: '#ffcb2e', pants: '#35427a', hairStyle: 'wavy', hair: '#6a3a1c' },
  zuhra: { outfit: 'pajama', top: '#8f6cf0', hairStyle: 'bob', hair: '#e0562a' },
  agent: { outfit: 'trench', top: '#c89a5a', hat: 'micmesh' },
  p1: { outfit: 'scarfcoat', top: '#4a8ff0', scarf: '#ff7a3a', hairStyle: 'topknot', hair: '#2b211c' }, p2: { outfit: 'puffer', top: '#e8407a', hat: 'beanie', hatCol: '#2fc4c0' },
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
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'open': { const j = r1(0.5 + 0.5 * Math.sin(f * 1.5)); A('temur', { expr: f < 34 ? 'grin' : 'beam', L: { a: 'point', b: 'reach', t: 0.35 + 0.1 * j }, R: f < 40 ? 'hip' : 'up', headTilt: r1(-7 + 3 * Math.sin(f * 0.9)) }, [1.02, 0.68, 0.2], { g0: 0.68, blob: false });
      A('dilya', { expr: 'panic', L: 'grab', R: 'grab', headTilt: tilt(f, 8, 0.7) }, [-1.5, 0.05 * bob(), 0.7]); A('anvar', { expr: 'shock', L: 'grab', R: 'grab', headTilt: tilt(f, 7, 0.6, 2) }, [1.95, 0.05 * bob(2), -1.1]); break; }
    case 'shine': { A('chief', { expr: f < 84 ? 'proud' : 'bliss', L: 'hip', R: { a: 'point', b: 'wave', t: osc(0.2) }, headTilt: tilt(f, 5, 0.18) }, [-1.3, 0, 0.7]); A('dilya', { expr: 'smugsmile', L: { a: 'point', b: 'reach', t: osc(0.45) }, propL: 'cloth', R: 'hip', headTilt: tilt(f, 6, 0.3) }, [0.82, 0, 0.7]); break; }
    case 'macro': A('temur', { expr: f < 151 ? 'think' : f < 183 ? 'sly' : 'grin', L: 'hang', R: 'hang', look: -0.8, headTilt: tilt(f, 5, 0.2) }, [0.72, 0.62, -0.55], { blob: false }); break;
    case 'demand': { const hit = f >= 212; A('temur', { expr: f < 222 ? 'stern' : 'grin', L: { a: 'point', b: 'reach', t: r1(hit ? 0.5 * Math.abs(Math.cos((f - 212) * 0.45)) : 0.2) }, R: f < 222 ? 'hip' : 'up', talk: talk(f, 200, 236), headTilt: tilt(f, 7, 0.45) }, [0.78, 0.77, 0.3], { g0: 0.76 }); A('chief', { expr: 'shock', L: 'grab', R: 'grab', headTilt: tilt(f, 6, 0.6) }, [-1.0, 0, 0.9]); break; }
    case 'angry': { const st = f > 262; A('chief', { expr: st ? 'pain' : 'angry', ...(st ? { L: { a: 'up', b: 'grab', t: osc(0.7) }, R: { a: 'up', b: 'grab', t: osc(0.7) } } : { L: 'hip', R: 'hip' }), headTilt: tilt(f, 6, 0.5), talk: talk(f, 240, 258) }, [0, 0.06 * (st ? bob() : 0), 2.9]); A('dilya', { expr: 'angry', L: 'hip', R: { a: 'wave', b: 'up', t: osc(0.6) }, propR: 'sketch', headTilt: tilt(f, 6, 0.45, 1) }, [-0.86, 0, 2.2]); A('anvar', { expr: 'stern', L: { a: 'wave', b: 'up', t: osc(0.55, 2) }, R: 'hip', headTilt: tilt(f, 6, 0.4, 2) }, [0.88, 0, 2.1]); break; }
    case 'skate': { const p = skateXZ(f), q = skateXZ(f + 2), d = clamp((q[0] - p[0]) * 9, -1, 1); const w = mo('Walking', f * 0.8, { amp: 1.9, arms: false }); w.mo.lean = r1(15 * d); A('chief', { expr: 'bliss', ...w, L: { a: 'point', b: 'wave', t: osc(0.22) }, R: { a: 'point', b: 'wave', t: osc(0.22, 1.5) }, headTilt: r1(8 * d) }, [p[0], 0, p[1]]); break; }
    case 'trip': { const p = skateXZ(f), t = ramp(f, 356, 374), y = f < 356 ? 0 : 0.75 * Math.sin(t * Math.PI); const land = f >= 374; const x = lerp(p[0], 0.75, t), z = lerp(p[1], 6.2, t); globalThis.SPIN = -f * 0.35;
      if (f < 356) A('chief', { expr: f < 350 ? 'bliss' : 'shock', ...mo('Walking', f * 0.8, { amp: 1.9, arms: false }), L: { a: 'point', b: 'wave', t: osc(0.22) }, R: { a: 'point', b: 'wave', t: osc(0.22, 1.5) } }, [x, 0, z]);
      else A('chief', { expr: land ? 'dizzy' : 'panic', ...(land ? { L: 'wave', R: 'hang' } : flap(f)), headTilt: land ? tilt(f, 6, 0.4) : 0 }, [x, y + (land ? 0.22 : 0.22 * t), z], { roll: r1(lerp(0, 14.2, t)) / 10 * (land ? 1 : 1), g0: 0, pk: land ? 's' + f : '' }); break; }
    case 'leak': { const w = f > 424, fl = 0.62 * ramp(f, 432, 480) * 0.55; A('chief', { expr: w ? 'panic' : f < 409 ? 'think' : 'shock', L: 'hip', R: 'holdUp', propR: 'umbrella', look: 0.3, headTilt: tilt(f, 6, w ? 0.5 : 0.25) }, [0.82, fl, 0.7], { blob: !w }); A('anvar', { expr: w ? 'shock' : 'nervous', L: w ? { a: 'up', b: 'wave', t: osc(0.6) } : 'chin', R: w ? 'holdUp' : 'hip', propR: w ? 'bucket' : null, headTilt: tilt(f, 7, 0.4, 1) }, [-0.92, fl, 0.5], { blob: !w }); break; }
    case 'crowd': break;
    case 'defect': A('usta', { expr: f < 556 ? 'think' : 'bored', L: f < 556 ? { a: 'point', b: 'holdUp', t: osc(0.2) } : { a: 'wave', b: 'holdUp', t: osc(0.5) }, R: f < 556 ? 'chin' : 'hip', propL: f < 556 ? 'magnifier' : null, look: -0.6, headTilt: tilt(f, 6, 0.25) }, [0.6, 0, 1.2]); break;
    case 'sim': A('farrux', { expr: f < 604 ? 'think' : 'pain', L: { a: 'point', b: 'hold', t: r1(0.35 + 0.35 * Math.abs(Math.sin((f - 582) * 0.26))) }, R: f < 604 ? 'chin' : { a: 'wave', b: 'holdUp', t: osc(0.4) }, look: -0.8, headTilt: tilt(f, 6, 0.3) }, [0.66, 0.1, 0.85]); break;
    case 'poke': A('buvi', { expr: f < 650 ? 'think' : 'hungry', L: { a: 'reach', b: 'up', t: r1(0.3 + 0.25 * Math.cos((f - 629) * 0.42)) }, R: 'hip', look: -0.9, headTilt: tilt(f, 5, 0.3) }, [0.52, 0.66, 1.0], { blob: false }); break;
    case 'agent': { const up = back(ramp(f, 756, 768), 1.3); const pk = f < 756 ? lerp(-1.6, -0.36, back(ramp(f, 735, 742))) - 1.3 * smooth(ramp(f, 747, 754)) : lerp(-1.3, 0.32, up); A('agent', { L: f < 786 ? 'mouth' : 'hip', R: f < 786 ? 'hip' : { a: 'thumb', b: 'wave', t: osc(0.2) }, headTilt: r1(tilt(f, 6, 0.16)) }, [f < 756 ? 0.1 : 0, pk, -1.4], { g0: 0.33, blob: f > 766 }); break; }
    case 'busy': { A('malik', { expr: f < 838 ? 'smile' : 'laugh', L: { a: 'wave', b: 'holdUp', t: osc(0.22) }, R: 'ear', propR: 'phoneEar', talk: talk(f, 810, 866), headTilt: r1(6 + tilt(f, 4, 0.2)) }, [0, 0.12, 1.7], { g0: 0.12 }); A('p1', { expr: 'neutral', ...mo('Walking', f * 1.1) }, [lerp(-2.4, 2.6, ramp(f, 806, 872)), 0.12, 0.3], { g0: 0.12 }); A('p2', { expr: 'bored', ...mo('Walking', f * 1.1 + 12) }, [lerp(2.6, -2.5, ramp(f, 802, 876)), 0.12, -0.35], { g0: 0.12 }); break; }
    case 'voice': A('malik', { expr: 'smile', L: 'hip', R: { a: 'point', b: 'holdUp', t: osc(0.2) }, talk: f % 8 < 5 ? 1 : 0, look: 0.7, headTilt: r1(5 + tilt(f, 4, 0.25)) }, [-0.78, 0.05, 0.7], { g0: 0, blob: false }); break;
    case 'suck': A('malik', { expr: f < 1040 ? 'nervous' : 'shock', L: 'hang', R: 'ear', propR: 'phoneEar', look: 0.6, headTilt: tilt(f, 6, 0.35) }, [-1.0, 0.12, 1.9], { g0: 0.12 }); break;
    case 'erase': { const on = f >= 1088; A('agent', { L: f > 1104 ? 'thumb' : 'hip', R: on && f < 1104 ? 'point' : f < 1088 ? { a: 'holdUp', b: 'wave', t: r1(ramp(f, 1072, 1086)) } : 'hip', headTilt: tilt(f, 6, 0.25) }, [0.28, 0.05 * (f > 1104 ? bob() : 0), 0.0]); break; }
    case 'friend': A('zuhra', { pose: 'sit', expr: f < 1150 ? 'smugsmile' : 'laugh', L: 'ear', propL: 'phonePink', R: { a: 'hold', b: 'wave', t: osc(0.2) }, talk: talk(f, 1150, 1168), headTilt: r1(-5 + tilt(f, 5, 0.2)) }, [-0.1, 0.18, 0.05], { cy: 800, g0: 0, blob: false }); break;
    case 'calm': A('malik', { expr: 'smile', L: { a: 'wave', b: 'holdUp', t: osc(0.22) }, R: 'ear', propR: 'phoneEar', talk: talk(f, 1174, 1206), headTilt: r1(6 + tilt(f, 4, 0.2)) }, [0, 0.12, 1.4], { g0: 0.12 }); break;
    case 'end': { const w = f > 1236; A('malik', { expr: w ? 'wink' : 'smile', L: w ? 'thumb' : 'hip', R: 'ear', propR: 'phoneEar', talk: w ? 0 : talk(f, 1208, 1234), headTilt: r1(5 + tilt(f, 4, 0.25)) }, [-0.72, 0.1, 0.42], { g0: 0, blob: false }); A('zuhra', { expr: w ? 'laugh' : 'bliss', L: 'ear', propL: 'phonePink', R: w ? 'thumb' : { a: 'hip', b: 'wave', t: osc(0.25) }, headTilt: r1(-5 + tilt(f, 4, 0.25, 1)) }, [0.72, 0.1, 0.42], { g0: 0, blob: false }); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n), e = 1 - (1 - t) ** 3; C('b' + t + c, (g) => { for (const [k, col] of [[1, c], [0.55, '#ffffff']]) { g.beginPath(); for (let i = 0; i < 20; i++) { const an = i * Math.PI / 10, r = k * (i % 2 ? 0.52 : 1 - 0.14 * (i % 4 ? 1 : 0)) * (70 + 190 * e); g[i ? 'lineTo' : 'moveTo'](Math.cos(an) * r, Math.sin(an) * r); } g.closePath(); g.globalAlpha = 1 - t * t * 0.9; g.fillStyle = col; g.fill(); if (k === 1) { g.lineWidth = 13 * (1 - t) + 3; g.strokeStyle = '#2b1f1c'; g.lineJoin = 'round'; g.stroke(); } } g.globalAlpha = 1; }, x, y, z, s); };
  // centred creature card: draws around (0,0) at world point (x,y,z)
  const C = (key, fn, x, y, z, s, extra) => { if (s < 0.02) return; out.push(FX(key, (p) => { p.g.translate(300, 500); fn(p.g); }, [x, y - 1.07 * s, z], s, extra)); };
  const noise = (k, x, y, z, s, mood = 'angry', roll = 0) => { const c = ['#ff3f3a', '#ff7a1f', '#e0308a', '#ffb01f'][k % 4], ph = Math.floor(f / 2) + k * 3; C('n' + k + mood + ph % 12, (g) => { g.scale(1.55, 1.55); g.rotate(roll + 0.12 * Math.sin(ph)); T.noiseGuy(g, (ph % 12) * 0.524, c, mood); }, x, y, z, s); };
  const wind = (k, x, y, z, s, fl = 1) => { const ph = Math.floor(f / 2) + k * 3; C('w' + k + ph % 12 + fl, (g) => { g.scale(1.05 * fl, 1.05); T.windGuy(g, (ph % 12) * 0.524); }, x, y, z, s); };
  if (S.id === 'demand') { burst(212, -0.34, 2.18, 0.12, 0.3); burst(226, -0.34, 2.18, 0.12, 0.3); }
  if (S.id === 'angry') { for (let i = 0; i < 8; i++) for (const s of [-1, 1]) puff(258 + i * 4, s * (0.34 + 0.02 * i), 2.95, 0.55, 13, 0.98 + 0.03 * i); }
  if (S.id === 'trip') { puff(374, 0.6, 6.4, 1.3, 18); burst(356, 0.27, 0.35, 5.3, 0.9); if (f > 377) { const t = q2((f * 0.03) % 1); C('st' + t, (g) => { g.translate(-210, -110); T.fxStars({ g, poly: new T.Pen(g).poly.bind(new T.Pen(g)) }, t); }, -0.75, 0.95, 6.35, 0.75); } }
  if (S.id === 'leak') for (let i = 0; i < 9; i++) { const t0 = 398 + i * 3.4, t = (f - t0) / 30; if (t < 0) continue; const fy = 0.32 + 0.6 * ramp(f, 427, 480); const y = Math.max(fy + 0.04 * Math.sin(f * 0.3 + i), 4.9 - 4.6 * t * t - 0.6 * t), a = i * 2.4; const x = Math.cos(a) * Math.min(1, t * 1.2) * (1.15 + 0.12 * i), z = -1.4 + 0.9 + Math.sin(a) * Math.min(1, t * 1.2) * 0.75, ph = Math.floor(f / 2) % 12; C('d' + i % 4 + ph, (g) => { g.scale(1.3, 1.3); T.dustGuy(g, ph * 2.6, i % 4 * 1.7); }, x, y, z, 0.4 + 0.05 * (i % 4)); }
  if (S.id === 'busy') { [[838, -1.0, 2.75], [846, 1.05, 3.05], [856, -0.75, 3.7]].forEach(([a, x, y], k) => { const t = back(ramp(f, a - 26 + k * 2, a - 14 + k * 2)); noise(k, x + 0.08 * Math.sin(f * 0.3 + k), y + 0.1 * Math.sin(f * 0.25 + k), -0.6, 0.62 * t); }); }
  if (S.id === 'hole' || S.id === 'suck') { const u = S.id === 'suck', H = u ? [0.3, 3.09, 0.62] : [-0.05, 3.09, 0.15];
    if (!u) [[-1.25, 3.6, -0.6], [1.3, 3.5, -0.6], [1.35, 1.7, -0.4]].forEach(([x, y, z], k) => { const t = back(ramp(f, 934 + k * 4, 944 + k * 4)); noise(k, x + 0.08 * Math.sin(f * 0.3 + k), y + 0.1 * Math.sin(f * 0.22 + k), z, 0.6 * t); });
    else { const IT = [[0, 'n', -1.2, 2.75, 1.3, 990, 1016], [1, 'n', 1.25, 1.7, 1.2, 994, 1022], [2, 'n', -1.15, 3.85, 1.1, 1000, 1028], [3, 'n', 1.2, 3.85, 1.1, 1004, 1034], [0, 'w', -1.2, 2.45, 1.3, 1018, 1041], [1, 'w', -1.1, 3.7, 1.2, 1024, 1045], [2, 'w', 1.2, 2.2, 1.3, 1027, 1049]];
      IT.forEach(([k, ty, x, y, z, a, b], i) => { if (f < a || f > b + 12) return; const pop = back(ramp(f, a, a + 8)), t = Math.pow(ramp(f, b - 8, b + 11), 1.6), ang = Math.atan2(y - H[1], x - H[0]) + t * 4.2, R = Math.hypot(x - H[0], y - H[1]) * (1 - t); const X = H[0] + Math.cos(ang) * R + (t ? 0 : 0.06 * Math.sin(f * 0.4 + i)), Y = H[1] + Math.sin(ang) * R + (t ? 0 : 0.07 * Math.sin(f * 0.3 + i)), Z = lerp(z, H[2], t), s = (ty === 'n' ? 0.85 : 0.9) * pop * (1 - 0.88 * t); ty === 'n' ? noise(k, X, Y, Z, s, t > 0.05 ? 'scared' : 'angry', r1(t * 5)) : wind(k, X, Y, Z, s, x > 0 ? -1 : 1); }); burst(1051, H[0], H[1], H[2] + 0.1, 0.8, 10, '#8ffff0'); } }
  if (S.id === 'erase') { [[-0.92, 1.05, 0.5], [-0.62, 2.25, 0.2], [1.0, 2.5, 0.2], [-0.95, 3.05, -0.3]].forEach(([x, y, z], k) => { const t = ramp(f, 1061 + k * 3, 1076 + k * 3), e = 1 - (1 - t) ** 2, sc = f >= 1086, die = ramp(f, 1093 + k * 2, 1101 + k * 2); if (t <= 0 || die >= 1) return; const jx = sc ? 0.05 * Math.sin(f * 2.1 + k) : 0; noise(k, lerp(0, x, e) + jx, lerp(4.8, y, e) + 0.08 * Math.sin(f * 0.35 + k), z, 0.66 * (0.4 + 0.6 * e) * (1 - die) * (1 + 0.5 * Math.sin(die * Math.PI)), sc ? 'scared' : 'angry'); });
    [[-0.92, 1.05, 0.5], [-0.62, 2.25, 0.2], [1.0, 2.5, 0.2], [-0.95, 3.05, -0.3]].forEach(([x, y, z], k) => { burst(1098 + k * 2, x, y, z + 0.1, 0.75, 10, ['#ffe45c', '#8ffff0', '#ffffff', '#ffe45c'][k]); puff(1099 + k * 2, x + 0.3, z + 0.1, 0.9, 16, y - 1); }); burst(1090, 1.02, 1.05, 0.7, 0.7); }
  if (S.id === 'calm') [3.45, 0.55, 2.45, 5.75].forEach((an, k) => { const b = Math.abs(Math.sin(f * 0.28 + k * 0.9)), R = 1.36 + 0.3 * b; noise(k, Math.cos(an) * R * 0.92, 1.3 + Math.sin(an) * R, 1.9, 0.6 * back(ramp(f, 1168 + k * 2, 1178 + k * 2)), b < 0.25 ? 'scared' : 'angry'); });
  if (S.id === 'hole' && f > 958) { const y = lerp(260, 0, back(ramp(f, 960, 970), 1.2)), h = r1(6 * Math.sin(f * 0.25)); C('pk' + r1(y) + h, (g) => { g.beginPath(); g.arc(0, 0, 168, 0, 7); g.fillStyle = '#1b1440'; g.fill(); g.save(); g.clip(); g.translate(0, 660 + y + 20); g.scale(1.18, 1.18); T.rick(g, CAST.agent, { L: 'hip', R: 'hip', headTilt: h }); g.restore(); }, -0.0525, 3.0825, 0.112, 0.25); }
  return out; };
