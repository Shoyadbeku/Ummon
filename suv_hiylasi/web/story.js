// "Suv hiylasi": why supermarkets spray cold water on vegetables. 42.47 s, 1275 frames. Word starts (frames) are in the comments
export const FPS = 30, TOTAL = 1275;
export const SHOTS = [
  { id: 'open', a: 0, b: 37 }, { id: 'spray', a: 38, b: 73 }, { id: 'clock', a: 74, b: 114, set: 'clock' }, { id: 'cold', a: 115, b: 149, set: 'noz' }, { id: 'install', a: 150, b: 199 },
  { id: 'sellers', a: 200, b: 242 }, { id: 'wet', a: 243, b: 305 }, { id: 'rotfast', a: 306, b: 344 }, { id: 'loss', a: 345, b: 412 }, { id: 'touch', a: 413, b: 468 }, { id: 'spoil', a: 469, b: 522 },
  { id: 'bins', a: 523, b: 588, set: 'alley' }, { id: 'dump', a: 589, b: 636, set: 'alley' }, { id: 'boss', a: 637, b: 670 }, { id: 'secret', a: 671, b: 720 }, { id: 'mist', a: 721, b: 755 },
  { id: 'mind', a: 756, b: 819, flip: 1 }, { id: 'field', a: 820, b: 887, set: 'field' }, { id: 'juicy', a: 888, b: 945 }, { id: 'scaleA', a: 946, b: 1021 }, { id: 'scaleB', a: 1022, b: 1080 },
  { id: 'queue', a: 1081, b: 1123 }, { id: 'soar', a: 1124, b: 1156, set: 'sky' }, { id: 'cover', a: 1157, b: 1215, set: 'alley' }, { id: 'end', a: 1216, b: 1274, set: 'alley' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



// shared timing for sets and cameras
const QT = [[76, 86], [92, 97], [101, 105], [108, 112]];
export const quarter = (f) => { let a = 0, k = 0; QT.forEach(([s, e]) => { a += Math.PI / 2 * smooth(ramp(f, s, e)); if (f >= e - 1) k = Math.max(k, 1.05 - Math.max(0, f - e) / 9); }); return { a, k: clamp(k) }; };
export const colY = (f) => 3.4 + 17 * Math.pow(ramp(f, 1121, 1160), 1.35);
export const pileK = (f) => 0.09 * smooth(ramp(f, 1184, 1214)) + 0.91 * smooth(ramp(f, 1212, 1250));
export const worldAt = () => ({});

const BASE = { az: 62, el: 54, sky: '#e6e9ff', ground: '#b08a78', hemi: 1.9, sun: '#fff0d2', sunI: 1.75, fog: '#fff2d8', fogNear: 22, fogFar: 90, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.2, vig: 0.42, shadowExt: 7, bloom: 0.4, ao: 0.5, rim: 0.12 };
const day = (f) => (f < 542 ? 0 : f < 562 ? 1 : 2);
export const lightFor = (S, f) => ({ ...BASE, ...(S.flip ? { az: -70 } : {}),
  ...(S.set === 'clock' ? { az: 70, vig: 0.5 } : {}), ...(S.set === 'noz' ? { sky: '#dff2ff', sun: '#eaf6ff', gain: '#eef8ff', az: 60, vig: 0.45 } : {}),
  ...(S.set === 'alley' ? { fogNear: 60, fogFar: 260, fog: '#cfe4ff', skyTop: '#3f8fe8', skyHor: '#cfeaff', el: 50, az: 65 } : {}),
  ...(S.id === 'bins' ? [{ az: 40 }, { az: 95, sky: '#ffd9b0', sun: '#ffc070', gain: '#fff0e0' }, { az: 125, sky: '#b9c2ff', hemi: 1.45, sunI: 1.35, gain: '#eef0ff' }][day(f)] : {}), ...(S.id === 'dump' ? { sky: '#c9d0ff', hemi: 1.5, sunI: 1.4 } : {}),
  ...(S.set === 'field' ? { fogNear: 40, fogFar: 170, fog: '#dff3ff', skyTop: '#3f9ff0', skyHor: '#d8f2ff', sunI: 2.0, el: 46, az: 75, gain: '#fffaea', shadowExt: 9 } : {}),
  ...(S.set === 'sky' ? { fogNear: 60, fogFar: 220, fog: '#cdeaff', skyTop: '#2f8ff0', skyHor: '#bfe8ff', sunI: 2.0, shadowExt: 14, az: 55, vig: 0.3 } : {}),
  ...(S.id === 'spoil' || S.id === 'rotfast' ? { sky: '#dfe0d0', gain: '#f6f6e4', vig: 0.58 } : {}),
  ...(S.id === 'boss' || S.id === 'secret' ? { sky: '#a9a4f0', hemi: 1.05, sunI: 1.5, sun: '#ffe0a8', el: 40, az: 80, vig: 0.8 } : {}), ...(S.id === 'mist' || S.id === 'juicy' ? { bloom: 0.8, gain: '#fffdf2', vig: 0.32 } : {}) });
const CAMS = {
  open: [ { f: 0, pos: [0.2, 1.3, 2.72], look: [0.0, 1.27, 1.4], fov: 52, roll: -5 }, { f: 12, pos: [0.16, 1.36, 2.95], look: [0, 1.32, 1.3], fov: 52, roll: -3 }, { f: 37, pos: [-0.25, 1.6, 4.5], look: [0, 1.45, 0.8], fov: 50, roll: 2 } ],
  spray: [ { f: 38, pos: [-1.5, 1.45, 1.5], look: [-1.5, 1.35, -2], fov: 52, roll: -4 }, { f: 73, pos: [1.15, 1.55, 2.5], look: [1.35, 1.35, -1.5], fov: 50, roll: 2 } ],
  clock: [ { f: 74, pos: [100.5, 1.7, 3.4], look: [100, 2.2, -0.3], fov: 56, roll: 4 }, { f: 114, pos: [99.9, 1.65, 4.6], look: [100, 1.95, -0.3], fov: 54, roll: -2 } ],
  cold: [ { f: 115, pos: [500.5, 1.15, 2.7], look: [500, 1.75, 0], fov: 56, roll: -5 }, { f: 149, pos: [499.8, 1.5, 3.3], look: [500, 1.5, 0], fov: 54, roll: 2 } ],
  install: [ { f: 150, pos: [-2.7, 1.3, 3.0], look: [-3.35, 1.75, -1], fov: 54, roll: 3 }, { f: 199, pos: [-3.3, 1.6, 3.9], look: [-3.6, 1.65, -1], fov: 54, roll: -2 } ],
  sellers: [ { f: 200, pos: [0.5, 1.35, 4.3], look: [0, 1.25, 0.6], fov: 48, roll: 3 }, { f: 242, pos: [-0.2, 1.45, 4.0], look: [0, 1.3, 0.6], fov: 48, roll: -2 } ],
  wet: [ { f: 243, pos: [-0.75, 1.5, 3.0], look: [-0.25, 1.15, 1.2], fov: 52, roll: -4 }, { f: 286, pos: [-0.3, 1.5, 3.7], look: [-0.05, 1.3, 1.1], fov: 52, roll: 0 }, { f: 305, pos: [0.2, 1.45, 3.35], look: [0.05, 1.22, 1.2], fov: 50, roll: 2 } ],
  rotfast: [ { f: 306, pos: [0.35, 1.45, 3.5], look: [0, 1.3, 1.2], fov: 50, roll: 3 }, { f: 344, pos: [-0.12, 1.42, 3.05], look: [0, 1.25, 1.2], fov: 50, roll: -3 } ],
  loss: [ { f: 345, pos: [0.4, 2.7, 5.3], look: [0, 0.95, 1.4], fov: 50, roll: 4 }, { f: 412, pos: [-0.3, 2.2, 5.0], look: [0, 1.0, 1.4], fov: 48, roll: -2 } ],
  touch: [ { f: 413, pos: [0.35, 1.62, 3.1], look: [0, 1.6, 1.4], fov: 46, roll: -3 }, { f: 445, pos: [0.1, 1.45, 2.85], look: [0, 1.32, 1.4], fov: 44, roll: 0 }, { f: 468, pos: [-0.1, 1.4, 2.6], look: [0, 1.22, 1.4], fov: 44, roll: 2 } ],
  spoil: [ { f: 469, pos: [-1.9, 1.5, 2.3], look: [-2.1, 1.2, -2], fov: 52, roll: 3 }, { f: 522, pos: [1.5, 1.6, 2.7], look: [1.2, 1.2, -2], fov: 52, roll: -3 } ],
  bins: [ { f: 523, pos: [200.6, 1.6, 4.9], look: [200, 1.25, 0], fov: 50, roll: -3 }, { f: 588, pos: [199.8, 1.8, 5.4], look: [200, 1.3, 0], fov: 50, roll: 2 } ],
  dump: [ { f: 589, pos: [200.5, 1.15, 5.0], look: [199.8, 1.4, 0], fov: 52, roll: 4 }, { f: 636, pos: [199.9, 1.5, 4.7], look: [199.95, 1.35, 0], fov: 51, roll: -2 } ],
  boss: [ { f: 637, pos: [0.7, 1.05, 4.0], look: [0, 1.3, 0.6], fov: 46, roll: 5 }, { f: 670, pos: [0.15, 1.3, 3.3], look: [0, 1.4, 0.6], fov: 46, roll: 0 } ],
  secret: [ { f: 671, pos: [-0.35, 1.45, 2.6], look: [0, 1.42, 0.6], fov: 44, roll: -4 }, { f: 720, pos: [0.1, 1.5, 2.15], look: [0, 1.47, 0.6], fov: 43, roll: 2 } ],
  mist: [ { f: 721, pos: [-0.7, 1.25, 3.2], look: [0, 1.25, 1.2], fov: 50, roll: -4 }, { f: 755, pos: [0.55, 1.5, 3.1], look: [0, 1.3, 1.2], fov: 50, roll: 3 } ],
  mind: [ { f: 756, pos: [0.6, 1.35, 1.1], look: [0.05, 1.5, 4.5], fov: 46, roll: 4 }, { f: 798, pos: [0.0, 1.55, 0.7], look: [0.0, 1.8, 4.5], fov: 46, roll: -1 }, { f: 819, pos: [-0.12, 2.2, 3.35], look: [-0.14, 2.3, 4.4], fov: 46, roll: 0 } ],
  field: [ { f: 820, pos: [300.4, 1.5, 5.4], look: [300, 1.5, 0], fov: 52, roll: -3 }, { f: 850, pos: [300.15, 1.45, 5.0], look: [300.1, 1.35, 0], fov: 50, roll: 0 }, { f: 887, pos: [299.8, 1.4, 4.7], look: [300.1, 1.3, 0], fov: 50, roll: 2 } ],
  juicy: [ { f: 888, pos: [0.6, 1.5, 3.5], look: [0, 1.45, 0.9], fov: 48, roll: 3 }, { f: 915, pos: [0.1, 1.55, 3.9], look: [0, 1.4, 0.9], fov: 50, roll: 0 }, { f: 945, pos: [-0.2, 1.55, 3.6], look: [0, 1.42, 0.9], fov: 48, roll: -2 } ],
  scaleA: [ { f: 946, pos: [-0.5, 1.45, 5.7], look: [0, 1.4, 1.2], fov: 44, roll: -3 }, { f: 1021, pos: [0.2, 1.5, 5.2], look: [0.02, 1.42, 1.2], fov: 44, roll: 1 } ],
  scaleB: [ { f: 1022, pos: [0.5, 1.3, 4.5], look: [0.05, 1.42, 1.3], fov: 45, roll: 4 }, { f: 1080, pos: [-0.1, 1.5, 5.2], look: [0, 1.42, 1.2], fov: 45, roll: -3 } ],
  queue: [ { f: 1081, pos: [5.9, 1.5, 4.4], look: [5.4, 1.5, -0.2], fov: 50, roll: 4 }, { f: 1123, pos: [5.1, 1.7, 5.0], look: [5.4, 1.65, -0.2], fov: 50, roll: -2 } ],
  cover: [ { f: 1157, pos: [199.4, 1.35, 4.6], look: [200, 1.35, 0], fov: 52, roll: -3 }, { f: 1215, pos: [200.2, 1.6, 5.2], look: [200, 1.5, 0], fov: 52, roll: 1 } ],
  end: [ { f: 1216, pos: [200.3, 1.5, 5.6], look: [200, 1.8, 0], fov: 54, roll: 3 }, { f: 1250, pos: [200.1, 2.2, 6.7], look: [200, 2.25, 0], fov: 54, roll: 0 }, { f: 1274, pos: [199.95, 2.5, 5.9], look: [200, 2.55, 0], fov: 52, roll: -2 } ] };
const FOCUS = { open: [0, 1.1, 1.5], spray: [0, 1, -1.6], clock: [100, 1.8, -0.2], cold: [500, 1.4, 0], install: [-3.2, 1, -0.6], sellers: [0, 1, 0.6], wet: [0, 1.1, 1.5], rotfast: [0, 1.1, 1.5], loss: [0, 0.6, 1.5], touch: [0, 1.2, 1.5], spoil: [0, 1, -1.6], bins: [200, 1, 0.5], dump: [200, 1, 0.5], boss: [0, 1.3, 0.6], secret: [0, 1.4, 0.6], mist: [0, 1.1, 1.5], mind: [0, 1.6, 4.4], field: [300, 1, 1.2], juicy: [0, 1.1, 1.2], scaleA: [0, 1.3, 1.4], scaleB: [0, 1.3, 1.4], queue: [5.4, 1.2, 0.3], cover: [200, 1, 0.5], end: [200, 1.6, 0.5] };
const KICKS = [{ f: 1, a: 0.02 }, { f: 86, a: 0.02 }, { f: 97, a: 0.02 }, { f: 105, a: 0.02 }, { f: 112, a: 0.02 }, { f: 178, a: 0.02 }, { f: 320, a: 0.015 }, { f: 448, a: 0.025 }, { f: 530, a: 0.02 }, { f: 549, a: 0.02 }, { f: 569, a: 0.02 }, { f: 852, a: 0.02 }, { f: 1041, a: 0.05 }, { f: 1086, a: 0.03 }, { f: 1126, a: 0.03 }, { f: 1220, a: 0.03 }, { f: 1230, a: 0.03 }, { f: 1240, a: 0.02 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f); let c;
  if (S.id === 'soar') { const y = colY(f), u = ramp(f, 1124, 1156); c = { pos: [400 + lerp(1.5, -0.9, u), y + lerp(0.3, 2.3, u), lerp(5.2, 5.0, u)], look: [400, y + lerp(1.0, 0.75, u), 0], fov: lerp(54, 60, u), roll: lerp(-5, 4, u) }; }
  else c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(S.id === 'mind' ? smooth(ramp(f, 811, 819)) : 0, S.id === 'field' ? 0.95 * (1 - ramp(f, 820, 828)) : 0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = S.id === 'soar' ? [400, colY(f) + 1, 0] : S.id === 'spray' || S.id === 'spoil' ? [c.look[0], 1, -1.6] : FOCUS[S.id]; c.F = F; c.shadowAt = [F[0], S.id === 'soar' ? F[1] : 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['alley', 'field', 'sky', 'clock', 'noz'].includes(S.set) ? 0 : ['touch', 'rotfast', 'secret'].includes(S.id) ? 20 : ['spray', 'spoil', 'install'].includes(S.id) ? 0 : 9, near: 0.1 }; };
const CAST = {
  boss: { outfit: 'suit', top: '#b3263e', tie: '#ffd23f', hat: 'bowler', hatCol: '#3a2d38', goatee: '#5a3420' },
  ali: { outfit: 'overalls', top: '#ffe27a', pants: '#4f9f2a', hat: 'beanie', hatCol: '#ff8a1f' },
  zuhra: { outfit: 'overalls', top: '#ffe27a', pants: '#4f9f2a', hairStyle: 'braids', hair: '#33221e' },
  malika: { outfit: 'dress', top: '#2f8fd8', hairStyle: 'bob', hair: '#d9602a' },
  bobo: { outfit: 'trench', top: '#8a7a5a', hat: 'fedora', hatCol: '#5a4a6a', band: '#ffb71a', beard: '#efece4' },
  bola: { kid: 1, outfit: 'tee', top: '#ff7a3a', pants: '#3f5fc0', hairStyle: 'spiky', hair: '#e8b83a' },
  dilnoza: { outfit: 'hoodie', top: '#ff5f9a', hairStyle: 'bun', hair: '#5a2f6a' },
  temur: { outfit: 'tee', top: '#28b5a8', pants: '#3a3f6a', hairStyle: 'curly', hair: '#3a2018' },
  dehqon: { outfit: 'overalls', top: '#e8503a', pants: '#4f7fc8', hat: 'straw', beard: '#c98a4a' },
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
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), sway = (a, b, w = 0.4, k = 0) => ({ a, b, t: osc(w, k) });
  // something carried above the head
  const over = (n, s = 1.2, y = -680) => ({ pk: n + f, post: (g) => { g.save(); g.translate(0, y); g.rotate(0.05 * Math.sin(f * 0.4)); T.drawProp(g, n, 0, 0, s); g.restore(); } });
  switch (S.id) {
    case 'open': A('boss', { expr: f < 16 ? 'grin' : 'sly', L: f < 16 ? 'up' : 'hip', R: 'holdUp', propR: 'remote', headTilt: tilt(f, 6, 0.32) }, [0, 0, 0.42]); break;
    case 'spray': A('boss', { expr: 'proud', L: sway('wave', 'up'), R: sway('wave', 'up', 0.4, 2), headTilt: tilt(f, 6, 0.25) }, [1.75, 0, -0.35]); break;
    case 'install': A('boss', { expr: f < 178 ? 'think' : 'proud', L: f < 178 ? 'hip' : 'up', R: f < 178 ? sway('up', 'wave', 0.7) : 'up', propR: 'wrench', headTilt: tilt(f, 6, 0.3) }, [-3.05, 0.98 + 0.03 * bob() * (f > 178 ? 1 : 0), -0.12], { g0: 0, s: 0.86 }); break;
    case 'sellers': A('ali', { expr: f < 222 ? 'shock' : 'nervous', L: f < 222 ? 'up' : 'chin', R: f < 222 ? 'up' : 'hip', look: 0.4, headTilt: tilt(f, 7, 0.28) }, [-0.5, 0, 0.6]); A('zuhra', { expr: 'shock', ...mo('Shrugging', (f - 200) * 1.2), look: -0.4, headTilt: tilt(f, 7, 0.26, 2) }, [0.52, 0, 0.65]); break;
    case 'wet': A('ali', { expr: 'nervous', L: sway('hip', 'wave', 0.3), R: 'point', look: 0.5, talk: talk(f, 245, 303), headTilt: tilt(f, 6, 0.27) }, [-0.52, 0, 0.45]); A('zuhra', { expr: 'sad', L: 'chin', R: 'hip', look: -0.6, headTilt: tilt(f, 5, 0.2, 1) }, [0.55, 0, 0.4]); break;
    case 'rotfast': A('ali', { expr: f < 322 ? 'panic' : 'pain', L: 'up', R: 'up', headTilt: tilt(f, 8, 0.5) }, [-0.52, 0, 0.35]); A('zuhra', { expr: f < 322 ? 'shock' : 'dizzy', L: 'mouth', R: f < 322 ? 'up' : 'mouth', headTilt: tilt(f, 6, 0.4, 1) }, [0.55, 0, 0.3]); break;
    case 'loss': A('ali', { expr: 'panic', R: 'point', L: sway('wave', 'up', 0.6), look: 0.6, talk: talk(f, 347, 386), headTilt: tilt(f, 7, 0.4) }, [-0.8, 0, 0.85]); A('zuhra', { expr: 'angry', L: 'point', R: sway('wave', 'holdUp', 0.55), look: -0.6, talk: talk(f, 377, 408), headTilt: tilt(f, 7, 0.4, 2) }, [0.82, 0, 0.85]); break;
    case 'spoil': { const x = lerp(-1.75, 1.5, smooth(ramp(f, 472, 522))); A('ali', { expr: 'panic', ...run(f, 1), L: 'up', R: 'up', headTilt: tilt(f, 8, 0.5) }, [x, 0.04 * bob(), -0.5]); break; }
    case 'bins': { [['ali', -1, 523], ['zuhra', 1, 542], ['ali', -1, 562]].forEach(([w, s, a], k) => { const e = [541, 561, 588][k]; if (f < a || f > e) return; const t = smooth(ramp(f, a, a + 7)); A(w, { expr: k < 2 ? 'nervous' : 'pain', ...(t < 1 ? run(f, -s) : {}), L: 'up', R: 'up', headTilt: r1(s * 5) }, [200 + s * lerp(1.9, 0.86, t), 0, 0.95], { cs: 1.08, ...over('rotcrate', 1.0, -660) }); }); break; }
    case 'dump': A('ali', { expr: f < 622 ? 'pain' : 'sad', L: 'up', R: 'up', headTilt: tilt(f, 5, 0.3) }, [199.1, 0, 0.95], { cs: 1.08, roll: f > 594 && f < 622 ? -0.12 : 0, pk: 'c' + f, post: (g) => { g.save(); g.translate(0, -660); g.rotate(smooth(ramp(f, 592, 602)) * 0.95); T.drawProp(g, f < 602 ? 'rotcrate' : 'emptycrate', 0, 0, 1); g.restore(); } }); A('zuhra', { expr: 'sad', L: 'mouth', R: 'hang', look: -0.6, headTilt: tilt(f, 5, 0.18) }, [200.95, 0, 0.75]); break;
    case 'boss': A('boss', { expr: 'sly', L: 'hip', R: 'chin', look: tilt(f, 1, 0.12), headTilt: tilt(f, 5, 0.14) }, [0, 0, 0.6]); break;
    case 'secret': A('boss', { expr: f < 700 ? 'smirk' : 'wink', L: f < 696 ? 'hip' : 'thumb', R: f < 696 ? 'mouth' : sway('holdUp', 'wave', 0.3), look: f < 696 ? tilt(f, 1, 0.24) : 0, headTilt: tilt(f, 7, 0.2) }, [0, 0, 0.6]); break;
    case 'mist': A('boss', { expr: 'bliss', L: 'up', R: sway('up', 'wave', 0.3), headTilt: tilt(f, 6, 0.2) }, [0, 0, 0.35]); break;
    case 'mind': A('malika', { expr: f < 776 ? 'shock' : 'bliss', L: f < 776 ? 'hold' : 'chin', R: f < 776 ? 'hang' : 'hip', look: tilt(f, 0.5, 0.1), headTilt: tilt(f, 6, 0.18) }, [0, 0, 4.5]); break;
    case 'field': { const h = f < 849; A('dehqon', { expr: h ? 'pain' : 'laugh', ...(h ? { L: 'hang', R: 'hold' } : { L: 'hip', R: 'up' }), headTilt: tilt(f, 6, h ? 0.8 : 0.35), squash: h ? r1(0.4 * Math.sin(f * 0.9)) / 10 + 0.04 : 0 }, [299.5, 0, 1.1]); break; }
    case 'juicy': { A('malika', { expr: f < 914 ? 'hungry' : 'bliss', L: 'hip', R: 'up', propR: f < 914 ? 'tomato' : 'bitten', headTilt: tilt(f, 6, 0.28) }, [0, 0.14, 0.55]); A('bobo', { expr: 'beam', L: 'up', R: 'hold', propL: 'carrot', headTilt: tilt(f, 6, 0.3, 1) }, [-0.78, 0.05 * bob(1), 0.0]); A('dilnoza', { expr: 'laugh', R: 'up', L: 'hold', propR: 'greens', headTilt: tilt(f, 6, 0.33, 2) }, [0.82, 0.05 * bob(2), 0.0]); break; }
    case 'scaleA': A('zuhra', { expr: f < 984 ? 'smile' : 'shock', L: 'hip', R: f < 984 ? 'hang' : 'up', look: 0.5, headTilt: tilt(f, 6, 0.24) }, [-0.95, 0, 0.3]); A('boss', { expr: f < 984 ? 'sly' : 'grin', L: 'point', R: 'hip', look: -0.4, talk: talk(f, 947, 975), headTilt: tilt(f, 6, 0.26, 1) }, [0.98, 0, 0.25]); break;
    case 'scaleB': A('zuhra', { expr: f < 1041 ? 'think' : 'shock', L: f < 1041 ? 'chin' : 'up', R: f < 1041 ? 'hang' : 'up', look: 0.6, headTilt: tilt(f, 6, 0.3) }, [-0.95, f > 1041 ? 0.12 * Math.max(0, Math.sin(ramp(f, 1041, 1053) * 3.14)) : 0, 0.3]); A('boss', { expr: f < 1041 ? 'sly' : 'laugh', L: f < 1041 ? 'hip' : 'up', R: f < 1041 ? 'chin' : 'up', headTilt: tilt(f, 7, 0.32, 1) }, [0.98, f > 1041 ? 0.05 * bob() : 0, 0.25]); break;
    case 'queue': A('zuhra', { expr: 'hungry', L: 'up', R: 'up', headTilt: tilt(f, 7, 0.4) }, [5.25, 0.05 * bob(), -0.75]);
      [['bobo', 4.6, 0.7, 'beam'], ['dilnoza', 6.4, 0.7, 'laugh'], ['bola', 4.95, 1.6, 'beam']].forEach(([w, x, z, e], k) => { const t = smooth(ramp(f, 1078 + k * 5, 1094 + k * 5)), s = x < 5.4 ? -1 : 1; if (f < 1078 + k * 5) return; A(w, { expr: e, ...(t < 1 ? run(f, -s, k) : {}), L: s < 0 ? 'hold' : sway('up', 'wave', 0.5, k), R: s < 0 ? sway('up', 'wave', 0.5, k) : 'hold', [s < 0 ? 'propR' : 'propL']: ['carrot', 'greens', 'tomato', 'carrot'][k], headTilt: tilt(f, 6, 0.4, k) }, [x + s * 1.6 * (1 - t), 0.07 * bob(k), z]); }); break;
    case 'soar': A('boss', { expr: f < 1140 ? 'panic' : 'laugh', L: sway('up', 'wave', 0.6), R: sway('up', 'wave', 0.6, 2), headTilt: tilt(f, 8, 0.45) }, [400, colY(f) + 0.01, 0], { g0: colY(f) }); break;
    case 'cover': A('ali', { expr: f < 1190 ? 'sad' : 'shock', L: f < 1190 ? 'hang' : 'up', R: f < 1190 ? 'mouth' : 'point', look: 0.5, headTilt: tilt(f, 6, 0.2) }, [199.08, 0, 0.9]); A('zuhra', { expr: f < 1190 ? 'sad' : 'hungry', L: f < 1190 ? 'chin' : 'up', R: f < 1190 ? 'hang' : 'up', look: -0.5, headTilt: tilt(f, 6, 0.24, 1) }, [200.95, 0, 0.9]); break;
    case 'end': { const y = Math.max(0, 2.1 * pileK(f)), t = ramp(f, 1236, 1248), up = f >= 1236; if (up) A('boss', { expr: f < 1256 ? 'laugh' : 'wink', L: f < 1256 ? 'up' : 'hip', R: f < 1256 ? 'up' : 'thumb', headTilt: tilt(f, 7, 0.3) }, [200, y + 3.2 * (1 - t) * (1 - t) - 0.02, 0.18], { g0: y, blob: t > 0.7 }); const o = smooth(ramp(f, 1216, 1234)) * 0.75;
      A('ali', { expr: 'laugh', L: sway('up', 'wave', 0.6), R: sway('up', 'wave', 0.6, 2), headTilt: tilt(f, 7, 0.4) }, [199.08 - o * 0.12, 0.1 * bob(), 1.2 + o]); A('zuhra', { expr: 'laugh', L: sway('up', 'wave', 0.6, 1), R: sway('up', 'wave', 0.6, 3), headTilt: tilt(f, 7, 0.4, 1) }, [200.95 + o * 0.05, 0.1 * bob(1.5), 1.2 + o]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
const STAR = (g, x, y, r, a) => { g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); for (let i = 0; i < 8; i++) { const q = i % 2 ? r * 0.3 : r, b = i * Math.PI / 4; g.lineTo(Math.cos(b) * q, Math.sin(b) * q); } g.closePath(); g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 5; g.strokeStyle = '#3f9fe0'; g.stroke(); g.restore(); };
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t + c, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, c, 12, 60, 240); }, [x, y, z], s)); };
  // twinkles around a point: n stars on one card
  const twinkle = (x, y, z, s, n = 7) => out.push(FX('tw' + f, (p) => { for (let i = 0; i < n; i++) { const u = (f * 0.06 + i * 0.37) % 1, r = 34 * Math.sin(u * Math.PI); if (r > 3) STAR(p.g, 60 + ((i * 173) % 480), 340 + ((i * 257) % 280), r, u * 1.2); } }, [x, y, z], s));
  if (S.id === 'install') { burst(178, -2.75, 1.65, -0.2, 0.75, 9); puff(152, -3.4, 0.2, 0.7); }
  if (S.id === 'mist') twinkle(0, 0.45, 1.95, 0.85, 9);
  if (S.id === 'juicy') { burst(914, 0.28, 1.5, 0.7, 0.5, 9, '#ff6a4a'); twinkle(0, 0.5, 2.0, 0.8, 7); }
  if (S.id === 'field') { burst(850, 300.12, 0.0, 1.7, 0.8, 9, '#c98a5a'); puff(849, 300.1, 1.75, 0.9); if (f > 852) twinkle(300.2, 0.0, 2.2, 0.8, 7); }
  if (S.id === 'mind' && f >= 779) { const t = back(ramp(f, 779, 790)); out.push(FX('mind' + f, (p) => { const g = p.g; g.translate(300, 560); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; const c = [[-150, 20, 95], [-95, -90, 100], [20, -125, 105], [130, -70, 100], [165, 35, 92], [85, 100, 100], [-60, 110, 100]]; for (const pass of [0, 1]) for (const [x, y, r] of c) { g.fillStyle = '#ffffff'; g.beginPath(); g.arc(x, y, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 165, 115, 0, 0, 7); g.fill(); for (const [x, y, r] of [[45, 250, 26], [75, 305, 16]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.stroke(); }
      g.save(); g.beginPath(); g.ellipse(0, -5, 178, 128, 0, 0, 7); g.clip(); g.fillStyle = '#8fdcff'; g.fillRect(-200, -160, 400, 320); g.fillStyle = '#fff3a0'; g.beginPath(); g.arc(105, -72, 32, 0, 7); g.fill(); g.fillStyle = '#7ccf4a'; g.beginPath(); g.ellipse(-60, 90, 230, 90, 0, 0, 7); g.fill(); g.fillStyle = '#a5623a'; g.beginPath(); g.ellipse(20, 140, 260, 80, 0, 0, 7); g.fill(); [['carrot', -95, 8], ['tomato', 0, 40], ['greens', 95, 48]].forEach(([n, x, y], i) => T.drawProp(g, n, x, y + 5 * Math.sin(f * 0.3 + i), 1.05)); g.restore(); g.lineWidth = 6; g.strokeStyle = '#bfe4ff'; g.beginPath(); g.ellipse(0, -5, 178, 128, 0, 0, 7); g.stroke(); }, [-0.12, 1.52, 4.35], 0.78)); }
  if (S.id === 'scaleA' && f > 988) twinkle(0.6, 0.62, 1.95, 0.5, 5);
  if (S.id === 'scaleB') { burst(1041, 0.45, 0.35, 1.8, 0.95, 10); puff(1041, 0.6, 1.95, 0.8, 16, 0.8); }
  if (S.id === 'queue') burst(1086, 6.0, 0.85, 0.5, 0.9, 10);
  if (S.id === 'bins') [530, 549, 569].forEach((a, k) => puff(a, 200 + (k % 2 ? 0.3 : -0.3), 0.9, 1.1, 14, 1.0));
  if (S.id === 'soar') puff(1124, 400, 1.2, 2.2, 14, 3.4);
  if (S.id === 'end') { burst(1248, 200, 2.0, 0.6, 1.1, 10); [1217, 1224, 1231, 1238].forEach((a, k) => puff(a, 200 + [-0.9, 0.9, -0.5, 0.6][k], 1.9, 1.1, 14)); }
  return out; };
