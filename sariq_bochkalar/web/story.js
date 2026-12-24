// "Sariq bochkalar": the ex-racer who put sand-filled yellow barrels in front of concrete pillars. 41.4 s, 1242 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1242;
export const SHOTS = [
  { id: 'hook', a: 0, b: 33 }, { id: 'pillars', a: 34, b: 66 }, { id: 'pile', a: 67, b: 109 }, { id: 'racer', a: 110, b: 136, set: 'track' }, { id: 'bring', a: 137, b: 178 }, { id: 'pour', a: 179, b: 203 }, { id: 'row', a: 204, b: 263 },
  { id: 'offic', a: 264, b: 312 }, { id: 'laugh', a: 313, b: 358 }, { id: 'speed', a: 359, b: 412 }, { id: 'iron', a: 413, b: 449, set: 'office' }, { id: 'flimsy', a: 450, b: 531, set: 'office' }, { id: 'dream', a: 532, b: 597 },
  { id: 'genius', a: 598, b: 639, set: 'garage' }, { id: 'plan', a: 640, b: 681, set: 'garage' }, { id: 'less', a: 682, b: 737, set: 'cut' }, { id: 'more', a: 738, b: 813, set: 'cut' },
  { id: 'hit', a: 814, b: 847 }, { id: 'burst', a: 848, b: 891 }, { id: 'sand', a: 892, b: 932 }, { id: 'step', a: 933, b: 1018 }, { id: 'pov', a: 1019, b: 1068 }, { id: 'soul', a: 1069, b: 1117 },
  { id: 'crowd', a: 1118, b: 1156 }, { id: 'thanks', a: 1157, b: 1197 }, { id: 'end', a: 1198, b: 1241 } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const seg = (K, f) => { if (f <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (f <= K[i][0]) return lerp(K[i - 1][1], K[i][1], (f - K[i - 1][0]) / (K[i][0] - K[i - 1][0])); return K[K.length - 1][1]; };

// ---------- barrels: rows from the front (0) to the pillar (5) ----------
export const ROWZ = [8.2, 7.1, 6.0, 4.9, 3.8, 2.7];
export const BAR = [[0, 8.2, 0], [0, 7.1, 1], [-0.56, 6.0, 2], [0.56, 6.0, 2], [-0.56, 4.9, 3], [0.56, 4.9, 3], [-0.56, 3.8, 4], [0.56, 3.8, 4], [-1.12, 2.7, 5], [0, 2.7, 5], [1.12, 2.7, 5]];
export const fill = (r) => [0.14, 0.25, 0.4, 0.56, 0.72, 0.88][r];
const HITS = [835, 862, 889, 915, 958, 980];
export const noseAt = (f) => seg([[814, 15.5], [835, 8.67], [862, 7.57], [889, 6.47], [915, 5.37], [933, 4.75], [958, 4.27], [980, 3.17], [998, 2.75]], f);
const dreamNose = (f) => Math.max(1.25, 8.67 - (f - 553) * 0.31);
export const dropT = (i) => 206 + (BAR.length - 1 - i) * 4;
export const barrelsAt = (f) => { const S = shotAt(f);
  return BAR.map(([x, z, r], i) => {
    if (['hook', 'pillars', 'pile', 'speed', 'pov'].includes(S.id)) return null;
    if (S.id === 'bring') { if (r === 5) return {}; if (i !== 7) return null; const t = ramp(f, 137, 163), d = ramp(f, 163, 169); if (d <= 0) return { x: carryX(f) - x, y: 1.98 + 0.05 * Math.abs(Math.sin(f * 0.4)), z: carryZ(f) - z, rz: 0.06 * Math.sin(f * 0.4) }; const q = f - 169; return { x: lerp(carryX(163) - x, 0, d), z: lerp(carryZ(163) - z, 0, d), y: d < 1 ? lerp(2.0, 0, d * d) + 0.5 * Math.sin(d * Math.PI) : 0, sy: q >= 0 && q < 8 ? 1 - 0.18 * Math.cos(q * 0.8) * (1 - q / 8) : 1, sx: q >= 0 && q < 8 ? 1 + 0.12 * Math.cos(q * 0.8) * (1 - q / 8) : 1 }; }
    if (S.id === 'pour') return r >= 3 ? {} : null;
    if (S.id === 'row') { const t = f - dropT(i); if (t < -7) return null; const q = t < 0 ? -t / 7 : 0, k = t >= 0 && t < 8 ? Math.cos(t * 0.8) * (1 - t / 8) : 0; return { y: 5 * q * q, sy: 1 - 0.2 * k, sx: 1 + 0.13 * k }; }
    if (S.id === 'laugh') return i === 0 ? { rz: 0 } : {};
    if (S.id === 'dream') { const tb = 553 + (8.67 - (z + 0.47)) / 0.31; return { burst: f > tb ? (f - tb) * 1.25 : 0, dir: -1 }; }
    if (['hit', 'burst', 'sand', 'step'].includes(S.id)) { const tb = HITS[r] + (i % 2) * 2, t = f - tb; return { burst: t > 0 ? t * 0.72 : 0, dir: -1, sx: t > -4 && t <= 0 ? 1 + 0.03 * (t + 4) : 1 }; }
    if (S.id === 'soul') return { burst: 140, dir: -1 };
    return {}; }); };
const carryZ = (f) => lerp(9.6, 5.0, smooth(ramp(f, 130, 163))), carryX = (f) => lerp(1.3, 0.75, ramp(f, 137, 163));

// ---------- vehicles: centre z, nose towards -z ----------
const FR = 2.4, WR = 1.45; // nose distance before / after the crush
const crashCar = (f, hit, z0face, v, x, o) => { if (f < hit) return { x, z: z0face + FR + (hit - f) * v, roll: f * 0.8, ...o }; const t = f - hit; return { x, z: z0face + WR + 0.35 * (1 - Math.exp(-t / 6)), wreck: 1, y: 0.22 * Math.max(0, Math.sin(Math.min(t, 9) / 9 * Math.PI)), rx: -0.13 * Math.max(0, Math.sin(Math.min(t, 10) / 10 * Math.PI)), still: 1, ...o, ry: (o.ry || 0) + (o.spin || 0) * (1 - Math.exp(-t / 7)) }; };
export const speedZ = (f) => lerp(88, 12, ramp(f, 359, 412));
export const povZ = (f) => { const t = ramp(f, 1019, 1068); return lerp(52, 3.9, t * (0.55 + 0.45 * t)); };
const crowdCars = [['open', 'pink', -4.4, 15, 0.1], ['open', 'green', 4.6, 14, -0.1], ['sedan', 'orange', -7.9, 20, 0.2], ['van', 'white', 8.2, 20, -0.2], ['sedan', 'purple', 4.4, 25, 0], ['van', 'blue', -4.4, 26, 0]];
export const carsAt = (f) => { const S = shotAt(f), u = ramp(f, S.a, S.b); switch (S.id) {
  case 'hook': return [crashCar(f, 9, 1.25, 0.42, 0, { id: 'red', c: 'red' })];
  case 'pillars': case 'pile': { const w = ramp(f, 34, 68); return [ { ...crashCar(f, 9, 1.25, 0.42, -1.05, { id: 'red', c: 'red', ry: -0.22 }) }, { ...crashCar(f, 68, 1.3, 0.62, lerp(4.4, 1.1, smooth(w)), { id: 'blu', c: 'blue', ry: 0.2 * Math.sin(w * Math.PI), spin: 0.25 }) },
      ...(f >= 67 ? [{ ...crashCar(f, 85, 4.7, 0.7, -0.3, { id: 'grn', t: 'sedan', c: 'orange', spin: -0.45 }) }, { id: 'amb', t: 'van', c: 'white', x: -5.2, z: lerp(16, 6.5, smooth(ramp(f, 74, 100))), roll: f, still: 1 }] : [{ id: 'bg1', t: 'sedan', c: 'purple', x: -5, z: -12 + (f - 34) * 0.7 - 20, ry: Math.PI, roll: f }]) ]; }
  case 'racer': return [{ id: 'race', t: 'race', c: 'blue', x: 400 + lerp(-0.5, 0.15, u), z: lerp(-9, 1.9, 1 - Math.pow(1 - u, 1.8)), ry: Math.PI + lerp(0.12, 0.0, u), roll: -f * 0.9 }];
  case 'row': case 'offic': case 'laugh': return [{ id: 'bg1', t: 'sedan', c: 'purple', x: -7.6, z: 60 - (f - 204) * 1.2, roll: f }, { id: 'bg2', t: 'van', c: 'teal', x: -4.3, z: 95 - (f - 204) * 0.95, roll: f }];
  case 'speed': return [{ id: 'spd', c: 'purple', x: 4.2 + 0.12 * Math.sin(f * 0.3), z: speedZ(f), roll: f * 1.1, dive: 0.015 * Math.sin(f * 1.3), lean: 0.02 * Math.sin(f * 0.4) }, { id: 'bg1', t: 'sedan', c: 'orange', x: -4.5, z: -20 + (f - 359) * 1.0, ry: Math.PI, roll: f }, { id: 'bg3', t: 'van', c: 'teal', x: 8.4, z: 72 - (f - 359) * 0.55, roll: f }];
  case 'iron': case 'flimsy': { const d = ramp(f, 419, 427), t = f - 427, y = f < 427 ? lerp(1.15, 0, d * d) : 0.13 * Math.abs(Math.sin(t * 0.42)) * Math.exp(-t / 5), go = smooth(ramp(f, 500, 511)); return [{ id: 'toy', t: 'sedan', c: 'red', s: 0.26, x: 500 + lerp(-0.72, 0.12, go), y: 1.025 + y, z: 1.35, ry: -Math.PI / 2, rx: f < 427 ? 0.12 * Math.sin(f * 0.6) : 0, roll: go * 9, still: 1 }]; }
  case 'dream': { const n = dreamNose(f), hit = 577; return [f < hit ? { id: 'nav', c: 'navy', x: 0, z: n + FR, roll: f, rx: 0 } : { ...crashCar(f, hit, 1.25, 0.31, 0, { id: 'nav', c: 'navy', spin: 0.12 }) }]; }
  case 'less': return [{ id: 'teal', c: 'teal', x: 196.6, y: 0, z: 0.2, ry: -Math.PI / 2, still: 1 }];
  case 'hit': case 'burst': case 'sand': case 'step': case 'soul': { const n = noseAt(f), j = HITS.reduce((a, h) => { const t = f - h; return a + (t >= 0 && t < 14 ? Math.sin(t * 0.7) * (1 - t / 14) : 0); }, 0); return [{ id: 'teal', c: 'teal', x: 0, z: n + FR, y: 0.05 * Math.max(0, j), roll: -n * 2.6, dive: -0.035 * j, still: f > 1000 }]; }
  case 'pov': return [{ id: 'red', c: 'red', x: 0.25 * Math.sin(f * 0.21) * (1 - u), z: povZ(f), roll: f, lean: 0.02 * Math.sin(f * 0.21) }];
  case 'crowd': return crowdCars.map(([t, c, x, z, ry], i) => ({ id: 'cr' + i, t, c, x, z, ry, still: 1, y: 0.05 * Math.max(0, Math.sin(f * 0.5 + i * 2)) }));
  case 'thanks': return [{ id: 'red', c: 'pink', x: -4.6, z: lerp(17, -1, u), roll: f }, { id: 'bg2', t: 'van', c: 'blue', x: -8.2, z: lerp(8, -14, u), roll: f }];
  case 'end': return [{ id: 'cr0', c: 'pink', x: -4.6, z: 5.6, ry: 0.35, still: 1 }, { id: 'cr1', c: 'green', x: 4.6, z: 5.8, ry: -0.35, still: 1 }];
} return []; };

export const propsAt = (f) => { const S = shotAt(f), o = {}, u = ramp(f, S.a, S.b); switch (S.id) {
  case 'hook': o.crack = f >= 9; o.bits = { f0: 9, z: 1.9 }; if (f > 12) o.smoke = [{ f0: 12, x: 0, z: 2.0 }]; break;
  case 'pillars': o.crack = 1; o.smoke = [{ f0: 0, x: -0.9, z: 2.0 }]; break;
  case 'pile': o.crack = 1; o.bits = { f0: 68, z: 2.1, x: 0.9 }; o.smoke = [{ f0: 0, x: -0.9, z: 2.0 }, { f0: 70, x: 1.1, z: 2.1 }, { f0: 87, x: -0.2, z: 5.2 }]; o.cones = [[3.1, 9.5], [2.5, 11]]; break;
  case 'bring': o.crack = 1; o.truck = { x: 5.0, z: 1.2, ry: 0.12 }; o.cones = [[-2.3, 9], [-2.5, 6], [2.5, 8.4]]; break;
  case 'pour': o.truck = { x: 5.0, z: 1.2, ry: 0.12 }; o.open = { x: 0, z: 6.6, lv: ramp(f, 181, 203) }; break;
  case 'row': o.truck = { x: 5.4, z: 0.6, ry: 0.12 }; break;
  case 'dream': o.crack = f >= 577; if (f >= 577) { o.bits = { f0: 577, z: 1.9 }; o.smoke = [{ f0: 577, x: 0, z: 2.0 }]; } break;
  case 'step': { const k = 0.12 + 0.88 * (f < 958 ? 1 : f < 980 ? lerp(0.6, 0.55, ramp(f, 962, 980)) + 0.4 * (1 - ramp(f, 958, 964)) : f < 998 ? 0.24 + 0.31 * (1 - ramp(f, 980, 986)) : 0.24 * (1 - ramp(f, 996, 1003))), v = f < 1003 ? 1 : 0; if (v) o.arrow = { x: 0, y: 2.05 + 0.06 * Math.sin(f * 0.5), z: noseAt(f) + 0.35, w: 0.55 + 0.75 * k, l: 0.3 + 1.0 * k, k }; break; }
  case 'genius': case 'plan': o.bulb = f < 626 ? 0 : 0.85 * back(ramp(f, 626, 634)) + 0.06 * Math.sin(f * 0.5); break;
  case 'less': case 'more': { const T = [[685, 699], [705, 721], [741, 753], [756, 771], [774, 790], [793, 808]]; o.lv = T.map(([a, b], i) => 0.9 * fill(i) * ramp(f, a + 3, b)); const k = T.findIndex(([a, b]) => f >= a && f <= b); if (k >= 0) o.pour = { x: k * 1.16, l: o.lv[k] }; break; }
  case 'iron': case 'flimsy': { const p = [468, 484].reduce((a, h) => { const t = f - h; return a + (t > -3 && t < 12 ? (t < 0 ? (t + 3) / 3 : Math.cos(t * 0.75) * (1 - t / 12)) : 0); }, 0), k = ramp(f, 508, 513); o.toy = { sx: 1 + 0.22 * p + 0.35 * k, sy: 1 - 0.38 * p - 0.72 * k * (1 + 0.1 * Math.sin((f - 512) * 1.2) * Math.exp(-Math.max(0, f - 512) / 5)), bx: 0.72 + 0.12 * k, rz: 0 }; break; }
} return o; };
export const worldAt = () => ({});

// ---------- light ----------
const BASE = { az: 62, el: 48, sky: '#e4e8ff', ground: '#bfa09a', hemi: 1.7, sun: '#fff0cf', sunI: 1.95, fog: '#ffe6bd', fogNear: 70, fogFar: 420, skyTop: '#2f86e6', skyHor: '#ffe9c0', sat: 1.22, vig: 0.42, shadowExt: 21, bloom: 0.4, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(['pile'].includes(S.id) ? { sky: '#c9cdf2', hemi: 1.4, sunI: 1.6, gain: '#f1f0ff', vig: 0.55 } : {}), ...(S.id === 'dream' ? { gain: '#ffe0f2', sky: '#e8c8ff', skyTop: '#b45ad8', skyHor: '#ffd0e4', fog: '#ffc8e0', vig: 0.75 } : {}), ...(S.id === 'speed' || S.id === 'crowd' ? { shadowExt: 24 } : {}),
  ...(S.id === 'soul' ? { sky: '#cfd8ff', gain: '#eef2ff', vig: 0.6 } : {}), ...(S.set === 'garage' ? { fogNear: 20, fogFar: 90, shadowExt: 6, az: 75, el: 55, vig: 0.62, sky: f < 626 ? '#8f98d8' : '#ffe6c0', hemi: f < 626 ? 1.05 : 1.55, sunI: f < 626 ? 0.9 : 1.7 } : {}), ...(S.set === 'office' ? { shadowExt: 6, az: 70, el: 55, fogNear: 30, fogFar: 120 } : {}), ...(S.set === 'cut' ? { shadowExt: 7, az: 68, el: 50, fogNear: 30, fogFar: 120, ground: '#5a8ab0' } : {}), ...(S.set === 'track' ? { skyTop: '#2f8fe8', skyHor: '#cfeaff', fog: '#d8ecff', shadowExt: 12 } : {}) });

// ---------- camera ----------
const K = (f, pos, look, fov = 50, roll = 0) => ({ f, pos, look, fov, roll });
const CAMS = {
  hook: [K(0, [1.35, 1.85, 3.5], [0.0, 1.35, 7.2], 60, -8), K(9, [4.2, 1.4, 5.0], [0, 1.45, 3.0], 60, -3), K(16, [4.4, 1.7, 6.8], [0, 1.6, 2.7], 56, 5), K(33, [4.4, 2.0, 8.2], [0, 1.9, 2.2], 54, 2)],
  pillars: [K(34, [-2.6, 0.7, 13.5], [0.2, 4.4, 0], 60, 5), K(66, [-1.8, 1.9, 13.6], [0.5, 2.2, 2.0], 54, -2)],
  pile: [K(67, [4.6, 1.6, 9.0], [0.3, 1.3, 3.2], 52, -5), K(84, [3.8, 2.4, 11.6], [0, 1.4, 4.0], 52, 2), K(109, [2.6, 3.4, 14.2], [-0.3, 1.5, 4.2], 50, -2)],
  racer: [K(110, [401.6, 1.0, 3.6], [399.9, 1.7, -6], 58, -7), K(136, [401.5, 1.9, 6.4], [400.1, 1.65, 0.5], 50, 4)],
  bring: [K(137, [-2.2, 1.3, 13.2], [1.0, 1.7, 5.5], 50, 4), K(178, [-1.2, 1.7, 11.0], [0.6, 1.45, 4.4], 50, -2)],
  pour: [K(179, [0.85, 2.75, 8.7], [-0.02, 1.0, 6.3], 50, -5), K(203, [0.45, 2.55, 8.3], [0, 1.15, 6.2], 48, 2)],
  row: [K(204, [3.6, 1.0, 13.6], [0, 1.7, 4.0], 50, -4), K(250, [2.5, 2.4, 13.4], [-0.35, 1.2, 5.2], 48, 1), K(263, [2.2, 2.4, 12.8], [-0.5, 1.2, 5.6], 47, 2)],
  offic: [K(264, [3.0, 1.0, 17.0], [2.4, 1.6, 9.5], 52, 4), K(312, [1.9, 1.35, 16.0], [1.6, 1.5, 9.2], 52, -1)],
  laugh: [K(313, [3.2, 0.75, 14.4], [2.65, 1.6, 9.2], 50, -5), K(336, [2.7, 0.9, 14.0], [2.62, 1.6, 9.2], 49, 3), K(345, [1.0, 1.3, 12.6], [-0.15, 1.35, 9.4], 42, 0), K(358, [0.5, 1.35, 12.2], [-0.2, 1.4, 9.4], 40, -2)],
  iron: [K(413, [499.6, 1.75, 4.9], [499.7, 1.7, 0.6], 48, -4), K(449, [500.0, 1.9, 5.2], [499.95, 1.7, 0.6], 48, 2)],
  flimsy: [K(450, [501.1, 1.6, 4.3], [500.3, 1.6, 0.7], 47, 4), K(492, [500.7, 1.65, 4.4], [500.2, 1.62, 0.7], 47, 0), K(531, [500.0, 1.85, 5.7], [500.0, 1.8, 0.5], 49, -2)],
  dream: [K(532, [5.4, 1.5, 13.4], [0, 1.2, 9.4], 52, 4), K(556, [5.6, 1.9, 9.8], [0, 1.3, 6.8], 52, -2), K(597, [5.2, 2.2, 7.8], [0, 1.5, 3.2], 52, 3)],
  genius: [K(598, [299.9, 1.5, 5.4], [299.5, 1.75, 0.2], 48, 4), K(639, [299.6, 1.75, 4.6], [299.5, 1.95, 0.2], 48, -2)],
  plan: [K(640, [301.6, 1.6, 5.2], [300.25, 1.75, -0.8], 54, -4), K(681, [300.6, 1.9, 4.4], [300.4, 1.95, -1.2], 54, 1)],
  less: [K(682, [199.0, 1.6, 6.0], [199.9, 1.5, 0], 46, -3), K(737, [200.8, 1.5, 4.9], [200.9, 1.42, 0], 46, 1)],
  more: [K(738, [202.1, 1.4, 4.9], [202.5, 1.42, 0], 46, 3), K(792, [204.9, 1.6, 5.0], [205.0, 1.45, 0], 47, -1), K(808, [197.3, 2.1, 5.2], [203.0, 1.25, -0.3], 57, 0), K(813, [197.4, 2.1, 5.1], [203.0, 1.25, -0.3], 57, 0)],
  hit: [K(814, [5.2, 0.9, 12.0], [0, 1.2, 16.6], 56, -5), K(835, [7.3, 1.2, 11.8], [0, 1.25, 10.1], 54, 2), K(847, [7.1, 1.3, 11.4], [0, 1.3, 9.8], 54, 3)],
  sand: [K(892, [2.6, 0.75, 1.9], [0.0, 1.75, 6.6], 58, 5), K(932, [2.3, 1.1, 1.8], [0.0, 1.7, 5.8], 58, -3)],
  soul: [K(1069, [5.9, 1.5, 7.2], [0, 1.4, 4.2], 55, -4), K(1096, [6.3, 2.1, 7.6], [0, 2.1, 4.2], 56, 1), K(1117, [5.2, 1.7, 7.0], [0, 1.55, 4.7], 52, 0)],
  crowd: [K(1118, [1.2, 2.4, 3.4], [0, 1.6, 12], 54, -4), K(1156, [-0.8, 4.6, 2.2], [0, 0.9, 11.5], 56, 2)],
  thanks: [K(1157, [3.4, 0.9, 13.2], [0.5, 1.15, 6.4], 48, 4), K(1197, [2.3, 1.35, 11.6], [0.35, 1.15, 6.2], 48, -3)],
  end: [K(1198, [0.9, 1.0, 16.6], [0, 1.9, 8.0], 50, 4), K(1226, [0.2, 1.4, 14.6], [0, 1.5, 9.0], 47, 0), K(1241, [0, 1.5, 13.6], [0, 1.5, 9.4], 44, -2)] };
const KICKS = [{ f: 9, a: 0.07 }, { f: 68, a: 0.05 }, { f: 85, a: 0.04 }, { f: 169, a: 0.03 }, { f: 427, a: 0.03 }, { f: 512, a: 0.02 }, { f: 553, a: 0.02 }, { f: 577, a: 0.06 }, ...HITS.map((f) => ({ f, a: 0.028 }))];
const keyed = (A, f) => { if (f <= A[0].f) return { ...A[0] }; if (f >= A[A.length - 1].f) return { ...A[A.length - 1] };
  for (let i = 0; i < A.length - 1; i++) if (f >= A[i].f && f <= A[i + 1].f) { const x = (f - A[i].f) / (A[i + 1].f - A[i].f), t = lerp(x, smooth(x), 0.6), a = A[i], b = A[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll, b.roll, t) }; } };
const FOCUS = { hook: [0, 1.2, 3.5], pillars: [0, 1.5, 3], pile: [0, 1.2, 4], racer: [400, 1, 0], bring: [0.8, 1, 5.4], pour: [0, 1, 6.4], row: [0, 1, 7], offic: [2.5, 1.2, 9.4], laugh: [2.5, 1.2, 9.4], iron: [500, 1.2, 1.1], flimsy: [500, 1.2, 1.1], dream: [0, 1, 6], genius: [299.5, 1.3, 0.2], plan: [300, 1.5, -0.2], less: [201, 1, 0], more: [203, 1, 0], hit: [0, 1, 9.5], burst: [0, 1, 8], sand: [0, 1, 7], step: [0, 1, 5.5], pov: [0, 1, 0], soul: [0, 1.3, 5], crowd: [0, 1, 10], thanks: [0, 0.8, 7], end: [0, 1.2, 9.6] };
export const camAt = (f) => { const S = shotAt(f); let c;
  if (S.id === 'speed') { const z = speedZ(f), u = ramp(f, 359, 412); c = { pos: [lerp(6.0, 3.1, smooth(u)), lerp(0.7, 1.15, u), z - lerp(6.4, 5.4, u)], look: [4.2, 1.05, z - 0.4], fov: 56, roll: lerp(6, -5, u) }; }
  else if (S.id === 'burst') { const n = noseAt(f), u = ramp(f, 848, 891); c = { pos: [lerp(7.6, 7.0, u), lerp(1.2, 1.7, u), n + lerp(2.7, 3.3, u)], look: [0, 1.45, n + 1.35], fov: 54, roll: lerp(-3, 3, u) }; }
  else if (S.id === 'step') { const n = noseAt(f), u = ramp(f, 933, 1018); c = { pos: [lerp(7.7, 6.6, u), lerp(1.7, 1.9, u), n + lerp(3.0, 4.0, u)], look: [0, 1.5, n + lerp(1.3, 1.9, u)], fov: 54, roll: lerp(3, -2, u) }; }
  else if (S.id === 'pov') { const z = povZ(f), u = ramp(f, 1019, 1068), q = 0.25 * Math.sin(f * 0.21) * (1 - u); c = { pos: [q + 0.1, 1.72, z + 0.75], look: [q * 0.5, lerp(1.7, 1.75, u), z - 6], fov: lerp(56, 68, u * u), roll: 2.4 * Math.sin(f * 0.21) }; }
  else c = keyed(CAMS[S.id], f);
  const sh = S.id === 'speed' ? 3 : S.id === 'pov' ? 1 + 3 * ramp(f, 1019, 1068) : 1;
  c.pos = [c.pos[0] + 0.012 * sh * Math.sin(f * 0.13 * sh), c.pos[1] + 0.010 * sh * Math.sin(f * 0.17 * sh + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 9 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 9); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(f >= 9 && f < 12 ? 0.18 * (1 - (f - 9) / 3) : 0, f >= 1064 && f <= 1068 ? 0.22 * (f - 1063) : 0, f >= 1069 && f < 1075 ? 0.7 * (1 - (f - 1069) / 6) : 0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = S.id === 'speed' ? [4.2, 1, speedZ(f)] : S.id === 'pov' ? [0, 1, povZ(f) - 4] : FOCUS[S.id]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.id === 'pov' ? 0 : S.set ? 6 : 5, near: 0.12 }; };

// ---------- cast ----------
const CAST = {
  hero: { outfit: 'racer', top: '#f6f7fb', trim: '#2f6bff', hairStyle: 'hair', hair: '#d3d8e4' }, heroH: { outfit: 'racer', top: '#f6f7fb', trim: '#2f6bff', hat: 'racer', hairStyle: 'hair', hair: '#d3d8e4' },
  rais: { outfit: 'suit', top: '#a8482a', tie: '#ffc814', hat: 'hardhat', hatCol: '#ffffff', moustache: '#5a3a2a' }, muhA: { outfit: 'suit', top: '#3d5a48', tie: '#ff7a2a', hairStyle: 'bald', hair: '#c9a06a', glasses: 'round' }, muhB: { outfit: 'vest', top: '#3a4a7a', hat: 'hardhat', hatCol: '#ff8a1f' },
  d1: { outfit: 'tee', top: '#ffb52e', hairStyle: 'curly', hair: '#4a2a1a' }, d2: { outfit: 'hoodie', top: '#ff6f9c', hairStyle: 'bun', hair: '#d9542e' }, d3: { outfit: 'hoodie', top: '#ff7a2a', hairStyle: 'spiky', hair: '#8a4a24' }, d4: { outfit: 'dress', top: '#2f9be8', hairStyle: 'long', hair: '#e0b04a' }, d5: { outfit: 'tee', top: '#9a5bff', hat: 'beanie', hatCol: '#2fb872' },
  d6: { outfit: 'overalls', top: '#ff5a4a', pants: '#2f55a8', hat: 'straw' }, d7: { outfit: 'school', top: '#8ad8c8', tie: '#ff3b3b', hairStyle: 'hair', hair: '#241a1c', glasses: 'round' }, d8: { outfit: 'dress', top: '#e2452f', hairStyle: 'pigtails', hair: '#2a1c1a' }, d9: { outfit: 'trench', hat: 'fedora', hatCol: '#7a5a3a' }, d10: { outfit: 'hoodie', top: '#18b8b0', hairStyle: 'curly', hair: '#c9682a' }, med: { outfit: 'lab', hairStyle: 'bun', hair: '#3a2a22' },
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
  const S = shotAt(f), out = [], u = ramp(f, S.a, S.b);
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(who.length - 1)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0], y: pos[1] + (pos[0] < 100 ? 0.045 : 0), z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  // driver sitting in a car from carsAt()
  const cars = Object.fromEntries(carsAt(f).map((c) => [c.id, c]));
  const drive = (who, id, opts, dx = 0, s = 0.86) => { const c = cars[id]; if (!c) return; const y = 0.62 - 0.47 * s, cz = 0.42, cr = Math.cos(c.ry || 0), sr = Math.sin(c.ry || 0); A(who, { pose: 'sit', L: 'hold', R: 'hold', ...opts }, [c.x + dx * cr + cz * sr, (c.y || 0) + y, c.z + cz * cr - dx * sr], { cy: SEAT, s, blob: false }); };
  switch (S.id) {
    case 'hook': { const h = f >= 9; globalThis.SPIN = -f * 0.35; drive('d1', 'red', { expr: h ? 'dizzy' : 'panic', ...(h ? { L: 'hang', R: 'hang' } : { L: { a: 'wave', b: 'up', t: osc(0.9) }, R: { a: 'up', b: 'wave', t: osc(0.9) } }), headTilt: h ? tilt(f, 12, 0.5) : tilt(f, 5, 0.8) }); if (h) out[0].key += f; break; }
    case 'pillars': drive('d2', 'blu', { expr: 'panic', headTilt: tilt(f, 6, 0.7), L: f > 50 ? 'up' : 'hold', R: f > 50 ? 'up' : 'hold' }); break;
    case 'pile': { drive('d2', 'blu', { expr: f < 68 ? 'panic' : 'dizzy', headTilt: tilt(f, 9, 0.4), L: 'hang', R: 'hang' }); globalThis.SPIN = -f * 0.35; if (f >= 68) out[out.length - 1].key += f;
      A('d1', { expr: 'sad', L: 'hang', R: 'chin', headTilt: 8 + tilt(f, 3, 0.2) }, [-2.0, 0, 6.6]); A('d7', { expr: f < 86 ? 'shock' : 'panic', L: { a: 'up', b: 'wave', t: osc(0.5) }, R: { a: 'wave', b: 'up', t: osc(0.5) }, headTilt: tilt(f, 6, 0.4) }, [2.7, 0, 6.3]); break; }
    case 'racer': { const c = cars.race; A('heroH', { pose: 'sit', expr: 'grin', L: { a: 'up', b: 'wave', t: osc(0.6) }, R: 'up', headTilt: tilt(f, 6, 0.4) }, [c.x, 0.42 - 0.4, c.z - 0.35], { cy: SEAT, s: 0.86, blob: false }); break; }
    case 'bring': { const c = f < 163; A('hero', { expr: c ? 'smile' : 'proud', ...(c ? { ...mo('Walking', f * 1.6, { arms: false }), L: 'up', R: 'up' } : { L: 'hip', R: f < 170 ? 'point' : 'thumb' }), headTilt: tilt(f, 4, 0.4) }, [c ? carryX(f) : 1.75, 0, c ? carryZ(f) : 5.0]); if (!c) { const t = smooth(ramp(f, 163, 169)); out[out.length - 1].x = lerp(carryX(163), 1.75, t); } break; }
    case 'pour': A('hero', { expr: 'smile', L: 'point', R: 'hold', headTilt: -6 + tilt(f, 4, 0.35), look: -0.5 }, [0.25, 0, 5.6]); break;
    case 'row': A('hero', { expr: f < 236 ? 'smile' : 'proud', ...(f < 250 ? { L: { a: 'point', b: 'wave', t: osc(0.5) }, R: { a: 'wave', b: 'up', t: osc(0.5) } } : { L: 'hip', R: 'thumb' }), look: 0.6, headTilt: tilt(f, 5, 0.3) }, [-1.75, 0.06 * bob(), 7.4]); break;
    case 'offic': case 'laugh': { const L = f >= 313, t = smooth(ramp(f, 264, 296)), w = f < 294;
      [['rais', 2.6, 9.4, 0], ['muhA', 1.75, 9.0, 1], ['muhB', 3.5, 9.0, 2]].forEach(([n, x, z, k]) => { const lg = L || f > 304 + k * 3; A(n, { expr: lg ? 'laugh' : w ? 'bored' : 'sly', ...(w ? mo('Walking', f * 1.5 + k * 11, { noR: k === 0 }) : lg ? mo('Laughing', (f - 300) * 1.6 + k * 40, {}) : { L: 'hip', R: 'hang' }), ...(k === 0 && !w && f < 336 ? { L: 'point' } : {}), ...(k === 0 && w ? { R: 'chin' } : {}), headTilt: lg ? tilt(f, 9, 0.55, k) : tilt(f, 3, 0.3, k), squash: lg ? r1(5 * Math.sin(f * 0.9 + k)) / 200 : 0 }, [x + (1 - t) * 1.4, lg ? 0.05 * bob(k) : 0, z + (1 - t) * 1.2]); });
      A('hero', { expr: f < 304 ? 'neutral' : f < 344 ? 'bored' : 'sly', L: 'hip', R: f < 344 ? 'hang' : 'hip', look: f < 350 ? 0.8 : 0, headTilt: tilt(f, 3, 0.15) }, [-0.45, 0, 9.5]); break; }
    case 'speed': drive('d10', 'spd', { expr: f < 385 ? 'grin' : 'laugh', headTilt: tilt(f, 6, 0.6) }); break;
    case 'iron': case 'flimsy': { const sh = f >= 494 && f < 532, sq = f >= 462 && f < 496; A('rais', { expr: f < 427 ? 'stern' : f < 450 ? 'proud' : sq ? 'sly' : sh ? 'think' : 'smirk', ...(sh ? mo('Shrugging', (f - 494) * 1.3, { legs: false }) : f < 427 ? { L: 'holdUp', R: 'hip' } : sq ? { L: 'hip', R: { a: 'hold', b: 'point', t: osc(0.39) } } : { L: 'point', R: 'hip' }), talk: talk(f, 413, 530), headTilt: tilt(f, 6, 0.28) }, [500.0, 0, 0.15]);
      [['muhA', -1.02, 1], ['muhB', 1.05, 2]].forEach(([n, x, k]) => A(n, { expr: sh ? 'think' : f < 427 ? 'neutral' : f < 434 ? 'shock' : sq ? 'laugh' : 'smirk', ...(sh ? mo('Shrugging', (f - 497 - k * 3) * 1.3, { legs: false }) : { L: 'hip', R: 'hang' }), headTilt: tilt(f, 6, 0.3, k) }, [500 + x, sq ? 0.04 * bob(k) : 0, -0.35])); break; }
    case 'dream': drive('d5', 'nav', { expr: f < 577 ? 'panic' : 'dizzy', ...(f < 577 ? { L: { a: 'wave', b: 'up', t: osc(0.9) }, R: { a: 'up', b: 'wave', t: osc(0.9) } } : {}), headTilt: tilt(f, 8, 0.6) }); if (f >= 577) { globalThis.SPIN = -f * 0.35; out[0].key += f; } break;
    case 'genius': A('hero', { expr: f < 626 ? 'think' : f < 632 ? 'shock' : 'grin', L: f < 626 ? 'hip' : { a: 'wave', b: 'up', t: osc(0.4) }, R: f < 626 ? 'chin' : 'thumb', look: f < 626 ? tilt(f, 0.8, 0.15) : 0, headTilt: tilt(f, 5, 0.2) }, [299.45, f >= 626 ? 0.18 * Math.sin(ramp(f, 626, 636) * Math.PI) : 0, 0.2], { g0: 0 }); break;
    case 'plan': A('hero', { expr: f < 662 ? 'proud' : 'sly', L: 'hip', R: { a: 'point', b: 'wave', t: r1(0.35 + 0.2 * Math.sin(f * 0.3)) }, look: 0.5, headTilt: tilt(f, 5, 0.22) }, [299.3, 0, -0.2]); break;
    case 'less': case 'more': { const X = seg([[682, -0.1], [699, 0], [705, 1.16], [724, 1.16], [738, 2.32], [753, 2.32], [757, 3.48], [771, 3.48], [775, 4.64], [790, 4.64], [794, 5.8], [813, 5.8]], f), pr = propsAt(f).pour; A('hero', { expr: f > 808 ? 'proud' : 'smile', L: pr ? 'point' : 'hold', R: f > 808 ? 'thumb' : 'hold', look: -0.3, headTilt: tilt(f, 5, 0.3) }, [200 + X + 0.14, 0.72, -1.05], { g0: 0.0 }); break; }
    case 'hit': case 'burst': case 'sand': case 'step': drive('d3', 'teal', { expr: f < 860 ? 'panic' : f < 990 ? 'shock' : 'beam', ...(f < 990 ? { L: { a: 'wave', b: 'up', t: osc(0.7) }, R: { a: 'up', b: 'wave', t: osc(0.7) } } : { L: 'up', R: 'up' }), headTilt: tilt(f, 6, 0.5) }); break;
    case 'soul': { const h = f < 1098 ? smooth(ramp(f, 1072, 1098)) : 1 - Math.pow(ramp(f, 1101, 1109), 2), gh = f < 1109; drive('d3', 'teal', { expr: gh ? (f < 1080 ? 'shock' : 'nervous') : 'beam', ...(gh ? { L: 'hang', R: 'hang' } : { L: 'up', R: 'up' }), look: gh ? 0.2 : 0, headTilt: tilt(f, 5, 0.3) }); const c = cars.teal; if (gh && f > 1072) A('d3', { pose: 'sit', expr: f < 1099 ? 'sad' : 'shock', L: f < 1099 ? { a: 'wave', b: 'hang', t: osc(0.3) } : 'up', R: f < 1099 ? { a: 'hang', b: 'wave', t: osc(0.3) } : 'up', over: ['halo', 0, -150, 1], headTilt: tilt(f, 6, 0.2) }, [c.x + 0.25 * Math.sin(f * 0.15) * h, 0.22 + 1.75 * h, c.z + 0.35], { cy: SEAT, s: 0.86, blob: false, shadow: false, tint: '#a9d8ff', alpha: 0.72, order: 6 }); break; }
    case 'crowd': [['d1', -1.9, 11], ['d2', -0.7, 11.6], ['d4', 0.55, 11.1], ['d6', 1.8, 11.6], ['d8', -2.9, 13.6], ['d9', -1.4, 14.3], ['d10', 0, 14.0], ['d5', 1.3, 14.5], ['d7', 2.8, 13.8], ['med', -2.2, 17.4], ['d3', -0.6, 17.2], ['d2', 0.9, 17.6], ['d6', 2.3, 17.2]].forEach(([w, x, z], k) => A(w, { expr: k % 3 ? 'laugh' : 'beam', ...(k % 2 ? mo('Cheering', f * 1.2 + k * 17) : flap(f, k)), headTilt: tilt(f, 6, 0.4, k) }, [x, 0.2 * bob(k * 1.7), z])); break;
    case 'thanks': { drive('d4', 'red', { expr: 'beam', L: 'up', R: { a: 'wave', b: 'up', t: osc(0.5) }, headTilt: tilt(f, 6, 0.4) }); A('hero', { expr: f < 1180 ? 'bliss' : 'proud', L: { a: 'hold', b: 'point', t: osc(0.4) }, R: 'hip', headTilt: tilt(f, 6, 0.25) }, [1.05, 0, 6.3]); break; }
    case 'end': { A('hero', { expr: f < 1224 ? 'grin' : 'wink', L: 'hip', R: f < 1222 ? { a: 'wave', b: 'up', t: osc(0.45) } : 'thumb', headTilt: tilt(f, 5, 0.25) }, [0, 0, 9.9]); [['d1', -1.15, 8.7], ['d2', 1.15, 8.7], ['rais', -2.2, 8.0], ['d3', 2.2, 8.0], ['muhA', -1.55, 6.9], ['d8', 1.6, 6.9]].forEach(([w, x, z], k) => A(w, { expr: w === 'rais' ? 'nervous' : k % 2 ? 'laugh' : 'beam', ...(w === 'rais' || w === 'muhA' ? mo('Standing_Clap', f * 1.3 + k * 9) : flap(f, k)), headTilt: tilt(f, 6, 0.4, k) }, [x, w === 'rais' ? 0 : 0.14 * bob(k), z])); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  // confetti pop: chunky coloured pieces that fly out and fall (thin rays turn into black needles under the ink outline)
  const conf = (a, x, y, z, s, n) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n), e = 1 - (1 - t) ** 3, k = Math.min(1, t * 6) * Math.min(1, (1 - t) * 4); out.push(FX('c' + a + '_' + t, (p) => { const g = p.g; g.translate(300, 700); for (let i = 0; i < 26; i++) { const b = i * 2.4, r = (110 + 190 * ((i * 7) % 10) / 10) * e, w = 17 * k, h = 11 * k; g.save(); g.translate(r * Math.cos(b), r * Math.sin(b) * 0.9 + 170 * t * t); g.rotate(i + t * 7); g.fillStyle = ['#ff3b3b', '#2f8bff', '#ffc814', '#2fb872', '#ff6fae'][i % 5]; g.strokeStyle = '#241f30'; g.lineWidth = 3; g.beginPath(); if (i % 3) g.rect(-w, -h, 2 * w, 2 * h); else g.arc(0, 0, 1.05 * h, 0, 7); g.fill(); g.stroke(); g.restore(); } }, [x, y, z], s)); };
  if (S.id === 'hook') { burst(9, 0.35, 0.3, 1.9, 2.0, 9); for (const [x, z] of [[-1.2, 2.6], [1.3, 2.7]]) puff(10, x, z, 1.1, 18, 0.1); }
  if (S.id === 'pile') { burst(68, 1.2, 0.3, 2.2, 1.6, 9); puff(69, 1.9, 3, 1, 16); burst(85, -0.4, 0.3, 5.0, 1.4, 9); puff(86, -1.3, 5.4, 1, 16); }
  if (S.id === 'bring') { puff(169, 0.15, 4.3, 0.8, 14); puff(170, 1.05, 4.3, 0.8, 14); }
  if (S.id === 'row') BAR.forEach(([x, z], i) => puff(dropT(i), x, z + 0.55, 0.6, 11));
  if (S.id === 'speed') for (let i = 0; i < 12; i++) { const a = 361 + i * 4; puff(a, 4.2 + (i % 2 ? 0.9 : -0.9), speedZ(a) + 2.6, 0.8, 12); }
  if (S.id === 'iron') { for (const x of [498.95, 500.05]) puff(427, x, 1.7, 0.55, 14, 0.95); }
  if (S.id === 'flimsy') { for (const x of [500.1, 501.05]) puff(512, x, 1.7, 0.5, 14, 0.95); }
  if (S.id === 'dream') { burst(577, 0.35, 0.3, 1.9, 2.0, 9); }
  if (S.id === 'burst' || S.id === 'hit' || S.id === 'sand' || S.id === 'step') HITS.forEach((h, r) => burst(h, 0.2, 0.2, ROWZ[r] + 0.6, 1.1, 7));
  if (S.id === 'crowd' || S.id === 'end') for (let i = 0; i < 6; i++) conf(S.a + 3 + i * 5, [-2, 2.2, 0, -2.6, 1.4, 2.8][i], 2.6 + (i % 3) * 0.5, S.id === 'end' ? 7 : 12, 1.1, 20);
  return out; };
