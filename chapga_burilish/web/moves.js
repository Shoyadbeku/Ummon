// timing + vehicle motion shared by the sets (city.js) and the story (story.js)
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ramp = (f, a, b) => clamp((f - a) / (b - a));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
export const back = (t) => { t = clamp(t) - 1; return t * t * (2.9 * t + 1.9) + 1; };
export const X = { city: 0, depot: 200, map: 400, house: 600, gas: 800, studio: 1000, office: 1200, cab: 1400 };
export const TOTAL = 1173;
// word starts (frames) are in ../words.json
export const SHOTS = [
  { id: 'hook', a: 0, b: 50, set: 'city' }, { id: 'depot', a: 51, b: 93, set: 'depot' }, { id: 'demo', a: 94, b: 138, set: 'city' }, { id: 'ban', a: 139, b: 175, set: 'depot' },
  { id: 'hear', a: 176, b: 217, set: 'depot' }, { id: 'heads', a: 218, b: 255, set: 'depot' }, { id: 'short', a: 256, b: 302, set: 'map' }, { id: 'two', a: 303, b: 360, set: 'house' },
  { id: 'cab', a: 361, b: 409, set: 'cab' }, { id: 'around', a: 410, b: 492, set: 'map' }, { id: 'crowd', a: 493, b: 526, set: 'gas' }, { id: 'waste', a: 527, b: 586, set: 'studio' },
  { id: 'laugh', a: 587, b: 618, set: 'gas' }, { id: 'calc', a: 619, b: 657, set: 'office' }, { id: 'wow', a: 658, b: 706, set: 'office' }, { id: 'light', a: 707, b: 750, set: 'city' },
  { id: 'wait', a: 751, b: 789, set: 'city' }, { id: 'bored', a: 790, b: 813, set: 'cab' }, { id: 'smoke', a: 814, b: 843, set: 'city' }, { id: 'turn', a: 844, b: 901, set: 'city' }, { id: 'crash', a: 902, b: 939, set: 'city' },
  { id: 'convoy', a: 940, b: 990, set: 'city' }, { id: 'tank', a: 991, b: 1041, set: 'studio' }, { id: 'barrels', a: 1042, b: 1078, set: 'studio' }, { id: 'orders', a: 1079, b: 1126, set: 'depot' },
  { id: 'zoom', a: 1127, b: 1147, set: 'city' }, { id: 'end', a: 1148, b: 1172, set: 'house' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

// polyline with rounded corners -> constant-speed sampler: at(metres) = { x, z, ry } (ry: vehicle front is local +z)
const path = (pts, r) => {
  const P = [pts[0]];
  for (let i = 1; i < pts.length - 1; i++) { const [a, b, c] = [pts[i - 1], pts[i], pts[i + 1]], u = Math.hypot(a[0] - b[0], a[1] - b[1]), v = Math.hypot(c[0] - b[0], c[1] - b[1]);
    const p = [b[0] + (a[0] - b[0]) / u * r, b[1] + (a[1] - b[1]) / u * r], q = [b[0] + (c[0] - b[0]) / v * r, b[1] + (c[1] - b[1]) / v * r];
    for (let k = 0; k <= 16; k++) { const t = k / 16, s = 1 - t; P.push([s * s * p[0] + 2 * s * t * b[0] + t * t * q[0], s * s * p[1] + 2 * s * t * b[1] + t * t * q[1]]); } }
  P.push(pts[pts.length - 1]);
  const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const pos = (d) => { d = clamp(d, 0, L[L.length - 1]); let i = 1; while (i < L.length - 1 && L[i] < d) i++; const u = (d - L[i - 1]) / (L[i] - L[i - 1] || 1); return [lerp(P[i - 1][0], P[i][0], u), lerp(P[i - 1][1], P[i][1], u)]; };
  const len = L[L.length - 1], e = 0.02 * r;
  return { len, at: (d) => { const [x, z] = pos(d), a = pos(Math.min(len, d + e) - 2 * e), b = pos(Math.max(0, d - e) + 2 * e); return { x, z, ry: Math.atan2(b[0] - a[0], b[1] - a[1]) }; } };
};
export const demoP = path([[1.7, 10], [1.7, -1.7], [-14, -1.7]], 3.4);
export const crashP = path([[1.7, 14], [1.7, -1.7], [-14, -1.7]], 3.4);
export const rightP = path([[1.7, 34], [1.7, 1.7], [34, 1.7]], 2.6);
export const shortP = path([[0.1, 3.3], [0.1, -0.1], [-1.05, -0.1]], 0.3);
export const longP = path([[0.1, 3.3], [0.1, -2.1], [2.1, -2.1], [2.1, -0.1], [-1.05, -0.1]], 0.3);
export const shortD = (f) => shortP.len * lerp(0.2, 1, smooth(ramp(f, 262, 300)));
export const longD = (f) => longP.len * lerp(0.1, 1, clamp(1.08 * smooth(ramp(f, 404, 484))));
export const IMPACT = 919;
const crashD = (f) => (f < IMPACT ? lerp(5.2, 15.7, Math.pow(ramp(f, 838, IMPACT), 1.25)) : 15.7 - 0.45 * easeOut(ramp(f, IMPACT, IMPACT + 7)));

export const trucksAt = (f) => { const S = shotAt(f), out = [], hum = 0.012 * Math.sin(f * 1.9);
  switch (S.id) {
    case 'hook': { const t = ramp(f, 0, 17); out.push({ x: -1.7, z: lerp(-2.6, 0.7, easeOut(t)), y: 0, ry: 0.10 * Math.sin(t * 5) * (1 - t), pitch: t < 1 ? 0.055 * Math.min(1, t * 3) : 0.055 * Math.exp(-(f - 17) / 5) * Math.cos((f - 17) * 0.7), who: 'sardor', expr: f < 30 ? 'shock' : 'nervous' }); break; }
    case 'demo': out.push({ ...demoP.at(lerp(2.5, 16.6, smooth(ramp(f, 86, 144)))), y: hum, blink: 1, who: 'sardor' }); break;
    case 'depot': case 'ban': case 'hear': case 'heads': case 'orders': for (const s of [-1, 1]) out.push({ x: X.depot + s * 3.7, z: -3.6, y: 0, ry: 0 }); break;
    case 'short': { const p = shortP.at(shortD(f)); out.push({ ...p, x: p.x + X.map, y: 0.02 + 0.006 * Math.sin(f), s: 0.17, blink: 1 }); break; }
    case 'around': { const p = longP.at(longD(f)); out.push({ ...p, x: p.x + X.map, y: 0.02 + 0.006 * Math.sin(f), s: 0.17 }); break; }
    case 'two': out.push({ x: X.house + 2.35, z: lerp(3.5, -0.2, easeOut(ramp(f, 303, 318))), y: 0, ry: 0 }); break;
    case 'end': out.push({ x: X.house + 2.35, z: lerp(3.0, -0.2, easeOut(ramp(f, 1146, 1154))), y: 0, ry: 0 }); break;
    case 'light': case 'wait': case 'smoke': out.push({ x: 1.7, z: 7.2, y: hum, ry: Math.PI, pitch: 0.004 * Math.sin(f * 2.3), blink: 1, who: 'sardor', expr: f < 730 ? 'think' : 'bored', look: 0.7 * Math.sin(f * 0.14) }); break;
    case 'turn': case 'crash': { const h = f - IMPACT; out.push({ ...crashP.at(crashD(f)), y: h > 0 && h < 9 ? 0.35 * Math.sin(h / 9 * Math.PI) : 0, roll: h > 0 ? 0.09 * Math.exp(-h / 7) * Math.sin(h * 0.8) : 0, blink: 1, who: 'sardor', expr: f < 900 ? 'smile' : h < 0 ? 'panic' : 'dizzy', boom: h >= 0 }); break; }
    case 'convoy': for (let i = 0; i < 5; i++) out.push({ ...rightP.at(lerp(33.5, 45, ramp(f, 934, 994)) - 6.6 * i), y: 0.015 * Math.sin(f * 1.7 + i), blink: -1, who: ['sardor', 'gulnora', 'malik', 'anvar', 'sardor'][i], expr: 'beam' }); break;
    case 'zoom': out.push({ x: -1.7, z: lerp(-17, 7.4, Math.pow(ramp(f, 1124, 1148), 1.1)), y: 0.05 * Math.abs(Math.sin(f * 0.9)), ry: 0, pitch: -0.025, who: 'gulnora', expr: 'laugh' }); break;
    default: }
  return out; };
// other cars: c = colour index
export const carsAt = (f) => { const S = shotAt(f), out = [];
  const stream = (n, gap, v, x, ry, d) => { for (let i = 0; i < n; i++) { const L = n * gap, z = ((f * v + i * gap) % L) - L * 0.55; out.push({ x, z: d * z, ry, c: i, who: ['malik', 'anvar', 'ziyoda', 'raqibA'][i % 4], expr: ['smile', 'bored', 'grin', 'sly'][i % 4], y: 0.01 * Math.sin(f * 1.3 + i * 2) }); } };
  if (S.id === 'hook') { out.push({ x: 1.7, z: lerp(4, -14, ramp(f, 0, 50)), ry: Math.PI, c: 1 }); out.push({ x: -1.7, z: -9.5, ry: 0, c: 2, who: 'anvar', expr: 'shock' }); }
  if (S.id === 'demo') { out.push({ x: -1.7, z: lerp(-22, -9, easeOut(ramp(f, 90, 130))), ry: 0, c: 2 }); out.push({ x: 1.7, z: 12.5, ry: Math.PI, c: 0 }); }
  if (S.id === 'light' || S.id === 'wait' || S.id === 'smoke') { stream(9, 7.2, 0.52, -1.7, 0, 1); if (S.id !== 'smoke') out.push({ x: 1.7, z: 13.4, ry: Math.PI, c: 9, who: 'raqibB', expr: 'angry' }); }
  if (S.id === 'turn' || S.id === 'crash') { const h = f - IMPACT; out.push({ x: -1.75 - (h > 0 ? 0.5 * easeOut(h / 8) : 0), z: h < 0 ? -4.75 + h * 0.72 : -4.75 - 0.9 * easeOut(h / 8), ry: h > 0 ? -0.35 * easeOut(h / 8) : 0, y: h > 0 && h < 10 ? 0.45 * Math.sin(h / 10 * Math.PI) : 0, pitch: h > 0 ? -0.05 * Math.sin(h * 0.9) * Math.exp(-h / 8) : 0, c: 0, who: 'malik', expr: f < 895 ? 'smile' : h < 0 ? 'shock' : 'dizzy', boom: h >= 0 }); }
  if (S.id === 'zoom') { out.push({ x: 1.7, z: lerp(-2, -20, ramp(f, 1127, 1147)), ry: Math.PI, c: 1 }); }
  if (S.set === 'gas') out.push({ x: X.gas - 3.3, z: -3.2, ry: 0.5, c: 2 });
  return out; };
// light: 0 red, 1 yellow, 2 green (for the N-S road)
export const signalAt = (f) => (f < 60 ? 0 : f < 200 ? 2 : f < 742 ? 0 : f < 751 ? 1 : 2);
