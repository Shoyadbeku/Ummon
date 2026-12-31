// shared primitives (ink-outlined cartoon look)
export function buildKit({ THREE, P, scene, toon }) {
  const add = (geo, mat, x = 0, y = 0, z = 0, par = scene, cast = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; par.add(m); return m; };
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), cyl = (a, b, h, n = 28) => new THREE.CylinderGeometry(a, b, h, n), sph = (r, a = 22, b = 16) => new THREE.SphereGeometry(r, a, b);
  const col = (c, o = {}) => toon({ color: c, ...o }), glow = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, ...o });
  const G = (x = 0, y = 0, z = 0, par = scene) => { const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g; };
  const rbox = (w, h, d, r = 0.1) => { const g = new THREE.BoxGeometry(w, h, d, 8, 8, 8), p = g.attributes.position, n = g.attributes.normal, v = new THREE.Vector3(), c = new THREE.Vector3(), K = THREE.MathUtils.clamp;
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); c.set(K(v.x, -w / 2 + r, w / 2 - r), K(v.y, -h / 2 + r, h / 2 - r), K(v.z, -d / 2 + r, d / 2 - r)); const q = v.clone().sub(c); if (q.lengthSq() < 1e-9) q.fromBufferAttribute(n, i); q.normalize(); v.copy(c).addScaledVector(q, r); p.setXYZ(i, v.x, v.y, v.z); n.setXYZ(i, q.x, q.y, q.z); } return g; };
  const lin = (g, x0, y0, x1, y1, st) => { const l = g.createLinearGradient(x0, y0, x1, y1); st.forEach(([t, c]) => l.addColorStop(t, c)); return l; };
  return { add, box, cyl, sph, col, glow, G, rbox, lin, tex: P.tex };
}
