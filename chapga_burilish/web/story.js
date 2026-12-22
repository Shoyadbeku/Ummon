// "Chapga burilish": why a delivery company banned left turns. 39.1 s, 1173 frames. Word starts (frames) are in ../words.json
import { X, clamp, lerp, ramp, smooth, easeOut, back, SHOTS, TOTAL, shotAt, trucksAt, carsAt, IMPACT } from './moves.js';
export { TOTAL, shotAt };
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));

const BASE = { az: 62, el: 52, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#d8ecff', fogNear: 45, fogFar: 170, skyTop: '#2f86ea', skyHor: '#c8e8ff', sat: 1.22, vig: 0.42, shadowExt: 13, bloom: 0.45, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE,
  ...({ depot: { sun: '#fff0d2', shadowExt: 9, sunI: 1.6, az: 72, el: 60, fogNear: 30, fogFar: 120 }, map: { shadowExt: 7, el: 58, az: 125, vig: 0.36, fogNear: 60, fogFar: 200 }, house: { shadowExt: 10, az: 58 }, gas: { shadowExt: 10, az: 70, el: 48 }, studio: { shadowExt: 6, az: 58, fogNear: 60, fogFar: 200 }, office: { shadowExt: 7, az: 72, el: 60, hemi: 1.8 }, cab: { shadowExt: 3, az: 75, el: 45, fogNear: 60, fogFar: 200 } }[S.set] || {}),
  ...(S.id === 'heads' ? { sky: '#b9c0ff', hemi: 1.45, vig: 0.6 } : {}), ...(S.id === 'smoke' ? { gain: '#fff0dc', skyHor: '#ffe0b0' } : {}),
  ...(S.id === 'crash' && f >= IMPACT ? { gain: '#fff0e4', vig: 0.55 } : {}), ...(S.id === 'light' ? { az: -70 } : {}), ...(S.id === 'calc' ? { vig: 0.55 } : {}) });

const at = (k, p) => [p[0] + X[k], p[1], p[2]];
const K = (k, keys) => keys.map(([f, pos, look, fov, roll]) => ({ f, pos: at(k, pos), look: at(k, look), fov, roll }));
const CAMS = {
  hook: K('city', [[0, [-1.75, 0.8, 7.6], [-1.75, 1.7, 0], 56, -8], [18, [-1.5, 1.1, 9.0], [-1.55, 1.65, 0], 54, 2], [50, [-1.1, 1.4, 9.6], [-1.35, 1.75, 0], 53, -1]]),
  depot: K('depot', [[51, [0.6, 1.2, 6.8], [0, 1.6, 0], 58, 4], [93, [-0.2, 1.7, 5.9], [0, 1.9, -0.6], 54, -1]]),
  demo: K('city', [[94, [1.2, 10.5, 12.5], [0.4, 0, 1.5], 46, 4], [138, [-1.6, 13.2, 9.0], [-1.3, 0, -0.9], 46, -3]]),
  ban: K('depot', [[139, [0.4, 1.9, 6.0], [-0.1, 2.35, -2.4], 52, -4], [152, [0.1, 2.0, 5.2], [-0.1, 2.35, -2.4], 52, 0], [175, [-0.3, 2.0, 5.6], [-0.1, 2.3, -2.4], 52, 2]]),
  hear: K('depot', [[176, [-0.5, 1.2, 8.7], [0, 1.15, 2], 52, -3], [217, [0.2, 1.35, 8.1], [0, 1.2, 2], 52, 2]]),
  heads: K('depot', [[218, [0.3, 1.3, 7.3], [0, 1.35, 2.5], 50, 5], [255, [-0.1, 1.4, 7.0], [0, 1.4, 2.5], 50, -4]]),
  short: K('map', [[256, [-0.7, 4.0, 5.6], [-0.45, 0, 0.9], 44, -5], [302, [-1.0, 3.1, 2.9], [-0.75, 0.15, -0.35], 42, 3]]),
  two: K('house', [[303, [0.3, 1.5, 8.2], [0.45, 2.0, 0], 56, -3], [360, [0.0, 1.5, 7.2], [0.2, 1.95, 0], 54, 2]]),
  cab: K('cab', [[361, [0.25, 1.75, 2.75], [0, 1.62, -0.6], 58, 7], [385, [-0.2, 1.8, 2.6], [0.03, 1.65, -0.6], 58, -7], [409, [0.2, 1.75, 2.5], [-0.02, 1.65, -0.6], 57, 5]]),
  around: K('map', [[410, [0.7, 6.4, 6.2], [0.6, 0, 0.2], 54, -4], [450, [1.0, 7.6, 4.4], [0.65, 0, -0.6], 52, 2], [492, [0.0, 6.2, 4.6], [0.6, 0, -0.65], 52, -2]]),
  crowd: K('gas', [[493, [0.7, 1.25, 8.4], [0, 1.75, 0], 56, 4], [526, [-0.3, 1.45, 7.7], [0, 1.6, 0], 54, -2]]),
  waste: K('studio', [[527, [0.2, 1.5, 6.6], [0, 1.55, 0], 48, -4], [548, [-0.1, 1.7, 7.4], [-0.15, 1.65, 0], 48, 0], [586, [-0.35, 1.8, 6.8], [-0.25, 1.55, 0], 48, 3]]),
  laugh: K('gas', [[587, [-0.3, 1.45, 6.9], [0, 1.5, 0], 50, -5], [618, [0.2, 1.5, 6.2], [0, 1.5, 0], 50, 4]]),
  calc: K('office', [[619, [-0.6, 1.4, 7.0], [0.15, 1.75, -0.6], 50, -3], [657, [0.2, 1.6, 6.3], [0.15, 1.75, -0.6], 50, 2]]),
  wow: K('office', [[658, [0.2, 1.5, 5.4], [0, 2.4, -1.6], 60, 3], [678, [0, 1.35, 6.0], [0, 2.1, -1.6], 59, 0], [706, [-0.2, 1.4, 6.6], [0, 1.95, -1.6], 58, -2]]),
  light: K('city', [[707, [1.0, 1.25, -1.2], [1.0, 1.75, 7], 54, 4], [750, [1.35, 1.6, 0.2], [1.3, 1.85, 7], 52, -2]]),
  wait: K('city', [[751, [3.9, 6.2, 17.2], [0.6, 1.0, 0.5], 48, -3], [789, [3.1, 5.2, 16.4], [0.2, 1.3, -1], 48, 2]]),
  bored: K('cab', [[790, [-0.2, 1.75, 2.75], [0, 1.65, -0.6], 56, -3], [813, [0.15, 1.75, 2.35], [0, 1.7, -0.6], 54, 2]]),
  smoke: K('city', [[814, [2.3, 0.95, 14.9], [1.7, 1.35, 10], 54, 5], [843, [1.2, 1.25, 15.7], [1.6, 1.6, 10], 54, -1]]),
  turn: K('city', [[844, [3.6, 5.4, 17.5], [0.4, 1.0, -1], 50, 3], [901, [2.6, 4.6, 10.6], [-0.7, 0.9, -5], 54, -2]]),
  crash: K('city', [[902, [-10.6, 1.5, -1.0], [-0.6, 1.5, -2.2], 60, -3], [919, [-10.6, 1.5, -2.2], [-0.9, 1.5, -3.0], 60, 1], [939, [-10.0, 1.7, -3.0], [-1.0, 1.7, -3.1], 60, 4]]),
  convoy: K('city', [[940, [-1.7, 2.4, 14.6], [-0.1, 1.8, 0], 58, -3], [990, [-1.8, 3.7, 15.2], [0.15, 1.5, 0], 56, 2]]),
  tank: K('studio', [[991, [-0.5, 1.1, 8.0], [0.0, 2.1, 0], 54, -4], [1041, [0.2, 1.7, 8.8], [0, 2.35, 0], 54, 2]]),
  barrels: K('studio', [[1042, [0.8, 1.1, 7.2], [0, 1.9, -0.6], 58, 5], [1078, [-0.2, 1.8, 9.4], [0, 2.75, -0.6], 57, -2]]),
  orders: K('depot', [[1079, [0.35, 2.6, 8.5], [0, 1.4, 0], 56, 4], [1126, [-0.3, 2.2, 8.7], [0, 1.6, 0], 56, -2]]),
  zoom: K('city', [[1127, [-1.0, 0.85, 12.4], [-1.6, 1.8, 0], 60, -5], [1147, [-1.3, 0.95, 12.8], [-1.6, 1.7, 2], 58, 3]]),
  end: K('house', [[1148, [0.4, 1.4, 7.4], [0.4, 1.7, 0], 57, 4], [1172, [0.0, 1.5, 6.6], [0.12, 1.6, 0], 54, -1]]) };
const FOCUS = { hook: [-1.6, 1.4, 3.6], depot: [200, 1.6, -0.4], demo: [0, 0, 0], ban: [200, 2.8, -2.2], hear: [200, 1, 3.4], heads: [200, 1.4, 3.2], short: [399.4, 0, 0], two: [600, 1.2, 1.4], cab: [1400, 1.6, -0.4], around: [400.5, 0, -0.5], crowd: [800, 1.3, 1.6], waste: [1000, 1.5, 0.3], laugh: [800, 1.4, 1.8], calc: [1200.2, 1.6, 0], wow: [1200, 1.4, 0], light: [1.7, 1.5, 4.8], wait: [1, 0, 6], bored: [1400, 1.6, -0.4], smoke: [1.7, 1.2, 10], turn: [0.5, 0, 0], crash: [-0.6, 1, -2.4], convoy: [-0.6, 1, 6], tank: [1000, 1.6, 0.5], barrels: [1000, 1.6, -0.4], orders: [200, 1, 2], zoom: [-1.7, 1, 4], end: [600.2, 1.2, 1.4] };
const KICKS = [[17, 0.03], [28, 0.045], [153, 0.055], [209, 0.02], [527, 0.02], [548, 0.02], [IMPACT, 0.08], [IMPACT + 8, 0.03], [678, 0.03], [1154, 0.025], [1161, 0.015]];
const keyed = (Q, f) => { if (f <= Q[0].f) return { ...Q[0] }; if (f >= Q[Q.length - 1].f) return { ...Q[Q.length - 1] }; for (let i = 0; i < Q.length - 1; i++) if (f <= Q[i + 1].f) { const t = smooth((f - Q[i].f) / (Q[i + 1].f - Q[i].f)) * 0.6 + 0.4 * (f - Q[i].f) / (Q[i + 1].f - Q[i].f), a = Q[i], b = Q[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll, b.roll, t) }; } };
export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f), k = S.set === 'map' ? 0.4 : 1;
  c.pos = [c.pos[0] + k * 0.012 * Math.sin(f * 0.13), c.pos[1] + k * 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]];
  for (const [t, a] of KICKS) { const d = f - t; if (d >= 0 && d < 9) { const s = (d % 2 ? -1 : 1) * a * (1 - d / 9); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  if (S.id === 'zoom') c.roll += 0.8 * Math.sin(f * 1.4);
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f >= IMPACT && f < IMPACT + 3 ? 0.35 * (1 - (f - IMPACT) / 3) : 0);
  c.F = FOCUS[S.id]; c.shadowAt = [c.F[0], 0, c.F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f), q = { depot: 9, office: 7, gas: 8, house: 6, cab: 8 }[S.set] || 0; return { focus: dist(C.pos, C.F), cinf: S.id === 'wow' ? 0 : q, near: 0.12 }; };

const CAST = {
  boss: { outfit: 'suit', top: '#6a2fb8', tie: '#ffd23f', hairStyle: 'pomp', hair: '#2a2430', goatee: '#2a2430' },
  sardor: { outfit: 'courier', hat: 'cap', hatCol: '#27408f' }, gulnora: { outfit: 'courier', hairStyle: 'bob', hair: '#b8402e' }, malik: { outfit: 'courier', hairStyle: 'curly', hair: '#3a2418' }, anvar: { outfit: 'courier', hat: 'beanie', hatCol: '#27408f', beard: '#8a5a34' },
  buvi: { outfit: 'robe', top: '#e85a8a', hairStyle: 'granny', hair: '#dcd8e2', glasses: 'round' }, ziyoda: { outfit: 'lab', shirt: '#ff9fb8', hairStyle: 'bob', hair: '#3a2438', glasses: 'round' },
  raqibA: { outfit: 'trench', top: '#3fa58f', hat: 'fedora', hatCol: '#2f7f70', band: '#ffd23f', moustache: '#3a2a22' }, raqibB: { outfit: 'tee', top: '#ff7a4a', pants: '#3b3f72', hairStyle: 'spiky', hair: '#f0c040' }, raqibC: { outfit: 'dress', top: '#2f8fe8', hairStyle: 'bun', hair: '#c04a80' }, raqibD: { outfit: 'hoodie', top: '#c0392b', hairStyle: 'bald', hair: '#7a5a3a', beard: '#7a5a3a' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25, talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
// ---------- Mixamo motions (motions only) driving our own 2D cards ----------
const MOC = await (await fetch('mocap.json')).json();
const MJ = MOC.Talking.joints, mj = (n) => MJ.indexOf(n), r1 = (v) => Math.round(v * 10) / 10;
const mo = (clip, t, o = {}) => {
  const c = MOC[clip], n = c.frames.length - 1; let x = Math.max(0, t) * (o.speed || 1); x = o.once ? Math.min(x, n) : x % n;
  const i = Math.min(n - 1, Math.floor(x)), u = x - i, A = c.frames[i], B = c.frames[i + 1];
  const Q = (j) => { const k = mj(j); return [0, 1, 2].map((d) => A[k][d] + (B[k][d] - A[k][d]) * u); };
  const F0 = c.frames[0], len = (a, b) => Math.hypot(...[0, 1, 2].map((d) => F0[mj(a)][d] - F0[mj(b)][d])), amp = o.amp ?? 1.35;
  const v2 = (a, b, k) => [r1((b[0] - a[0]) * k * amp), r1(-(b[1] - a[1]) * k)], chest = Q('Spine2'), out = {};
  for (const [side, pre] of [['L', 'Right'], ['R', 'Left']]) { if (o.arms === false || o['no' + side]) continue; const kA = 72 / len(pre + 'Arm', pre + 'ForeArm'), sh = Q(pre + 'Arm'), el = Q(pre + 'ForeArm'), hd = Q(pre + 'Hand'); out[side] = { mo: [v2(sh, el, kA), v2(el, hd, kA)], front: hd[2] - chest[2] > 8 }; }
  const hips = Q('Hips'), kL = 128 / len('LeftUpLeg', 'LeftLeg');
  const legs = o.legs === false ? null : ['Right', 'Left'].map((pre) => { const h = Q(pre + 'UpLeg'), k = Q(pre + 'Leg'), f = Q(pre + 'Foot'); return [v2(h, k, kL), v2(k, f, kL)]; });
  const nk = Q('Neck'), hd = Q('Head'), lean = Math.atan2(chest[0] - hips[0], chest[1] - hips[1]) * 57.3;
  out.mo = { root: [r1(clamp((hips[0] - F0[0][0]) * 2.6, -30, 30)), r1(o.legs === false ? 0 : -(hips[1] - (o.rest ?? 97)) * 3.0)], lean: r1(lean * 0.5), legs };
  out.headTilt = r1((Math.atan2(hd[0] - nk[0], hd[1] - nk[1]) * 57.3) * 0.8); return out; };
const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.3 + k * 9, { amp: 1.7 }); w.mo.lean = 11 * dir; return w; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });

// put a point given in vehicle space into the world (matches rotation order YXZ with pitch/roll)
const inTruck = (t, [x, y, z]) => { const s = t.s || 1, p = t.pitch || 0, r = t.roll || 0; [x, y] = [x * Math.cos(r) - y * Math.sin(r), x * Math.sin(r) + y * Math.cos(r)]; [y, z] = [y * Math.cos(p) - z * Math.sin(p), y * Math.sin(p) + z * Math.cos(p)]; const c = Math.cos(t.ry), q = Math.sin(t.ry); return [t.x + s * (x * c + z * q), (t.y || 0) + s * y, t.z + s * (-x * q + z * c)]; };

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975, p = extra.set === null ? pos : at(S.set, pos);
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (q) => { const g = q.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: p[0], y: p[1], z: p[2], ground: extra.g0 ?? 0, ...extra }); };
  // driver bust behind a windshield
  const bust = (v, isCar) => { if (!v.who) return; const o = { expr: v.expr || 'smile', blink: blinkAt(f, v.who.length * 5), look: r1(v.look || 0), L: v.expr === 'laugh' || v.expr === 'beam' ? 'wave' : 'wheel', R: v.expr === 'panic' || v.expr === 'shock' ? 'head' : 'wheel', headTilt: tilt(f, v.boom ? 9 : v.expr === 'panic' ? 7 : 3, v.boom ? 0.35 : 0.3, v.x) }, s = isCar ? 0.6 : 1;
    const p = inTruck(v, isCar ? [0, 1.11 - 1.215 * s, 0.775] : [0.0, 1.71 - 1.215, 1.85]);
    out.push({ key: 'bust' + isCar + v.who + JSON.stringify(o) + (v.boom ? f : ''), draw: (q) => { const g = q.g; g.save(); g.beginPath(); g.rect(0, 0, 600, 435); g.clip(); g.translate(300, 1075); g.scale(1.5, 1.5); T.rick(g, CAST[v.who], o); g.restore(); }, x: p[0], y: p[1], z: p[2], s, rotY: v.ry, pitch: v.pitch || 0, roll: v.roll || 0, blob: false, shadow: false }); };
  if (S.set === 'city') { trucksAt(f).forEach((v) => bust(v, false)); carsAt(f).forEach((v) => bust(v, true)); }
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  if (f >= IMPACT) globalThis.SPIN = -f * 0.35;
  switch (S.id) {
    case 'hook': { const j = f < 10 ? 0.55 * Math.sin((f + 3) / 13 * Math.PI) : 0; A('boss', { expr: f < 14 ? 'panic' : f < 28 ? 'stern' : 'proud', L: f < 28 ? 'wave' : 'hip', R: f < 28 ? 'up' : { a: 'point', b: 'wave', t: osc(0.35) }, headTilt: tilt(f, f < 14 ? 9 : 5, f < 14 ? 0.9 : 0.25), talk: talk(f, 14, 48) }, [f < 8 ? lerp(-2.05, -2.5, f / 8) : -2.5, j, 3.75]); break; }
    case 'depot': A('boss', { expr: 'stern', L: 'hip', R: 'holdUp', propR: 'megaphone', talk: talk(f, 52, 92), headTilt: tilt(f, 6, 0.32) }, [0, 0.5, -0.45], { g0: 0.5 });
      [['sardor', -1.05, 1.6], ['gulnora', 1.05, 1.5], ['malik', -1.75, 0.3], ['anvar', 1.75, 0.3]].forEach(([w, x, z], k) => A(w, { expr: ['think', 'smile', 'neutral', 'think'][k], look: k % 2 ? -1 : 1, L: k === 0 ? 'hold' : 'hang', R: k === 1 ? 'chin' : 'hang', ...(k === 0 ? { propL: 'parcel' } : {}), headTilt: tilt(f, 4, 0.2, k) }, [x, 0.02 * bob(k), z])); break;
    case 'ban': A('boss', { expr: f < 153 ? 'sly' : 'proud', L: 'hip', R: f < 146 ? 'point' : f < 153 ? 'up' : { a: 'point', b: 'thumb', t: osc(0.3) }, look: 0.8, headTilt: tilt(f, 5, 0.25), talk: talk(f, 140, 172) }, [-0.95, 0, 0.2]); break;
    case 'hear': ['sardor', 'malik', 'gulnora'].forEach((w, k) => { const sh = f >= 200 + k * 2; A(w, { expr: sh ? 'shock' : ['smile', 'think', 'grin'][k], ...(sh ? { L: 'hang', R: 'hang' } : { L: 'hold', R: 'hold', propR: 'parcel' }), look: sh ? 0 : tilt(f, 0.8, 0.15, k), headTilt: tilt(f, 5, 0.2, k) }, [[-0.95, 0, 0.95][k], sh && f < 210 + k * 2 ? 0.22 * Math.sin((f - 200 - k * 2) / 10 * Math.PI) : 0, [2.9, 2.3, 2.9][k]]); }); break;
    case 'heads': [['anvar', -0.88, 2.4], ['malik', 0.88, 2.4], ['sardor', 0, 3.2]].forEach(([w, x, z], k) => { const t = smooth(ramp(f, 220 + k * 2, 228 + k * 2)); A(w, { expr: f < 225 + k * 2 ? 'shock' : ['pain', 'panic', 'panic'][(k + (f > 242)) % 3], L: { a: 'hang', b: 'head', t: r1(t) }, R: { a: 'hang', b: 'head', t: r1(t) }, headTilt: tilt(f, 9, 0.42, k * 2) }, [x + 0.03 * Math.sin(f * 0.9 + k), 0, z]); }); break;
    case 'two': { const t = smooth(ramp(f, 318, 341)); A('buvi', { expr: f < 338 ? 'smile' : 'beam', L: f < 338 ? 'wave' : 'hold', R: f < 338 ? { a: 'wave', b: 'up', t: osc(0.4) } : 'hold', ...(f >= 344 ? { propR: 'parcel' } : {}), headTilt: tilt(f, 5, 0.25), look: 0.6 }, [-0.7, 0.03 + (f > 344 ? 0.08 * bob() : 0), 1.2]);
      if (f > 312) A('sardor', { expr: 'grin', ...(t < 1 ? mo('Walking', f * 1.6, { arms: false }) : {}), L: f < 344 ? 'hold' : 'thumb', R: f < 344 ? 'hold' : 'wave', ...(f < 344 ? { propL: 'parcel' } : {}), look: -0.6, headTilt: tilt(f, 4, 0.3) }, [lerp(1.35, 0.42, t), 0.03, lerp(2.4, 1.6, t)]); break; }
    case 'cab': A('sardor', { expr: f < 372 ? 'nervous' : f < 385 ? 'panic' : f < 398 ? 'pain' : 'dizzy', L: 'wheel', R: 'wheel', headTilt: r1(-13 * [0, 1, 2].reduce((a, i) => a + smooth(ramp(f, 370 + i * 13, 376 + i * 13)) * (1 - smooth(ramp(f, 378 + i * 13, 383 + i * 13))), 0)), look: -0.8, sp: f >= 398 ? f : 0 }, [0, 0.3, -0.5], { roll: 0.05, blob: false }); if (f >= 398) globalThis.SPIN = -f * 0.35; break;
    case 'crowd': { A('boss', { expr: 'stern', L: 'hip', R: 'hip', look: tilt(f, 1, 0.15), headTilt: tilt(f, 3, 0.2) }, [0, 0.1, 0.4]); [['raqibA', -0.95, 1.7, 1], ['raqibC', 0.98, 1.6, -1], ['raqibD', -1.75, 0.7, 1], ['raqibB', 1.8, 0.7, -1]].forEach(([w, x, z, d], k) => A(w, { expr: ['sly', 'think', 'angry', 'laugh'][k], ...(d > 0 ? { R: 'point', L: 'hip' } : { L: 'point', R: k === 1 ? 'chin' : 'hip' }), talk: talk(f + k * 4, 493, 526), look: d * 0.8, headTilt: tilt(f, 6, 0.3, k) }, [x, 0.1 + 0.03 * bob(k), z])); break; }
    case 'waste': if (f > 562) A('raqibB', { expr: f < 574 ? 'shock' : 'laugh', L: f < 574 ? 'head' : 'point', R: f < 574 ? 'head' : 'hip', headTilt: tilt(f, 7, 0.4) }, [lerp(2.6, 0.72, back(ramp(f, 562, 571))), 0.12, 1.1]); break;
    case 'laugh': { A('boss', { expr: f < 602 ? 'angry' : 'stern', L: 'cross', R: 'cross', headTilt: tilt(f, 2, 0.2) }, [0, 0.1, 0.9]); [['raqibA', -0.92, 1.5], ['raqibC', 0.92, 1.5], ['raqibD', -1.45, 0.3], ['raqibB', 1.5, 0.3]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...(k % 2 ? { L: f % 12 < 6 ? 'hold' : 'point', R: 'hold' } : { R: f % 12 < 6 ? 'hold' : 'point', L: 'hold' }), headTilt: tilt(f, 11, 0.55, k * 1.4), squash: r1(0.4 * Math.sin(f * 0.8 + k)) / 10 }, [x, 0.1 + 0.07 * bob(k), z])); break; }
    case 'calc': A('ziyoda', { expr: f < 640 ? 'think' : 'shock', L: 'hip', R: { a: 'point', b: 'wave', t: osc(1.1) }, look: 0.9, headTilt: tilt(f, 6, 0.3), talk: 0 }, [-0.78, 0, 0.9]); break;
    case 'wow': { const w = f >= 676; [['raqibA', -1.15, 1.2], ['raqibC', 1.15, 1.2], ['raqibB', 0.05, 2.0]].forEach(([n, x, z], k) => { const d = f - 676 - k * 2; A(n, { expr: d < 0 ? ['sly', 'think', 'smirk'][k] : 'shock', ...(d < 0 ? { L: 'hip', R: 'chin' } : k === 2 ? { L: 'head', R: 'head' } : { L: 'up', R: 'up' }), headTilt: tilt(f, d < 0 ? 4 : 7, d < 0 ? 0.2 : 0.55, k) }, [x, d >= 0 && d < 12 ? 0.4 * Math.sin(d / 12 * Math.PI) : 0, z - 0.0], { s: 0.72 }); }); void w; break; }
    case 'bored': A('sardor', { expr: f < 802 ? 'bored' : 'sleepy', L: 'wheel', R: f < 802 ? 'chin' : 'wheel', headTilt: f < 802 ? 8 : r1(8 + 10 * smooth(ramp(f, 802, 811))) }, [0, 0.3 - 0.07 * smooth(ramp(f, 802, 811)), -0.5], { blob: false }); break;
    case 'convoy': A('boss', { expr: 'proud', L: 'hip', R: { a: 'point', b: 'wave', t: osc(0.35) }, look: 0.8, headTilt: tilt(f, 5, 0.25) }, [-1.25, 0, 7.4]); break;
    case 'tank': { A('boss', { expr: f < 1012 ? 'grin' : 'beam', L: 'hip', R: { a: 'point', b: 'up', t: osc(0.3) }, look: 0.8, headTilt: tilt(f, 6, 0.28) }, [-1.15, 0.12 + 0.05 * bob(), 1.3], { g0: 0.12 }); break; }
    case 'barrels': A('boss', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 7, 0.4) }, [-0.95, 0.12 + 0.2 * bob(), 1.3], { g0: 0.12 }); A('gulnora', { expr: 'beam', ...flap(f, 1), headTilt: tilt(f, 7, 0.4, 2) }, [0.95, 0.12 + 0.2 * bob(1.5), 1.3], { g0: 0.12 }); break;
    case 'orders': [['malik', -1.25, 3.0], ['gulnora', 1.25, 3.0]].forEach(([w, x, z], k) => A(w, { expr: k ? 'laugh' : f < 1100 ? 'shock' : 'beam', L: Math.floor(f / 6 + k) % 2 ? 'up' : 'hold', R: Math.floor(f / 6 + k) % 2 ? 'up' : 'hold', ...(Math.floor(f / 6 + k) % 2 ? {} : { propR: 'parcel' }), headTilt: tilt(f, 7, 0.45, k * 2) }, [x, 0.06 * bob(k), z])); break;
    case 'end': { const c = f >= 1161; A('buvi', { expr: c ? 'laugh' : 'hungry', L: c ? 'hold' : 'up', R: c ? 'hold' : 'up', ...(c ? { propR: 'parcel' } : {}), headTilt: tilt(f, 6, 0.35) }, [-0.75, 0.03 + (c ? 0.18 * bob() : 0), 1.3]); A('sardor', { expr: f < 1160 ? 'laugh' : 'wink', L: f < 1155 ? 'hold' : f < 1160 ? 'point' : 'thumb', R: f < 1160 ? 'wave' : 'hip', ...(f < 1155 ? { propL: 'parcel' } : {}), headTilt: tilt(f, 5, 0.3) }, [0.55, 0.03 + (f < 1160 ? 0.1 * bob() : 0), 1.9]); break; }
    default: }
  return out; };

const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, p, s = 1, n = 16, c) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n), w = at(S.set, p); out.push(FX('puff' + t + (c || ''), (q) => { q.g.translate(150, 560); q.g.scale(1.4, 1.4); if (c) { q.g.fillStyle = c; q.g.strokeStyle = '#2b1f1c'; q.g.lineWidth = 7; for (const pass of [0, 1]) for (let i = 0; i < 6; i++) { const b = i * 1.05 + 0.4, d = 24 + 60 * t, r = (46 + 18 * (i % 2)) * (0.5 + 0.7 * t); q.g.beginPath(); q.g.arc(107 + d * Math.cos(b), 180 + d * 0.8 * Math.sin(b), r, 0, 7); if (pass) q.g.fill(); else q.g.stroke(); } if (t < 0.6) { q.g.beginPath(); q.g.arc(107, 180, 40, 0, 7); q.g.fill(); } } else T.fxPuff(q, t); }, w, s, { alpha: c ? q2(Math.min(1, 1.9 * (1 - t))) : 1 })); };
  const burst = (a, p, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t + c, (q) => { q.g.translate(50, 450); T.fxBurst(q, t, c, 12, 60, 240); }, at(S.set, p), s)); };
  const stars = (a, b, p, s) => { if (f < a || f > b) return; const t = q2(((f - a) % 24) / 24); out.push(FX('st' + t, (q) => { q.g.translate(90, 400); T.fxStars(q, t); }, at(S.set, p), s)); };
  const flying = (a, n, from, to, h, s) => { const t = (f - a) / n; if (t < 0 || t >= 1) return; const p = lerp3(from, to, t); p[1] += 4 * h * t * (1 - t); out.push(FX('fly', (q) => { q.g.translate(300, 500); T.drawProp(q.g, 'parcel', 0, 24, 1.6); }, at(S.set, p), s, { roll: t * 6, shadow: true })); };
  if (S.id === 'hook') { for (let i = 0; i < 9; i++) for (const s of [-1, 1]) puff(-7 + i * 3, [-1.7 + s * 1.15, -0.55, lerp(-1.4, 3.0, i / 9)], 0.85, 16, '#eef1fa'); burst(28, [-0.5, -0.3, 4.0], 0.8); puff(28, [-0.5, -0.3, 4.0], 0.8, 16, '#fff0d0'); }
  if (S.id === 'ban') burst(153, [0, 1.8, -1.5], 1.9, 11);
  if (S.id === 'hear') [0, 1, 2].forEach((i) => puff(209 + i * 2, [[-1.0, 0.0, 1.0][i], -0.25, 3.8], 0.6));
  if (S.id === 'demo') for (let i = 0; i < 6; i++) { const v = trucksAt(100 + i * 6)[0]; puff(102 + i * 6, [v.x, -0.7, v.z], 0.9); }
  if (S.id === 'around') for (let i = 0; i < 11; i++) { const v = trucksAt(410 + i * 6)[0]; puff(412 + i * 6, [v.x - 400, -0.27, v.z + 0.02], 0.26, 14); }
  if (S.id === 'heads') stars(244, 255, [0, 1.42, 3.25], 0.6);
  if (S.id === 'waste') { burst(558, [-1.33, -0.7, 0.9], 0.8, 10, '#ffb21a'); }
  if (S.id === 'light') for (let i = 0; i < 8; i++) puff(700 + i * 8, [0.8 + (i % 2) * 0.1, 0.0, 10.2], 0.8, 18, '#b9bccb');
  if (S.id === 'wait' || S.id === 'smoke') for (let i = 0; i < 36; i++) { const a = 738 + i * 3; puff(a, [1.1 - 0.12 * Math.sin(i * 1.9) - (f - a) * 0.012, -0.12 + (f - a) * 0.045, 10.35 + (f - a) * 0.03], S.id === 'smoke' ? 0.75 : 0.95, 30, ['#a9adbf', '#8f93a8', '#bfc2d0'][i % 3]); }
  if (S.id === 'crash') { const c = [-2.6, 0.7, -2.75]; burst(IMPACT, [c[0], -0.1, c[2]], 2.2, 13); burst(IMPACT + 2, [c[0] - 0.2, 0.3, c[2] + 0.2], 1.6, 13, '#ff7a2a'); for (const [dx, dy, d] of [[-0.6, -0.4, 1], [0.7, -0.3, 2], [0, 0.4, 3], [-0.3, -0.6, 8], [0.5, 0, 10]]) puff(IMPACT + d, [c[0], c[1] + dy, c[2] + dx * 1.6], 1.35, 18, '#fff4e4');
    const v = trucksAt(f)[0]; stars(IMPACT + 6, 939, ((p) => [p[0] - 0.8, 2.35, p[2]])(inTruck(v, [0, 3, 1.4])), 0.9); const u = carsAt(f)[0]; stars(IMPACT + 6, 939, [u.x - 0.9, 1.15, u.z + 0.2], 0.75);
    [[-3.4, 0.4, -0.6, 1.8], [-2.9, 0.4, 0.8, 2.4], [2.2, 0.3, 0.8, 2.8], [-4.4, 0.3, -1.4, 1.4]].forEach(([x, y, z, h], i) => flying(IMPACT + i, 22, [0.3, 0.9, -0.4], [x, y - 1.1, z], h, 0.62)); }
  if (S.id === 'barrels') [1052, 1062, 1070, 1076].forEach((a, i) => burst(a, [[-1.5, 1.4, -0.6, 0][i], 0.6 + i * 0.8, 0.2], 0.9));
  if (S.id === 'zoom') for (let i = 0; i < 7; i++) for (const s of [-1, 1]) { const v = trucksAt(1127 + i * 3)[0]; puff(1128 + i * 3, [v.x + s * 1.1, -0.7, v.z - 1], 0.9, 14, '#eef1fa'); }
  if (S.id === 'end') { for (const s of [-1, 1]) puff(1149, [2.35 + s, -0.7, 2.2], 0.9, 16, '#eef1fa'); flying(1155, 6, [0.05, 0.25, 2.0], [-0.6, 0.1, 1.6], 0.35, 0.8); burst(1161, [-0.7, 0.75, 1.8], 0.7); }
  void clamp; void easeOut; void back;
  return out; };
