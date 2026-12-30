// A big cartoon bare foot (heel at x=-1.2, toes at +x, sole at y=0) in one smooth skin: leg rings, a fan around the ankle, then rings forward.
export function buildFoot({ THREE, kit, sk, toon }, par, opts = {}) {
  const { add, col, G } = kit, cl = sk.cl, skin = toon({ color: opts.skin || '#ffc795', side: THREE.DoubleSide }), g = G(0, 0, 0, par);
  const lerp = (a, b, t) => a + (b - a) * t, pv = [-.38, 1.02];
  const rings = []; const LEG = opts.leg ?? 2.2; // each ring: front point, back point, half width
  for (let i = 0; i < 8; i++) { const k = 1 - i / 8, y = pv[1] + LEG * k; rings.push([[pv[0] + .1 * k, y], [pv[0] - .62 - .16 * k, y], .31 + .1 * k]); }
  for (let i = 0; i <= 12; i++) { const a = i / 12, th = a * Math.PI / 2, R = .62 + (1.02 - .62) * a ** 1.5 + .36 * Math.sin(th * 2) ** 1.6; rings.push([[pv[0], pv[1]], [pv[0] - Math.cos(th) * R, pv[1] - Math.sin(th) * R], .31 + .05 * Math.sin(th * 2)]); }
  for (let i = 1; i <= 14; i++) { const a = i / 14, x = pv[0] + a * 1.38; rings.push([[x, lerp(1.02, .32, a ** .8) - .05 * Math.sin(a * 3.1)], [x, .12 * Math.sin(a * Math.PI) ** 2 * .6], .31 + .16 * Math.sin(a * 1.9)]); }
  rings.push([[1.1, .22], [1.1, .05], .34]); rings.push([[1.12, .15], [1.12, .12], .05]);
  const n = rings.length - 1; add(sk.grid((u, v) => { const [f, b, w] = rings[Math.round(u * n)], a = v * 6.2832, c = Math.cos(a), s = Math.sin(a), k = Math.sign(c) * Math.abs(c) ** .9; return [(f[0] + b[0]) / 2 + (f[0] - b[0]) / 2 * k, (f[1] + b[1]) / 2 + (f[1] - b[1]) / 2 * k, s * w]; }, n, 40, true), skin, 0, 0, 0, g);
  const nails = []; const nailM = col('#ffe9e2'); [[.31, .165, 1.16], [.085, .115, 1.17], [-.085, .105, 1.12], [-.24, .098, 1.05], [-.37, .09, .95]].forEach(([z, r, x], i) => { const t = add(new THREE.SphereGeometry(r, 26, 18), skin, x, r * .96, z, g); t.scale.set(1.35, .95, .92); const q = add(new THREE.SphereGeometry(r * .66, 20, 14), i ? nailM : nailM.clone(), x + r * .8, r * 1.6, z, g, false); q.scale.set(1.0, .5, 1.05); q.rotation.z = -.72; nails.push(q); });
  g.userData = { nails, skin }; return g;
}
