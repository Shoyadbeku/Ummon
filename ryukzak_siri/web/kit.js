// Shared building blocks for the cartoon world (no set dressing here)
import { toCreasedNormals } from './lib/jsm/BufferGeometryUtils.js';
export function makeKit({ THREE, P, scene, toon, cv }) {
  const tex = (c, x = 1, y = 1) => P.tex(c, x, y);
  const add = (geo, mat, x = 0, y = 0, z = 0, par = scene, cast = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; par.add(m); return m; };
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), cyl = (a, b, h, n = 28) => new THREE.CylinderGeometry(a, b, h, n), sph = (r, a = 24, b = 16) => new THREE.SphereGeometry(r, a, b), tor = (r, t, a = 6.2832, n = 36) => new THREE.TorusGeometry(r, t, 12, n, a);
  const memo = {}; const col = (c, o) => (o ? toon({ color: c, ...o }) : memo[c] || (memo[c] = toon({ color: c }))), glow = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, ...o });
  const G = (x = 0, y = 0, z = 0, par = scene) => { const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g; };
  const rbox = (w, h, d, r = 0.1, puff = 0, n = 10) => { const g = new THREE.BoxGeometry(w, h, d, n, n, n), p = g.attributes.position, nn = g.attributes.normal, v = new THREE.Vector3(), c = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const u = v.x / w * 2, s = v.z / d * 2;
      // snap the inner grid to the rounded zone so corners stay smooth
      c.set(THREE.MathUtils.clamp(v.x, -w / 2 + r, w / 2 - r), THREE.MathUtils.clamp(v.y, -h / 2 + r, h / 2 - r), THREE.MathUtils.clamp(v.z, -d / 2 + r, d / 2 - r));
      const q = v.clone().sub(c); if (q.lengthSq() < 1e-9) q.fromBufferAttribute(nn, i); q.normalize(); v.copy(c).addScaledVector(q, r); v.y += puff * (1 - u * u) * (1 - s * s) * (v.y > 0 ? 1 : 0);
      p.setXYZ(i, v.x, v.y, v.z); nn.setXYZ(i, q.x, q.y, q.z); } return g; };
  // rounded-rectangle profile: rt = top corner radius, rb = bottom corner radius; origin at the bottom centre
  const profile = (w, h, rt, rb) => { const s = new THREE.Shape(), x = w / 2; s.moveTo(-x + rb, 0); s.lineTo(x - rb, 0); s.quadraticCurveTo(x, 0, x, rb); s.lineTo(x, h - rt); s.bezierCurveTo(x, h - rt * 0.4, x - rt * 0.4, h, x - rt, h); s.lineTo(-x + rt, h); s.bezierCurveTo(-x + rt * 0.4, h, -x, h - rt * 0.4, -x, h - rt); s.lineTo(-x, rb); s.quadraticCurveTo(-x, 0, -x + rb, 0); return s; };
  const extrude = (shape, depth, bev, seg = 5, cs = 14) => { const g = toCreasedNormals(new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: bev > 0, bevelThickness: bev, bevelSize: bev, bevelOffset: -bev, bevelSegments: seg, curveSegments: cs }), 0.7); g.translate(0, 0, -depth / 2); return g; };
  const tube = (pts, r, n = 40, closed = false) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), closed), n, r, 10, closed);
  const lin = (g, x0, y0, x1, y1, st) => { const l = g.createLinearGradient(x0, y0, x1, y1); st.forEach(([t, c]) => l.addColorStop(t, c)); return l; };
  const canvas = (w, h, fn) => { const [c, g] = cv(w, h); fn(g, P.rng(w + h * 3)); return c; };
  const tm = (c, x = 1, y = 1, o = {}) => toon({ map: tex(c, x, y), ...o });
  const noInk = (m) => { m.userData.ndSkip = true; m.castShadow = false; m.receiveShadow = false; return m; };
  return { add, box, cyl, sph, tor, col, glow, G, rbox, profile, extrude, tube, tex, lin, canvas, tm, noInk, steel: toon({ color: '#aab6c8' }) };
}
