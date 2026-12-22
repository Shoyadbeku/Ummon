// "Sut hiylasi": why supermarkets hide the milk. 45.92 s, 1378 frames. Word starts (frames) are in work/words3.json
export const FPS = 30, TOTAL = 1378;
export const SHOTS = [
  { id: 'open', a: 0, b: 49, set: 'ext' }, { id: 'daily', a: 50, b: 116 }, { id: 'carry', a: 117, b: 188, flip: 1 }, { id: 'fly', a: 189, b: 231 }, { id: 'hide', a: 232, b: 283 },
  { id: 'staff', a: 284, b: 335 }, { id: 'rush', a: 336, b: 390, flip: 1 }, { id: 'idea', a: 391, b: 476, flip: 1 }, { id: 'no', a: 477, b: 529 }, { id: 'flowers', a: 530, b: 604 },
  { id: 'oven', a: 605, b: 672 }, { id: 'smell', a: 673, b: 708 }, { id: 'milkman', a: 709, b: 783, flip: 1 }, { id: 'map', a: 784, b: 884, set: 'map' }, { id: 'grab', a: 885, b: 976 },
  { id: 'list', a: 977, b: 1029 }, { id: 'pile', a: 1030, b: 1099 }, { id: 'sales', a: 1100, b: 1221, set: 'sales' }, { id: 'globe', a: 1222, b: 1311, set: 'globe' }, { id: 'end', a: 1312, b: 1377 } ];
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

export const lightFor = (S, f) => ({ ...BASE, fog: '#eaf4ff', fogNear: 22, fogFar: 90, shadowExt: 9, ...(S.flip ? { az: -62 } : {}),
  ...(S.set === 'ext' ? { fogNear: 60, fogFar: 260, fog: '#cfe4ff', shadowExt: 12, az: 100, sunI: 1.9, skyTop: '#3f8fe8', skyHor: '#cfeaff' } : {}),
  ...(S.id === 'hide' ? { sky: '#a9b4f0', hemi: 1.25, sunI: 1.1, vig: 0.62, gain: '#eaf0ff' } : {}), ...(S.id === 'end' ? { sky: '#c4ccff', hemi: 1.45, sunI: 1.4, vig: 0.55 } : {}),
  ...(S.id === 'idea' ? { gain: '#fff3d8', vig: 0.6 } : {}), ...(S.id === 'oven' || S.id === 'smell' ? { gain: '#fff0dc', sun: '#ffdca8' } : {}),
  ...(S.set === 'map' ? { shadowExt: 7, vig: 0.4, az: 130, el: 50 } : {}), ...(S.set === 'globe' ? { sky: '#aab4ff', ground: '#503a80', hemi: 1.35, sunI: 2.1, el: 35, az: 60, bloom: 0.8, fogNear: 100, fogFar: 300 } : {}), ...(S.set === 'sales' ? { shadowExt: 8 } : {}) });
export const cartZ = (f) => lerp(-6.5, 1.0, ramp(f, 885, 976));
export const worldAt = (f) => ({ });
const CAMS = {
  open: [ { f: 0, pos: [99.9, 1.35, 4.1], look: [99.95, 1.45, 1.6], fov: 44, roll: -6 }, { f: 12, pos: [99.95, 1.4, 4.3], look: [100, 1.45, 1.6], fov: 44, roll: -3 }, { f: 49, pos: [100.2, 1.7, 9.6], look: [100, 2.3, 0], fov: 58, roll: 1 } ],
  daily: [ { f: 50, pos: [0.7, 1.1, 11.2], look: [0, 1.1, 6.4], fov: 46, roll: 4 }, { f: 116, pos: [-0.3, 1.35, 11.6], look: [0, 1.15, 6.4], fov: 46, roll: -1 } ],
  hide: [ { f: 232, pos: [3.4, 1.2, -7.5], look: [4.7, 1.3, -13], fov: 52, roll: -3 }, { f: 283, pos: [4.6, 1.35, -7.7], look: [4.6, 1.3, -13], fov: 48, roll: 1 } ],
  fly: [ { f: 189, pos: [0, 1.7, 12.4], look: [0, 1.4, 0], fov: 62, roll: 0 }, { f: 216, pos: [0, 1.5, -6.3], look: [1.2, 1.3, -14], fov: 66, roll: -5 }, { f: 231, pos: [3.2, 1.3, -7.6], look: [4.7, 1.2, -13.5], fov: 52, roll: 2 } ],
  staff: [ { f: 284, pos: [0.8, 1.2, 7.3], look: [0, 1.15, 3], fov: 46, roll: 3 }, { f: 335, pos: [-0.3, 1.35, 7.0], look: [0, 1.2, 3], fov: 44, roll: -2 } ],
  rush: [ { f: 336, pos: [0.7, 1.0, 3.0], look: [0, 1.5, 11], fov: 54, roll: -4 }, { f: 390, pos: [-0.2, 1.2, 1.8], look: [0, 1.35, 11], fov: 56, roll: 3 } ],
  idea: [ { f: 391, pos: [-0.6, 1.3, 1.6], look: [0, 1.15, 8.4], fov: 50, roll: 3 }, { f: 476, pos: [0.4, 1.4, 2.0], look: [0, 1.15, 8.4], fov: 50, roll: -2 } ],
  no: [ { f: 477, pos: [0.2, 1.4, 9.2], look: [0, 1.4, 6], fov: 40, roll: -4 }, { f: 529, pos: [0, 1.45, 8.7], look: [0, 1.42, 6], fov: 42, roll: 3 } ],
  flowers: [ { f: 530, pos: [-0.8, 1.2, 11.2], look: [-0.1, 1.05, 7], fov: 50, roll: -3 }, { f: 562, pos: [-0.35, 1.3, 11.0], look: [-0.1, 1.05, 7], fov: 48, roll: 1 }, { f: 604, pos: [0.5, 1.35, 11.0], look: [0.1, 1.05, 7], fov: 48, roll: -1 } ],
  oven: [ { f: 605, pos: [0.5, 1.2, 10.7], look: [0.0, 1.25, 6], fov: 53, roll: 3 }, { f: 672, pos: [-0.3, 1.4, 10.6], look: [0.0, 1.3, 6], fov: 53, roll: -2 } ],
  smell: [ { f: 673, pos: [-0.4, 1.3, 10.9], look: [-0.1, 1.3, 6], fov: 54, roll: -3 }, { f: 708, pos: [0.3, 1.3, 10.4], look: [0.0, 1.3, 6], fov: 53, roll: 2 } ],
  milkman: [ { f: 709, pos: [0.8, 1.3, 3.6], look: [0, 1.55, 10], fov: 52, roll: 3 }, { f: 783, pos: [-0.2, 1.4, 4.4], look: [0, 1.65, 10], fov: 50, roll: -1 } ],
  map: [ { f: 784, pos: [200.4, 3.6, 7.2], look: [200, 0.3, 1.6], fov: 48, roll: 3 }, { f: 812, pos: [200, 6.6, 7.4], look: [200, 0.1, 0.2], fov: 48, roll: 0 }, { f: 884, pos: [200.3, 6.4, 6.4], look: [200.1, 0.1, -0.2], fov: 47, roll: -2 } ],
  list: [ { f: 977, pos: [-0.5, 1.4, 5.6], look: [0.05, 1.25, 1.4], fov: 50, roll: -3 }, { f: 1029, pos: [0.3, 1.45, 5.2], look: [0.05, 1.3, 1.4], fov: 50, roll: 1 } ],
  pile: [ { f: 1030, pos: [0.9, 0.9, 5.4], look: [0.05, 1.25, 1.4], fov: 50, roll: 4 }, { f: 1099, pos: [-0.4, 1.3, 6.4], look: [0.05, 1.6, 1.4], fov: 51, roll: -2 } ],
  sales: [ { f: 1100, pos: [399.3, 1.4, 6.6], look: [400, 1.5, 0], fov: 52, roll: -3 }, { f: 1184, pos: [400.1, 1.5, 6.4], look: [400, 1.6, 0], fov: 52, roll: 0 }, { f: 1206, pos: [400.3, 1.1, 7.2], look: [400.15, 2.6, 0], fov: 60, roll: 4 }, { f: 1221, pos: [400.3, 1.1, 7.4], look: [400.15, 2.8, 0], fov: 61, roll: 3 } ],
  globe: [ { f: 1222, pos: [300, 1.8, 4.2], look: [300, 1.6, 0], fov: 50, roll: -6 }, { f: 1311, pos: [300, 1.9, 6.4], look: [300, 1.7, 0], fov: 52, roll: 5 } ],
  end: [ { f: 1312, pos: [3.7, 1.2, -7.6], look: [4.8, 1.3, -13], fov: 48, roll: 3 }, { f: 1345, pos: [4.9, 1.4, -9.0], look: [4.9, 1.35, -13], fov: 45, roll: 0 }, { f: 1377, pos: [4.9, 1.45, -9.5], look: [4.9, 1.45, -13], fov: 42, roll: -2 } ] };
const FOCUS = { open: [100, 1.4, 1.7], daily: [0, 1.2, 6.6], hide: [4.8, 1.2, -11.8], fly: [0, 1, -6], staff: [0, 1, 3], rush: [0, 1, 7], idea: [0, 1, 7.6], no: [0, 1.4, 6], flowers: [0, 1, 7.2], oven: [0, 1, 6.3], smell: [0, 1, 6.6], milkman: [0, 1.3, 8.4], map: [200, 0, 0], list: [0, 1, 1.4], pile: [0, 1, 1.4], sales: [400, 1.5, 0.5], globe: [300, 1.6, 1.2], end: [4.8, 1.2, -11.8] };
const KICKS = [{ f: 12, a: 0.03 }, { f: 266, a: 0.02 }, { f: 542, a: 0.03 }, { f: 566, a: 0.03 }, { f: 933, a: 0.02 }, { f: 959, a: 0.02 }, { f: 982, a: 0.02 }, { f: 1075, a: 0.03 }, { f: 1090, a: 0.03 }, { f: 1188, a: 0.05 }, { f: 1258, a: 0.02 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};


export const carryZ = (f) => lerp(9.0, 0.5, ramp(f, 117, 188));
export const camAt = (f) => { const S = shotAt(f); let c;
  if (S.id === 'carry') { const z = carryZ(f), u = ramp(f, 117, 188); c = { pos: [lerp(0.7, -0.4, u), lerp(1.0, 1.3, u), z - lerp(3.7, 4.4, u)], look: [0, 1.4, z + 1], fov: 50, roll: lerp(4, -3, u) }; }
  else if (S.id === 'grab') { const z = cartZ(f), u = ramp(f, 885, 976); c = { pos: [lerp(-0.6, 0.5, u), 1.55, z + lerp(4.6, 4.0, u)], look: [0, 1.15, z - 0.4], fov: 48, roll: lerp(-3, 2, u) }; }
  else c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = S.id === 'carry' ? [0, 1, carryZ(f)] : S.id === 'grab' ? [0, 1, cartZ(f)] : S.id === 'fly' ? [c.pos[0], 0, c.pos[2] - 4] : FOCUS[S.id]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['ext', 'map'].includes(S.set) || S.id === 'fly' ? 0 : S.set ? 6 : 12, near: 0.12 }; };
const CAST = {
  owner: { outfit: 'suit', top: '#2b3566', tie: '#ffcf30', hairStyle: 'hair', hair: '#4a4550', moustache: '#3a3038' },
  jasur: { outfit: 'hoodie', top: '#2f9be8', hairStyle: 'hair', hair: '#2a1f24' },
  lola: { outfit: 'hoodie', top: '#8a4fe0', hairStyle: 'pigtails', hair: '#7a3d20', print: '#ffd23f' },
  bek: { outfit: 'tee', top: '#3fae5a', hairStyle: 'curly', hair: '#2a1d1a' },
  karim: { outfit: 'suit', top: '#6b7280', tie: '#3f8bf0', hairStyle: 'bald', hair: '#8a8a92', glasses: 'round' },
  salim: { outfit: 'suit', top: '#7a4a2e', tie: '#3fae5a', hairStyle: 'hair', hair: '#2b1d18', goatee: '#2b1d18' },
  nodira: { outfit: 'suit', top: '#a0327a', shirt: '#ffe9f4', hairStyle: 'bun', hair: '#2b211c' },
  dizA: { outfit: 'tee', top: '#2b2933', pants: '#5a4fa0', hairStyle: 'curly', hair: '#e0762a' },
  dizB: { outfit: 'hoodie', top: '#28b5a8', hairStyle: 'bun', hair: '#d14f9a' },
  otabek: { outfit: 'hoodie', top: '#3fae5a', hairStyle: 'spiky', hair: '#5a3420' }, sevara: { outfit: 'school', top: '#ff9ac0', pants: '#4a3fa8', hairStyle: 'pigtails', hair: '#1f1a20' },
  doston: { outfit: 'vest', top: '#3a5a9a', hat: 'cap', hatCol: '#3a6fe0' }, umid: { outfit: 'overalls', top: '#f2e2c0', hairStyle: 'hair', hair: '#a8622a' },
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

const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.3 + k * 9, { amp: 1.7 }); w.mo.lean = 11 * dir; return w; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });

Object.assign(CAST, { boss: { outfit: 'suit', top: '#1f8a5a', tie: '#ff8a1f', hairStyle: 'hair', hair: '#d9a441', glasses: 'round' },
  sotA: { outfit: 'overalls', top: '#fff4dc', pants: '#e2362c', hat: 'cap', hatCol: '#e2362c' }, sotB: { outfit: 'overalls', top: '#fff4dc', pants: '#e2362c', hairStyle: 'pigtails', hair: '#8a4a24' } });
export const mapPath = [[0.0, 2.9], [-1.55, 2.3], [-1.55, -1.7], [-0.72, -2.1], [-0.72, 1.6], [0.1, 2.0], [0.1, -1.7], [0.78, -2.0], [0.78, 1.6], [1.6, 1.7], [1.5, -1.85]];
export const mapAt = (t) => { const L = [0]; for (let i = 1; i < mapPath.length; i++) L.push(L[i - 1] + Math.hypot(mapPath[i][0] - mapPath[i - 1][0], mapPath[i][1] - mapPath[i - 1][1])); const d = clamp(t) * L[L.length - 1]; let i = 1; while (i < L.length - 1 && L[i] < d) i++; const u = (d - L[i - 1]) / (L[i] - L[i - 1]); return [lerp(mapPath[i - 1][0], mapPath[i][0], u), lerp(mapPath[i - 1][1], mapPath[i][1], u)]; };
export const mapT = (f) => ramp(f, 800, 876);
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], u = (f - S.a) / (S.b - S.a);
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'open': { globalThis.SNIP = f < 6 ? 0.5 : f < 12 ? 0.5 * (1 - (f - 6) / 6) : 0.05;
      A('boss', { expr: f < 12 ? 'grin' : 'proud', L: f < 14 ? 'hip' : { a: 'wave', b: 'up', t: osc(0.4) }, R: f < 14 ? 'holdUp' : { a: 'wave', b: 'up', t: osc(0.4, 2) }, propR: 'scissors', snip: r1(globalThis.SNIP * 4), headTilt: tilt(f, 5, 0.3) }, [99.85, 0.13, 1.75], { g0: 0.13 });
      [['sotA', -1.35, 1.2], ['sotB', 1.3, 1.2], ['jasur', -1.9, 2.9], ['lola', 1.75, 3.0], ['bek', -2.4, 1.9], ['nodira', 2.35, 1.9]].forEach(([w, x, z], k) => A(w, { expr: f < 12 ? 'smile' : 'laugh', ...(f < 12 ? { L: 'hang', R: 'hang' } : flap(f, k)), headTilt: tilt(f, 5, 0.35, k) }, [100 + x, 0.13 + (f > 12 ? 0.16 * bob(k) : 0), z], { g0: 0.13 })); break; }
    case 'daily': { A('boss', { expr: f < 92 ? 'think' : 'sly', L: 'hip', R: 'chin', look: tilt(f, 1, 0.12), headTilt: tilt(f, 5, 0.12) }, [0.02, 0.22, 5.8], { g0: 0 });
      [['jasur', -1], ['lola', 1]].forEach(([w, s], k) => { const t = smooth(ramp(f, 58 + k * 6, 78 + k * 6)); A(w, { expr: 'hungry', ...(t < 1 ? run(f, -s, k) : {}), ...(s < 0 ? { R: 'point', L: t < 1 ? 'hang' : 'wave' } : { L: 'point', R: t < 1 ? 'hang' : 'wave' }), headTilt: r1(-s * 5 + 4 * Math.sin(f * 0.4)) }, [s * lerp(2.6, 0.86, t), 0.05 * bob(k), 7.15]); }); break; }
    case 'carry': { const z = carryZ(f); A('boss', { expr: f < 150 ? 'sly' : 'proud', ...run(f, 0), L: 'up', R: 'up', look: tilt(f, 1, 0.16), headTilt: tilt(f, 4, 0.45) }, [0.12 * Math.sin(f * 0.2), 0.05 * bob(), z], { cs: 1.08, pk: 'st', post: (g) => { g.save(); g.translate(0, -690); g.rotate(0.07 * Math.sin(f * 0.4)); T.drawProp(g, 'stack', 0, 0, 1.25); g.restore(); }, pk2: 0 }); out[out.length - 1].key += f;
      A('umid', { expr: 'shock', L: 'wave', R: 'wave', headTilt: tilt(f, 6, 0.3) }, [-0.95, 0, 10.2]); A('sevara', { expr: 'shock', L: 'wave', R: 'hang' }, [0.95, 0, 9.9]); break; }
    case 'fly': A('boss', { expr: 'sly', L: 'hip', R: 'chin' }, [4.6, 0, -11.8]); break;
    case 'hide': { const h = f < 262; A('boss', { expr: h ? 'sly' : 'proud', ...(h ? { L: 'hip', R: { a: 'point', b: 'holdUp', t: osc(0.35) }, propR: Math.floor((f - 232) / 10) % 2 ? 'bread' : 'milk' } : { L: 'hip', R: f > 268 ? 'mouth' : 'point' }), look: tilt(f, 1, 0.22), headTilt: tilt(f, 6, 0.22) }, [4.55, 0, -11.7]); break; }
    case 'staff': A('sotA', { expr: 'shock', L: 'up', R: 'up', headTilt: tilt(f, 7, 0.3), squash: r1(0.3 * Math.sin(f * 0.5)) / 10 }, [-0.5, 0, 3.0]); A('sotB', { expr: f < 312 ? 'shock' : 'nervous', ...mo('Shrugging', (f - 284) * 1.1), look: -0.6, headTilt: tilt(f, 7, 0.26, 2) }, [0.52, 0, 3.1]); break;
    case 'rush': ['doston', 'nodira', 'aziz', 'sevara', 'otabek', 'bek'].forEach((w, k) => { const t = ramp(f, 326 + k * 7, 366 + k * 7); if (t <= 0 || t >= 1) return; const s = k % 2 ? 1 : -1; A(w, { expr: k % 2 ? 'panic' : 'pain', ...run(f, 0, k), ...(k % 3 === 0 ? flap(f, k) : {}), headTilt: tilt(f, 6, 0.5, k) }, [s * lerp(0.35, 0.95, t), 0.1 * bob(k), lerp(11.4, 3.4, t)]); }); break;
    case 'idea': { A('sotA', { expr: 'beam', ...mo('Talking', f - 391, { noL: true }), L: 'point', talk: talk(f, 392, 472), headTilt: tilt(f, 5, 0.25) }, [0.95, 0, 7.3]); A('sotB', { expr: f < 430 ? 'smile' : 'laugh', R: 'point', L: 'hip', talk: talk(f, 430, 474), headTilt: tilt(f, 5, 0.28, 1) }, [-0.95, 0, 7.3]);
      if (f > 428) ['jasur', 'lola', 'umid', 'bek'].forEach((w, k) => { const t = ramp(f, 428 + k * 8, 452 + k * 8); if (t <= 0 || t >= 1) return; const s = k % 2 ? 1 : -1; A(w, { expr: 'laugh', ...run(f, s, k), L: 'up', R: 'up', }, [lerp(-s * 2.6, s * 2.8, t), 0.05, 9.7], { pk: 'mk', post: (g) => T.drawProp(g, 'milk', 0, -680, 1.4) }); }); break; }
    case 'no': A('boss', { expr: f < 505 ? 'stern' : 'sly', L: 'hip', R: f < 505 ? { a: 'wave', b: 'holdUp', t: osc(0.75) } : 'thumb', headTilt: r1(9 * Math.sin(f * 0.38)), talk: talk(f, 484, 526) }, [0, 0, 6.0]); break;
    case 'flowers': A('boss', { expr: 'proud', L: { a: 'wave', b: 'up', t: osc(0.4) }, R: { a: 'wave', b: 'up', t: osc(0.4, 1.5) }, headTilt: tilt(f, 6, 0.25) }, [0, 0.18, 5.9], { g0: 0 }); break;
    case 'oven': A('boss', { expr: f < 640 ? 'proud' : 'bliss', L: 'hip', R: 'point', look: 0.7, headTilt: tilt(f, 5, 0.22) }, [-0.66, 0, 6.9]); break;
    case 'smell': { const t = smooth(ramp(f, 673, 706)); A('umid', { expr: 'bliss', L: 'hold', R: 'hold', ...mo('Walking', f * 0.7, { arms: false }), headTilt: tilt(f, 5, 0.3) }, [lerp(-1.5, -0.35, t), 0.55 + 0.08 * Math.sin(f * 0.25), 7.3], { roll: -0.42 + 0.06 * Math.sin(f * 0.2), g0: 0 }); break; }
    case 'milkman': { const t = ramp(f, 700, 752); A('umid', { expr: f < 760 ? 'smile' : 'shock', ...(t < 1 ? mo('Walking', f * 1.2) : {}), ...(t < 1 ? {} : { L: 'wave', R: 'hold' }), look: t < 1 ? 0 : tilt(f, 1, 0.35), headTilt: tilt(f, 5, 0.24) }, [0, 0, lerp(11.2, 8.0, smooth(t))]); break; }
    case 'map': { const [x, z] = mapAt(mapT(f)); A('umid', { expr: f < 812 ? 'smile' : f < 846 ? 'nervous' : f < 876 ? 'pain' : 'hungry', ...(f < 876 ? run(f, 0) : flap(f)), headTilt: tilt(f, 8, 0.5) }, [200 + x, 0.12 + 0.04 * bob(), z], { s: 0.85, g0: 0.12 }); break; }
    case 'grab': { const z = cartZ(f), g = [933, 959, 982].some((c) => f > c - 14 && f < c); A('umid', { expr: f < 918 ? 'think' : g ? 'hungry' : 'beam', ...mo('Walking', f * 1.3, { arms: false }), L: g ? 'up' : 'hold', R: g ? 'wave' : 'hold', look: tilt(f, 1, 0.24), headTilt: tilt(f, 7, 0.24) }, [0, 0.03 * bob(), z - 0.62]); break; }
    case 'list': A('umid', { expr: f < 1000 ? 'think' : 'shock', R: 'holdUp', propR: 'list', L: f < 1000 ? 'chin' : 'wave', look: 0.9, headTilt: f < 1000 ? 7 : tilt(f, 8, 0.6) }, [-0.62, 0, 1.7]); break;
    case 'pile': A('umid', { expr: f < 1062 ? 'panic' : 'dizzy', ...(f < 1085 ? flap(f) : { L: 'hang', R: 'hang' }), look: 0.7, headTilt: tilt(f, 8, 0.4) }, [-0.55, 0, 1.5]); globalThis.SPIN = -f * 0.35; if (f >= 1062) out[out.length - 1].key += f; break;
    case 'sales': { const up = f >= 1188; A('boss', { expr: up ? 'laugh' : f < 1136 ? 'think' : 'proud', ...(up ? flap(f) : f < 1136 ? { L: 'hip', R: 'chin' } : { L: 'hip', R: 'point' }), look: 0.6, headTilt: tilt(f, 6, 0.3) }, [399.15, up ? 0.22 * bob() : 0, 2.0]); break; }
    case 'end': { A('boss', { expr: f < 1346 ? 'sly' : 'wink', L: f < 1346 ? 'hip' : 'mouth', R: f < 1346 ? { a: 'point', b: 'wave', t: osc(0.3) } : 'thumb', talk: f < 1340 ? talk(f, 1314, 1338) : 0, headTilt: tilt(f, 5, 0.2) }, [4.88, 0, -11.7]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x, y, z], s)); };
  if (S.id === 'carry') for (let i = 0; i < 9; i++) puff(119 + i * 8, (i % 2 ? 0.25 : -0.25), carryZ(119 + i * 8) + 0.4, 0.6);
  if (S.id === 'hide') { burst(266, 5.4, 0.7, -12.6, 0.8); puff(266, 5.4, -12.5, 0.8); }
  if (S.id === 'daily') { bubble(92, 116, -0.05, 1.35, 5.8, 0.0001, 'milk'); }
  if (S.id === 'rush') for (let i = 0; i < 7; i++) puff(338 + i * 7, i % 2 ? 0.8 : -0.8, 7 - (i % 3), 0.7);
  if (S.id === 'flowers') { puff(541, -0.65, 7.9, 0.9); puff(565, 0.65, 7.9, 0.9); burst(542, -0.65, 0.5, 6.4, 1.2); burst(566, 0.65, 0.5, 6.4, 1.2); }
  if (S.id === 'milkman') { const z = lerp(11.2, 8.0, smooth(ramp(f, 700, 752))); bubble(716, 783, -0.52, 1.72, z - 0.1, 0.42, 'milk'); }
  if (S.id === 'grab') [933, 959, 982].forEach((c, i) => burst(c, [0, 0, 0][i], 0.75, cartZ(f) + 0.5, 0.5, 9));
  if (S.id === 'map') { burst(876, 201.55, -0.35, -2.4, 0.8, 9); }
  if (S.id === 'sales') { puff(1188, 401.3, 0.9, 1.4, 20); puff(1190, 400.6, 1.0, 1.1, 18); }
  return out; };
