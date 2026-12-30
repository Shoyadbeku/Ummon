// A parametric cartoon sneaker, 3 m long: toe at +x, sole at y=0. Pure maths first (used by the cameras too), meshes below.
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const herm = (K) => (x) => { if (x <= K[0][0]) return K[0][1]; const n = K.length - 1; if (x >= K[n][0]) return K[n][1]; let i = 0; while (x > K[i + 1][0]) i++;
  const sl = (k) => (k <= 0 || k >= n ? 0 : (K[k + 1][1] - K[k - 1][1]) / (K[k + 1][0] - K[k - 1][0])), h = K[i + 1][0] - K[i][0], t = (x - K[i][0]) / h, t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * K[i][1] + (t3 - 2 * t2 + t) * h * sl(i) + (3 * t2 - 2 * t3) * K[i + 1][1] + (t3 - t2) * h * sl(i + 1); };
const wB = herm([[0, .47], [.3, .43], [.45, .45], [.7, .57], [.86, .53], [1, .44]]);
export const halfW = (t) => wB(t) * (t < .16 ? Math.sqrt(cl(1 - ((.16 - t) / .16) ** 2)) : t > .76 ? Math.sqrt(cl(1 - ((t - .76) / .24) ** 2)) : 1);
const spring = (t) => .2 * cl((t - .72) / .28) ** 2 + .05 * cl((.12 - t) / .12) ** 2;
export const soleTop = herm([[0, .44], [.3, .4], [.6, .31], [1, .3]]);
export const topY = herm([[0, 1.42], [.05, 1.43], [.17, 1.2], [.27, 1.26], [.34, 1.36], [.42, 1.24], [.55, 1.03], [.7, .82], [.84, .72], [.94, .62], [1, .44]]);
const gK = herm([[0, .4], [.22, .36], [.33, .24], [.42, .17], [.58, .13], [.66, .1], [.7, 0]]);
export const gap = (t) => (t >= .7 ? 0 : Math.min(halfW(t) * .8, t > .62 ? .115 * Math.sqrt(cl((.7 - t) / .08)) : gK(t)));
const X = (t) => -1.5 + 3 * t;
/** point on the upper: t along the shoe (0 heel, 1 toe), s 0 at the sole .. 1 at the opening edge, d = side (+1/-1), o = push out */
export const up = (t, s, d, o = 0) => { const W = halfW(t) * .96, g = gap(t), y0 = soleTop(t) + spring(t) - .05, y1 = topY(t) + spring(t) * .6, a = s * Math.PI / 2;
  return [X(t), y0 + (y1 - y0) * Math.sin(a) ** .92 + o * Math.sin(a) * .8, d * (g + (W - g) * Math.cos(a) ** .8 + o * Math.cos(a * .8))]; };
export const XS = .6;
export const EYE_T = [.645, .585, .525, .465, .405], XT = .322; // five ordinary eyelets, then the extra one
export const eye = (i, d, o = .02) => (i === 5 ? up(XT, XS, d, o) : up(EYE_T[i], .74, d, o));
export const tongueP = (t) => [X(t), topY(t) + spring(t) * .6 - .02 + cl((.4 - t) / .14) ** 1.5 * .42, 0];

export function shoeKit({ THREE, P, toon, cv, kit }) {
  const { add, col, G, tex } = kit, V = (a) => new THREE.Vector3(...a), DS = THREE.DoubleSide;
  const grid = (fn, nu, nv, wrap = false) => { const pos = [], uv = [], id = [], m = wrap ? nv : nv + 1; for (let i = 0; i <= nu; i++) for (let j = 0; j < m; j++) { const p = fn(i / nu, j / nv); pos.push(p[0], p[1], p[2]); uv.push((p[0] + 1.5) / 3, p[1] / 1.6); }
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * m + j, b = i * m + (j + 1) % m, c = a + m, d = b + m; id.push(a, c, b, b, c, d); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(id); g.computeVertexNormals(); return g; };
  const tm = (u) => .5 - .5 * Math.cos(Math.PI * u);
  const tube = (pts, r = .04, n = 60, seg = 10) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(V), false, 'centripetal'), n, r, seg);
  // sole: rings around the outline
  const ringSole = (rows) => (hi) => { const N = hi ? 96 : 36, g = grid((u, v) => { const [k, y, cap] = rows[Math.min(rows.length - 1, Math.round(u * (rows.length - 1)))], a = v * 2 * Math.PI, t = .5 + .5 * Math.cos(a), d = Math.sin(a) >= 0 ? 1 : -1; const w = halfW(t) * k * (cap ?? 1); return [X(.5 + (t - .5) * (1 + (k - 1) * .3) * (cap ? .97 : 1)), (typeof y === 'function' ? y(t) : y) + spring(t), d * w]; }, rows.length - 1, N, true); return g; };
  const outG = ringSole([[.001, 0], [.9, 0], [1.0, .012], [1.03, .05], [1.03, .1], [1.0, .11]]), S = (k) => (t) => .1 + (soleTop(t) - .1) * k;
  const midG = ringSole([[1.0, S(0)], [1.06, S(.12)], [1.09, S(.35)], [1.07, S(.65)], [1.08, S(.88)], [1.03, S(1)], [.9, S(1.01), .9], [.4, S(1.0), .3]]);
  const sideG = (d, o = 0) => (hi) => grid((u, v) => { const p = up(tm(u), v, d, o); if (o < 0) p[1] = Math.min(p[1], up(tm(u), 1, d)[1] - .01); return p; }, hi ? 110 : 40, hi ? 22 : 9);
  const tongueG = (hi) => grid((u, v) => { const t = .7 - .46 * u, c = tongueP(t), e = tongueP(t - .01), q = Math.atan2(e[1] - c[1], e[0] - c[0]), a = v * 6.2832, w = (.1 + .15 * cl(u * 1.6)) * Math.min(1, Math.sqrt(cl((1.0 - u) / .1)) + .02), th = .05 * Math.min(1, cl((1 - u) / .05) + .1); const h = Math.sin(a) * th - .05 * Math.cos(a) ** 2; return [c[0] + Math.sin(q) * h, c[1] - Math.cos(q) * h * 1 , Math.cos(a) * w]; }, hi ? 60 : 24, hi ? 24 : 12, true);
  const rimPts = (() => { const o = []; for (let i = 0; i <= 44; i++) o.push(up(.7 * (1 - tm(i / 44 * .5) * 2), 1, 1)); for (let i = 1; i <= 44; i++) o.push(up(.7 * (tm(i / 44 * .5 + .5) * 2 - 1), 1, -1)); return o; })();
  const rimG = (hi) => tube(rimPts, .05, hi ? 200 : 60, hi ? 12 : 6);
  const inG = (hi) => grid((u, v) => { const a = v * 6.2832, t = .5 + .5 * Math.cos(a); return [X(.03 + t * .9), soleTop(t) + .03 + spring(t), Math.sin(a) * halfW(.03 + t * .9) * .85 / Math.max(.001, Math.abs(Math.sin(a))) * u]; }, 4, hi ? 60 : 24, true);
  const cache = {}, geo = (k, f, hi) => (cache[k + hi] ??= f(hi));
  // painted panels, side projection: 1600 x 853 px over 3 m x 1.6 m
  const paint = (c) => { const [cc, g] = cv(1600, 853), px = (t) => t * 1600, py = (y) => 853 - y / 1.6 * 853, INK = '#2a1a20'; g.fillStyle = c.main; g.fillRect(0, 0, 1600, 853);
    const curve = (a) => { g.beginPath(); a.forEach(([t, y], i) => (i ? g.lineTo(px(t), py(y)) : g.moveTo(px(t), py(y)))); }, seq = (a, b, n, f) => Array.from({ length: n + 1 }, (_, i) => { const t = a + (b - a) * i / n; return [t, f(t)]; });
    const pan = (pts, fill, st = true) => { curve(pts); g.closePath(); g.fillStyle = fill; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); if (st) { g.save(); g.clip(); curve(pts); g.closePath(); g.setLineDash([16, 11]); g.lineWidth = 30; g.strokeStyle = 'rgba(0,0,0,0)'; g.stroke(); g.restore(); g.setLineDash([]); } };
    const stitch = (pts) => { curve(pts); g.setLineDash([15, 11]); g.lineWidth = 4.5; g.strokeStyle = c.stitch || '#fff3d0'; g.stroke(); g.setLineDash([]); };
    g.fillStyle = 'rgba(0,0,0,.16)'; for (let t = .72; t < .9; t += .017) for (let y = .5; y < .95; y += .05) { g.beginPath(); g.arc(px(t), py(y), 5, 0, 7); g.fill(); }
    pan([...seq(.7, 1.02, 16, (t) => .62 - .02 * Math.sin((t - .7) * 9)), [1.02, 0], [.62, 0], [.655, .45]], c.accent); stitch(seq(.71, 1, 14, () => .575));
    pan([[-.02, 0], ...seq(0, .2, 10, (t) => 1.05 - t * 1.2), [.27, .55], [.29, 0]], c.accent); stitch([[0, 1.0], [.18, .78], [.25, .54], [.27, .3]]);
    pan([...seq(.3, .7, 30, (t) => topY(t) - .27), ...seq(0, .4, 30, (t) => topY(.7 - t) + .3)], c.dark, false); stitch(seq(.31, .7, 26, (t) => topY(t) - .24));
    pan([[.33, .92], [.47, .66], [.41, .62], [.56, .33], [.37, .56], [.43, .61]], c.logo, false);
    pan([[.27, .8], [.41, .5], [.35, .47], [.46, .28], [.3, .43], [.36, .47]], c.logo, false); return tex(cc); };
  const HERO = { main: '#f23a2c', accent: '#ffc928', dark: '#2b3f9a', logo: '#ffffff', lace: '#ffffff', sole: '#fffaf0', out: '#2b3f9a', lin: '#27336f', rim: '#ffc928' };
  const mats = {}, mat = (c) => (mats[c.main + c.accent] ??= { side: toon({ map: paint(c), side: DS }), lin: toon({ color: c.lin || '#3a3560', side: DS }), sole: toon({ color: c.sole || '#fffaf0', side: DS }), out: toon({ color: c.out || c.dark, side: DS }), rim: col(c.rim || c.accent), ton: toon({ color: c.main, side: DS }), lace: col(c.lace || '#fff'), ring: col('#e8edf6'), gold: col('#ffd21f', { emissive: '#5a3a00' }), hole: new THREE.MeshBasicMaterial({ color: '#160d18' }) });
  const torG = new THREE.TorusGeometry(.055, .02, 10, 24), torX = new THREE.TorusGeometry(.07, .027, 12, 30), disc = new THREE.CircleGeometry(.056, 22), disX = new THREE.CircleGeometry(.07, 26);
  const nrm = (i, d) => { const t = i === 5 ? XT : EYE_T[i], s = i === 5 ? XS : .74, a = V(up(t + .02, s, d)).sub(V(up(t - .02, s, d))), b = V(up(t, s + .04, d)).sub(V(up(t, s - .04, d))); return a.cross(b).normalize().multiplyScalar(d); };
  const NR = {}; for (const d of [-1, 1]) for (let i = 0; i < 6; i++) { const n = nrm(i, d); if (n.y < 0) n.multiplyScalar(-1); NR[i + '' + d] = n; }
  const crossLace = (a, b, d, h) => { const A = eye(a, d, .0), B = eye(b, -d, .0), tm_ = (EYE_T[a] + EYE_T[b]) / 2, m = tongueP(tm_), q = (k) => [A[0] + (B[0] - A[0]) * k, m[1] + .1 + h, A[2] + (B[2] - A[2]) * k]; const na = NR[a + '' + d], nb = NR[b + '' + -d]; return tube([A, [A[0] + na.x * .06, A[1] + na.y * .07, A[2] + na.z * .05], q(.5), [B[0] + nb.x * .06, B[1] + nb.y * .07, B[2] + nb.z * .05], B], .036, 26, 8); };
  const lG = {}, laces = () => (lG.a ??= [crossLace(0, 0, 1, 0), ...[0, 1, 2, 3].flatMap((i) => [crossLace(i, i + 1, 1, .012), crossLace(i, i + 1, -1, .05)])]);
  const bowG = () => (lG.b ??= (() => { const c = tongueP(.4), k = [c[0], c[1] + .16, 0], o = []; for (const d of [-1, 1]) { const e = eye(4, d, 0); o.push(tube([e, [e[0], e[1] + .1, e[2] * .8], k], .036, 20, 8)); o.push(tube([k, [k[0] + .02, k[1] + .2, d * .22], [k[0] + .1, k[1] + .17, d * .47], [k[0] + .16, k[1] - .02, d * .5], [k[0] + .1, k[1] + .0, d * .25], k], .036, 40, 8)); o.push(tube([k, [k[0] + .16, k[1] + .08, d * .14], [k[0] + .34, k[1] - .02, d * .3], [k[0] + .46, k[1] - .28, d * .42]], .034, 26, 8)); } return o; })());
  /** opts: c colours, hi detail, lace: true/false, bow, half (only the far side: cut-away), extra (show the sixth hole) */
  const shoe = (par, x, y, z, s, o = {}) => { const c = { ...HERO, ...(o.c || {}) }, hi = !!o.hi, m = mat(c), g = G(x, y, z, par); g.scale.setScalar(s); const cast = o.cast ?? true;
    add(geo('out', outG, hi), m.out, 0, 0, 0, g, cast); add(geo('mid', midG, hi), m.sole, 0, 0, 0, g, cast);
    for (const d of o.half ? [-1] : [-1, 1]) { add(geo('s' + d, sideG(d), hi), m.side, 0, 0, 0, g, cast); add(geo('l' + d, sideG(d, -.05), hi), m.lin, 0, 0, 0, g, false); }
    if (!o.half) { add(geo('rim', rimG, hi), m.rim, 0, 0, 0, g, false); add(geo('ton', tongueG, hi), m.ton, 0, 0, 0, g, cast); add(geo('in', inG, hi), m.lin, 0, 0, 0, g, false); }
    const rings = []; if (hi || o.eyes) for (const d of o.half ? [-1] : [-1, 1]) for (let i = 0; i < (o.extra === false ? 5 : 6); i++) { const e = G(0, 0, 0, g), p = eye(i, d, .012); e.position.set(...p); e.quaternion.setFromUnitVectors(V([0, 0, 1]), NR[i + '' + d]); add(i === 5 ? torX : torG, i === 5 ? m.gold : m.ring, 0, 0, 0, e, false); add(i === 5 ? disX : disc, m.hole, 0, 0, .004, e, false); e.userData = { i, d }; rings.push(e); }
    const L = G(0, 0, 0, g), Bw = G(0, 0, 0, g); if (!o.half && o.lace !== false) { laces().forEach((q) => add(q, m.lace, 0, 0, 0, L, false)); if (o.bow !== false) bowG().forEach((q) => add(q, m.lace, 0, 0, 0, Bw, false)); if (o.bow !== false) add(new THREE.SphereGeometry(.065, 14, 10), m.lace, tongueP(.4)[0], tongueP(.4)[1] + .16, 0, Bw, false); }
    if (hi) for (let i = 0; i < 11; i++) { const t = .09 + i * .082, q = add(new THREE.BoxGeometry(.13, .05, halfW(t) * 1.5), m.rim, X(t), spring(t) + .005, 0, g, false); q.rotation.z = Math.atan2(spring(t + .02) - spring(t - .02), .12); }
    if (hi) for (const d of [-1, 1]) for (let i = 0; i < 3; i++) { const t = .07 + i * .085, q = add(new THREE.SphereGeometry(.05, 14, 10), m.rim, X(t), .28 - i * .006, d * halfW(t) * 1.07, g, false); q.scale.set(1.5, .8, .5); }
    g.userData = { rings, laces: L, bow: Bw, m }; return g; };
  return { shoe, tube, grid, NR, V, cl };
}
