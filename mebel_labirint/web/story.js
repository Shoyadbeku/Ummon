// "Mebel labirint": why a furniture store became one long maze. 38.41 s, 1153 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1153;
export const SHOTS = [
  { id: 'hook', a: 0, b: 45, set: 'maze' }, { id: 'dash', a: 46, b: 102, set: 'hall', flip: 1 }, { id: 'wall', a: 103, b: 162, set: 'hall' }, { id: 'maze', a: 163, b: 257, set: 'maze' },
  { id: 'laugh', a: 258, b: 307, set: 'office' }, { id: 'chair', a: 308, b: 377, set: 'hall' }, { id: 'angry', a: 378, b: 420, set: 'hall', flip: 1 }, { id: 'km', a: 421, b: 466, set: 'long' }, { id: 'nope', a: 467, b: 507, set: 'office' },
  { id: 'no', a: 508, b: 583, set: 'office' }, { id: 'look', a: 584, b: 652, set: 'shelf' }, { id: 'plan', a: 653, b: 689, set: 'office' }, { id: 'arrows', a: 690, b: 755, set: 'hall' }, { id: 'rooms', a: 756, b: 873, set: 'rooms' },
  { id: 'home', a: 874, b: 959, set: 'home' }, { id: 'candle', a: 960, b: 1023, set: 'hall' }, { id: 'enter', a: 1024, b: 1057, set: 'hall', flip: 1 }, { id: 'cart', a: 1058, b: 1099, set: 'hall' }, { id: 'end', a: 1100, b: 1152, set: 'hall' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
// route through the round maze: ring by ring, in through the gaps, to the checkout in the middle
const ROUTE = (() => { const P = [[0, 4.1], [0, 3.5]], arc = (r, a0, a1) => { const n = 40; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; P.push([Math.cos(a) * r, Math.sin(a) * r]); } }, D = Math.PI / 180; arc(2.68, 92 * D, 402 * D); arc(2.05, 402 * D, 92 * D); arc(1.42, 92 * D, 402 * D); P.push([0.5, 0.55]); const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); return { P, L }; })();
export const pathAt = (t) => { const { P, L } = ROUTE, d = clamp(t) * L[L.length - 1]; let i = 1; while (i < L.length - 1 && L[i] < d) i++; const u = (d - L[i - 1]) / (L[i] - L[i - 1] || 1); return [lerp(P[i - 1][0], P[i][0], u), lerp(P[i - 1][1], P[i][1], u)]; };
export const hallPath = [[-2.2, -11], [-2.2, -6.2], [0, -4.2], [2.1, -2.2], [1.1, 0.2], [0, 2.4], [0, 6], [0, 11.4]];
const hallX = (z) => { for (let i = 1; i < hallPath.length; i++) if (z <= hallPath[i][1]) { const [x0, z0] = hallPath[i - 1], [x1, z1] = hallPath[i]; return lerp(x0, x1, smooth(ramp(z, z0, z1))); } return 0; };
export const cartZ = (f) => lerp(-0.6, 5.0, ramp(f, 1058, 1099));
export const lookX = (f) => lerp(-0.1, 4.9, smooth(ramp(f, 580, 656)) * 0.5 + ramp(f, 584, 652) * 0.5);
export const roomX = (f) => { const K = [[756, -0.9], [800, 0.35], [820, 1.7], [826, 3.7], [842, 5.4], [850, 7.6], [873, 9.2]]; if (f <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (f <= K[i][0]) return lerp(K[i - 1][1], K[i][1], ramp(f, K[i - 1][0], K[i][0])); return 9.2; };

const BASE = { az: 118, el: 56, sky: '#e6e4ff', ground: '#b08a80', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#efe6ff', fogNear: 24, fogFar: 90,
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.flip ? { az: -62 } : {}), ...(S.set === 'maze' ? { shadowExt: 8, az: 130, el: 52, fogNear: 60, fogFar: 200, ground: '#ff9a50' } : {}), ...(S.set === 'office' ? { sky: '#d8d8ff', ground: '#8a5a4a', hemi: 1.6, vig: 0.5, gain: '#fff4e4' } : {}),
  ...(S.set === 'long' ? { fog: '#ffe6bc', fogNear: 14, fogFar: 75 } : {}), ...(S.id === 'candle' ? { hemi: 1.15, sunI: 1.15, sky: '#c4b8ff', vig: 0.62, gain: '#fff0da', bloom: 0.9 } : {}), ...(S.set === 'home' ? (f < 892 ? { hemi: 1.45, sunI: 1.1, sat: 0.95 } : { gain: '#fff4e0', bloom: 0.7 }) : {}), ...(S.set === 'rooms' ? { el: 48, az: 80, shadowExt: 8 } : {}) });
export const worldAt = (f) => ({});
const CAMS = {
  hook: [ { f: 0, pos: [0.5, 2.5, 6.2], look: [0.05, 2.0, 0], fov: 52, roll: -7 }, { f: 10, pos: [0.35, 2.7, 6.5], look: [0, 1.75, 0], fov: 54, roll: -3 }, { f: 45, pos: [-0.3, 4.4, 9.0], look: [0, 1.25, -0.6], fov: 54, roll: 2 } ],
  dash: [ { f: 46, pos: [99.9, 1.3, -12.6], look: [100.42, 1.25, -7], fov: 52, roll: 5 }, { f: 102, pos: [99.7, 1.55, -12.5], look: [100.4, 1.2, -7], fov: 50, roll: -2 } ],
  wall: [ { f: 103, pos: [100.3, 1.3, 1.6], look: [100, 1.5, -6], fov: 52, roll: -3 }, { f: 130, pos: [100, 1.4, 1.2], look: [100, 1.6, -6], fov: 52, roll: 1 }, { f: 162, pos: [99.85, 1.65, 1.2], look: [100, 2.0, -6], fov: 50, roll: 3 } ],
  maze: [ { f: 163, pos: [-2.6, 3.2, 6.6], look: [0, 0.6, 0], fov: 50, roll: -5 }, { f: 205, pos: [0.4, 6.4, 7.6], look: [0, 0.4, -0.3], fov: 52, roll: 0 }, { f: 257, pos: [1.6, 7.6, 6.2], look: [0, 0.35, -0.45], fov: 54, roll: 4 } ],
  laugh: [ { f: 258, pos: [200.5, 1.2, 5.2], look: [200, 1.55, -0.6], fov: 50, roll: 4 }, { f: 307, pos: [199.75, 1.4, 4.7], look: [200, 1.5, -0.6], fov: 49, roll: -2 } ],
  chair: [ { f: 308, pos: [100.7, 1.3, 7.0], look: [100, 1.35, 2], fov: 46, roll: -3 }, { f: 377, pos: [99.7, 1.5, 6.5], look: [100, 1.5, 2], fov: 46, roll: 2 } ],
  angry: [ { f: 378, pos: [100.3, 1.35, 3.4], look: [100, 1.45, 7], fov: 40, roll: 4 }, { f: 396, pos: [100, 1.4, 3.2], look: [100, 1.4, 7], fov: 42, roll: -3 }, { f: 420, pos: [99.7, 1.7, 4.2], look: [100, 1.2, 11], fov: 48, roll: 2 } ],
  km: [ { f: 421, pos: [300.6, 1.0, 4.2], look: [300, 1.3, -6], fov: 50, roll: 4 }, { f: 466, pos: [299.7, 1.9, 5.0], look: [300.1, 1.0, -6], fov: 52, roll: -2 } ],
  nope: [ { f: 467, pos: [200.35, 1.5, 4.5], look: [200, 1.5, 0], fov: 46, roll: -3 }, { f: 507, pos: [199.85, 1.5, 4.2], look: [200, 1.52, 0], fov: 45, roll: 2 } ],
  no: [ { f: 508, pos: [200.3, 1.4, 4.2], look: [200, 1.5, 1], fov: 42, roll: 4 }, { f: 545, pos: [200, 1.55, 4.0], look: [200, 1.62, 1], fov: 46, roll: -1 }, { f: 583, pos: [199.8, 1.55, 4.3], look: [200, 1.7, 1], fov: 50, roll: 2 } ],
  plan: [ { f: 653, pos: [199.5, 1.3, 4.1], look: [200, 1.65, 0.8], fov: 50, roll: -4 }, { f: 689, pos: [200.1, 1.5, 3.7], look: [200, 1.75, 0.8], fov: 50, roll: 2 } ],
  candle: [ { f: 960, pos: [100.85, 1.3, 5.6], look: [100.38, 1.45, 3], fov: 40, roll: 5 }, { f: 990, pos: [100.1, 1.5, 7.2], look: [100.05, 1.35, 3], fov: 44, roll: 0 }, { f: 1023, pos: [99.95, 1.5, 6.8], look: [100.05, 1.36, 3], fov: 43, roll: -2 } ],
  enter: [ { f: 1024, pos: [100.5, 1.3, 4.3], look: [100, 1.25, 10], fov: 50, roll: -4 }, { f: 1057, pos: [99.8, 1.5, 3.9], look: [100, 1.2, 9], fov: 50, roll: 2 } ],
  end: [ { f: 1100, pos: [100.5, 1.1, -0.9], look: [100.1, 1.1, -6], fov: 50, roll: -4 }, { f: 1128, pos: [100.1, 1.4, -0.5], look: [100.1, 1.5, -6], fov: 52, roll: 1 }, { f: 1152, pos: [99.95, 1.6, -0.7], look: [100.1, 1.7, -6], fov: 50, roll: 3 } ],
  home: [ { f: 874, pos: [500.3, 1.4, 4.6], look: [500, 1.35, 0], fov: 50, roll: 3 }, { f: 959, pos: [499.85, 1.5, 5.1], look: [500, 1.45, 0], fov: 52, roll: -2 } ] };
const FOCUS = { hook: [0, 0.6, 1], dash: [100, 1, -7], wall: [100, 1, -3.6], maze: [0, 0.3, 0], laugh: [200, 1, 0.4], chair: [100, 1, 2.4], angry: [100, 1, 7], km: [300, 1, 0], nope: [200, 1.4, 0.4], no: [200, 1.4, 1], plan: [200, 1.4, 0.8], candle: [100.2, 1.2, 3.2], enter: [100, 1, 8.2], end: [100, 1, -5], home: [500, 1, 1] };
const KICKS = [{ f: 9, a: 0.05 }, { f: 113, a: 0.06 }, { f: 386, a: 0.03 }, { f: 573, a: 0.03 }, { f: 670, a: 0.02 }, { f: 897, a: 0.015 }, { f: 1081, a: 0.012 }, { f: 1132, a: 0.03 }];
const keyed = (K, f) => { if (f <= K[0].f) return { ...K[0] }; if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) { const a = K[i], b = K[i + 1], t0 = (f - a.f) / (b.f - a.f), t = 0.65 * smooth(t0) + 0.35 * t0; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) }; } };
const walkZ = (f) => lerp(-3.4, 4.2, ramp(f, 690, 755));
export const camAt = (f) => { const S = shotAt(f); let c;
  if (S.id === 'arrows') { const z = walkZ(f), u = ramp(f, 690, 755); c = { pos: [100 + lerp(hallX(z + 4) * 0.75, 0.35, u), lerp(0.75, 1.5, u), z + lerp(4.6, 4.2, u)], look: [100 + hallX(z + 0.4), lerp(0.75, 1.0, u), z], fov: 52, roll: lerp(-5, 2, u) }; }
  else if (S.id === 'cart') { const z = cartZ(f), u = ramp(f, 1058, 1099); c = { pos: [100 + lerp(0.7, -0.4, u), 1.6, z + lerp(3.9, 4.3, u)], look: [100, 1.2, z - 0.4], fov: 50, roll: lerp(4, -3, u) }; }
  else if (S.id === 'look') { const x = lookX(f), u = ramp(f, 584, 652); c = { pos: [600 + x + lerp(0.5, -0.2, u), 1.5, lerp(3.6, 3.9, u)], look: [600 + x, 1.55, 0.3], fov: 46, roll: lerp(-4, 3, u) }; }
  else if (S.id === 'rooms') { const u = ramp(f, 756, 873); let cx = 0; for (let i = -8; i <= 8; i++) cx += roomX(f + i) / 17; c = { pos: [400 + cx + lerp(0.3, -0.2, u), 1.7, 6.3], look: [400 + cx, 1.45, -1.5], fov: 47, roll: lerp(-2, 2, u) }; }
  else c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = S.id === 'arrows' ? [100 + hallX(walkZ(f)), 1, walkZ(f)] : S.id === 'cart' ? [100, 1, cartZ(f)] : S.id === 'look' ? [600 + lookX(f), 1, 0.8] : S.id === 'rooms' ? [c.look[0], 1, 1] : FOCUS[S.id]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.set === 'maze' || S.id === 'rooms' || S.id === 'home' ? 0 : S.id === 'candle' ? 16 : 9, near: 0.12 }; };
const CAST = {
  egasi: { outfit: 'suit', top: '#b3243f', tie: '#ffc23a', shirt: '#fff2d8', hairStyle: 'hair', hair: '#e9e4da', moustache: '#cfc8ba' },
  xaridor: { outfit: 'hoodie', top: '#ffb81f', hat: 'beanie', hatCol: '#1fa39c' },
  dilnoza: { outfit: 'dress', top: '#ff5f8a', hairStyle: 'lokon', hair: '#b5451f' },
  tohir: { outfit: 'tee', top: '#4a7bff', pants: '#2c3560', hat: 'flatcap', hatCol: '#a8703a', moustache: '#5a3a20' },
  zuhra: { outfit: 'dress', top: '#8a5ff0', hairStyle: 'bun', hair: '#2b1d28' }, kamol: { outfit: 'army', top: '#58a86a', belt: '#5a3a20', hat: 'straw' },
  masA: { outfit: 'suit', top: '#56617f', tie: '#20c0b8', hat: 'bowler', hatCol: '#3a3f5c', moustache: '#3a2a22' },
  masB: { outfit: 'suit', top: '#e08a2a', shirt: '#fff6e4', hairStyle: 'lokon', hair: '#3a2230', glasses: 'round' },
  masC: { outfit: 'suit', top: '#3f8f5a', tie: '#ff6a4d', hairStyle: 'spiky', hair: '#d9722a' },
  kassir: { outfit: 'apron', top: '#ff8a4a', pants: '#5b4fd6', hat: 'cap', hatCol: '#19a8b0' },
  xotin: { outfit: 'dress', top: '#19a8b0', hairStyle: 'lokon', hair: '#5a2f1c' }, bola: { kid: true, outfit: 'school', top: '#fff2d8', tie: '#ff5f4a', pants: '#8a5ff0', hairStyle: 'spiky', hair: '#4a3020' },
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


const backHead = (g, c) => { g.fillStyle = '#f4f1ec'; g.beginPath(); g.ellipse(0, -524, 86, 72, 0, 0, 7); g.fill(); g.fillStyle = c; g.beginPath(); g.ellipse(0, -400, 46, 66, 0, 0, 7); g.fill(); g.fillRect(-50, -350, 100, 62); };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975, X = { maze: 0, hall: 100, office: 200, long: 300, rooms: 400, home: 500, shelf: 600 }[S.set];
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: X + pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const giant = (o) => A('egasi', o, [S.id === 'hook' ? -0.75 : 0, -2.0, -4.3], { s: 2.75, blob: false, shadow: false });
  switch (S.id) {
    case 'hook': { const d = f < 9; giant({ expr: d ? 'panic' : f < 14 ? 'grin' : 'laugh', ...(d ? { L: 'up', R: 'up' } : { L: { a: 'up', b: 'wave', t: osc(0.45) }, R: { a: 'wave', b: 'up', t: osc(0.45) } }), expr: f < 16 ? 'grin' : 'laugh', headTilt: tilt(f, 6, 0.3) });
      [['xaridor', -1.05, 2.66], ['dilnoza', 0.85, 2.72], ['tohir', -1.95, 1.8], ['zuhra', 1.92, 1.9], ['kamol', 0.1, 1.5]].forEach(([w, x, z], k) => { const hop = f > 9 ? Math.max(0, 0.42 * Math.sin(clamp((f - 9) / 12) * Math.PI)) : 0; A(w, { expr: d ? 'shock' : 'panic', ...(d ? { L: 'up', R: 'up' } : { ...run(f, 0, k), ...flap(f, k) }), headTilt: tilt(f, 7, 0.5, k) }, [x + (f > 20 ? 0.12 * Math.sin((f - 20) * 0.13 + k * 2) : 0), 0.03 + hop, z], { s: 0.46, g0: 0.03 }); }); break; }
    case 'dash': { 
      [['xaridor', -0.45, 0, 6.0], ['dilnoza', 0.55, 8, 6.4], ['tohir', -0.75, 18, 6.0], ['zuhra', 0.35, 26, 6]].forEach(([w, x, d, v], k) => { const t = ramp(f, 40 + d * 0.55, 108 + d * 0.8); A(w, { expr: k % 2 ? 'laugh' : 'hungry', ...run(f, 0, k), ...(k % 2 ? flap(f, k) : {}), headTilt: tilt(f, 6, 0.45, k) }, [x, 0.08 * bob(k), lerp(1.2, -9.2 + k * 0.9, t)]); }); break; }
    case 'wall': { const hit = f >= 113; if (f < 124) A('kassir', { expr: 'beam', L: 'wave', R: 'hang' }, [2.05, 0, -8.7]);
      if (f > 126) { const t = back(ramp(f, 127, 139)); A('egasi', { expr: f < 142 ? 'sly' : 'laugh', L: { a: 'wave', b: 'up', t: osc(0.35) }, R: 'wave', headTilt: tilt(f, 6, 0.28) }, [0, lerp(0.2, 1.72, t), -5.75], { blob: false, s: 1.05 }); }
      [['xaridor', -0.56, -3.7], ['dilnoza', 0.56, -3.5]].forEach(([w, x, z], k) => { const jump = hit ? Math.max(0, 0.35 * Math.sin(ramp(f, 113, 123) * Math.PI)) : 0; A(w, { expr: hit ? (f < 138 ? 'shock' : k ? 'nervous' : 'pain') : 'smile', ...(hit ? (f < 128 ? { L: 'up', R: 'up' } : k ? { L: 'wave', R: 'chin' } : { L: 'hip', R: 'point' }) : run(f, 0, k)), headTilt: tilt(f, 6, 0.3, k) }, [x, jump, z + (hit ? 0.35 : 0)]); }); break; }
    case 'maze': { giant({ expr: f < 215 ? 'proud' : 'laugh', L: { a: 'wave', b: 'up', t: osc(0.3) }, R: { a: 'up', b: 'wave', t: osc(0.3) }, headTilt: tilt(f, 6, 0.22) }); if (f > 196) { const t = ramp(f, 196, 262) * 0.42, [x, z] = pathAt(t); A('xaridor', { expr: f < 215 ? 'smile' : f < 240 ? 'nervous' : 'dizzy', ...run(f, 0), headTilt: tilt(f, 8, 0.4) }, [x, 0.03 + 0.03 * bob(), z], { s: 0.42, g0: 0.03 }); globalThis.SPIN = -f * 0.3; if (f >= 240) out[out.length - 1].key += f; } break; }
    case 'laugh': { [['masB', 0.42, -0.45, 2], ['masA', -0.12, -0.1, 0], ['masC', 0.95, 0.15, 1]].forEach(([w, x, z, k]) => A(w, { expr: 'laugh', ...(k === 0 ? { L: 'point', R: 'hold' } : k === 1 ? { L: 'point', R: 'hold' } : { L: 'up', R: 'hold' }), headTilt: tilt(f, 9, 0.55, k * 2), squash: r1(0.4 * Math.sin(f * 0.8 + k)) / 10 }, [x, 0.04 * bob(k), z])); A('egasi', { expr: f < 285 ? 'stern' : 'bored', L: 'cross', R: 'cross', headTilt: tilt(f, 3, 0.15) }, [-0.6, 0, 1.0], { s: 0.92 }); break; }
    case 'chair': A('xaridor', { expr: f < 342 ? 'think' : f < 362 ? 'nervous' : 'pain', L: f < 342 ? 'hip' : 'up', R: f < 342 ? 'chin' : f < 362 ? 'wave' : 'up', look: r1(Math.sin(f * 0.22)), headTilt: tilt(f, 9, 0.22) }, [-0.12, 0, 2.5]); break;
    case 'angry': { if (f < 399) A('xaridor', { expr: f % 6 < 3 ? 'pain' : 'angry', L: { a: 'up', b: 'wave', t: osc(0.9) }, R: { a: 'wave', b: 'up', t: osc(0.9) }, headTilt: tilt(f, 9, 0.8) }, [0, 0.09 * bob(), 7.0], { tint: '#ffb3a0' }); else { const t = ramp(f, 399, 424); A('xaridor', { expr: 'neutral', ...run(f, 0), headTilt: 0, noBrows: true }, [0.15 * Math.sin(f * 0.4), 0.06 * bob(), lerp(7.2, 11.5, t)], { pk: 'bk', post: (g) => backPost(g, f) }); } break; }
    case 'km': { globalThis.SPIN = -f * 0.3; A('xaridor', { expr: f < 444 ? 'pain' : 'dizzy', ...mo('Walking', f * 0.8, { amp: 0.7 }), L: 'hang', R: 'hang', headTilt: r1(12 + 6 * Math.sin(f * 0.2)) }, [-0.3, 0, lerp(-0.9, 0.7, ramp(f, 421, 466))]); if (f >= 444) out[out.length - 1].key += f; break; }
    case 'nope': [['masA', -0.5, 0.3, 0], ['masB', 0.5, 0.35, 1]].forEach(([w, x, z, k]) => A(w, { expr: k ? 'bored' : 'stern', ...(k ? { L: 'hip', R: { a: 'wave', b: 'holdUp', t: osc(0.7) } } : { L: 'cross', R: 'cross' }), look: r1(0.8 * Math.sin(f * 0.5 + k)), headTilt: r1(10 * Math.sin(f * 0.45 + k)), talk: talk(f, k ? 484 : 467, k ? 503 : 484) }, [x, 0, z])); break;
    case 'no': A('egasi', { expr: f < 535 ? 'stern' : f < 573 ? 'sly' : 'proud', L: 'hip', R: f < 573 ? { a: 'wave', b: 'holdUp', t: osc(0.75) } : 'thumb', headTilt: r1(9 * Math.sin(f * 0.36)), talk: talk(f, 516, 566) }, [0, 0, 1.0]); break;
    case 'look': { const x = lookX(f); A('xaridor', { expr: f < 640 ? 'hungry' : 'shock', R: { a: 'holdUp', b: 'wave', t: osc(0.25) }, propR: 'magnifier', L: 'hold', look: r1(0.9 * Math.sin(f * 0.25)), headTilt: r1(6 + 6 * Math.sin(f * 0.25)) }, [x - 0.12, 0.36 + 0.05 * bob(), 0.12], { s: 1.12 }); break; }
    case 'plan': A('egasi', { expr: f < 670 ? 'sly' : 'grin', L: 'hip', R: f < 670 ? 'chin' : 'up', look: 0.4, headTilt: tilt(f, 6, 0.25) }, [0, 0, 0.8]); break;
    case 'arrows': { const z = walkZ(f); A('xaridor', { expr: f < 722 ? 'smile' : 'beam', ...mo('Walking', f * 1.7, { amp: 1.4 }), look: tilt(f, 1, 0.15), headTilt: tilt(f, 6, 0.3) }, [hallX(z), 0.04 * bob(), z]); [['dilnoza', -2.6], ['tohir', -4.6]].forEach(([w, d], k) => { if (z + d > -5.5) A(w, { expr: 'smile', ...mo('Walking', f * 1.7 + k * 12, { amp: 1.3 }), headTilt: tilt(f, 5, 0.3, k) }, [hallX(z + d), 0.04 * bob(k + 1), z + d]); }); break; }
    case 'rooms': { const x = roomX(f), fast = roomX(f + 1) - roomX(f - 1) > 0.12; A('xaridor', { expr: f < 780 ? 'hungry' : fast ? 'laugh' : 'beam', ...mo('Walking', f * (fast ? 2.4 : 1.5), { amp: 1.5 }), ...(fast ? { L: 'up', R: 'up' } : { R: 'point' }), headTilt: tilt(f, 7, 0.3) }, [x, 0.05 * bob(), 1.75]); break; }
    case 'home': { const nw = f >= 892; A('xaridor', { expr: nw ? (f < 930 ? 'hungry' : 'bliss') : 'sad', ...(nw ? (f < 932 ? flap(Math.floor(f / 2) * 2) : { L: 'hold', R: 'hold' }) : { L: 'hang', R: 'hang' }), headTilt: tilt(f, 6, 0.2) }, [-0.05, nw ? 0.05 * bob() : 0, 1.0]); if (f > 926) { const t = back(ramp(f, 926, 936)); A('xotin', { expr: 'laugh', L: 'wave', R: 'hang', headTilt: tilt(f, 6, 0.3) }, [0.74, 0.06 * bob(1), 0.1], { s: Math.max(0.05, t) }); A('bola', { expr: 'laugh', ...flap(f, 1), headTilt: tilt(f, 8, 0.35) }, [-0.74, 0.18 * bob(2), 0.5], { s: Math.max(0.05, t) }); } break; }
    case 'candle': A('xaridor', { expr: f < 984 ? 'think' : f < 1000 ? 'smile' : 'beam', L: f < 984 ? 'chin' : 'hip', R: f < 984 ? 'hang' : 'point', look: 0.9, headTilt: tilt(f, 6, 0.2) }, [-0.5, 0, 2.9]); break;
    case 'enter': { const z = 10.2 - 1.9 * ramp(f, 1024, 1057); A('xaridor', { expr: 'smile', ...mo('Walking', f * 1.6, { arms: false }), L: 'hold', R: 'hold', headTilt: tilt(f, 6, 0.3) }, [0, 0.04 * bob(), z]); break; }
    case 'cart': { const z = cartZ(f), g = [1070, 1077, 1084, 1091, 1098].some((c) => f > c - 8 && f < c - 1); A('xaridor', { expr: g ? 'hungry' : 'laugh', ...run(f, 0), L: g ? 'wave' : 'hold', R: g ? 'up' : 'hold', look: tilt(f, 1, 0.4), headTilt: tilt(f, 8, 0.4) }, [0, 0.05 * bob(), z - 0.95]); break; }
    case 'end': { globalThis.SPIN = -f * 0.3; A('egasi', { expr: 'laugh', L: { a: 'up', b: 'wave', t: osc(0.4) }, R: { a: 'wave', b: 'up', t: osc(0.4) }, headTilt: tilt(f, 7, 0.32) }, [-0.22, 0.16 * bob(), -8.3]); A('kassir', { expr: f < 1112 ? 'smile' : 'shock', L: f < 1112 ? 'hang' : 'up', R: f < 1112 ? 'hang' : 'up', headTilt: tilt(f, 6, 0.4) }, [1.95, 0, -8.2]); A('xaridor', { expr: f < 1118 ? 'proud' : f < 1132 ? 'panic' : 'dizzy', L: f < 1132 ? 'wave' : 'hang', R: f < 1118 ? 'hold' : f < 1132 ? 'up' : 'point', look: 0.7, headTilt: tilt(f, 8, 0.35) }, [-0.66, 0, -4.8]); if (f >= 1132) out[out.length - 1].key += f; break; }
  }
  return out; };
const backPost = (g, f) => backHead(g, '#f0a91a');
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x, y, z], s)); };
  const sprite = (a, b, prop, pos, s, k = 4) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 7))), w = q2(0.12 * Math.sin(f * 0.35)); out.push(FX('sp' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t * k, t * k); g.rotate(w); T.drawProp(g, prop, 0, 0, 1); }, pos, s)); };
  if (S.id === 'hook') { puff(9, -0.75, 2.75, 0.8, 18); puff(9, 0.55, 2.85, 0.8, 18); burst(9, -0.1, -0.3, 2.9, 1.0, 9); }
  if (S.id === 'dash') for (let i = 0; i < 9; i++) puff(48 + i * 6, 100 + (i % 2 ? 0.5 : -0.5), 3 - i * 1.0, 0.7);
  if (S.id === 'wall') { [-1.6, -0.6, 0.5, 1.5].forEach((x, i) => puff(113, 100 + x, -5.0, 1.0, 20)); }
  if (S.id === 'chair') bubble(322, 377, 100.42, 1.42, 2.3, 0.62, 'chair', 2.3);
  if (S.id === 'angry') { for (let i = 0; i < 6; i++) { puff(378 + i * 4, 99.5, 7.0, 0.55, 11, 1.5); puff(380 + i * 4, 100.5, 7.0, 0.55, 11, 1.5); } for (let i = 0; i < 4; i++) puff(400 + i * 5, 100 + (i % 2 ? 0.3 : -0.3), 7.4 + i * 0.9, 0.6); }
  if (S.id === 'no') { bubble(536, 572, 200.42, 1.62, 0.8, 0.52, 'tired', 2.3); burst(573, 200.42, 1.5, 0.95, 0.85, 10); puff(573, 200.35, 0.95, 0.7, 14, 1.5); }
  if (S.id === 'plan') { sprite(670, 689, 'bulb', [200, 1.5, 0.9], 0.5, 3.0); burst(670, 200.0, 1.5, 0.7, 1.0, 9); }
  if (S.id === 'enter') { const z = 10.2 - 1.9 * ramp(f, 1024, 1057); bubble(1028, 1057, 100.5, 1.32, z - 0.05, 0.5, 'candle', 2.3); }
  if (S.id === 'candle') burst(984, 100.42, 0.9, 3.0, 1.0, 10);
  if (S.id === 'cart') [1070, 1077, 1084, 1091, 1098].forEach((c) => burst(c, 100, 0.7, cartZ(f) + 0.6, 0.5, 8));
  if (S.id === 'end') burst(1132, 100.38, 1.6, -5.4, 1.0, 9);
  if (S.id === 'home') [[897, 0, -1.0], [908, 1.6, -1.6], [913, 1.4, 0], [918, -1.7, -0.3]].forEach(([a, x, z]) => puff(a, 500 + x, z, 0.8, 13));
  return out; };
