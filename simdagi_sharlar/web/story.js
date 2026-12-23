// "Simdagi sharlar": why orange balls hang on power lines. 45.02 s, 1351 frames. Word starts (frames): transcribe.py output
export const FPS = 30, TOTAL = 1351;
export const SHOTS = [
  { id: 'open', a: 0, b: 40 }, { id: 'cross', a: 41, b: 103 }, { id: 'volt', a: 104, b: 154 }, { id: 'ball', a: 155, b: 202 }, { id: 'hang', a: 203, b: 235 }, { id: 'order', a: 236, b: 255 },
  { id: 'laugh', a: 256, b: 311 }, { id: 'deco', a: 312, b: 355 }, { id: 'scare', a: 356, b: 412 }, { id: 'plain', a: 413, b: 474 }, { id: 'wind', a: 475, b: 541 }, { id: 'heavy', a: 542, b: 590 }, { id: 'sag', a: 591, b: 625 }, { id: 'angry', a: 626, b: 658 },
  { id: 'no', a: 659, b: 685 }, { id: 'down', a: 686, b: 753 }, { id: 'pilots', a: 754, b: 829 }, { id: 'heli', a: 830, b: 889 }, { id: 'plane', a: 890, b: 927 }, { id: 'thin', a: 928, b: 972 }, { id: 'pov', a: 973, b: 1040 }, { id: 'hit', a: 1041, b: 1080 }, { id: 'splash', a: 1081, b: 1115 },
  { id: 'bright', a: 1116, b: 1175 }, { id: 'far', a: 1176, b: 1231 }, { id: 'danger', a: 1232, b: 1279 }, { id: 'save', a: 1280, b: 1321 }, { id: 'end', a: 1322, b: 1350 } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t, lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a)), PI = Math.PI, sin = Math.sin, cos = Math.cos;
const damp = (f, a, k = 6, w = 0.9) => (f < a ? 0 : Math.exp(-(f - a) / k) * cos((f - a) * w));

const BASE = { az: 60, el: 50, sky: '#e2e8ff', ground: '#a89a8a', hemi: 1.72, sun: '#fff0d2', sunI: 1.95, fog: '#cfeaff', fogNear: 90, fogFar: 480, skyTop: '#1f86ee', skyHor: '#c4ecff', sat: 1.24, vig: 0.42, shadowExt: 14, bloom: 0.45, ao: 0.45, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...({ open: { az: 40, el: 42, shadowExt: 18 }, cross: { shadowExt: 30 }, volt: { gain: '#eef4ff', vig: 0.6, az: 100 }, hang: { shadowExt: 18 }, laugh: { shadowExt: 18 }, deco: { gain: '#fff2fa', bloom: 0.7 }, sag: { shadowExt: 18 }, down: { shadowExt: 26, az: 120 }, pilots: { az: 70, el: 40 }, wind: { skyTop: '#5f8fc8', skyHor: '#d6e2ee', sat: 1.12, gain: '#f2f5ff' },
  pov: { gain: '#fff6ec' }, hit: { vig: 0.6, gain: '#fff0e6' }, splash: { shadowExt: 18 }, bright: { sun: '#ffe2a8', el: 38, az: 70, gain: '#fff6e6', bloom: 0.8 }, far: { bloom: 0.8 }, danger: { shadowExt: 18 }, save: { shadowExt: 26, sun: '#ffe9c0' }, end: { az: 40, el: 42, shadowExt: 18 } }[S.id] || {}) });

// ---------- the power line ----------
export const SPAN = 36, WIRES = [{ y: 20, z: 4.2 }, { y: 20, z: -4.2 }, { y: 25.2, z: 0, top: 1 }, { y: 16, z: 3.2 }, { y: 16, z: -3.2 }];
export const riverX = (z) => -12 + 3.2 * sin(z * 0.026);
export const wireP = (k, x, W, f) => { const w = WIRES[k], c = Math.round(x / (2 * SPAN)) * 2 * SPAN, u = (x - c) / SPAN, e = 1 - u * u; let y = w.y - 4 * e, z = w.z; const s = (W && W.sway) || 0.05;
  z += s * e * sin(f * 0.17 + k * 0.7 + x * 0.04); y += s * 0.25 * e * sin(f * 0.23 + k + x * 0.09);
  if (W && W.load && !c) for (const L of W.load) if (L.k === k) y -= L.h * Math.pow(x < L.x ? (x + SPAN) / (L.x + SPAN) : (SPAN - x) / (SPAN - L.x), L.pw || 1.2);
  if (W && W.kick && !k) y += W.kick * Math.exp(-Math.abs(x - W.kickX) / 9) * e; return [x, y, z]; };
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

// ---------- cast ----------
const CAST = {
  anvar: { outfit: 'engineer', top: '#12a594', hat: 'site', hatCol: '#ffffff', moustache: '#c8642a' },
  zafar: { outfit: 'lineman', top: '#2456c8', hat: 'site', hatCol: '#ff4a3a', bolt: '#ffd21e' }, zafarZ: { outfit: 'lineman', top: '#2456c8', hat: 'zap', hair: '#3a2438' },
  nilu: { outfit: 'lineman', top: '#8a3fd0', strap: '#ff9ac0', hat: 'site', hatCol: '#35b6ff', bolt: '#ffffff', hairStyle: 'pigtails', hair: '#5a2f1c' },
  tosh: { outfit: 'lineman', top: '#2f9a4a', hat: 'site', hatCol: '#ffc21e', bolt: '#ff4a3a', goatee: '#2a1f24' },
  rustam: { outfit: 'tee', top: '#ff5a4a', pants: '#3b4a8a', hat: 'flatcap', hatCol: '#7a5a3a', moustache: '#2b2320' }, malika: { outfit: 'dress', top: '#ff5fa0', hairStyle: 'bun', hair: '#c8542a' }, jamol: { outfit: 'hoodie', top: '#ffb52e', hat: 'beanie', hatCol: '#8a4fe0' },
  rustamP: { outfit: 'tee', top: '#ff5a4a', pants: '#3b4a8a', hat: 'party', hairStyle: 'hair', hair: '#2b2320', moustache: '#2b2320' }, malikaP: { outfit: 'dress', top: '#ff5fa0', hat: 'party', hairStyle: 'bun', hair: '#c8542a' },
  uchuv: { outfit: 'flight', top: '#8a5a34', hat: 'headset', hairStyle: 'hair', hair: '#3a2a22', scarf: '#ff3b5c' }, uchuvZ: { outfit: 'flight', top: '#4a3a34', hat: 'zap', hair: '#2a2226', scarf: '#8f2a3a' },
  aziza: { outfit: 'flight', top: '#1f8a9a', hat: 'aviator', hatCol: '#b8692e', scarf: '#ffd42e' }, baliq: { outfit: 'overalls', top: '#ffe08a', pants: '#2f7a9a', hat: 'straw', beard: '#e8e4dc' },
};
const osc = (f, w, k = 0) => r1(0.5 + 0.5 * sin(f * w + k)), bob = (f, k = 0) => Math.abs(sin(f * 0.4 + k));

// ---------- world state: balls, vehicles, arcs, birds ----------
const ROW = [-16, -11, -6, -1, 4, 9], ROW2 = [-20, -12, -4, 4, 12, 20];
const row = (o = {}) => [...[...ROW, 14.5, 19.5, 24.5].map((x) => ({ k: 0, x, r: 1.1, ...o })), ...ROW2.map((x) => ({ k: 2, x, r: 0.95, ...o }))];
const traffic = (f, o = {}) => [['jeep', 'pink', 15.5, 0], ['truck', 'sky', 10.5, 1], ['tuk', 'green', 15.4, 0], ['jeep', 'yellow', 10.5, 1], ['truck', 'purple', 15.5, 0], ['jeep', 'white', 10.5, 1]].map(([t, c, x, back_], i) => { const s = ((i * 41 + f * (0.5 + (i % 3) * 0.08)) % 190), z = back_ ? -140 + s : 50 - s; return { id: 'tr' + i, t, c, x, z, ry: back_ ? PI : 0, roll: f * 1.1, y: 0.04 }; });
const boatV = (f, z = 6) => ({ id: 'boat', t: 'boat', c: 'red', x: riverX(z) - 1.5, y: -1.0 + 0.08 * sin(f * 0.12), z, ry: PI + 0.15, rz: 0.05 * sin(f * 0.1), who: 'baliq', o: { expr: 'smile', L: 'hang', R: { a: 'wave', b: 'up', t: osc(f, 0.3) }, headTilt: tilt(f, 5, 0.2) }, seat: [0, 0.75, -1.4] });
const heliV = (f, p, o = {}, w = 'uchuv', c = 'red') => ({ id: 'heli' + c, t: 'heli', c, ry: PI, who: w, seat: [0, 1.0, -0.6], ss: 0.98, ...p, o: { L: 'hold', R: 'hold', headTilt: tilt(f, 4, 0.3), ...o } });
const planeV = (f, p, o = {}, w = 'aziza', c = 'blue') => ({ id: 'plane' + c, t: 'plane', c, ry: PI, who: w, seat: [0, 1.4, 0.35], ss: 1.0, ...p, o: { L: 'hang', R: 'hang', headTilt: tilt(f, 4, 0.33), ...o } });
const liftV = (f, id, p, who, o, base = [2, -17, -9], c = 'yellow') => ({ id, t: 'lift', c, ry: 0, x: p[0], y: p[1], z: p[2], base, who, seat: [0, 0.62, 0], ss: 1, o });
const memo = { f: -1, W: null };
export const worldAt = (f) => { if (memo.f === f) return memo.W; memo.f = f; return (memo.W = mkWorld(f)); };
const HX = -8; // the ball the engineer rides in the first and the last shot
const povZ = (f) => lerp(-88, -11, ramp(f, 973, 1040)), farZ = (f) => lerp(-104, -46, ramp(f, 1176, 1231));
const HIT = 1045;
const mkWorld = (f) => { const S = shotAt(f), u = ramp(f, S.a, S.b), W = { veh: [], balls: [], sway: 0.12 };
  switch (S.id) {
    case 'open': { W.kick = -2.0 * Math.exp(-f / 9) * cos(f * 0.52); W.kickX = HX; W.balls = [{ k: 0, x: HX, r: 1.5, rz: 0.12 * damp(f, 0, 14, 0.5), sq: 0.12 * damp(f, 0, 7, 1.1) }]; W.arcs = [{ x0: -26, x1: HX - 1.7, n: 26, amp: 0.7, w: 1.5 }, { x0: HX + 1.7, x1: 10, n: 26, amp: 0.7, w: 1.5 }]; if (f > 12) W.arcs = W.arcs.map((a, i) => ({ ...a, amp: 0.35 })); W.veh = [boatV(f, -6), ...traffic(f)]; W.wireR = 0.06; break; }
    case 'cross': W.veh = [boatV(f, lerp(6, 11, u)), ...traffic(f + 40), { id: 'tuk1', t: 'tuk', c: 'yellow', x: 10.5, z: lerp(-6, 22, ramp(f, 58, 103)), ry: PI, roll: f, who: 'jamol', o: { expr: 'smile', L: 'hold', R: 'hold', headTilt: tilt(f, 4, 0.3) } }]; W.wireR = 0.06; break;
    case 'volt': { const h = lerp(21, 37, ramp(f, 104, 140)); W.arcs = [0, 1, 2, 3].map((i) => { const x = h - i * 6.5 + 2; return { x0: x, x1: Math.min(34.2, x + 4), n: 12, amp: 0.24, w: 1 }; }).filter((a) => a.x1 > a.x0 + 0.5); W.arcs.push({ k: 3, x0: Math.min(27, h - 5), x1: Math.min(34, h + 2), n: 12, amp: 0.4 }); W.veh = traffic(f); W.wireR = 0.055; W.inkD = 18; break; }
    case 'ball': { const t = ramp(f, 155, 163), y = lerp(9, 1.72, t * t) + (f > 163 ? 0.7 * Math.abs(damp(f, 163, 6, 0.42)) * ramp(f, 163, 167) : 0); W.balls = [{ p: [27, y, 9], r: 1.72, sq: f >= 163 ? 0.17 * damp(f, 163, 5, 0.9) : -0.08, paint: easeOut(ramp(f, 180, 196)) }]; const q = ramp(f, 174, 184); W.pot = { p: [27.5 + 0.2 * q, lerp(5.6, 4.0, easeOut(q * 1.6)), 9.4], rz: lerp(0, 2.5, smooth(q)) }; if (f > 198) W.pot = null; break; }
    case 'hang': { const n = (f - 203) / 5; W.balls = ROW.map((x, i) => ({ k: 0, x, r: 1.15 * back(n - i, 2.6), sq: 0.1 * damp(f, 203 + i * 5, 4, 1.2) })).filter((b) => b.r > 0.02); W.kick = -0.5 * Math.abs(sin((f - 203) * PI / 5)); W.kickX = ROW[Math.min(5, Math.max(0, Math.floor(n)))]; const x = lerp(-13.6, 8.6, u), p = wireP(0, x, {}, f); W.veh = [liftV(f, 'l1', [x, p[1] - 1.6, 6.3], 'nilu', { expr: 'beam', L: 'up', R: { a: 'wave', b: 'up', t: osc(f, 1.25) }, propR: 'wrench', headTilt: tilt(f, 6, 0.6) }, [3, -16, -13]), boatV(f, -4), ...traffic(f)]; break; }
    case 'order': W.balls = [{ p: [25.0, 1.3, 5.4], r: 1.3, rz: 0.2 }, ...row({ r: 1.5 })]; W.veh = traffic(f); break;
    case 'laugh': W.balls = row({ r: 1.5 }); W.sway = 0.5; W.veh = [{ id: 'dj', t: 'jeep', c: 'pink', x: 10.7, z: 22.6, ry: PI - 0.18, y: 0.03 * bob(f), who: 'malika', o: { expr: f < 272 ? 'shock' : 'laugh', L: f < 272 ? 'hold' : 'up', R: 'point', headTilt: tilt(f, 9, 0.5) } }, { id: 'dt', t: 'truck', c: 'sky', x: 15.0, z: 20.4, ry: PI + 0.14, y: 0.03 * bob(f, 1), who: 'rustam', o: { expr: f < 280 ? 'grin' : 'laugh', L: 'up', R: 'hold', headTilt: tilt(f, 9, 0.45, 2) } }, { id: 'du', t: 'tuk', c: 'green', x: 12.7, z: 25.2 - 1.6 * (1 - easeOut(ramp(f, 256, 270))), ry: PI + 0.05, y: 0.03 * bob(f, 2), who: 'jamol', o: { expr: f < 296 ? 'smile' : 'laugh', L: 'hip', R: 'up', headTilt: tilt(f, 8, 0.48, 1) } }]; break;
    case 'deco': W.balls = ROW.map((x, i) => ({ k: 0, x, r: 1.25 * (0.6 + 0.4 * back((f - 312 - i * 2) / 7)), party: i, spin: f * 0.09, sq: 0.07 * sin(f * 0.42 + i) })).concat(ROW2.map((x, i) => ({ k: 2, x, r: 1.0, party: i + 2, spin: -f * 0.07 }))); W.bunting = 1; W.sway = 0.35; W.veh = [boatV(f, -10)]; break;
    case 'scare': { const g = f >= 384, t = f - 384, k = g ? 1 + 0.5 * back(ramp(f, 384, 391), 3) : 1; W.balls = [{ k: 0, x: -6, r: 1.05 * k, face: g ? 1 : 0, sq: g ? 0.13 * damp(f, 384, 6, 1.1) : 0.02 * sin(f * 0.2), rz: g ? 0.07 * sin(f * 1.3) : 0 }]; W.kick = g ? -0.7 * damp(f, 384, 9, 0.7) : 0; W.kickX = -6; const X = [-8.75, -8.2, -7.6, -4.4, -3.85, -3.3, -8.6]; W.birds = X.map((x, i) => { const p = i === 6 ? [-6.1, wireP(0, -6, W, f)[1] + 1.02, 4.25] : wireP(0, x, W, f), h = Math.max(0, sin(f * 0.32 + i * 1.9)) * 0.1; if (!g) { const inn = i > 3 ? smooth(ramp(f, 354 + i * 2, 366 + i * 2)) : 1; return { p: [p[0] + (1 - inn) * 3, p[1] + 0.03 + h + (1 - inn) * 3, p[2] + (1 - inn)], ry: 0.5 * sin(f * 0.07 + i * 2), s: 0.95, fly: inn < 1 }; } const s = x < -6 ? -1 : 1, d = Math.max(0, t - (i % 3)); return { p: [p[0] + s * d * (0.13 + (i % 3) * 0.05), p[1] + 0.3 + d * (0.10 + (i % 4) * 0.045), p[2] + d * (0.12 - (i % 3) * 0.05)], ry: s * 1.0, rz: -s * 0.4, s: 0.95, fly: 1, eye: 1.7 }; }); W.veh = [boatV(f, -14)]; break; }
    case 'plain': W.balls = row({ r: 1.4 }); W.veh = [{ id: 'dt', t: 'truck', c: 'sky', x: 15.6, z: 15.6, ry: PI + 0.3 }, { id: 'dj', t: 'jeep', c: 'pink', x: 9.6, z: 15.2, ry: PI - 0.4 }]; break;
    case 'wind': W.sway = 3.4; W.balls = ROW.map((x) => ({ k: 0, x, r: 1.3, rz: 0.3 * sin(f * 0.17 + x), rx: 0.35 * sin(f * 0.17 + x * 0.04) })); { const x = -2.3, y = 14.6 + 0.3 * sin(f * 0.2); W.veh = [{ ...liftV(f, 'l1', [x + 0.25 * sin(f * 0.17), y, 7.2], 'tosh', { expr: f < 505 ? 'panic' : 'pain', L: 'mouth', R: 'up', headTilt: r1(10 + 8 * sin(f * 0.5)) }, [3, -15, -10]), rz: 0.12 * sin(f * 0.17 + 1) }]; } W.wind = [-4, 16.4, 6]; break;
    case 'heavy': { const st = Math.abs(sin((f - 542) * 0.2)); W.balls = [{ p: [27 + 0.12 * sin(f * 0.2), 3.05 + 0.13 * st - 0.35 * smooth(ramp(f, 570, 588)), 10.2], r: 1.35, rz: 0.1 * sin(f * 0.2) }]; break; }
    case 'sag': { const h = 11.0 * smooth(ramp(f, 589, 606)) + 1.3 * damp(f, 604, 9, 0.5) * ramp(f, 603, 605); W.load = [{ k: 0, x: 13, h, pw: 1.35 }]; W.balls = [{ k: 0, x: 13, r: 1.75, sq: 0.08 * damp(f, 604, 6, 0.8) }, { k: 0, x: 2, r: 1.2 }, { k: 0, x: 22.5, r: 1.2 }]; W.wireR = 0.07; W.inkD = 22; if (f > 604) W.arcs = [{ x0: 14.9, x1: 18.5, n: 10, amp: 0.35 }, { x0: 7.5, x1: 11.1, n: 10, amp: 0.35 }]; break; }
    case 'angry': W.balls = [{ p: [29.3, 1.2, 6.2], r: 1.15 }, { p: [24.6, 1.1, 5.6], r: 1.05 }, ...row({ r: 1.2 })]; break;
    case 'no': W.balls = [{ p: [25.6, 1.3, 5.0], r: 1.3, rz: -0.2 }, ...row({ r: 1.5 })]; break;
    case 'down': W.balls = [{ k: 0, x: 8.5, r: 1.3, rz: 0.06 * sin(f * 0.17) }]; W.wireR = 0.06; W.veh = [{ id: 'dt', t: 'truck', c: 'sky', x: 10.4, z: 38, ry: PI }, { id: 'dj', t: 'jeep', c: 'pink', x: 15.4, z: 33, ry: 0.0 }]; break;
    case 'pilots': { const t = easeOut(ramp(f, 750, 776)); W.veh = [heliV(f, { x: -0.7 + 0.2 * sin(f * 0.1), y: 60.6 + 0.15 * sin(f * 0.17), z: lerp(-45, 0.2, t), rz: 0.06 * sin(f * 0.1), rx: -0.06 }, { expr: f < 806 ? 'proud' : 'grin', L: f < 792 ? 'hold' : { a: 'wave', b: 'up', t: osc(f, 0.45) } }), planeV(f, { x: 0.5 - 0.2 * sin(f * 0.09), y: 56.0 + 0.2 * sin(f * 0.15 + 1), z: lerp(-60, 0.6, easeOut(ramp(f, 752, 784))), rz: 0.1 * sin(f * 0.09 + 1) }, { expr: f < 800 ? 'smile' : 'beam', R: f < 784 ? 'hang' : { a: 'wave', b: 'up', t: osc(f, 0.4) } })]; W.noYard = 1; break; }
    case 'heli': { const z = lerp(-64, -30, u); W.veh = [heliV(f, { x: riverX(z) + 0.8 * sin(f * 0.07), y: 1.5 + 0.25 * sin(f * 0.13), z, rz: 0.12 * sin(f * 0.07 + 1), rx: -0.12 }, { expr: f < 866 ? 'beam' : 'bliss', headTilt: tilt(f, 6, 0.3) })]; break; }
    case 'plane': { const z = lerp(-60, -22, u); W.veh = [planeV(f, { x: 13 + 1.6 * sin((f - 890) * 0.09), y: 4.6 + 0.6 * sin(f * 0.1), z, rz: -0.42 * cos((f - 890) * 0.09), rx: 0.04 }, { expr: 'laugh', L: 'up', R: 'hang' }), ...traffic(f + 20)]; break; }
    case 'thin': { const z = lerp(-60, -16, u); W.veh = [heliV(f, { x: -12 + 0.5 * sin(f * 0.1), y: 14.4 + 0.3 * sin(f * 0.15), z, rx: -0.1, rz: 0.05 * sin(f * 0.1) }, { expr: 'smile', headTilt: tilt(f, 8, 0.25) })]; W.wireR = 0.005; W.inkD = 0; break; }
    case 'pov': { W.wireR = 0.02; W.inkD = 0; W.wireA = f < 1027 ? lerp(0.5, 0.0, smooth(ramp(f, 976, 992))) : easeOut(ramp(f, 1027, 1031)); W.cock = { p: 0.1 * sin(f * 0.1) - (f > 1029 ? 0.45 * easeOut(ramp(f, 1029, 1034)) : 0), r: 0.14 * sin(f * 0.09), shake: f > 1029 ? 0.5 : 0 }; W.veh = [boatV(f, 24)]; break; }
    case 'hit': { const t = f - HIT, k = ramp(f, 1041, HIT), d = Math.max(0, f - 1057); W.veh = [heliV(f, { x: -12, y: 14.0 + (t > 0 ? 0.25 * sin(t * 2.2) * Math.exp(-t / 9) : 0) - 0.011 * d * d, z: (t < 0 ? lerp(-7, 0.6, k) : 0.6 + 0.8 * easeOut(t / 5)), rx: t < 0 ? -0.1 : 0.22 * damp(f, HIT, 9, 0.6) + d * 0.02, rz: t < 0 ? 0 : 0.35 * sin(t * 0.55) + d * 0.02, ry: PI + d * 0.16, stop: t > 5, rotA: 0.6 + t * 0.12, bend: t > 0 ? 0.2 * sin(t * 0.9) : 0 }, { expr: 'panic', ...flap(f), headTilt: tilt(f, 12, 0.9) }, t > 3 ? 'uchuvZ' : 'uchuv')]; W.load = t > -1 && !d ? [{ k: 0, x: -12, h: -0.6 * easeOut(ramp(f, HIT - 1, HIT + 3)), pw: 3 }] : []; W.arcs = t >= 0 ? [{ x0: -21, x1: -12.4, n: 22, amp: 0.6, w: 1.3 }, { x0: -11.6, x1: -2, n: 22, amp: 0.6, w: 1.3 }, { x0: -14, x1: -10, n: 12, amp: 1.1, w: 1.2 }] : []; if (d > 8) W.arcs = W.arcs.slice(0, 2).map((a) => ({ ...a, amp: 0.4 })); W.bits = { p: [-12, 16.4, 3], a: HIT }; W.wireR = 0.05; W.only = [0, 2]; break; }
    case 'splash': { const t = f - 1084; W.veh = [{ ...heliV(f, { x: -12.6, z: 4, y: t < 0 ? lerp(4.6, -0.4, ramp(f, 1080, 1084)) : -1.0 - 0.6 * ramp(f, 1084, 1115) + 0.22 * sin(t * 0.3), rx: -0.85, ry: PI + 0.9, rz: 0.12 * sin(t * 0.2), stop: 1, rotA: 0.5, bend: 0.12 }), who: null }, { id: 'ch', t: 'chute', c: '#ff8a1f', x: -10.4 + 0.5 * sin(f * 0.12), y: lerp(4.4, 0.5, ramp(f, 1081, 1115)), z: 7.6, rz: 0.16 * sin(f * 0.12), who: 'uchuvZ', seat: [0, 0, 0], full: 1, ss: 0.8, o: { expr: 'dizzy', L: 'up', R: 'up', headTilt: tilt(f, 10, 0.24) } }]; W.bits = { p: [-12.6, -0.6, 5], a: 1084 }; break; }
    case 'bright': W.balls = row({ r: 1.3 }).map((b, i) => ({ ...b, glow: 0.35 + 0.25 * sin(f * 0.2 + i), gs: 0.75, r: b.r * (1 + 0.05 * sin(f * 0.2 + i)), rz: 0.05 * sin(f * 0.17) })); W.veh = [boatV(f, -8), ...traffic(f)]; W.sway = 0.4; break;
    case 'far': W.wireR = 0.01; W.wireA = 0.0; W.inkD = 0; W.balls = row({}).map((b, i) => { const q = back((f - 1183 - (i % 6) * 2.2) / 7, 2.4); return { ...b, r: 1.9 * Math.max(0.03, q), glow: 0.75 * clamp(q) * (0.7 + 0.3 * sin(f * 0.35 + i)), gs: 0.85 }; }); W.cock = { p: 0.06 * sin(f * 0.1), r: 0.1 * sin(f * 0.09) }; break;
    case 'danger': { const t = f - 1246, up_ = smooth(ramp(f, 1246, 1276)); W.balls = [-18, -14, -10, -6].map((x) => ({ k: 0, x, r: 0.8, glow: 0.35, gs: 0.7 })); W.arcs = [{ x0: -13.1, x1: -10.9, n: 12, amp: 0.3 }, { x0: -17.1, x1: -14.9, n: 12, amp: 0.3 }, { x0: -9.1, x1: -6.9, n: 12, amp: 0.3 }]; W.veh = [heliV(f, { x: -12, y: 11.7 + 8.6 * up_, z: lerp(-6.0, -1.0, ramp(f, 1232, 1246)) + 2.0 * up_, rx: 0.42 * sin(up_ * PI) - 0.06, rz: 0.06 * sin(f * 0.2) }, { expr: f < 1246 ? 'shock' : f < 1262 ? 'beam' : 'laugh', L: f < 1246 ? 'point' : 'hold', R: f < 1262 ? 'hold' : 'up', headTilt: tilt(f, 6, 0.5) })]; W.wireR = 0.05; W.inkD = 16; W.only = [0]; break; }
    case 'save': { W.balls = row({ r: 1.45 }); const hop = (a, x, z0, z1, h) => { const t = ramp(f, a, a + 40), z = lerp(z0, z1, t); return { x, z, y: 15 + h * Math.exp(-(((z - 2) / 11) ** 2)) + 0.2 * sin(f * 0.2 + x), rx: -0.03 * (z - 2) * Math.exp(-(((z - 2) / 11) ** 2)) * -1.6, rz: 0.12 * sin(f * 0.13 + x) }; }; W.veh = [heliV(f, hop(1272, -5.6, -24, 13, 11), { expr: 'laugh', L: 'up', R: 'hold' }), planeV(f, hop(1277, 2.6, -34, 11, 14), { expr: 'beam', R: 'up' }), planeV(f, hop(1276, -12, -44, 2, 15), { expr: 'grin', L: 'up' }, 'aziza', 'green'), heliV(f, hop(1281, 8, -36, 2, 14), { expr: 'beam', R: 'up' }, 'uchuv', 'purple'), boatV(f, 4), ...traffic(f)]; break; }
    case 'end': { W.balls = row({ r: 1.05 }).filter((b) => Math.abs(b.x - HX) > 3.2 || b.k); W.balls.push({ k: 0, x: HX, r: 1.5, rz: 0.05 * sin(f * 0.2), glow: 0.3, gs: 0.7 }); W.veh = [heliV(f, { x: -13 + (f - 1322) * 0.42, y: 22.2, z: -13, ry: PI / 2 * -1, rx: -0.1 }, { expr: 'laugh', L: 'up' }), boatV(f, -6), ...traffic(f)]; W.wireR = 0.06; break; }
  }
  return W; };

// ---------- cameras ----------
const K2 = (S, f, a, b, e = smooth) => { const t = e(ramp(f, S.a, S.b)); return { pos: lerp3(a.p, b.p, t), look: lerp3(a.l, b.l, t), fov: lerp(a.v, b.v, t), roll: lerp(a.r || 0, b.r || 0, t) }; };
const k = (p, l, v, r) => ({ p, l, v, r });
const KICKS = [[0, 0.05], [163, 0.06], [183, 0.03], [208, 0.02], [213, 0.02], [218, 0.02], [223, 0.02], [228, 0.02], [384, 0.06], [604, 0.05], [646, 0.04], [1029, 0.05], [HIT, 0.09], [1084, 0.05], [1249, 0.03]];
export const camAt = (f) => { const S = shotAt(f), W = worldAt(f), u = ramp(f, S.a, S.b); let c, F; const V = W.veh[0], sh = (a, w = 2.3) => a * sin(f * w);
  switch (S.id) {
    case 'open': { const p = wireP(0, HX, W, f), t = smooth(ramp(f, 9, 40)); c = { pos: [lerp(HX + 0.8, HX + 5.6, t), lerp(p[1] + 1.7, 20.6, t), lerp(9.3, 21.0, t)], look: [lerp(HX + 0.05, HX + 1.0, t), lerp(p[1] + 1.55, 16.6, t), 4.2], fov: lerp(52, 56, t), roll: lerp(-9, 3, easeOut(f / 20)) }; F = [HX, p[1] + 1, 4.2]; break; }
    case 'cross': { const t = smooth(u); c = { pos: [lerp(-13, 12, t), lerp(3.4, 4.2, t), lerp(33, 35, t)], look: [lerp(-12.5, 13, t), lerp(9.0, 10.5, t), 0], fov: lerp(60, 62, t), roll: lerp(-4, 3, t) }; F = [c.look[0], 4, 6]; break; }
    case 'volt': { const t = smooth(ramp(f, 100, 136)), x = lerp(12, 28.4, t), p = wireP(0, x, W, f); c = { pos: [x, p[1] + lerp(1.5, 1.7, t), lerp(7.4, 8.6, t)], look: [x + lerp(8, 4.6, t), lerp(p[1] + 1.0, 19.1, t), lerp(3.0, 4.4, t)], fov: 56, roll: lerp(-8, 2, t) }; F = [x + 5, 18, 4]; break; }
    case 'ball': c = K2(S, f, k([26.5, 1.0, 17.4], [27.1, 2.1, 9], 51, -5), k([27.4, 1.5, 17.6], [27.1, 1.9, 9], 51, 3)); F = [27, 1.7, 10.5]; break;
    case 'hang': { const x = lerp(-13, 6.4, u); c = { pos: [x + 3.4, 18.7, 15.4], look: [x - 0.6, 16.2, 4], fov: 60, roll: lerp(-5, 4, u) }; F = [x, 16, 5]; break; }
    case 'order': c = K2(S, f, k([26.0, 0.9, 12.9], [27.1, 2.0, 9], 58, -6), k([26.4, 1.2, 11.9], [27.1, 1.9, 9], 58, -1)); F = [27, 1.5, 9]; break;
    case 'laugh': c = K2(S, f, k([13.4, 1.0, 32.6], [12.7, 4.4, 20], 60, 4), k([12.4, 1.5, 33.2], [12.9, 5.4, 20], 62, -3)); F = [12.7, 1.5, 24]; break;
    case 'deco': c = K2(S, f, k([-6.0, 16.4, 13.8], [-4.4, 18.2, 4], 58, -6), k([-2.2, 17.0, 14.6], [-3.4, 18.4, 4], 60, 5)); F = [-5, 17, 4.5]; break;
    case 'scare': { const t = ramp(f, 356, 383), g = easeOut(ramp(f, 384, 389)); c = { pos: [lerp(-7.0, -6.2, smooth(t)), 16.7, lerp(lerp(13.6, 12.6, t), 10.6, g)], look: [-6.05, lerp(16.5, 16.35, g), 4.2], fov: lerp(46, 58, g), roll: lerp(4, -5, g) }; F = [-6, 16, 5]; break; }
    case 'plain': c = K2(S, f, k([12.0, 1.3, 26.6], [12.7, 2.1, 20], 52, 3), k([13.2, 1.45, 26.0], [12.7, 2.15, 20], 52, -2)); F = [12.7, 1.4, 20.4]; break;
    case 'wind': c = K2(S, f, k([-3.6, 17.2, 15.4], [-4.6, 16.2, 5], 56, -7), k([-4.6, 16.0, 15.2], [-3.8, 16.0, 5], 57, 6)); c.roll += 2.5 * sin(f * 0.17); F = [-4.4, 16, 6]; break;
    case 'heavy': c = K2(S, f, k([28.0, 0.8, 17.4], [27, 2.05, 10], 50, 4), k([26.5, 1.1, 16.9], [27, 1.95, 10], 50, -3)); F = [27, 1.6, 10.6]; break;
    case 'sag': c = K2(S, f, k([11.4, 1.2, 17.6], [13, 6.2, 4], 64, -5), k([13.4, 1.3, 16.8], [13, 4.3, 4], 62, 3), easeOut); F = [13, 3, 6]; break;
    case 'angry': c = K2(S, f, k([27.8, 1.2, 16.0], [27, 1.55, 10], 48, 4), k([26.7, 1.35, 15.3], [27, 1.5, 10], 48, -3)); F = [27, 1.5, 10.6]; break;
    case 'no': c = K2(S, f, k([26.6, 1.3, 13.0], [27, 1.75, 9.4], 50, -5), k([27.2, 1.45, 12.3], [27, 1.7, 9.4], 50, 3)); F = [27, 1.6, 9.4]; break;
    case 'down': { const t = smooth(ramp(f, 686, 742)), w = smooth(ramp(f, 742, 754)); c = { pos: [lerp(10.2, 10.9, t), lerp(19.6, 18.2, t), lerp(-3.0, -2.0, t)], look: [12.0, lerp(3.4, 70, w), lerp(15, 30, w)], fov: lerp(56, 54, t), roll: lerp(-5, 4, t) }; F = [12.4, 0, 22]; break; }
    case 'pilots': c = { pos: [lerp(-2.6, -1.4, u), lerp(59.6, 59.0, u), lerp(10.4, 9.6, u)], look: [-0.1, 59.6, -2], fov: 60, roll: lerp(5, -4, u) }; F = [0, 59, 0]; break;
    case 'heli': c = { pos: [V.x + lerp(2.6, -1.8, smooth(u)), lerp(0.9, 2.3, u) + sh(0.01), V.z + lerp(8.0, 7.4, u)], look: [V.x, V.y + 1.5, V.z], fov: 56, roll: lerp(-6, 5, u) }; F = [V.x, V.y + 1.2, V.z]; break;
    case 'plane': c = { pos: [13 + lerp(-1.6, 1.4, u), lerp(3.4, 4.4, u), V.z + lerp(9.6, 8.2, u)], look: [lerp(13, V.x, 0.8), V.y + 1.5, V.z], fov: 56, roll: lerp(5, -4, u) }; F = [V.x, V.y + 1, V.z]; break;
    case 'thin': { const p = wireP(0, -11, W, f); c = { pos: [lerp(-10.6, -11.4, u), p[1] - 0.25, lerp(6.6, 6.9, u)], look: [-12, p[1] + 0.15, -20], fov: lerp(50, 46, u), roll: lerp(-5, 2, u) }; F = [V.x, V.y + 1, V.z]; break; }
    case 'pov': { const z = povZ(f), q = f > 1029 ? 0.05 : 0.006; c = { pos: [riverX(z) * 0.4 - 7.2 + 0.4 * sin(f * 0.07), 15.6 + 0.35 * sin(f * 0.11), z], look: [-12 + sh(q), lerp(12.8, 15.4, u) + sh(q, 2.9), z + 20], fov: lerp(66, 72, u), roll: 4 * sin(f * 0.07) }; F = [-12, 15, z + 20]; break; }
    case 'hit': { const d = Math.max(0, f - 1057); c = { pos: [lerp(-8.4, -7.6, u), lerp(14.4, 15.2, u), lerp(12.4, 14.8, u)], look: [-12, Math.max(9.2, V.y + 1.4 + d * 0.06), 2], fov: 58, roll: lerp(-5, 7, u) + (f > HIT ? 5 * damp(f, HIT, 8, 1.0) : 0) }; F = [-12, V.y + 1, 2]; break; }
    case 'splash': c = K2(S, f, k([-9.0, 1.6, 17.4], [-11.6, 3.0, 5], 58, 6), k([-11.6, 2.1, 17.0], [-11.4, 2.5, 5], 56, -3), easeOut); F = [-11.6, 1, 6]; break;
    case 'bright': c = K2(S, f, k([-17.6, 17.3, 8.0], [-15.6, 16.8, 4.2], 52, 7), k([-21.4, 18.8, 9.6], [-10, 16.8, 2.4], 56, -3)); F = [-15, 16.5, 4.2]; break;
    case 'far': { const z = farZ(f); c = { pos: [-7 + 0.4 * sin(f * 0.07), 16.2 + 0.3 * sin(f * 0.11), z], look: [-6.5 + sh(0.006), 15.6 + sh(0.006, 2.9), z + 30], fov: lerp(62, 54, smooth(u)), roll: 3 * sin(f * 0.07) }; F = [-7, 16, 0]; break; }
    case 'danger': { const t = smooth(ramp(f, 1246, 1279)); c = { pos: [lerp(-10.8, -12.8, u), lerp(13.6, 14.2, t), lerp(9.0, 12.6, t)], look: [-12, lerp(14.1, 17.6, t), 0], fov: lerp(54, 60, t), roll: lerp(-4, 5, u) }; F = [V.x, V.y + 1, V.z]; break; }
    case 'save': c = K2(S, f, k([-1.8, 10.5, 34], [-2.4, 17.5, 0], 58, -4), k([-3.4, 12.5, 32], [-2.6, 20.5, 0], 62, 3)); F = [-2, 17, 2]; break;
    case 'end': { const p = wireP(0, HX, W, f), t = easeOut(ramp(f, 1322, 1348)); c = { pos: [lerp(HX + 3.2, HX + 0.8, t), p[1] + lerp(2.4, 1.7, t), lerp(14.6, 9.3, t)], look: [HX + 0.05, p[1] + lerp(1.9, 1.55, t), 4.2], fov: 52, roll: lerp(5, -7, t) }; F = [HX, p[1] + 1, 4.2]; break; }
  }
  c.pos = [c.pos[0] + 0.012 * sin(f * 0.13), c.pos[1] + 0.010 * sin(f * 0.17 + 1), c.pos[2]];
  for (const [a, g] of KICKS) { const d = f - a; if (d >= 0 && d < 9 && shotAt(a) === S) { const s = (d % 2 ? -1 : 1) * g * (1 - d / 9); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  if (f === 470) c.pos = [c.pos[0], c.pos[1] + 0.006, c.pos[2]];  // avoids a one-frame rasteriser streak across the screen
  c.flash = Math.max(f >= HIT && f < HIT + 2 ? 0.55 - (f - HIT) * 0.4 : 0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.F = F; c.shadowAt = F; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['ball', 'heavy', 'angry', 'no', 'order', 'plain', 'scare', 'volt'].includes(S.id) ? 6 : 0, near: 0.1 }; };

// ---------- 2D characters ----------
const CS = 1.25, blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0), talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
const SEAT = { jeep: [0, 1.2, 0.35], truck: [0, 1.72, -1.7], tuk: [0, 1.15, 0.2] };
export const actorsAt = (f, T) => { const S = shotAt(f), W = worldAt(f), out = [], up = ['ball', 'order', 'heavy', 'angry', 'no'].includes(S.id) ? 0.1 : ['plain', 'sag'].includes(S.id) ? 0.05 : 0;  // keep shoes above the yard and road surface
  const A = (who, opts, pos0, extra = {}) => { const pos = [pos0[0], pos0[1] + up, pos0[2]]; const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = 975;
    out.push({ key: who + JSON.stringify(o) + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); if (extra.cut) g.clearRect(0, extra.cut, 600, 1000 - extra.cut); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? up, ...extra }); };
  for (const c of W.veh) { if (!c.who) continue; const [lx, ly, lz] = c.seat || SEAT[c.t], s = c.ss || 0.84, a = c.ry || 0, rx = c.rx || 0, rz = c.rz || 0; const x1 = lx * cos(rz) - ly * sin(rz), y1 = lx * sin(rz) + ly * cos(rz), y2 = y1 * cos(rx) - lz * sin(rx), z2 = y1 * sin(rx) + lz * cos(rx), x3 = x1 * cos(a) + z2 * sin(a), z3 = -x1 * sin(a) + z2 * cos(a);
    A(c.who, c.o, [c.x + x3, (c.y || 0) + y2 - (c.full ? 0.2 : 0.71 * s), c.z + z3], { ...(c.full ? {} : { cut: 660, pk: 'car' }), s, blob: false, roll: rz * cos(a) }); }
  const O = (w, q = 0) => osc(f, w, q), by = (x) => wireP(0, x, W, f);
  switch (S.id) {
    case 'open': { const p = by(HX); A('anvar', { expr: f < 14 ? 'panic' : f < 28 ? 'laugh' : 'proud', ...(f < 28 ? flap(f) : { L: 'hip', R: { a: 'point', b: 'up', t: O(0.4) } }), headTilt: tilt(f, 11, 0.55), squash: r1(0.8 * damp(f, 0, 8, 0.9)) / 10 }, [HX, p[1] + 1.38, 4.25], { blob: false, roll: 0.22 * damp(f, 0, 12, 0.5) }); break; }
    case 'volt': { const z = f >= 138; A(z ? 'zafarZ' : 'zafar', { expr: z ? 'dizzy' : f < 128 ? 'proud' : 'nervous', L: z ? 'up' : 'hip', R: z ? 'up' : { a: 'holdUp', b: 'wave', t: O(0.5) }, propR: 'wrench', headTilt: z ? tilt(f, 14, 2.2) : tilt(f, 5, 0.3) }, [33.2 + (z ? 0.05 * sin(f * 2.6) : 0), 17.98, 4.75], { blob: false }); break; }
    case 'ball': { const h = f >= 163, d = Math.max(0, f - 163); A('tosh', { expr: h ? 'shock' : 'smile', ...(h ? flap(f) : { L: 'hang', R: 'up' }), headTilt: tilt(f, 8, 0.5) }, [26.45 - 0.2 * easeOut(d / 10), h ? 0.75 * Math.max(0, sin(d / 11 * PI)) * (d < 11 ? 1 : 0) : 0, 11.6]); A('nilu', { expr: f < 182 ? 'shock' : 'beam', L: f < 182 ? 'mouth' : 'up', R: f < 182 ? 'wave' : 'point', headTilt: tilt(f, 7, 0.4, 1) }, [27.95 + 0.1 * easeOut(d / 10), h ? 0.6 * Math.max(0, sin(d / 10 * PI)) * (d < 10 ? 1 : 0) : 0, 11.4]); break; }
    case 'order': A('anvar', { expr: 'stern', L: { a: 'point', b: 'up', t: O(0.7) }, R: 'wave', propR: 'megaphone', talk: talk(f, 236, 253), headTilt: tilt(f, 7, 0.6) }, [26.95, 0, 9]); break;
    case 'deco': { const j = (q) => 0.35 * Math.abs(sin(f * 0.42 + q)); [['rustamP', 2, 0], ['malikaP', 3, 1.4]].forEach(([w, i, q]) => { const p = by(ROW[i]); A(w, { expr: 'laugh', ...flap(f, i), headTilt: tilt(f, 12, 0.42, q) }, [ROW[i], p[1] + 1.55 + j(q), 4.3], { blob: false, roll: 0.14 * sin(f * 0.42 + q) }); }); break; }
    case 'plain': { [['rustam', 11.55, 19.6, 0], ['malika', 13.75, 19.6, 1], ['jamol', 12.65, 20.8, 2]].forEach(([w, x, z, q]) => { const s = f >= 424 + q * 6, sm = mo('Shrugging', Math.max(0, f - 424 - q * 6) * 1.1); A(w, { expr: f < 430 ? 'think' : f < 449 ? ['smile', 'sly', 'smile'][q] : 'grin', ...(s ? { ...sm } : { L: 'hip', R: 'chin' }), talk: q === 2 ? talk(f, 430, 468) : 0, headTilt: tilt(f, 7, 0.22, q) }, [x, 0.02, z]); }); break; }
    case 'wind': { const p = by(-6), w = sin(f * 0.17); A('zafar', { expr: f < 515 ? 'panic' : 'pain', L: 'up', R: 'up', headTilt: tilt(f, 8, 0.6), ...{ mo: mo('Walking', f * 2.6, { arms: false }).mo } }, [p[0] + 1.0, p[1] - 0.75 + 0.2 * w, p[2] + 1.35], { blob: false, roll: -1.15 + 0.25 * w }); break; }
    case 'heavy': { const w = mo('Walking', (f - 542) * 1.0, { arms: false }); [['zafar', 26.35, 0], ['tosh', 27.75, 1]].forEach(([n, x, q]) => A(n, { expr: f < 566 ? 'pain' : q ? 'panic' : 'pain', ...w, L: 'up', R: 'up', headTilt: tilt(f, 6, 0.4, q), squash: r1(0.5 + 0.4 * sin(f * 0.4) + 1.2 * ramp(f, 570, 588)) / 10 }, [x + 0.12 * sin(f * 0.2), 0, 10.75 + q * 0.05])); break; }
    case 'sag': A('nilu', { expr: f < 600 ? 'shock' : 'panic', L: 'up', R: 'up', headTilt: tilt(f, 9, 0.7) }, [12.1, 0.02, 7.4]); A('jamol', { expr: 'panic', ...run(f, 1), L: 'up', R: 'wave' }, [13.7 + 1.4 * u01(f, 591, 625), 0.02, 8.6]); break;
    case 'angry': A('zafar', { expr: 'stern', L: 'cross', R: 'cross', headTilt: r1(5 * sin(f * 0.45)) }, [26.0, 0, 9.9]); A('tosh', { expr: 'stern', L: 'cross', R: 'cross', headTilt: r1(-5 * sin(f * 0.45)) }, [28.0, 0, 9.9]); A('nilu', { expr: f < 640 ? 'stern' : 'pain', ...(f < 640 ? { L: 'hip', R: 'hip' } : { L: 'up', R: { a: 'wave', b: 'up', t: O(1.0) } }), talk: talk(f, 628, 655), headTilt: tilt(f, 8, 0.6), squash: r1(0.9 * Math.max(0, sin((f - 636) * 0.63))) / 10 }, [27, 0.22 * Math.max(0, sin((f - 640) * 0.63)) * (f > 640 ? 1 : 0), 10.7]); break;
    case 'no': A('anvar', { expr: f < 672 ? 'stern' : 'sly', L: 'hip', R: { a: 'wave', b: 'holdUp', t: O(0.8) }, talk: talk(f, 660, 684), headTilt: r1(9 * sin(f * 0.42)) }, [27, 0, 9.4]); break;
    case 'down': [['rustam', 10.6, 15.4, 0], ['malika', 12.9, 17.0, 1], ['jamol', 15.0, 15.0, 2], ['nilu', 12.2, 22.4, 3], ['tosh', 9.6, 21.0, 4], ['zafar', 15.2, 21.4, 5]].forEach(([w, x, z, q]) => A(w, { expr: q % 2 ? 'shock' : 'smile', ...flap(f, q), headTilt: tilt(f, 8, 0.35, q) }, [x, 0.03 + 0.15 * bob(f, q), z], { s: 1.7 })); break;
    case 'save': break;
    case 'end': { const p = by(HX); A('anvar', { expr: f < 1337 ? 'proud' : 'wink', L: 'hip', R: 'thumb', headTilt: tilt(f, 6, 0.25) }, [HX, p[1] + 1.38, 4.25], { blob: false }); break; }
  }
  return out; };
const u01 = (f, a, b) => ramp(f, a, b);

// ---------- 2D effects ----------
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), W = worldAt(f), out = [];
  const on = (a, n) => f >= a && f < a + n;
  const puff = (a, x, y, z, s = 1, n = 16) => { if (!on(a, n)) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(90, 500); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const smoke = (a, x, y, z, s = 1, n = 18, c = '70,62,80') => { if (!on(a, n)) return; const t = q2((f - a) / n), q = a % 7; out.push(FX('smk' + t + q + c, (p) => { const g = p.g; for (let i = 0; i < 5; i++) { const an = i * 1.257 + q, d = 30 + 110 * t, r = (48 + 26 * (i % 2)) * (0.6 + 0.7 * t) * (1 - 0.4 * t); g.fillStyle = `rgba(${c},${(0.9 * (1 - t)).toFixed(2)})`; g.beginPath(); g.arc(300 + d * cos(an), 520 + d * 0.8 * sin(an) - 140 * t, r, 0, 7); g.fill(); } }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (!on(a, n)) return; const t = q2((f - a) / n); out.push(FX('b' + t + c, (p) => { const g = p.g, r = 270 * (0.45 + 0.55 * easeOut(t * 1.6)); g.translate(300, 500); g.rotate(0.3 + t * 0.3); g.globalAlpha = 1 - Math.pow(t, 5); for (const [k_, cc] of [[1, c], [0.58, '#ffffff']]) { const cut = t > 0.45 ? (t - 0.45) * 1.5 : 0; g.beginPath(); for (let i = 0; i < 24; i++) { const a = i * PI / 12, q = r * k_ * (i % 2 ? 0.52 : i % 4 ? 0.82 : 1); g.lineTo(cos(a) * q, sin(a) * q); } g.closePath(); if (cut) { g.moveTo(r * cut * k_, 0); g.arc(0, 0, r * cut * k_ * 0.8, 0, 7, true); } g.fillStyle = cc; g.fill('evenodd'); if (k_ === 1) { g.lineWidth = 11; g.lineJoin = 'round'; g.strokeStyle = '#2b1f1c'; g.stroke(); } } g.globalAlpha = 1; }, [x, y - 1.07 * s, z], s)); };
  const splash = (a, x, y, z, s, n = 16) => { if (!on(a, n)) return; const t = q2((f - a) / n); out.push(FX('sp' + t, (p) => { p.g.translate(0, 390); p.g.scale(0.75, 0.75); T.fxSplash(p, t); }, [x, y, z], s)); };
  const firework = (a, x, y, z, s, c) => { if (!on(a, 18)) return; const t = q2((f - a) / 18); out.push(FX('fw' + t + c, (p) => { const g = p.g; for (let i = 0; i < 24; i++) { const an = i * PI / 12, r0 = (i % 2 ? 230 : 280) * easeOut(t); g.strokeStyle = c; g.globalAlpha = 1 - t * t; g.lineWidth = 24 * (1 - t) + 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(300 + cos(an) * r0 * (0.55 + 0.4 * t), 500 + sin(an) * r0 * (0.55 + 0.4 * t)); g.lineTo(300 + cos(an) * r0, 500 + sin(an) * r0); g.stroke(); } g.globalAlpha = 1; }, [x, y, z], s)); };
  const streaks = (a = 0.7, dir = 0) => { const C = camAt(f), d = C.look.map((v, i) => v - C.pos[i]), l = Math.hypot(...d), kk = 1.2 / l, th = 2.4 * Math.tan(C.fov * PI / 360) * 1.25; out.push(FX('st' + (f >> 1) + dir, (p) => { const g = p.g; let s = ((f >> 1) * 7919 + 13) % 2147483647; const r = () => (s = s * 16807 % 2147483647) / 2147483647; g.lineCap = 'round'; for (let i = 0; i < 24; i++) { g.strokeStyle = `rgba(255,255,255,${a * (0.5 + r() * 0.5)})`; g.lineWidth = 2.5 + r() * 4.5; g.beginPath(); if (dir) { const x = r() * 600, y = 90 + r() * 820, w = 60 + r() * 130; g.moveTo(x, y); g.quadraticCurveTo(x + w / 2, y - 10, x + w, y + 4); } else { const an = r() * 6.283, q0 = 0.82 + r() * 0.25, q1 = q0 + 0.22 + r() * 0.25; g.moveTo(300 + cos(an) * 300 * q0, 500 + sin(an) * 500 * q0); g.lineTo(300 + cos(an) * 300 * q1, 500 + sin(an) * 500 * q1); } g.stroke(); } }, [C.pos[0] + d[0] * kk, C.pos[1] + d[1] * kk - th * 0.475, C.pos[2] + d[2] * kk], th / 2.25, { order: 9 })); };
  const bubble = (a, b, x, y, z, s, prop, kk = 2) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9)) * (1 - ramp(f, b - 4, b))), w = q2(0.05 * sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-20, 235, 27], [-5, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 15, kk); }, [x, y, z], s)); };
  const stars = (x, y, z, s) => { const t = q2((f % 20) / 20); out.push(FX('stars' + t, (p) => { p.g.translate(90, 380); T.fxStars(p, t); }, [x, y, z], s)); };
  switch (S.id) {
    case 'open': { const p = wireP(0, HX, W, f); burst(-3, HX - 0.75, p[1] + 0.9, 6.3, 0.55, 11, '#7ff0ff'); burst(-1, HX + 1.05, p[1] + 1.3, 6.3, 0.6, 11, '#ffe45c'); if (f < 30) streaks(0.75); break; }
    case 'volt': streaks(0.45); burst(138, 33.0, 19.6, 4.6, 1.3, 9, '#7ff0ff'); smoke(141, 33.2, 19.4, 4.2, 0.7); smoke(147, 33.3, 19.5, 4.2, 0.7); break;
    case 'ball': if (f >= 178 && f < 194) { const b = q2(ramp(f, 178, 183)), e = q2(ramp(f, 188, 194)); out.push(FX('pour' + b + e, (p) => { const g = p.g, y0 = 170 + 560 * e, y1 = 170 + 640 * b; g.beginPath(); g.moveTo(262, y0); g.lineTo(338, y0); for (let y = y0; y <= y1; y += 20) g.lineTo(334 + 10 * sin(y * 0.03 + f), y); for (let y = y1; y >= y0; y -= 20) g.lineTo(266 + 10 * sin(y * 0.035 + f + 1), y); g.closePath(); g.fillStyle = '#ff8a10'; g.fill(); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.stroke(); }, [27.2, 2.45, 10.4], 0.7)); } for (const s of [-1, 1]) { puff(163, 27 + s * 1.5, -0.05, 10.6, 1.3, 16); puff(165, 27 + s * 2.2, -0.05, 11.2, 1.0, 14); } burst(184, 27.1, 3.2, 10.7, 1.1, 9, '#ffb03a'); break;
    case 'hang': ROW.forEach((x, i) => burst(203 + i * 5, x, wireP(0, x, W, f)[1] + 0.2, 5.6, 1.5, 8)); break;
    case 'deco': [[313, -9, 22.6, -3, '#ff4fa0'], [320, -2, 23.6, -4, '#ffe45c'], [327, -6.4, 21.8, -3, '#7dff8a'], [334, -9.6, 23.4, -4, '#7ff0ff'], [340, -1.6, 22.2, -3, '#ff8a3a'], [345, -5.6, 24.0, -4, '#ff4fa0']].forEach(([a, x, y, z, c]) => firework(a, x + 1, y - 3.2, z, 4.2, c)); break;
    case 'scare': burst(384, -6, 16.2, 2.6, 4.4, 12, '#ffe45c'); if (on(384, 14)) streaks(0.9); for (let i = 0; i < 5; i++) smoke(385 + i, [-8.8, -7.6, -4.4, -3.3, -6][i], 16.2 + (i % 2) * 0.4, 5, 0.55, 14, '255,255,255'); break;
    case 'plain': bubble(432, 470, 12.7, 1.95, 20.0, 0.92, 'balloons', 1.7); break;
    case 'wind': streaks(0.75, 1); break;
    case 'heavy': for (let i = 0; i < 5; i++) puff(546 + i * 8, 26.3 + (i % 2) * 1.4, 0.0, 11.2, 0.7, 12); break;
    case 'sag': for (const s of [-1, 1]) smoke(604, 13 + s * 1.7, 4.6, 6, 0.7, 12, '255,255,255'); break;
    case 'angry': for (const a of [630, 644, 653]) for (const s of [-1, 1]) smoke(a, 27 + s * 0.55, 1.35, 10.8, 0.45, 10, '255,255,255'); for (const a of [645, 655]) puff(a, 27, -0.05, 11.1, 0.8, 9); break;
    case 'pilots': if (f < 780) streaks(0.6); break;
    case 'heli': for (let i = 0; i < 10; i++) { const a = 826 + i * 7, z = lerp(-64, -30, ramp(a, 830, 889)) + 1.5; splash(a, riverX(z) + (i % 2 ? 2.0 : -2.0), -0.8, z, 1.1, 13); smoke(a + 2, riverX(z) + (i % 2 ? 2.4 : -2.4), -0.6, z, 0.9, 14, '255,255,255'); } streaks(0.35); break;
    case 'plane': streaks(0.5); break;
    case 'pov': if (f > 1010) streaks(0.4 + 0.3 * ramp(f, 1010, 1040)); break;
    case 'hit': burst(HIT, -11.0, 16.5, 4.8, 2.3, 7); burst(HIT + 7, -12.6, 16.8, 4.8, 1.3, 7, '#7ff0ff'); { const v = W.veh[0]; for (let i = 0; i < 9; i++) smoke(HIT + 2 + i * 4, v.x + (i % 3 - 1) * 0.7, v.y + 1.7, v.z + 1.4, 1.1, 16); } break;
    case 'splash': splash(1084, -12.6, -0.7, 6.0, 4.2, 20); splash(1086, -14.6, -0.8, 6.6, 2.4, 16); for (let i = 0; i < 9; i++) smoke(1086 + i * 4, -12.8 + (i % 3 - 1) * 0.5, 1.2, 4.6, 1.5, 18); { const v = W.veh[1]; stars(v.x, v.y + 0.9, v.z + 0.1, 0.8); } break;
    case 'danger': if (f > 1246 && f < 1272) streaks(0.55); break;
    case 'end': burst(1337, HX + 0.62, wireP(0, HX, W, f)[1] + 2.75, 4.7, 0.35, 9); break;
  }
  return out; };
