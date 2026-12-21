// "Restoran": a cosy fast-food hall built from primitives with painted textures (ink-outlined cartoon look)
export function buildRoom({ THREE, P, scene, toon, cv }) {
  const tex = (c, x = 1, y = 1) => P.tex(c, x, y);
  const add = (geo, mat, x = 0, y = 0, z = 0, par = scene, cast = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; par.add(m); return m; };
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), cyl = (a, b, h, n = 28) => new THREE.CylinderGeometry(a, b, h, n);
  const col = (c, o = {}) => toon({ color: c, ...o }), glow = (c) => new THREE.MeshBasicMaterial({ color: c });
  const G = (x = 0, y = 0, z = 0, par = scene) => { const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g; };
  // puffy box: rounded corners
  const rbox = (w, h, d, r = 0.1, puff = 0) => { const g = new THREE.BoxGeometry(w, h, d, 14, 14, 14), p = g.attributes.position, n = g.attributes.normal, v = new THREE.Vector3(), c = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const u = v.x / w * 2, s = v.z / d * 2;
      c.set(THREE.MathUtils.clamp(v.x, -w / 2 + r, w / 2 - r), THREE.MathUtils.clamp(v.y, -h / 2 + r, h / 2 - r), THREE.MathUtils.clamp(v.z, -d / 2 + r, d / 2 - r));
      const q = v.clone().sub(c); if (q.lengthSq() < 1e-9) q.fromBufferAttribute(n, i); q.normalize(); v.copy(c).addScaledVector(q, r); v.y += puff * (1 - u * u) * (1 - s * s) * (v.y > 0 ? 1 : 0);
      p.setXYZ(i, v.x, v.y, v.z); n.setXYZ(i, q.x, q.y, q.z); } return g; };
  const lin = (g, x0, y0, x1, y1, st) => { const l = g.createLinearGradient(x0, y0, x1, y1); st.forEach(([t, c]) => l.addColorStop(t, c)); return l; };

  // ---- shell ----
  const RX = 7, ZB = -5.2, ZF = 11, HT = 3.7;
  const floorC = (() => { const [c, g] = cv(1024, 1024), r = P.rng(4); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const d = (i + j) % 2, L = r() * 5; g.fillStyle = d ? `hsl(222,58%,${40 + L}%)` : `hsl(210,52%,${76 + L}%)`; g.fillRect(i * 256, j * 256, 256, 256);
      g.fillStyle = 'rgba(255,255,255,.10)'; g.beginPath(); g.moveTo(i * 256 + 30, j * 256 + 256); g.lineTo(i * 256 + 150, j * 256); g.lineTo(i * 256 + 200, j * 256); g.lineTo(i * 256 + 80, j * 256 + 256); g.fill(); }
    g.strokeStyle = 'rgba(20,24,60,.75)'; g.lineWidth = 7; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 256, 0); g.lineTo(i * 256, 1024); g.moveTo(0, i * 256); g.lineTo(1024, i * 256); g.stroke(); } return c; })();
  const fl = add(new THREE.PlaneGeometry(RX * 2, ZF - ZB), toon({ map: tex(floorC, RX * 2 / 3, (ZF - ZB) / 3) }), 0, 0, (ZF + ZB) / 2, scene, false); fl.rotation.x = -Math.PI / 2;
  const ceilC = (() => { const [c, g] = cv(512, 512); g.fillStyle = '#e6e9f2'; g.fillRect(0, 0, 512, 512); g.strokeStyle = '#8f96b4'; g.lineWidth = 5; for (let i = 0; i <= 2; i++) { g.beginPath(); g.moveTo(i * 256, 0); g.lineTo(i * 256, 512); g.moveTo(0, i * 256); g.lineTo(512, i * 256); g.stroke(); } return c; })();
  const ce = add(new THREE.PlaneGeometry(RX * 2, ZF - ZB), new THREE.MeshBasicMaterial({ map: tex(ceilC, 5, 6), color: '#f4f4fb' }), 0, HT, (ZF + ZB) / 2, scene, false); ce.rotation.x = Math.PI / 2;
  // wall: brick-tile upper part + wooden wainscot
  const wallC = (seed) => { const [c, g] = cv(1024, 1024), r = P.rng(seed); g.fillStyle = '#0f5f5c'; g.fillRect(0, 0, 1024, 1024);
    for (let y = 0; y < 8; y++) for (let x = -1; x < 6; x++) { const L = 40 + r() * 8; g.fillStyle = `hsl(${168 + r() * 8},56%,${L}%)`; g.beginPath(); g.roundRect(x * 205 + (y % 2) * 102 + 4, y * 88 + 4, 197, 80, 10); g.fill(); g.fillStyle = 'rgba(255,255,255,.13)'; g.fillRect(x * 205 + (y % 2) * 102 + 14, y * 88 + 10, 176, 9); }
    g.fillStyle = '#7a3f1f'; g.fillRect(0, 704, 1024, 320); for (let i = 0; i < 6; i++) { g.fillStyle = lin(g, 0, 750, 0, 1000, [[0, '#b0642f'], [1, '#95501f']]); g.beginPath(); g.roundRect(i * 171 + 14, 752, 143, 232, 12); g.fill(); g.strokeStyle = '#4c2410'; g.lineWidth = 6; g.stroke(); }
    g.fillStyle = '#d08a45'; g.fillRect(0, 700, 1024, 28); g.fillStyle = '#4c2410'; g.fillRect(0, 728, 1024, 7); g.fillRect(0, 696, 1024, 6); return c; };
  const paintC = (() => { const [c, g] = cv(1024, 1024), r = P.rng(31); g.fillStyle = '#8f1218'; g.fillRect(0, 0, 1024, 1024); g.fillStyle = '#b5700a'; g.fillRect(0, 440, 1024, 264);
    for (let y = 0; y < 8; y++) for (let x = -1; x < 6; x++) { g.fillStyle = y < 5 ? `hsl(${356 + r() * 6},84%,${49 + r() * 6}%)` : `hsl(${43 + r() * 5},100%,${53 + r() * 7}%)`; g.beginPath(); g.roundRect(x * 205 + (y % 2) * 102 + 4, y * 88 + 4, 197, 80, 10); g.fill(); g.fillStyle = 'rgba(255,255,255,.14)'; g.fillRect(x * 205 + (y % 2) * 102 + 14, y * 88 + 10, 176, 9); }
    g.fillStyle = '#e09a08'; g.fillRect(0, 704, 1024, 320); for (let i = 0; i < 6; i++) { g.fillStyle = lin(g, 0, 750, 0, 1000, [[0, '#ffd42e'], [1, '#ffbf14']]); g.beginPath(); g.roundRect(i * 171 + 14, 752, 143, 232, 12); g.fill(); g.strokeStyle = '#a5650a'; g.lineWidth = 6; g.stroke(); }
    g.fillStyle = '#ffe574'; g.fillRect(0, 700, 1024, 28); g.fillStyle = '#7a3a08'; g.fillRect(0, 728, 1024, 7); g.fillRect(0, 696, 1024, 6); return c; })();
  const paintU = { r: { value: 0 }, y: { value: 0 }, pr: { value: 0 }, py: { value: 0 } };
  const paintable = (mat, rep, k) => { const m2 = tex(paintC, rep, 1); mat.onBeforeCompile = (s) => { Object.assign(s.uniforms, { map2: { value: m2 }, uR: paintU.r, uY: paintU.y, uPR: paintU.pr, uPY: paintU.py, uRep: { value: rep }, uK: { value: k } });
    s.fragmentShader = 'uniform sampler2D map2; uniform float uR, uY, uPR, uPY, uRep, uK;\n' + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      { float u = vMapUv.x / uRep, v = vMapUv.y, up = step(.5703, v); float lane = floor(v * 10.); float h = fract(sin(lane * 12.98 + uK) * 43758.5);
        float amt = mix(uY, uR, up) * 1.35 - h * .3 + .012 * sin(v * 190.) + .006 * sin(v * 520.); vec4 q = texture2D(map2, vMapUv); q.rgb *= 1. + mix(uPY, uPR, up);
        diffuseColor.rgb = mix(diffuseColor.rgb, q.rgb, step(u, amt)); }`); }; return mat; };
  const wall = (w, x, z, ry, s) => { const m = add(new THREE.PlaneGeometry(w, HT), paintable(toon({ map: tex(wallC(s), w / 3.7, 1) }), w / 3.7, s), x, HT / 2, z, scene, false); m.rotation.y = ry; return m; };
  wall(RX * 2, 0, ZB, 0, 3); wall(ZF - ZB, -RX, (ZF + ZB) / 2, Math.PI / 2, 5); wall(ZF - ZB, RX, (ZF + ZB) / 2, -Math.PI / 2, 7); wall(RX * 2, 0, ZF, Math.PI, 9);
  for (const [x, z] of [[-3, 0], [0, 0], [3, 0], [-3, 4], [3, 4], [0, 4]]) add(box(1.3, 0.05, 0.62), glow('#fffdf2'), x, HT - 0.02, z, scene, false);
  // windows on the left wall and the right wall with a sunny city
  const cityC = (() => { const [c, g] = cv(768, 512), r = P.rng(12); g.fillStyle = lin(g, 0, 0, 0, 512, [[0, '#5cb8ff'], [1, '#ffe9b8']]); g.fillRect(0, 0, 768, 512);
    for (const [k, cl] of [[0, '#8fb9e6'], [1, '#5b84c4']]) for (let i = 0; i < 12; i++) { const h = 130 + r() * 200 - k * 60, x = i * 68 - 10; g.fillStyle = cl; g.fillRect(x, 512 - h, 58, h); g.fillStyle = 'rgba(255,250,200,.75)'; for (let y = 512 - h + 14; y < 500; y += 26) for (let q = 0; q < 3; q++) if (r() < 0.7) g.fillRect(x + 8 + q * 16, y, 9, 13); }
    g.fillStyle = 'rgba(255,255,255,.35)'; for (const a of [120, 460]) { g.beginPath(); g.moveTo(a, 512); g.lineTo(a + 200, 0); g.lineTo(a + 270, 0); g.lineTo(a + 70, 512); g.fill(); } return c; })();
  const winM = new THREE.MeshBasicMaterial({ map: tex(cityC) }), frM = col('#f3e6cf');
  const win = (x, z, ry) => { const g = G(x, 2.05, z); g.rotation.y = ry; add(new THREE.PlaneGeometry(2.5, 1.7), winM, 0, 0, 0.03, g, false); for (const y of [-0.9, 0.9]) add(box(2.75, 0.13, 0.16), frM, 0, y, 0.06, g, false); for (const q of [-1.31, 0, 1.31]) add(box(0.11, 1.9, 0.14), frM, q, 0, 0.06, g, false); };
  for (const z of [-1, 2.4, 6]) { win(-RX, z, Math.PI / 2); win(RX, z, -Math.PI / 2); }
  // sunbeams
  const beamC = (() => { const [c, g] = cv(256, 256); g.fillStyle = lin(g, 0, 0, 256, 0, [[0, 'rgba(255,214,110,.55)'], [1, 'rgba(255,214,110,0)']]); g.fillRect(0, 0, 256, 256); return c; })();
  const beamM = new THREE.MeshBasicMaterial({ map: tex(beamC), transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, opacity: 0.6 });
  for (const z of [-1, 2.4]) { const m = add(new THREE.PlaneGeometry(6, 1.5), beamM, -4.2, 1.35, z, scene, false); m.rotation.z = -0.32; m.receiveShadow = false; m.userData.ndSkip = true; m.renderOrder = 1; }

  // ---- kitchen counter, menu boards ----
  const cntC = (() => { const [c, g] = cv(1024, 256); g.fillStyle = lin(g, 0, 0, 0, 256, [[0, '#f0503a'], [1, '#b92a2a']]); g.fillRect(0, 0, 1024, 256); for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#ffe9c4' : '#f0503a'; g.beginPath(); g.roundRect(i * 64, 0, 64, 62, [0, 0, 30, 30]); g.fill(); g.strokeStyle = '#4a1414'; g.lineWidth = 5; g.stroke(); } return c; })();
  add(box(11, 1.0, 0.9), toon({ map: tex(cntC, 1, 1) }), 0, 0.5, -2.7); add(rbox(11.2, 0.1, 1.1, 0.045), col('#f7dca8'), 0, 1.05, -2.7);
  const burgerIcon = (g, x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.lineWidth = 6; g.strokeStyle = '#3a1d12'; const b = (f, a) => { g.fillStyle = f; g.beginPath(); a(); g.fill(); g.stroke(); };
    b('#e79a3c', () => { g.moveTo(-60, -8); g.bezierCurveTo(-60, -70, 60, -70, 60, -8); g.closePath(); }); b('#63b53c', () => g.roundRect(-66, -8, 132, 14, 7)); b('#6e3820', () => g.roundRect(-60, 6, 120, 20, 9)); b('#ffd23f', () => { g.moveTo(-58, 6); g.lineTo(58, 6); g.lineTo(20, 24); g.closePath(); }); b('#e79a3c', () => g.roundRect(-60, 26, 120, 24, 11)); g.restore(); };
  const fryIcon = (g, x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.lineWidth = 6; g.strokeStyle = '#3a1d12'; for (let i = -3; i <= 3; i++) { g.fillStyle = '#ffd23f'; g.beginPath(); g.rect(i * 13 - 6, -62 + Math.abs(i) * 6, 12, 70); g.fill(); g.stroke(); } g.fillStyle = '#e2362c'; g.beginPath(); g.moveTo(-50, -14); g.quadraticCurveTo(0, 14, 50, -14); g.lineTo(38, 56); g.lineTo(-38, 56); g.closePath(); g.fill(); g.stroke(); g.restore(); };
  const cupIcon = (g, x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.lineWidth = 6; g.strokeStyle = '#3a1d12'; g.beginPath(); g.moveTo(8, -40); g.lineTo(18, -78); g.stroke(); g.fillStyle = '#4fb4ff'; g.beginPath(); g.moveTo(-34, -36); g.lineTo(34, -36); g.lineTo(24, 54); g.lineTo(-24, 54); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-40, -46, 80, 14, 6); g.fill(); g.stroke(); g.restore(); };
  const menuC = (k) => { const [c, g] = cv(512, 256); g.fillStyle = lin(g, 0, 0, 0, 256, [[0, '#fff4cf'], [1, '#ffcf6b']]); g.fillRect(0, 0, 512, 256); const I = [burgerIcon, fryIcon, cupIcon];
    for (let i = 0; i < 3; i++) { I[(i + k) % 3](g, 90 + i * 166, 104, 0.95); g.fillStyle = '#b5532a'; g.beginPath(); g.roundRect(50 + i * 166, 190, 80, 11, 5); g.roundRect(62 + i * 166, 212, 56, 11, 5); g.fill(); } return c; };
  const boards = []; for (let i = -2; i <= 2; i++) { const g = G(i * 2.3, 2.75, -4.7); boards.push(g); g.rotation.x = 0.16; add(box(2.2, 1.12, 0.12), col('#3a2430'), 0, 0, 0, g, false); add(new THREE.PlaneGeometry(2.04, 0.96), new THREE.MeshBasicMaterial({ map: tex(menuC(((i % 3) + 3) % 3)) }), 0, 0, 0.075, g, false); }
  // back shelf with fryers, cups
  add(box(11, 1.15, 0.6), col('#aeb9cc'), 0, 0.57, -4.85); add(box(11, 0.06, 0.66), col('#dfe7f2'), 0, 1.18, -4.85);
  for (let i = 0; i < 7; i++) { const x = -4.6 + i * 1.5; if (i % 2) { add(box(0.8, 0.62, 0.5), col('#7d8aa6'), x, 1.5, -4.85); add(box(0.5, 0.2, 0.02), glow('#ff9a3d'), x, 1.56, -4.59, scene, false); for (const q of [-0.2, 0, 0.2]) add(new THREE.SphereGeometry(0.035, 10, 8), col('#e2362c'), x + q, 1.32, -4.58, scene, false); } else for (let k = 0; k < 3; k++) for (let j = 0; j < 3 - k; j++) add(cyl(0.085, 0.065, 0.2, 16), col(['#ff6a4d', '#ffd23f', '#4fb4ff'][(j + k) % 3]), x - 0.2 + j * 0.2 + k * 0.1, 1.31 + k * 0.2, -4.8); }

  // ---- food ----
  const burger = (par, x, y, z, s) => { const g = G(x, y, z, par); g.scale.setScalar(s); const bun = col('#eda044');
    add(cyl(0.5, 0.44, 0.2, 40), bun, 0, 0.1, 0, g); add(cyl(0.54, 0.54, 0.15, 40), col('#6b3520'), 0, 0.28, 0, g);
    const ch = add(box(0.86, 0.035, 0.86), col('#ffcf30'), 0, 0.375, 0, g); ch.rotation.y = 0.6;
    for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283; const l = add(new THREE.SphereGeometry(0.12, 12, 8), col(i % 2 ? '#6cc13f' : '#58aa30'), Math.cos(a) * 0.47, 0.43 + (i % 2) * 0.02, Math.sin(a) * 0.47, g); l.scale.y = 0.38; }
    add(cyl(0.48, 0.48, 0.08, 40), col('#e8402e'), 0, 0.48, 0, g);
    const top = add(new THREE.SphereGeometry(0.54, 40, 20, 0, 6.2832, 0, Math.PI / 2), bun, 0, 0.53, 0, g); top.scale.y = 0.78;
    const r = P.rng(9); for (let i = 0; i < 26; i++) { const a = i * 2.4, t = 0.15 + 0.95 * Math.sqrt(i / 26); const s2 = add(new THREE.SphereGeometry(0.03, 8, 6), col('#fff0c8'), Math.sin(t) * Math.cos(a) * 0.545, 0.53 + Math.cos(t) * 0.425, Math.sin(t) * Math.sin(a) * 0.545, g, false); s2.scale.set(1, 0.7, 1.4); s2.rotation.y = r() * 6; } return g; };
  const fries = (par, x, y, z, s) => { const g = G(x, y, z, par); g.scale.setScalar(s); const m = add(cyl(0.34, 0.24, 0.5, 4), col('#e2362c'), 0, 0.25, 0, g); m.rotation.y = Math.PI / 4; m.scale.z = 1; const r = P.rng(5);
    for (let i = 0; i < 22; i++) { const q = add(box(0.065, 0.6, 0.065), col(i % 3 ? '#ffd23f' : '#f5b92c'), (r() - 0.5) * 0.2, 0.58 + r() * 0.12, (r() - 0.5) * 0.2, g); q.rotation.set((r() - 0.5) * 0.22, r(), (r() - 0.5) * 0.25); } return g; };
  const cup = (par, x, y, z, s, c = '#3f9bf0') => { const g = G(x, y, z, par); g.scale.setScalar(s); add(cyl(0.24, 0.17, 0.62), col(c), 0, 0.31, 0, g); add(cyl(0.225, 0.2, 0.16), col('#fff'), 0, 0.33, 0, g); add(cyl(0.27, 0.27, 0.06), col('#fff'), 0, 0.65, 0, g); const st = add(cyl(0.028, 0.028, 0.5, 10), col('#ff5a4d'), 0.05, 0.88, 0, g); st.rotation.z = -0.2; return g; };
  const tray = G(0.05, 1.1, -2.42); add(rbox(1.15, 0.045, 0.62, 0.02), col('#7a4bc2'), 0, 0.02, 0, tray); const heroB = burger(tray, 0, 0.04, 0.02, 0.44); fries(tray, -0.38, 0.04, -0.02, 0.52); cup(tray, 0.39, 0.04, -0.04, 0.6);

  // ---- furniture ----
  const sofaMats = ['#ff9430', '#ffad52', '#e0721a'].map((c) => col(c));
  const sofa = (x, z, ry = 0, w = 2.5) => { const o = G(x, 0, z); o.rotation.y = ry; const g = G(0, 0, 0, o); const [A, B, C] = sofaMats;
    add(rbox(w, 0.3, 0.98, 0.09), C, 0, 0.24, -0.45, g); g.userData.cush = [];
    for (const s of [-1, 1]) { g.userData.cush.push(add(rbox(w / 2 - 0.2, 0.26, 0.92, 0.12, 0.05), B, s * (w / 4 - 0.1), 0.43, -0.4, g)); const bk = add(rbox(w / 2 - 0.16, 0.82, 0.34, 0.16), A, s * (w / 4 - 0.1), 0.88, -0.86, g); bk.rotation.x = -0.14; add(new THREE.SphereGeometry(0.035, 12, 8), C, s * (w / 4 - 0.1), 0.95, -0.68, g, false);
      add(rbox(0.32, 0.64, 1.06, 0.15), A, s * (w / 2 - 0.05), 0.46, -0.43, g); for (const q of [-0.05, -0.85]) add(cyl(0.045, 0.03, 0.12, 10), col('#5a2f18'), s * (w / 2 - 0.16), 0.05, q, g); }
    for (const [s, c] of [[-1, '#7b4fd0'], [1, '#ff5f7a']]) { const p = add(rbox(0.42, 0.42, 0.16, 0.075), col(c), s * (w / 2 - 0.34), 0.8, -0.58, g); p.rotation.set(-0.25, 0, s * 0.35); }
    o.userData.body = g; return o; };
  const redM = col('#ec2f2b'), redD = col('#b81f22'), steel = col('#aab6c8');
  const chair = (x, z, ry = 0) => { const o = G(x, 0, z); o.rotation.y = ry; add(rbox(0.62, 0.07, 0.58, 0.03), redM, 0, 0.44, -0.3, o); const b = add(rbox(0.62, 0.52, 0.06, 0.028), redM, 0, 0.98, -0.62, o); b.rotation.x = -0.08; for (const q of [-0.14, 0, 0.14]) add(box(0.05, 0.34, 0.03), redD, q, 0.98, -0.58, o, false);
    for (const sx of [-1, 1]) { add(cyl(0.024, 0.024, 0.44, 10), steel, sx * 0.26, 0.22, -0.05, o); add(cyl(0.024, 0.024, 0.95, 10), steel, sx * 0.26, 0.47, -0.58, o); } add(box(0.52, 0.03, 0.03), steel, 0, 0.18, -0.05, o); return o; };
  const table = (x, z, r = 0.42) => { const g = G(x, 0, z); add(cyl(r, r, 0.06, 40), col('#f7dca8'), 0, 0.72, 0, g); add(cyl(0.05, 0.05, 0.7, 14), steel, 0, 0.36, 0, g); add(cyl(0.24, 0.28, 0.05, 28), steel, 0, 0.025, 0, g); return g; };
  const plant = (x, z, s = 1) => { const g = G(x, 0, z); g.scale.setScalar(s); add(cyl(0.26, 0.19, 0.42), col('#e86a3a'), 0, 0.21, 0, g); add(cyl(0.29, 0.29, 0.08), col('#f28152'), 0, 0.42, 0, g); for (let i = 0; i < 11; i++) { const a = i * 2.4, t = 0.15 + (i % 4) * 0.2; const l = add(new THREE.SphereGeometry(0.5, 14, 10), col(i % 2 ? '#3fae4a' : '#2c8f45'), Math.cos(a) * t * 0.75, 0.95 - t * 0.2, Math.sin(a) * t * 0.75, g); l.scale.set(0.2, 1.0, 0.07); l.rotation.set(Math.sin(a) * t, -a + 1.57, -Math.cos(a) * t); } };
  const S = [sofa(0, 0.6), sofa(-3.3, 0.1, 0.18), sofa(3.3, 0.1, -0.18), sofa(-4.2, 3.6, 0.9), sofa(4.2, 3.6, -0.9)];
  const T1 = table(-1.8, 1.0); burger(T1, 0.02, 0.75, 0, 0.24); cup(T1, 0.22, 0.75, 0.14, 0.34, '#ffb02e');
  const T2 = table(1.85, 1.0); fries(T2, 0, 0.75, 0, 0.36); cup(T2, -0.22, 0.75, 0.1, 0.34);
  plant(-6.2, -1.6, 1.4); plant(6.2, -1.6, 1.4); plant(-1.75, -1.5, 1.1); plant(1.9, -1.5, 1.1); plant(-6.2, 5, 1.4); plant(6.2, 5, 1.4);
  const chairs = []; for (const [x, z, r, d] of [[-0.52, 0.6, 0, 0], [0.52, 0.6, 0, 3], [-2.8, 0.1, 0.1, 34], [-3.8, 0.0, 0.2, 36], [2.8, 0.1, -0.1, 35], [3.8, 0.0, -0.2, 37], [-1.4, 2.1, 0.35, 33], [1.2, 2.1, -0.2, 36], [-1.55, -0.7, 0, 31], [1.55, -0.7, 0, 32], [-4.2, 3.6, 0.9, 40], [4.2, 3.6, -0.9, 40]]) { const c = chair(x, z, r); c.userData.d = d; chairs.push(c); }
  // pendant lamps
  const lamps = []; for (const [x, z] of [[-1.6, 0.4], [1.6, 0.4], [-4, 1.5], [4, 1.5], [-1.2, -2.4], [1.2, -2.4]]) { const g = G(x, HT, z); add(cyl(0.012, 0.012, 0.8, 8), col('#2b2330'), 0, -0.4, 0, g, false); add(cyl(0.07, 0.3, 0.26, 28), col('#ffc53a'), 0, -0.9, 0, g, false); add(new THREE.SphereGeometry(0.11, 16, 12), glow('#fffbe0'), 0, -1.04, 0, g, false); lamps.push(g); }

  // the eating table + the money
  const T3 = table(0, 1.5, 0.6), eat = [burger(T3, -0.3, 0.75, 0.05, 0.3), burger(T3, 0.3, 0.75, 0.05, 0.3)]; const eatX = [fries(T3, 0, 0.75, -0.1, 0.34), cup(T3, 0.02, 0.75, 0.26, 0.3)];
  const billC = (() => { const [c, g] = cv(256, 128); g.fillStyle = '#54b867'; g.fillRect(0, 0, 256, 128); g.strokeStyle = '#1f6b35'; g.lineWidth = 9; g.strokeRect(9, 9, 238, 110); g.fillStyle = '#c9f0c4'; g.beginPath(); g.ellipse(128, 64, 38, 38, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#1f6b35'; g.beginPath(); g.arc(128, 64, 15, 0, 7); g.fill(); return c; })();
  const billM = toon({ map: tex(billC), side: THREE.DoubleSide, emissive: '#16381c' }), bandM = col('#fff0c0'), sideM = col('#8fd49a');
  const piles = [2, 4, 7].map((n, k) => { const g = G([-0.52, 0.02, 0.56][k], 1.1, -2.35); for (let i = 0; i < n; i++) { const b = add(box(0.44, 0.1, 0.22), [sideM, sideM, billM, billM, sideM, sideM], 0, 0.05 + i * 0.103, 0, g); b.rotation.y = Math.sin(i * 2.3 + k) * 0.12; const w = add(box(0.08, 0.104, 0.226), bandM, 0, 0, 0, b, false); } return g; });
  const bills = []; { const r = P.rng(63); for (let i = 0; i < 90; i++) { const m = add(new THREE.PlaneGeometry(0.3, 0.15), billM, 0, -9, 0, scene, false); m.userData.p = [(r() - 0.5) * 3.4, r(), -3.3 + r() * 2.9, r() * 6, 0.8 + r() * 0.6]; { const q = m.userData.p; if (Math.abs(q[0]) < 0.6) q[2] = -4.3 + r() * 0.5; } bills.push(m); } }

  const out3 = (t) => 1 - Math.pow(1 - Math.max(0, Math.min(1, t)), 3);
  return { kit: { add, box, cyl, col, glow, G, rbox, tex, lin, burger, fries, cup, chair, table, plant, steel, redM, burgerIcon, fryIcon, cupIcon, cityC }, update(W, f) {
    boards.forEach((b) => { b.visible = f < 190 || f > 238; }); paintU.r.value = W.red; paintU.y.value = W.yel; paintU.pr.value = W.pr; paintU.py.value = W.py;
    T3.visible = W.eat != null; if (W.eat) { eat.forEach((b, i) => { const s = 0.3 * W.eat[i]; b.visible = s > 0.02; b.scale.setScalar(Math.max(0.001, s)); }); eatX.forEach((o) => { o.visible = W.eat[2] > 0.02; }); eatX[0].scale.setScalar(0.34 * Math.max(0.01, W.eat[2])); eatX[1].scale.setScalar(0.3 * Math.max(0.01, W.eat[2])); }
    tray.visible = !W.money; piles.forEach((g, k) => { const t = W.money ? (f - W.money[k]) / 6 : -9; g.visible = t > -1; g.position.y = 1.1 + (t < 0 ? 2.4 * t * t : 0); const q = t >= 0 && t < 1 ? 0.16 * (1 - t) : 0; g.scale.set(1 + q, 1 - q, 1 + q); });
    bills.forEach((m) => { m.visible = !!W.money && f > 1222; if (!m.visible) return; const [x, y0, z, a, v] = m.userData.p, t = (f - 1222) * 0.045 * v, y = 3.6 - ((t + y0 * 2.7) % 3.6) + Math.max(0, 1 - (f - 1222) / 14) * 2.5; m.position.set(x + 0.16 * Math.sin(f * 0.12 + a), y, z); m.rotation.set(a + f * 0.11 * v, a * 2 + f * 0.05, Math.sin(f * 0.13 + a)); });

    lamps.forEach((g, i) => { g.rotation.z = 0.035 * Math.sin(f * 0.09 + i * 1.7) + (W.shake || 0) * 0.16 * Math.sin(f * 0.9 + i); });
    heroB.scale.set(0.44 * (1 + W.sq), 0.44 * (1 - W.sq), 0.44 * (1 + W.sq));
    S.forEach((o, i) => { o.visible = W.sofas; const b = o.userData.body;
      if (i === 0) { b.position.x = W.sofaX; b.rotation.z = W.sofaTilt; b.position.y = Math.abs(W.sofaTilt) * 1.1; b.userData.cush.forEach((c, k) => { const s = 1 - 0.13 * W.sink[k]; c.scale.set(1 + (1 - s) * 0.35, s, 1); }); } });
    chairs.forEach((c) => { const t = f - (W.chair0 + c.userData.d); c.visible = f >= W.chair0 && t > -7; const q = t < 0 ? -t / 7 : 0; c.position.y = 3.6 * q * q + (t < 0 ? 0.6 * q : t < 7 ? 0.10 * Math.sin(t / 7 * Math.PI) : 0); const s = t >= 0 && t < 5 ? 0.12 * (1 - t / 5) : 0; c.scale.set(1 + s, 1 - s, 1 + s); c.rotation.z = t >= 0 && t < 9 ? 0.05 * Math.sin(t * 1.6) * (1 - t / 9) : 0; });
  } };
}
