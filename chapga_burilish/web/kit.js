// small building kit: ink-outlined toon primitives shared by every set
export function buildKit({ THREE, P, scene, toon }) {
  const tex = (c, x = 1, y = 1) => P.tex(c, x, y);
  const add = (geo, mat, x = 0, y = 0, z = 0, par = scene, cast = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; par.add(m); return m; };
  const memo = new Map(), once = (k, fn) => { if (!memo.has(k)) memo.set(k, fn()); return memo.get(k); };
  const box = (w, h, d) => once(`b${w},${h},${d}`, () => new THREE.BoxGeometry(w, h, d)), cyl = (a, b, h, n = 28) => once(`c${a},${b},${h},${n}`, () => new THREE.CylinderGeometry(a, b, h, n));
  const sph = (r, a = 20, b = 14) => once(`s${r},${a},${b}`, () => new THREE.SphereGeometry(r, a, b)), plane = (w, h) => once(`p${w},${h}`, () => new THREE.PlaneGeometry(w, h));
  const col = (c, o) => (o ? toon({ color: c, ...o }) : once('m' + c, () => toon({ color: c }))), glow = (c) => once('g' + c, () => new THREE.MeshBasicMaterial({ color: c }));
  const G = (x = 0, y = 0, z = 0, par = scene) => { const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g; };
  // rounded box
  const rbox = (w, h, d, r = 0.1) => once(`r${w},${h},${d},${r}`, () => { const g = new THREE.BoxGeometry(w, h, d, 10, 10, 10), p = g.attributes.position, n = g.attributes.normal, v = new THREE.Vector3(), c = new THREE.Vector3();
    // snap the outer grid lines onto the rounding zone so edges stay smooth
    const snap = (x, s) => { const k = Math.round((x / s + 0.5) * 10), t = [0, 0.13, 0.5, 1][Math.min(k, 10 - k)] ?? null, a = -s / 2; if (t !== null) return k <= 5 ? a + t * r : -a - t * r; return a + r + (s - 2 * r) * (k - 3) / 4; };
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); v.set(snap(v.x, w), snap(v.y, h), snap(v.z, d));
      c.set(THREE.MathUtils.clamp(v.x, -w / 2 + r, w / 2 - r), THREE.MathUtils.clamp(v.y, -h / 2 + r, h / 2 - r), THREE.MathUtils.clamp(v.z, -d / 2 + r, d / 2 - r));
      const q = v.clone().sub(c); if (q.lengthSq() < 1e-9) q.fromBufferAttribute(n, i); q.normalize(); v.copy(c).addScaledVector(q, r); p.setXYZ(i, v.x, v.y, v.z); n.setXYZ(i, q.x, q.y, q.z); } return g; });
  const lin = (g, x0, y0, x1, y1, st) => { const l = g.createLinearGradient(x0, y0, x1, y1); st.forEach(([t, c]) => l.addColorStop(t, c)); return l; };
  return { add, box, cyl, sph, plane, col, glow, G, rbox, tex, lin };
}
