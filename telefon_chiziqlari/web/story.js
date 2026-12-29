// "Telefon chiziqlari": why metal phones carry plastic lines. 45.46 s, 1364 frames. Word starts (frames) are in work/words.json
export const FPS = 30, TOTAL = 1364;
export const SHOTS = [
  { id: 'hook', a: 0, b: 41 }, { id: 'eng', a: 42, b: 65 }, { id: 'ped', a: 66, b: 124, flip: 1 }, { id: 'cut', a: 125, b: 193, set: 'bench' }, { id: 'fill', a: 194, b: 256, set: 'bench' },
  { id: 'demand', a: 257, b: 297 }, { id: 'angry', a: 298, b: 370, flip: 1 }, { id: 'slide', a: 371, b: 444, set: 'show' }, { id: 'ugly', a: 445, b: 522 }, { id: 'cheap', a: 523, b: 583, set: 'market' },
  { id: 'years', a: 584, b: 655, set: 'park' }, { id: 'bezak', a: 656, b: 706, set: 'park' }, { id: 'slam', a: 707, b: 765, set: 'wall' }, { id: 'block', a: 766, b: 835, set: 'wall' }, { id: 'unaware', a: 836, b: 858, set: 'wall' },
  { id: 'remove', a: 859, b: 949 }, { id: 'hill', a: 950, b: 1003, set: 'hill' }, { id: 'net', a: 1004, b: 1078, set: 'net' }, { id: 'brick', a: 1079, b: 1149, set: 'brick' }, { id: 'tiny', a: 1150, b: 1194 },
  { id: 'gate', a: 1195, b: 1245, set: 'gate' }, { id: 'enter', a: 1246, b: 1301, set: 'gate' }, { id: 'inside', a: 1302, b: 1337, set: 'gate' }, { id: 'end', a: 1338, b: 1363 } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- shared timings ----------
export const CUTS = [{ x: -0.72, z: -0.62, t: 143 }, { x: 0.72, z: -0.62, t: 157 }, { x: 0.72, z: 0.62, t: 168 }, { x: -0.72, z: 0.62, t: 181 }];
export const FILLS = [213, 224, 235, 246];
export const sawBench = (f) => { let i = 0; while (i < 3 && f > CUTS[i].t + 2) i++; const c = CUTS[i], p = i ? CUTS[i - 1] : { x: -1.5, z: -0.2, t: 122 }, u = smooth(ramp(f, p.t + 2, c.t - 5)), d = f <= c.t ? smooth(ramp(f, c.t - 6, c.t)) : 1 - smooth(ramp(f, c.t + 2, c.t + 9));
  return { pos: [lerp(p.x, c.x, u), 1.0 - 0.52 * d, lerp(p.z, c.z, u) + 0.05], on: d > 0.45 }; };
export const seasonAt = (f) => (f < 602 ? 0 : f < 620 ? 1 : f < 638 ? 2 : f < 656 ? 3 : 0);
const HITS = [772, 780, 787, 795, 803, 812, 820, 828], HP = [[-0.65, 2.3], [0.6, 3.0], [-0.15, 1.5], [0.85, 1.7], [-0.9, 3.4], [0.3, 2.5], [-0.75, 1.1], [0.8, 3.7]];
export const worldAt = (f) => ({ hits: HITS });

const BASE = { az: 118, el: 56, sky: '#e2e8ff', ground: '#a88aa0', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 22, fogFar: 90, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 8, bloom: 0.5, ao: 0.5, rim: 0.12 };
const SL = {
  bench: { shadowExt: 4, az: 60, el: 62 }, market: { az: 70, el: 50, fogNear: 40, fogFar: 160, skyTop: '#2f9be8', skyHor: '#d2f0ff', shadowExt: 9 },
  park: { az: 60, el: 48, fogNear: 60, fogFar: 260, skyTop: '#38a5f0', skyHor: '#d6f3ff', shadowExt: 10 }, wall: { az: 70, el: 45, sky: '#bfc4ff', ground: '#6a4aa0', hemi: 1.5, sunI: 1.9, fog: '#6a4ac0', fogNear: 30, fogFar: 120, skyTop: '#1b1450', skyHor: '#7a4ac8', bloom: 0.7, shadowExt: 9 },
  hill: { az: 40, el: 32, sky: '#ffe2d0', ground: '#b06a60', sun: '#ffd9a0', sunI: 2.0, fog: '#ffc890', fogNear: 30, fogFar: 160, skyTop: '#ff7a5a', skyHor: '#ffe29a', shadowExt: 8 }, net: { az: 70, el: 50, fogNear: 60, fogFar: 200, shadowExt: 6 },
  brick: { az: 60, el: 52, fogNear: 40, fogFar: 180, skyTop: '#39b0f0', skyHor: '#fff0cf', shadowExt: 7 }, gate: { az: 70, el: 52, fogNear: 50, fogFar: 200, skyTop: '#2f9be8', skyHor: '#ffe9c0', shadowExt: 10 }, show: { az: 65, el: 55, shadowExt: 7, bloom: 0.7, fogNear: 60, fogFar: 200 } };
export const lightFor = (S, f) => ({ ...BASE, ...(S.flip ? { az: 62 } : {}), ...(SL[S.set] || {}), ...(S.id === 'hook' ? { gain: '#fff3e0', vig: 0.55, bloom: 0.8 } : {}), ...(S.id === 'ped' ? { hemi: 1.45, vig: 0.62 } : {}), ...(S.id === 'angry' ? { gain: '#ffe6e0', vig: 0.6 } : {}),
  ...(S.id === 'ugly' && f > 466 ? { gain: '#eaffd8', vig: 0.6 } : {}), ...(S.set === 'park' && seasonAt(f) === 2 ? { sky: '#dfe8ff', skyTop: '#8fb4d8', skyHor: '#eef6ff', gain: '#eef4ff' } : {}), ...(S.set === 'park' && seasonAt(f) === 1 ? { gain: '#fff0d8', skyTop: '#5a9ad8' } : {}),
  ...(S.id === 'inside' ? { az: -100, el: 50, sky: '#e6fff0', hemi: 1.85, skyTop: '#123a66', skyHor: '#3fc0c8' } : {}), ...(S.id === 'net' && f >= 1036 ? { gain: '#ffe4e0' } : {}) });
const K = (f, x, y, z, a, b, c, fov, roll = 0) => ({ f, pos: [x, y, z], look: [a, b, c], fov, roll });
const CAMS = {
  hook: [K(0, 0.35, 1.72, 2.55, -0.02, 1.86, 0, 50, -7), K(8, 0.32, 1.72, 2.7, -0.02, 1.84, 0, 50, -4), K(41, 0.05, 1.7, 4.0, 0, 1.65, 0, 54, 1)],
  eng: [K(42, 0.3, 1.85, 2.4, -0.3, 2.0, -0.55, 46, 5), K(65, -0.3, 1.95, 1.75, -0.4, 2.05, -0.55, 46, -2)],
  ped: [K(66, 0.9, 1.2, 5.6, 0, 1.55, 0, 50, 4), K(124, -0.4, 1.6, 4.8, 0, 1.6, 0, 50, -2)],
  cut: [K(125, 0.4, 2.1, 3.7, 0, 0.25, 0, 50, -5), K(150, 0.15, 2.45, 3.6, 0, 0.2, 0, 50, 0), K(193, -0.35, 2.6, 3.4, 0, 0.2, 0, 50, 3)],
  fill: [K(194, -0.9, 1.7, 3.5, -0.05, 0.25, 0, 50, 5), K(256, 0.3, 2.5, 3.4, 0, 0.2, 0, 50, -2)],
  demand: [K(257, 0.4, 1.35, 4.4, 0, 1.6, 0, 48, 4), K(297, -0.1, 1.6, 3.7, 0, 1.65, 0, 48, -2)],
  angry: [K(298, 0.7, 1.1, 5.0, 0, 1.15, 0, 46, -5), K(334, 0.0, 1.35, 4.3, 0, 1.25, 0, 46, 1), K(370, -0.3, 1.45, 3.7, 0, 1.35, 0, 46, 3)],
  slide: [K(371, 0.5, 1.0, 5.5, 0.05, 1.0, 1.8, 50, -4), K(400, 0.2, 1.6, 6.3, 0, 1.9, 0, 50, 1), K(444, -0.2, 1.4, 5.9, 0, 1.6, 0, 50, 3)],
  ugly: [K(445, -0.4, 1.5, 4.7, 0, 1.6, 0, 50, 3), K(478, 0.1, 1.55, 4.9, 0, 1.55, 0, 50, -1), K(522, 0.3, 1.4, 5.4, 0, 1.5, 0, 50, -4)],
  cheap: [K(523, 0.3, 1.55, 2.7, 0.1, 1.6, 0, 48, -4), K(545, 0.0, 1.6, 4.4, 0, 1.6, 0, 50, 0), K(583, -0.3, 1.65, 4.8, 0, 1.6, 0, 50, 2)],
  years: [K(584, 0.8, 1.2, 6.3, 0, 1.75, 0, 52, -3), K(620, 0.0, 1.35, 6.0, 0, 1.8, 0, 52, 2), K(655, -0.7, 1.25, 5.7, 0, 1.8, 0, 52, -2)],
  bezak: [K(656, 0.4, 1.4, 4.4, 0, 1.75, 0.6, 48, 3), K(706, -0.15, 1.5, 3.8, 0, 1.75, 0.6, 48, -2)],
  slam: [K(707, 0.4, 0.8, 7.6, 0, 2.1, 0, 56, -2), K(733, 0.2, 0.9, 7.2, 0, 2.5, 0, 56, 0), K(765, -0.3, 1.1, 7.7, 0, 2.65, 0, 56, 2)],
  block: [K(766, 1.3, 1.6, 6.6, 0, 2.3, 0, 54, 4), K(835, -1.0, 1.9, 5.9, 0, 2.35, 0, 54, -3)],
  unaware: [K(836, 0.4, 1.3, 6.4, 0, 1.55, 2, 48, -3), K(858, -0.1, 1.35, 5.8, 0, 1.55, 2, 48, 2)],
  remove: [K(859, 0.4, 1.4, 5.5, 0, 1.55, 0, 48, 4), K(900, 0.05, 1.6, 4.8, 0, 1.6, 0, 50, 0), K(949, -0.3, 1.5, 5.2, 0, 1.55, 0, 50, -3)],
  hill: [K(950, -0.5, 1.2, 5.2, 0.2, 1.9, 0, 52, -4), K(1003, 0.3, 1.5, 4.5, 0.15, 2.0, 0, 52, 2)],
  net: [K(1004, 0.5, 1.6, 4.6, 0, 2.0, 0, 52, 4), K(1034, 0, 2.3, 6.1, 0, 2.55, 0, 52, 0), K(1078, -0.6, 2.3, 6.6, 0, 2.6, 0, 52, -3)],
  brick: [K(1079, 0.4, 1.6, 3.4, 0, 1.5, 0, 46, -4), K(1112, 0, 1.6, 3.6, 0, 1.45, 0, 48, 0), K(1149, -0.3, 1.7, 4.0, 0, 1.55, 0, 50, 3)],
  tiny: [K(1150, 0.4, 1.6, 4.0, -0.05, 1.7, 0, 48, 3), K(1176, 0.1, 1.9, 2.6, 0.02, 1.95, 0, 46, 0), K(1194, 0.0, 2.13, 0.75, 0.0, 2.13, 0, 40, -3)],
  gate: [K(1195, 0.0, 1.8, 14, 0, 2.6, 0, 54, 3), K(1245, 0.1, 1.7, 7.4, 0, 2.5, 0, 54, -1)],
  enter: [K(1246, 0.9, 1.4, 7.4, 0, 2.2, 0, 54, -3), K(1301, 0, 2.0, 5.0, 0, 2.3, 0, 56, 3)],
  inside: [K(1302, 0.3, 2.9, -8.0, 0, 2.0, 0, 58, -3), K(1337, -0.2, 2.4, -11.6, 0, 2.1, 0, 56, 3)],
  end: [K(1338, -0.3, 1.8, 3.4, 0, 1.75, 0, 50, 4), K(1363, 0.05, 1.75, 3.9, 0, 1.7, 0, 52, 0)] };
const X0 = { bench: 100, market: 200, park: 300, wall: 400, hill: 500, brick: 600, gate: 700, show: 800, net: 900 };
const FZ = { hook: 0, eng: -0.4, slide: 1, bezak: 1, unaware: 2.4, years: 1.5, gate: 2, enter: 1, inside: -3 };
const KICKS = [{ f: 0, a: 0.012 }, { f: 143, a: 0.02 }, { f: 157, a: 0.02 }, { f: 168, a: 0.02 }, { f: 181, a: 0.025 }, ...FILLS.map((f) => ({ f, a: 0.012 })), { f: 274, a: 0.035 }, { f: 335, a: 0.03 }, { f: 452, a: 0.03 }, { f: 467, a: 0.03 }, { f: 734, a: 0.07 }, ...HITS.map((f) => ({ f, a: 0.014 })), { f: 902, a: 0.03 }, { f: 926, a: 0.03 }, { f: 1036, a: 0.03 }, { f: 1113, a: 0.03 }, { f: 1127, a: 0.03 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const u = (f - K[i].f) / (K[i + 1].f - K[i].f), t = lerp(u, smooth(u), 0.65), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => { const S = shotAt(f), o = X0[S.set] || 0, c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  if (S.id === 'hook') { c.look = [c.look[0] + 0.006 * Math.sin(f * 2.9), c.look[1] + 0.006 * Math.sin(f * 3.7), c.look[2]]; }
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.pos = [c.pos[0] + o, c.pos[1], c.pos[2]]; c.look = [c.look[0] + o, c.look[1], c.look[2]];
  c.F = [o, 1.4, FZ[S.id] || 0]; c.shadowAt = [o, 0, S.id === 'inside' ? -4 : S.id === 'gate' ? 4 : c.F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: S.id === 'tiny' && f > 1176 ? Math.max(0.6, C.pos[2]) : dist(C.pos, C.F), cinf: ['gate', 'net', 'bench', 'wall'].includes(S.set) ? 3 : S.set === 'park' || S.set === 'hill' ? 5 : 11, near: 0.12 }; };
const CAST = {
  vali: { outfit: 'engineer', hat: 'hardhat', hatCol: '#ff7a1f', glasses: 'round', moustache: '#4a3026' },
  pier: { outfit: 'breton', top: '#2b3f9a', hairStyle: 'beret', hatCol: '#e2207a', hair: '#3a241a', goatee: '#3a241a' },
  mira: { outfit: 'dress', top: '#ffb81e', hairStyle: 'bun', hair: '#7a3fd0' },
  leo: { outfit: 'suit', top: '#19b8a6', shirt: '#fff', tie: '#ff3f6a', hairStyle: 'quiff', hair: '#ffcf4a' },
  sardor: { outfit: 'hoodie', top: '#7ac92e', hairStyle: 'curly', hair: '#2a1d1a' }, kamola: { outfit: 'tee', top: '#ff6a4d', pants: '#3a4fb0', hairStyle: 'bun', hair: '#a8321e' },
  timur: { outfit: 'hoodie', top: '#ff8a1f', hat: 'beanie', hatCol: '#2f6fe0' }, bobo: { outfit: 'vest', top: '#8a5fc0', hat: 'flatcap', hatCol: '#7a6a58', beard: '#f2f0ea' },
  sotuvchi: { outfit: 'overalls', top: '#ffe27a', pants: '#2f9a5a', hat: 'straw', moustache: '#4a3026' }, usta: { outfit: 'vest', top: '#ff8a1f', hat: 'hardhat', hatCol: '#ffd42e', moustache: '#2a1d1a' }, malika: { outfit: 'school', top: '#8fe0ff', pants: '#e2207a', hairStyle: 'pigtails', hair: '#2b1d18' } };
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
  const S = shotAt(f), out = [], ox = X0[S.set] || 0;
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0] + ox, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  // radio-signal creatures: (x, y, z) is the centre of the body
  const Sg = (kind, expr, x, y, z, s, o = {}, extra = {}) => { const q = { arms: o.arms, sq: r1((o.sq || 0) * 10) / 10, w: r1(o.w ?? f * 0.6), look: o.look || 0 }; out.push({ key: 'sig' + kind + expr + JSON.stringify(q), draw: (p) => T.signal(p.g, kind, expr, q), x: x + ox, y: y - 0.934 * s, z, s, ground: extra.g0 ?? 0, blob: false, ...extra }); };
  const bob = (k = 0, w = 0.4) => Math.abs(Math.sin(f * w + k)), KD = ['net', 'call', 'hi'];
  switch (S.id) {
    case 'hook': A('vali', { expr: 'laugh', L: 'up', R: 'point', headTilt: tilt(f, 5, 0.7) }, [-0.5, 0.5, -0.55], { g0: -9 });
      A('pier', { expr: 'panic', ...flap(f), headTilt: tilt(f, 6, 0.5) }, [-1.25, 0.1 * bob(), -1.9]); A('mira', { expr: 'shock', L: 'mouth', R: 'wave', headTilt: tilt(f, 5, 0.45, 1) }, [1.15, 0.06 * bob(1), -1.7]); break;
    case 'eng': A('vali', { expr: f < 52 ? 'proud' : 'sly', L: 'hip', R: f < 52 ? 'point' : 'thumb', headTilt: tilt(f, 6, 0.3) }, [-0.42, 0.5, -0.55], { g0: -9 }); A('leo', { expr: 'nervous', L: 'mouth', R: 'wave', headTilt: tilt(f, 6, 0.4) }, [0.75, 0, -2.1]); break;
    case 'ped': A('pier', { expr: 'bliss', L: 'hold', R: { a: 'point', b: 'wave', t: osc(f, 0.25) }, headTilt: tilt(f, 6, 0.2) }, [-0.88, 0, 0.95]); A('mira', { expr: 'beam', L: { a: 'holdUp', b: 'point', t: osc(f, 0.5) }, R: 'hip', propL: 'rag', headTilt: tilt(f, 6, 0.22, 2) }, [0.88, 0, 0.95]); A('leo', { expr: 'hungry', L: 'up', R: 'up', headTilt: tilt(f, 6, 0.25, 1) }, [1.35, 0.05 * bob(), -1.5]); break;
    case 'cut': A('vali', { expr: Math.abs(((f - 143) % 13)) < 6 ? 'laugh' : 'proud', L: 'hold', R: { a: 'point', b: 'hold', t: osc(f, 0.4) }, headTilt: tilt(f, 7, 0.4) }, [0.1, -0.8, -2.45], { g0: -9 }); break;
    case 'fill': { const n = FILLS.filter((t) => f >= t).length; A('vali', { expr: n >= 4 ? 'laugh' : n % 2 ? 'proud' : 'grin', L: n % 2 ? 'point' : 'up', R: n % 2 ? 'up' : 'point', headTilt: tilt(f, 7, 0.35) }, [-0.1, -0.8, -2.45], { g0: -9 }); break; }
    case 'demand': { const h = f >= 274; A('vali', { expr: h ? 'angry' : 'stern', talk: talk(f, 258, 296), L: h ? 'hip' : 'point', R: h ? { a: 'point', b: 'hold', t: f < 284 ? 0 : osc(f, 0.9) } : 'up', headTilt: tilt(f, 6, 0.5) }, [0, 0.12 + (h ? 0 : 0.1 * smooth(ramp(f, 262, 272))), -0.62], { g0: 0 }); A('pier', { expr: 'shock', L: 'hang', R: 'mouth', look: -0.6, headTilt: 6 }, [0.98, 0, 0.9]); A('leo', { expr: 'nervous', L: 'mouth', R: 'hang', look: 0.6, headTilt: -6 }, [-1.02, 0, 0.8]); break; }
    case 'angry': { const g = f >= 335; A('mira', { expr: g ? 'angry' : 'stern', L: 'hip', R: g ? { a: 'wave', b: 'up', t: osc(f, 0.9) } : 'hip', headTilt: tilt(f, 7, 0.6) }, [0.72, 0.05 * bob(1, 0.6), 0]); A('pier', { expr: g ? 'pain' : 'angry', L: 'up', R: 'up', headTilt: tilt(f, 9, 0.8) }, [0, 0.12 * bob(0, 0.5), 0.35]); A('leo', { expr: g ? 'angry' : 'pain', L: { a: 'wave', b: 'point', t: osc(f, 0.8) }, R: 'cross', headTilt: tilt(f, 7, 0.55, 2) }, [-0.76, 0.05 * bob(2, 0.6), -0.05]); break; }
    case 'slide': { const t = ramp(f, 398, 446), u = Math.pow(t, 1.2), py = lerp(3.52, 0.98, u), pz = lerp(-1.95, 1.35, u); A('mira', { pose: 'sit', expr: t <= 0 ? 'nervous' : 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 9, 0.6) }, [0.28 * Math.sin(f * 0.16) * (t > 0 ? 1 : 0.2), py + 0.2, pz + 0.12], { cy: 700, cs: 1.2, shadow: true, blob: false, g0: py }); out.forEach((q) => { q.y -= 0.63; });
      A('pier', { expr: 'bliss', L: 'hip', R: { a: 'point', b: 'holdUp', t: osc(f, 0.5) }, propR: 'rag', headTilt: tilt(f, 5, 0.25) }, [-1.42, 0, 1.0]); A('leo', { expr: f < 396 ? 'proud' : 'hungry', L: 'point', R: 'up', look: -0.6, headTilt: tilt(f, 5, 0.3) }, [1.42, 0, 0.6]); break; }
    case 'ugly': { const n = f >= 452, m = f >= 467; A('pier', { expr: m ? 'pain' : n ? 'shock' : 'bliss', L: m ? 'up' : 'hang', R: m ? 'mouth' : n ? 'wave' : 'point', headTilt: m ? tilt(f, 9, 0.5) : 0 }, [-0.84 - 0.08 * smooth(ramp(f, 480, 500)), 0, 0.95]); A('mira', { expr: m ? 'sad' : n ? 'shock' : 'beam', L: n ? 'mouth' : 'point', R: m ? 'mouth' : 'hang', headTilt: tilt(f, 6, 0.3) }, [0.88, 0, 0.95]); A('vali', { expr: 'proud', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.25) }, [1.3, 0, -1.6]); break; }
    case 'cheap': A('sotuvchi', { expr: 'grin', L: { a: 'wave', b: 'up', t: osc(f, 0.4) }, R: { a: 'point', b: 'wave', t: osc(f, 0.4, 1) }, talk: talk(f, 524, 580), headTilt: tilt(f, 7, 0.35) }, [-0.42, 0.42, -0.85], { g0: -9 }); A('timur', { expr: 'laugh', L: 'hip', R: 'point', headTilt: tilt(f, 7, 0.5) }, [-0.76, 0.05 * bob(), 0.95]); A('leo', { expr: 'sad', L: 'mouth', R: 'mouth', headTilt: tilt(f, 5, 0.4) }, [0.78, 0, 0.95]); break;
    case 'years': [['kamola', -0.62, 1.4], ['sardor', 0.62, 1.7], ['bobo', 0.0, -1.4], ['malika', -1.3, -2.6]].forEach(([w, x, z], k) => { const ww = mo('Walking', f * 1.5 + k * 11, { nR: 0 }); delete ww.R; A(w, { expr: ['smile', 'beam', 'smile', 'laugh'][k], ...ww, L: 'hang', R: 'holdUp', propR: 'tel', look: 0.8, headTilt: tilt(f, 5, 0.2, k) }, [x, 0.03 * bob(k), z]); }); break;
    case 'bezak': A('sardor', { expr: f < 688 ? 'think' : 'wink', L: f < 688 ? 'chin' : 'hip', R: 'holdUp', propR: 'tel', look: f < 688 ? 0.9 : 0, headTilt: f < 688 ? 7 : tilt(f, 6, 0.3) }, [-0.42, 0, 0.9]); A('kamola', { expr: f < 684 ? 'smile' : 'laugh', L: 'point', R: 'hip', look: -0.5, headTilt: tilt(f, 6, 0.28) }, [0.62, 0, 0.6]); break;
    case 'slam': { const h = f >= 734, j = h ? Math.max(0, Math.sin((f - 734) / 9 * Math.PI)) * (f < 743 ? 0.55 : 0) : 0; A('timur', { expr: h ? 'panic' : 'smile', L: h ? 'up' : 'hang', R: h ? 'up' : 'holdUp', propR: 'tel', look: h ? 0 : 0.8, headTilt: tilt(f, 6, 0.5) }, [-1.05, j, 2.7]); A('malika', { expr: h ? 'shock' : 'smile', L: h ? 'wave' : 'hold', R: h ? 'wave' : 'hang', headTilt: tilt(f, 6, 0.45, 2) }, [1.1, j * 0.8, 2.5]); break; }
    case 'block': HITS.forEach((h, i) => { const [hx, hy] = HP[i], t = (f - h) / 17; if (t < -1) return; if (t < 0) { const u = 1 + t, e = u * u; Sg(KD[i % 2], i % 3 ? 'laugh' : 'grin', lerp(hx * 2.2 + (i % 2 ? 1.2 : -1.2), hx, e), lerp(1.0 + (i % 3) * 0.7, hy, e) + 0.35 * Math.sin(u * 3.14), lerp(5.2, 0.42, e), 1.15, { arms: 'up' }); } else { const d = f - h, sq = d < 5 ? -0.55 * (1 - d / 5) : 0; const y = hy - Math.max(0, d - 7) ** 2 * 0.011; if (y > 0.28) Sg(KD[i % 2], d < 8 ? 'pain' : 'dizzy', hx, y, 0.42 + 0.02 * d, 1.15, { sq, arms: d < 8 ? 'up' : 0 }, { roll: d > 6 ? 0.05 * (d - 6) * (i % 2 ? 1 : -1) : 0 }); else Sg(KD[i % 2], 'dizzy', hx, 0.27, 0.9, 1.15, {}, { roll: (i % 2 ? 1 : -1) * 1.4 }); } }); break;
    case 'unaware': [['bobo', -0.72, 2.2], ['kamola', 0.02, 2.6], ['sardor', 0.76, 2.2]].forEach(([w, x, z], k) => A(w, { expr: ['think', 'nervous', 'shock'][k], ...mo('Shrugging', (f - 832) * 1.3 + k * 3), headTilt: tilt(f, 8, 0.28, k) }, [x, 0, z])); Sg('net', 'dizzy', -0.5, 2.9 - 0.0, 0.5, 1.1, {}, { roll: 0.3 }); break;
    case 'remove': { const a = f >= 902, b = f >= 926, ps = (s) => ({ L: s < 0 ? 'hip' : { a: 'point', b: 'hold', t: osc(f, 1.1) }, R: s < 0 ? { a: 'point', b: 'hold', t: osc(f, 1.1) } : 'hip' });
      A('pier', { expr: a ? 'laugh' : f > 880 ? 'pain' : 'sly', ...(a ? { L: 'up', R: 'up' } : ps(-1)), headTilt: a ? tilt(f, 7, 0.5) : -7 }, [-0.88 - (a ? 0.04 : 0), a ? 0.12 * bob() : 0, 0.95]); A('mira', { expr: b ? 'laugh' : f > 886 ? 'pain' : 'sly', ...(b ? { L: 'up', R: 'up' } : ps(1)), headTilt: b ? tilt(f, 7, 0.5, 1) : 7 }, [0.88, b ? 0.12 * bob(1) : 0, 0.95]); if (a) A('vali', { expr: 'panic', ...flap(f), headTilt: tilt(f, 7, 0.6) }, [1.15, 0.06 * bob(), -1.6]); break; }
    case 'hill': { const t = f >= 976; A('kamola', { expr: f < 966 ? 'think' : t ? 'panic' : 'shock', L: t ? { a: 'wave', b: 'up', t: osc(f, 0.6) } : 'hip', R: 'up', propR: 'telplain', headTilt: tilt(f, 8, 0.4) }, [0, 0.54 + (t ? 0.14 * bob(0, 0.35) : 0), 0.2], { cs: 1.08, s: 1.12, g0: 0.55 }); break; }
    case 'net': { const w = mo('Walking', f * 2.6, { amp: 1.7 }); const x = f >= 1036; w.mo.lean = 9; A('timur', { expr: x ? 'pain' : f < 1022 ? 'grin' : 'nervous', ...w, headTilt: tilt(f, 6, 0.5) }, [0.0, 1.36 + 0.04 * bob(0, 0.6), 0.5], { s: 0.95, blob: false }); A('sardor', { expr: x ? 'panic' : 'think', L: x ? 'up' : 'hip', R: x ? 'up' : 'chin', headTilt: tilt(f, 7, 0.4) }, [-0.88, 0, 2.2], { g0: 0 }); A('malika', { expr: x ? 'sad' : 'smile', L: x ? 'mouth' : 'point', R: x ? 'mouth' : 'hang', headTilt: tilt(f, 6, 0.35) }, [0.88, 0, 2.1], { g0: 0 }); break; }
    case 'brick': { const n = f >= 1113; A('kamola', { expr: n ? (f < 1130 ? 'shock' : 'sad') : 'beam', L: n ? 'mouth' : 'point', R: n ? 'mouth' : 'hip', headTilt: tilt(f, 6, 0.35) }, [-0.62, 0.42, -0.75], { g0: -9 }); A('usta', { expr: n ? 'proud' : 'grin', L: n && f < 1130 ? 'point' : 'hip', R: f > 1132 ? 'thumb' : { a: 'wave', b: 'holdUp', t: osc(f, 0.45) }, propR: f > 1132 ? null : 'trowel', headTilt: tilt(f, 6, 0.3) }, [0.62, 0.42, -0.75], { g0: -9 }); break; }
    case 'tiny': A('vali', { expr: f < 1172 ? 'proud' : 'sly', L: 'hip', R: 'point', talk: talk(f, 1151, 1180), look: 0.7, headTilt: tilt(f, 5, 0.3) }, [-1.0, 0, 0.55]); break;
    case 'gate': { A('vali', { expr: 'beam', L: 'hip', R: 'point', look: 0.6, headTilt: tilt(f, 5, 0.3) }, [-1.35, 0, 3.4]); [0, 1, 2].forEach((i) => { const t = ramp(f, 1212 + i * 9, 1240 + i * 9); if (t > 0) Sg(KD[i], 'smile', lerp(2.6, 0.5 + 0.35 * i, smooth(t)), 1.0 + i * 0.75 + 0.08 * Math.sin(f * 0.4 + i), 3.4 - i * 0.5, 1.3, { arms: 'up' }); }); break; }
    case 'enter': for (let i = 0; i < 16; i++) { const t = ramp(f, 1224 + i * 5, 1254 + i * 5); if (t <= 0 || t >= 1) continue; const s = i % 2 ? 1 : -1, z = lerp(5.6, -2.2, t), k = clamp((z - 1.2) / 3.2); Sg(KD[i % 3], i % 3 ? 'laugh' : 'beam', s * lerp(0.18, 1.9, k * k) , 1.0 + (i * 7 % 5) * 0.55 + 0.16 * Math.sin(f * 0.35 + i), z, 1.25, { arms: 'up' }, { roll: 0.14 * Math.sin(f * 0.4 + i) }); } break;
    case 'inside': for (let i = 0; i < 14; i++) { const t = ramp(f, 1270 + i * 5, 1306 + i * 5), o = i % 4 === 3; if (t <= 0 || t >= 1) continue; const z = o ? lerp(-9.5, 2.5, t) : lerp(2.2, -10.2, t), k = clamp((-z - 1) / 5), s = i % 2 ? 1 : -1; Sg(KD[i % 3], o ? 'smile' : 'laugh', s * lerp(0.2, 0.95, k), 1.0 + (i * 7 % 5) * 0.5 + 0.18 * Math.sin(f * 0.35 + i), z, 1.2, { arms: 'up' }, { roll: 0.16 * Math.sin(f * 0.4 + i) }); }
      [[-0.95, -6.6], [0.95, -6.8]].forEach(([x, z], k) => Sg(KD[k], 'beam', x, 0.36 + 0.22 * bob(k, 0.45), z, 1.25, { arms: 'up' }, { blob: false })); break;
    case 'end': A('vali', { expr: f < 1350 ? 'proud' : 'wink', L: 'hip', R: 'up', headTilt: tilt(f, 6, 0.3) }, [0.05, 0.5, -0.55], { g0: -9 }); A('pier', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 6, 0.4) }, [-1.15, 0.1 * bob(), -1.7]); A('mira', { expr: 'beam', L: 'up', R: 'up', headTilt: tilt(f, 6, 0.4, 1) }, [1.35, 0.1 * bob(1), -2.0]);
      for (let i = 0; i < 8; i++) { const o = i % 2, x = o ? 0.42 : -0.42, t = ((f - 1338 + i * 5) % 20) / 20; if (o) Sg(KD[i % 3], 'laugh', x + 0.35 * t, lerp(1.55, 2.6, t), 0.35 + 0.5 * t, 0.45 + 0.45 * t, { arms: 'up' }, { shadow: false }); else Sg(KD[i % 3], 'laugh', x - 0.9 * (1 - t), lerp(2.7, 1.55, t), 0.35 + 0.6 * (1 - t), 0.9 - 0.45 * t, { arms: 'up' }, { shadow: false }); } break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = X0[S.set] || 0;
  // (x, y, z) is the centre of every effect
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(90, 250); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x + ox, y - 1.1 * s, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffffff') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t + c, (p) => { p.g.translate(50, 250); T.fxBurst(p, t, c, 12, 60, 240); }, [x + ox, y - 1.08 * s, z], s)); };
  const prop = (nm, x, y, z, s, k = 2.6, rot = 0) => out.push(FX('p' + nm + k + q2(rot), (p) => { const g = p.g; g.translate(300, 500); g.rotate(rot); T.drawProp(g, nm, 0, 0, k); }, [x + ox, y - 1.07 * s, z], s));
  const bubble = (a, b, x, y, z, s, pr, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.06 * Math.sin(f * 0.2)); out.push(FX('bub' + pr + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, pr, 0, 0, k); }, [x + ox, y - 1.07 * s, z], s)); };
  if (S.id === 'cut') CUTS.forEach((c) => { burst(c.t, c.x, 0.4, c.z + 0.2, 0.45, 8); puff(c.t, c.x, 0.4, c.z + 0.25, 0.4, 14); });
  if (S.id === 'fill') FILLS.forEach((t, i) => burst(t, CUTS[i].x, 0.35, CUTS[i].z + 0.2, 0.45, 9, '#ffffff'));
  if (S.id === 'demand') { burst(274, 0.45, 1.15, 0.35, 0.7, 9); }
  if (S.id === 'angry') [[-0.76, 0.0], [0, 0.4], [0.72, 0.05]].forEach(([x, z], k) => { for (const s of [-1, 1]) for (let j = 0; j < 7; j++) { const a = 302 + k * 4 + j * 12; if (f >= a && f < a + 12) { const t = (f - a) / 12; out.push(FX('st' + q2(t) + s, (p) => { const g = p.g; g.globalAlpha = 1 - t * t; g.translate(300, 500); g.scale(s * (0.5 + t), 0.5 + t); T.drawProp(g, 'steam', 0, 0, 1); }, [x + s * (0.33 + 0.16 * t), 1.72 + 0.25 * t - 1.07, z - 0.05], 1)); } } });
  if (S.id === 'ugly') { burst(452, 0, 2.15, 0.35, 1.1, 10, '#ffffff'); burst(467, 0, 1.22, 0.35, 1.1, 10, '#ffffff'); }
  if (S.id === 'cheap') { burst(537, 0.6, 1.8, 0.2, 0.7, 9); puff(584 - 40, 1.05, 2.0, 0.9, 0.3); }
  if (S.id === 'bezak') { bubble(661, 706, 0.05, 2.72, 0.55, 0.78, 'telbow', 1.75); }
  if (S.id === 'slam') for (let i = 0; i < 9; i++) puff(734 + (i % 3), -1.8 + i * 0.45, 0.35, 0.7 + (i % 2) * 0.5, 1.7, 24);
  if (S.id === 'block') HITS.forEach((h, i) => burst(h, HP[i][0], HP[i][1], 0.3, 1.25, 9));
  if (S.id === 'remove') { burst(902, -0.1, 2.15, 0.35, 1.2, 10); burst(926, 0.1, 1.22, 0.35, 1.2, 10); puff(902, 0.4, 2.15, 0.35, 0.9); puff(926, -0.4, 1.22, 0.35, 0.9); }
  if (S.id === 'hill' && f >= 964) { const t = back(ramp(f, 964, 973)); prop('nosig', -0.62, 2.75, 0.25, 0.62 * Math.max(0.05, t) * (1 + 0.06 * Math.sin(f * 0.6)), 2.4, 0.08 * Math.sin(f * 0.35)); }
  if (S.id === 'net') burst(1036, 0, 4.35, 0.8, 1.6, 10, '#ff5a5a');
  if (S.id === 'brick') { burst(1113, 0, 1.45, 0.4, 1.0, 10, '#ffffff'); for (const x of [-0.35, 0, 0.35]) puff(1113, x, 1.45, 0.45, 0.9, 16); puff(1127, -0.4, 1.1, 0.4, 0.6); puff(1127, 0.4, 1.1, 0.4, 0.6); }
  if (S.id === 'enter') for (let i = 0; i < 16; i++) burst(1248 + i * 5, i % 2 ? 0.15 : -0.15, 1.0 + (i * 7 % 5) * 0.55, 0.85, 0.7, 8, '#ffffff');
  return out; };
