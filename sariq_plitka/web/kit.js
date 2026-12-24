// small modelling kit shared by all sets (ink-outlined toon primitives)
export function buildKit({ THREE, P, scene, toon }) {
  const tex = (c, x = 1, y = 1) => P.tex(c, x, y);
  const add = (geo, mat, x = 0, y = 0, z = 0, par = scene, cast = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; par.add(m); return m; };
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), cyl = (a, b, h, n = 24) => new THREE.CylinderGeometry(a, b, h, n), sph = (r, a = 20, b = 14) => new THREE.SphereGeometry(r, a, b);
  const cc = {}, col = (c, o) => (o ? toon({ color: c, ...o }) : (cc[c] ||= toon({ color: c }))), glow = (c) => new THREE.MeshBasicMaterial({ color: c });
  const G = (x = 0, y = 0, z = 0, par = scene) => { const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g; };
  const rbox = (w, h, d, r = 0.1, n = 8) => { const g = new THREE.BoxGeometry(w, h, d, n, n, n), p = g.attributes.position, nn = g.attributes.normal, v = new THREE.Vector3(), c = new THREE.Vector3(), cl = THREE.MathUtils.clamp;
    // pull the inner grid lines onto the bevel so the corners stay round with few segments
    const snap = (t, L) => { const h = L / 2, k = Math.abs(t) / h; return Math.sign(t) * (k > 0.99 ? h : k > 0.7 ? h - r * 0.3 : k > 0.4 ? h - r : Math.abs(t) * 0.5); };
    for (let i = 0; i < p.count; i++) { v.set(snap(p.getX(i), w), snap(p.getY(i), h), snap(p.getZ(i), d)); c.set(cl(v.x, -w / 2 + r, w / 2 - r), cl(v.y, -h / 2 + r, h / 2 - r), cl(v.z, -d / 2 + r, d / 2 - r));
      const q = v.clone().sub(c); if (q.lengthSq() < 1e-9) q.fromBufferAttribute(nn, i); q.normalize(); v.copy(c).addScaledVector(q, r); p.setXYZ(i, v.x, v.y, v.z); nn.setXYZ(i, q.x, q.y, q.z); } return g; };
  const lin = (g, x0, y0, x1, y1, st) => { const l = g.createLinearGradient(x0, y0, x1, y1); st.forEach(([t, c]) => l.addColorStop(t, c)); return l; };
  const rod = (par, mat, a, b, r = 0.03) => { const A = new THREE.Vector3(...a), D = new THREE.Vector3(...b).sub(A), m = add(cyl(r, r, 1, 12), mat, 0, 0, 0, par); m.userData.set = (p, q) => { A.set(...p); D.set(...q).sub(A); m.scale.set(1, D.length(), 1); m.position.copy(A).addScaledVector(D, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), D.normalize()); }; m.userData.set(a, b); return m; };
  return { add, box, cyl, sph, col, glow, G, rbox, tex, lin, rod };
}
