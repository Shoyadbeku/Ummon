import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { GLTFLoader } from './lib/jsm/GLTFLoader.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, lightFor, actorsAt, worldAt, fxAt, RH, planeAt, PLANE_YAW } from './story.js';

// resolution: 4K by default (2160x3840); "#s0.5" in the URL renders a half-size preview
const SC = (() => { const m = location.hash.match(/s([0-9.]+)/); return m ? +m[1] : 1; })();
const W = Math.round(2160 * SC), H = Math.round(3840 * SC), PXK = H / 1920; // pixel params are tuned at 1920 tall
const canvas = document.getElementById('c'); canvas.width = W; canvas.height = H;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.08, 2500);
const rx = (a) => a * Math.PI / 180;

// ---------- painted textures (own) ----------
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const hsl = (h, s, l, a = 1) => `hsla(${h},${s}%,${l}%,${a})`;
const asphalt = (seed = 3) => { const [c, g] = cv(256, 256), r = P.rng(seed); g.fillStyle = '#5b5e66'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1400; i++) { g.fillStyle = hsl(225, 6, 30 + r() * 30, 0.5); g.fillRect(r() * 256, r() * 256, 2, 2); }
  for (let i = 0; i < 6; i++) { g.fillStyle = hsl(220, 8, 34, 0.35); g.beginPath(); g.ellipse(r() * 256, r() * 256, 20 + r() * 40, 8 + r() * 14, r() * 3, 0, 7); g.fill(); } return c; };
const concrete = (seed = 5) => { const [c, g] = cv(256, 256), r = P.rng(seed); g.fillStyle = '#b9b3a8'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 60; i++) { g.fillStyle = hsl(36, 8, 62 + r() * 14, 0.45); g.beginPath(); g.ellipse(r() * 256, r() * 256, 10 + r() * 30, 6 + r() * 14, 0, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(70,60,50,0.55)'; g.lineWidth = 3; g.strokeRect(1, 1, 254, 254); return c; };
const corrugated = (base = '#b8c4cf') => { const [c, g] = cv(256, 256); g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let x = 0; x < 256; x += 16) { g.fillStyle = 'rgba(40,50,70,0.18)'; g.fillRect(x, 0, 6, 256); g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(x + 8, 0, 3, 256); }
  g.fillStyle = 'rgba(60,40,30,0.25)'; g.fillRect(0, 248, 256, 8); return c; };
const brick = (seed = 2, hue = 12) => { const [c, g] = cv(256, 256), r = P.rng(seed); g.fillStyle = hsl(hue, 20, 70); g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 16; y++) for (let x = 0; x < 5; x++) { g.fillStyle = hsl(hue + r() * 8, 42 + r() * 12, 44 + r() * 12); g.fillRect(x * 52 + (y % 2) * 26 - 26 + 2, y * 16 + 2, 48, 12); } return c; };
const shingles = (hue = 8, seed = 9) => { const [c, g] = cv(256, 256), r = P.rng(seed); g.fillStyle = hsl(hue, 45, 42); g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 12; y++) for (let x = 0; x < 9; x++) { g.fillStyle = hsl(hue + r() * 6, 48, 46 + r() * 10); g.fillRect(x * 32 + (y % 2) * 16 - 16, y * 22, 30, 20); g.fillStyle = 'rgba(30,10,10,0.35)'; g.fillRect(x * 32 + (y % 2) * 16 - 16, y * 22 + 18, 30, 3); } return c; };
const siding = (hue, sat = 35, lig = 78) => { const [c, g] = cv(256, 256); g.fillStyle = hsl(hue, sat, lig); g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 21) { g.fillStyle = hsl(hue, sat, lig - 16, 0.6); g.fillRect(0, y, 256, 3); } return c; };

// ---------- materials ----------
const grad = (() => { const d = new Uint8Array([90, 90, 90, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 2, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const toon = (opts) => new THREE.MeshToonMaterial({ gradientMap: grad, ...opts });
const texM = (c, rx_ = 1, ry_ = 1, color = '#ffffff') => toon({ map: P.tex(c, rx_, ry_), color });
const M = {
  grass: texM(P.grass(6), 1, 1), lawn: texM(P.grass(16), 1, 1, '#e8ffd8'), asphalt: texM(asphalt(), 1, 1), concrete: texM(concrete(), 1, 1),
  floor: texM(concrete(15), 1, 1, '#d9d4cc'), wall: texM(corrugated(), 1, 1), wallIn: texM(corrugated('#d6d0c2'), 1, 1),
  brick: texM(brick(), 1, 1), shingle: texM(shingles(), 1, 1), shingleB: texM(shingles(205, 4), 1, 1), shingleG: texM(shingles(140, 7), 1, 1),
  sidY: texM(siding(46, 60, 80), 1, 1), sidB: texM(siding(205, 40, 80), 1, 1), sidW: texM(siding(40, 20, 90), 1, 1), sidP: texM(siding(350, 45, 84), 1, 1), sidG: texM(siding(110, 30, 78), 1, 1),
  white: toon({ color: '#f4f1ea' }), trunk: toon({ color: '#6a4a32' }), leaf: toon({ color: '#5f9a3e' }), leaf2: toon({ color: '#77ad48' }), pine: toon({ color: '#3f6b36' }),
  steel: toon({ color: '#6f7780' }), steelD: toon({ color: '#4a5058' }), window: toon({ color: '#3a4a66' }), door: toon({ color: '#7a4a2e' }),
  olive: toon({ color: '#66734a' }), silver: toon({ color: '#c4cad1' }), glass: toon({ color: '#9fd2ee' }), black: toon({ color: '#2a2a30' }),
  enemy: toon({ color: '#5d636d' }), enemyB: toon({ color: '#8b98a8' }), red: toon({ color: '#c23b30' }), yellow: toon({ color: '#e8b730' }), blue: toon({ color: '#2e4f9a' }),
  lamp: new THREE.MeshBasicMaterial({ color: '#fff3c4' }), hill: toon({ color: '#7aa64c' }), hillFar: toon({ color: '#8cb06a' }), mount: toon({ color: '#9aaebd' }),
};
const NOINK = 'noink';

// ---------- mint.gg CC0 models (github.com/mintdotgg/free-3d-models) ----------
const MNAMES = (await (await fetch('models/list.txt')).text()).trim().split('\n');
const MOD = {};
{ const L = new GLTFLoader();
  await Promise.all(MNAMES.map(async (n) => {
    const g = (await L.loadAsync('models/' + n + '.glb')).scene;
    g.traverse((o) => { if (!o.isMesh) return; const m = o.material;
      if (m.map) { m.map.anisotropy = 4; }
      o.material = toon({ map: m.map || null, color: m.color ? m.color.clone() : new THREE.Color('#fff'), vertexColors: !!o.geometry.attributes.color && m.vertexColors, transparent: m.transparent, opacity: m.opacity, alphaTest: m.alphaTest || 0, side: m.side });
      o.castShadow = true; o.receiveShadow = true; });
    g.updateMatrixWorld(true);
    const b = new THREE.Box3().setFromObject(g), c = b.getCenter(new THREE.Vector3()), sz = b.getSize(new THREE.Vector3());
    const w = new THREE.Group(); w.add(g); g.position.set(-c.x, -b.min.y, -c.z);
    MOD[n] = { obj: w, size: sz };
  })); }
const tintCache = new Map();
/** clone a model; fit = {x|y|z|max: metres} (smallest scale wins), tint multiplies the colour */
const mint = (n, fit, opts = {}) => {
  const m = MOD[n]; const o = m.obj.clone(true);
  let k = Infinity; for (const [ax, v] of Object.entries(fit)) k = Math.min(k, v / (ax === 'max' ? Math.max(m.size.x, m.size.y, m.size.z) : m.size[ax]));
  o.scale.setScalar(k); if (opts.sx) o.scale.x *= opts.sx;
  if (opts.tint) o.traverse((q) => { if (!q.isMesh) return; const key = q.material.uuid + opts.tint;
    if (!tintCache.has(key)) { const t = q.material.clone(); t.color.multiply(new THREE.Color(opts.tint)); tintCache.set(key, t); } q.material = tintCache.get(key); });
  if (opts.cast === false) o.traverse((q) => { if (q.isMesh) q.castShadow = false; });
  const g = new THREE.Group(); g.add(o); if (opts.yaw) o.rotation.y = opts.yaw;
  g.userData.k = k; g.userData.size = m.size.clone().multiplyScalar(k); return g;
};
/** local-space point near the max-x end of a model group (for the propeller) */
const noseOf = (g) => { g.updateMatrixWorld(true); const inv = g.matrixWorld.clone().invert(); let mx = -Infinity; const pts = [];
  g.traverse((o) => { if (!o.isMesh) return; const pa = o.geometry.attributes.position, mw = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), v = new THREE.Vector3();
    for (let i = 0; i < pa.count; i += 3) { v.fromBufferAttribute(pa, i).applyMatrix4(mw); pts.push(v.clone()); if (v.x > mx) mx = v.x; } });
  const near = pts.filter((v) => v.x > mx - 0.4); const c = new THREE.Vector3(); near.forEach((v) => c.add(v)); c.divideScalar(near.length); c.x = mx; return c; };


// ---------- ink / normal-depth contract ----------
const ndMat = new THREE.ShaderMaterial({
  vertexShader: `varying vec3 vN; varying float vD; void main(){ vN = normalize(normalMatrix*normal); vec4 mv = modelViewMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying vec3 vN; varying float vD; void main(){ vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n; gl_FragColor = vec4(n*.5+.5, vD); }`,
  side: THREE.DoubleSide,
});
const cardNd = (map) => new THREE.ShaderMaterial({
  uniforms: { map: { value: map } },
  vertexShader: `varying vec2 vUv; varying float vD; void main(){ vUv=uv; vec4 mv = modelViewMatrix*vec4(position,1.); vD=-mv.z; gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `uniform sampler2D map; varying vec2 vUv; varying float vD; void main(){ if(texture2D(map,vUv).a<.5) discard; gl_FragColor=vec4(0.,0.,0.,vD); }`,
  side: THREE.DoubleSide,
});

// ---------- helpers ----------
const add = (geo, mat, x = 0, y = 0, z = 0, parent = scene, opts = {}) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = opts.cast ?? true; m.receiveShadow = true; parent.add(m); return m;
};
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
/** box with world-scaled UVs per face (1 tile per `t` metres) */
const tbox = (w, h, d, t = 2) => {
  const g = box(w, h, d), uv = g.attributes.uv;
  const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; uv.setXY(i, uv.getX(i) * dims[f][0] / t, uv.getY(i) * dims[f][1] / t); }
  return g;
};
const plane = (w, d, mat, x, y, z, t = 4, parent = scene) => { const g = new THREE.PlaneGeometry(w, d); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / t, uv.getY(i) * d / t);
  const m = add(g, mat, x, y, z, parent, { cast: false }); m.rotation.x = -Math.PI / 2; return m; };

// ---------- sky ----------
const skyU = { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3() }, sunCol: { value: new THREE.Color() }, sunSize: { value: 0 } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(2000, 32, 16), new THREE.ShaderMaterial({
  uniforms: skyU, side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform vec3 top, hor, sunDir, sunCol; uniform float sunSize; varying vec3 vP;
    void main(){ float h = clamp(vP.y,0.,1.); vec3 c = mix(hor, top, pow(h, .55)); if(vP.y<0.) c = hor;
      float s = dot(normalize(vP), normalize(sunDir)); c += sunCol * (smoothstep(1.-sunSize, 1.-sunSize*.6, s) + .35*pow(max(s,0.), 24.)*step(.001,sunSize));
      gl_FragColor = vec4(c,1.); }`,
}));
sky.userData.sky = true; scene.add(sky);

// ---------- lights ----------
const hemi = new THREE.HemisphereLight('#ffffff', '#ffffff', 1); scene.add(hemi);
const sun = new THREE.DirectionalLight('#ffffff', 2); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; sun.shadow.radius = 2;
scene.add(sun); scene.add(sun.target);
scene.fog = new THREE.Fog('#ffffff', 40, 600);
// hall lamps (only switched on for the interior shots)
const hallLights = [];
for (const x of [-30, -10, 10, 30]) for (const z of [-18, 4, 22]) { const l = new THREE.PointLight('#ffe2b0', 0, 34, 1.2); l.position.set(x, RH - 2.2, z); scene.add(l); hallLights.push(l); }

// ---------- world ----------
const world = new THREE.Group(); scene.add(world);
const FX0 = -50, FX1 = 50, FZ0 = -36, FZ1 = 36; // factory footprint
const HOLE = { x0: -4, x1: 4, z0: 7, z1: 15 };   // roof hatch the camera flies through
// ground + airfield
plane(2400, 2400, M.grass, 0, -0.02, 0, 6, world);
plane(150, 90, M.concrete, 125, 0.01, 0, 8, world);
plane(500, 22, M.asphalt, 160, 0.02, 70, 10, world);
plane(26, 72, M.concrete, 60, 0.015, 0, 8, world);
// factory walls (east wall has a big open hangar door at z -14..14)
const WT = 0.6;
const wallBox = (w, h, d, x, y, z) => { add(tbox(w, h, d, 3), M.wall, x, y, z, world); };
wallBox(FX1 - FX0, RH, WT, 0, RH / 2, FZ0); wallBox(FX1 - FX0, RH, WT, 0, RH / 2, FZ1);
wallBox(WT, RH, FZ1 - FZ0, FX0, RH / 2, 0);
wallBox(WT, RH, 22, FX1, RH / 2, -25); wallBox(WT, RH, 22, FX1, RH / 2, 25); wallBox(WT, RH - 9, 28, FX1, 9 + (RH - 9) / 2, 0);
// inner wall skin (lighter, faces inwards)
for (const [w, d, x, z] of [[FX1 - FX0 - 1.4, 0.1, 0, FZ0 + 0.36], [FX1 - FX0 - 1.4, 0.1, 0, FZ1 - 0.36], [0.1, FZ1 - FZ0 - 1.4, FX0 + 0.36, 0]]) add(tbox(w, RH, d, 3), M.wallIn, x, RH / 2, z, world, { cast: false });
// windows band on the long walls (outside)
for (let x = FX0 + 6; x < FX1 - 4; x += 8) for (const z of [FZ0 - 0.34, FZ1 + 0.34]) add(box(5, 1.6, 0.1), M.window, x, RH - 2.6, z, world, { cast: false });
// big painted number on the hangar
// floor
plane(FX1 - FX0, FZ1 - FZ0, M.floor, 0, 0.02, 0, 5, world);
// roof slab with a hatch
const RT = 0.5;
const roofPiece = (x0, x1, z0, z1) => add(tbox(x1 - x0, RT, z1 - z0, 4), M.concrete, (x0 + x1) / 2, RH - RT / 2, (z0 + z1) / 2, world);
roofPiece(FX0 - 0.4, HOLE.x0, FZ0 - 0.4, FZ1 + 0.4); roofPiece(HOLE.x1, FX1 + 0.4, FZ0 - 0.4, FZ1 + 0.4);
roofPiece(HOLE.x0, HOLE.x1, FZ0 - 0.4, HOLE.z0); roofPiece(HOLE.x0, HOLE.x1, HOLE.z1, FZ1 + 0.4);
// parapet
for (const [w, d, x, z] of [[FX1 - FX0 + 1, 0.4, 0, FZ0 - 0.2], [FX1 - FX0 + 1, 0.4, 0, FZ1 + 0.2], [0.4, FZ1 - FZ0 + 1, FX0 - 0.2, 0], [0.4, FZ1 - FZ0 + 1, FX1 + 0.2, 0]]) add(tbox(w, 0.7, d, 2), M.concrete, x, RH + 0.35, z, world);
// steel trusses under the roof + hanging lamps
for (let x = FX0 + 5; x < FX1; x += 10) {
  add(box(0.5, 0.9, FZ1 - FZ0 - 1), M.steel, x, RH - 0.9, 0, world, { cast: false });
  for (let z = FZ0 + 4; z < FZ1 - 2; z += 6) { const d = add(box(0.18, 1.6, 0.18), M.steelD, x, RH - 2.1, z, world, { cast: false }); d.rotation.x = 0.5; }
}
for (const x of [-30, -10, 10, 30]) for (const z of [-18, 4, 22]) {
  add(new THREE.CylinderGeometry(0.03, 0.03, 1.6, 6), M.black, x, RH - 1.1, z, world, { cast: false });
  add(new THREE.ConeGeometry(0.9, 0.6, 16, 1, true), M.steelD, x, RH - 2.1, z, world, { cast: false });
  const b = add(new THREE.SphereGeometry(0.28, 12, 8), M.lamp, x, RH - 2.35, z, world, { cast: false }); b.userData.ndSkip = true;
}

// ---------- airplanes ----------
const plaque = (mat, r, x, y, z, parent, rotx = 0) => { const d = add(new THREE.CylinderGeometry(r, r, 0.04, 20), mat, x, y, z, parent, { cast: false }); d.rotation.x = rotx; return d; };
const propMat = new THREE.MeshBasicMaterial({ color: '#c8ccd2', transparent: true, opacity: 0.32, depthWrite: false, side: THREE.DoubleSide });
let FNOSE = null;
const fighter = (skin = null, opts = {}) => {
  const g = new THREE.Group();
  const m = mint('vintage-propeller-fighter-plane', { x: 11 }, { yaw: Math.PI / 2, tint: skin === M.silver ? '#d8dde2' : undefined }); g.add(m);
  if (!FNOSE) FNOSE = noseOf(g);
  const prop = new THREE.Group(); prop.position.set(FNOSE.x + 0.12, FNOSE.y, FNOSE.z); g.add(prop);
  const disc = add(new THREE.CylinderGeometry(1.6, 1.6, 0.02, 28), propMat, 0, 0, 0, prop, { cast: false }); disc.rotation.z = Math.PI / 2; disc.userData.ndSkip = true;
  g.userData.prop = prop; prop.visible = false;
  return g;
};
const recon = () => {
  const g = new THREE.Group();
  const m = mint('vintage-four-engine-bomber', { x: 26 }, { yaw: Math.PI / 2 }); g.add(m);
  m.position.y = -m.userData.size.y * 0.5; const k = m.userData.k;
  let rawBox = null;
  m.traverse((o) => { if (!o.isMesh) return;
    const geo = o.geometry.clone(), pa = geo.attributes.position, uv = geo.attributes.uv; rawBox = new THREE.Box3().setFromBufferAttribute(pa);
    // clean toon colours baked per vertex from the texture (crisp at 4K, no blurry texels), cool grey enemy paint
    const im = o.material.map.image, c = document.createElement('canvas'); c.width = 256; c.height = 256; const x = c.getContext('2d'); x.drawImage(im, 0, 0, 256, 256);
    const px = x.getImageData(0, 0, 256, 256).data, col = new Float32Array(pa.count * 3);
    for (let i = 0; i < pa.count; i++) { const u = Math.min(255, Math.max(0, Math.floor(uv.getX(i) * 256))), v = Math.min(255, Math.max(0, Math.floor(uv.getY(i) * 256))), j = (v * 256 + u) * 4;
      const l = (0.3 * px[j] + 0.59 * px[j + 1] + 0.11 * px[j + 2]) / 255, t = Math.pow(Math.min(1, 0.25 + l * 1.05), 1.1);
      col[i * 3] = t * 0.80; col[i * 3 + 1] = t * 0.84; col[i * 3 + 2] = t * 0.92; }
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
    // cut the solid canopy bump away: the pilot sits in an open cockpit under our own glass
    const idx = geo.index.array, keep = [];
    for (let t = 0; t < idx.length; t += 3) { let cut = true; for (let e = 0; e < 3; e++) { const v = idx[t + e], X = pa.getX(v), Y = pa.getY(v), Z = pa.getZ(v); if (!(Z > 0.2 && Z < 0.38 && Y > 0.036 && Math.abs(X) < 0.043)) { cut = false; break; } } if (!cut) keep.push(idx[t], idx[t + 1], idx[t + 2]); }
    geo.setIndex(keep); o.geometry = geo;
    o.material = toon({ vertexColors: true, color: '#ffffff' }); });
  const cy = (rawBox.min.y + rawBox.max.y) / 2, cz = (rawBox.min.z + rawBox.max.z) / 2;
  const L = (zr, yr) => [(zr - cz) * k, (yr - cy) * k];
  const [ckx, sill] = L(0.29, 0.054);
  // cockpit tub (open, dark inside), seat, instrument panel
  const deck = add(new THREE.CircleGeometry(1, 48), toon({ color: '#2f343c', side: THREE.DoubleSide }), ckx, sill - 0.26, 0, g, { cast: false }); deck.rotation.x = -Math.PI / 2; deck.scale.set(1.3, 0.62, 1);
  const wall = add(new THREE.CylinderGeometry(1, 1, 0.3, 64, 1, true), toon({ color: '#3a3f47', side: THREE.DoubleSide }), ckx, sill - 0.13, 0, g, { cast: false }); wall.scale.set(1.3, 1, 0.62);
  add(new THREE.BoxGeometry(0.08, 0.16, 0.5), toon({ color: '#454b55' }), ckx + 1.0, sill + 0.06, 0, g, { cast: false });
  for (const dz of [-0.25, 0, 0.25]) { const d = add(new THREE.CylinderGeometry(0.04, 0.04, 0.02, 14), toon({ color: '#e8e4d8' }), ckx + 0.95, sill + 0.08, dz * 0.6, g, { cast: false }); d.rotation.z = Math.PI / 2; }
  // glass canopy + frame
  const glass = add(new THREE.SphereGeometry(1, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#cfeaff', transparent: true, opacity: 0.2, depthWrite: false, side: THREE.DoubleSide }), ckx, sill, 0, g, { cast: false });
  glass.scale.set(1.3, 0.78, 0.6); glass.userData.ndSkip = true; glass.renderOrder = 4;
  const frameM = toon({ color: '#3b4048' });
  const ring = (sx, sy, sz, rx_, ry_, x0) => { const r = add(new THREE.TorusGeometry(1, 0.025, 8, 64, Math.PI), frameM, x0, sill, 0, g, { cast: false }); r.scale.set(sx, sy, sz); r.rotation.set(rx_, ry_, 0); return r; };
  ring(1.3, 0.78, 1, 0, 0, ckx);                                // spine bar (along the length)
  for (const f of [-0.55, 0.0, 0.55]) { const w = Math.sqrt(1 - f * f); ring(0.6 * w, 0.78 * w, 1, 0, Math.PI / 2, ckx + f * 1.3); } // hoops across
  const base = add(new THREE.TorusGeometry(1, 0.035, 8, 64), frameM, ckx, sill, 0, g, { cast: false }); base.scale.set(1.3, 0.6, 1); base.rotation.x = Math.PI / 2;
  const shine = add(new THREE.PlaneGeometry(0.08, 0.6), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.55, depthWrite: false }), ckx - 0.55, sill + 0.45, 0.42, g, { cast: false });
  shine.rotation.set(-0.5, 0, 0.6); shine.userData.ndSkip = true; shine.renderOrder = 5;
  g.userData.cockpit = { x: ckx, sill };
  g.userData.props = [];
  return g;
};
// assembly hall: three rows of planes at different stages
const hallPlanes = [];
[[-36, -20], [-20, -20], [-4, -20], [12, -20], [28, -20], [-36, -4], [-20, -4], [16, -2], [32, -4], [-30, 24], [-14, 24], [20, 24], [36, 24]].forEach(([x, z], i) => {
  const p = fighter(i % 3 === 1 ? M.silver : M.olive, { noWings: i % 5 === 3 }); p.position.x = x; p.position.z = z; p.rotation.y = i % 2 ? 0.05 : -0.04; world.add(p); hallPlanes.push(p);
});
// work stands: step ladders and workbenches next to the planes
{ const r = P.rng(31);
  for (const [x, z] of [[-36, -16.0], [-4, -16.0], [28, -16.0], [-20, -0.2], [-14, 20.5], [32, -0.4]]) { const l = mint('step-ladder', { y: 2.4 }); l.position.set(x + 2.5, 0, z); l.rotation.y = r() * 0.6; world.add(l);
    const wb = mint('wooden-workbench', { x: 2.2 }); wb.position.set(x - 2.5, 0, z + 0.6); world.add(wb); } }
// crates, toolboxes and oil drums
{ const r = P.rng(5); const kinds = [['low-poly-wooden-supply-crate', { x: 1.6 }], ['red-oil-drum', { y: 1.1 }], ['red-metal-toolbox', { x: 0.9 }], ['low-poly-wooden-supply-crate', { x: 1.3 }], ['red-oil-drum', { y: 1.1 }]];
  for (let i = 0; i < 34; i++) { const x = -44 + r() * 88, z = -32 + r() * 64; if (Math.abs(z - 10) < 7 && Math.abs(x) < 8) continue; if (hallPlanes.some((p) => Math.hypot(p.position.x - x, p.position.z - z) < 7)) continue;
    const [n, fit] = kinds[i % kinds.length]; const o = mint(n, fit); o.position.set(x, 0, z); o.rotation.y = r() * 6; world.add(o);
    if (n === 'red-oil-drum' && r() < 0.6) { const o2 = mint(n, fit); o2.position.set(x + 1.2, 0, z + 0.3); world.add(o2); } } }
// parked planes on the apron + one rolling out
const apron = [];
for (let i = 0; i < 6; i++) { const p = fighter(M.olive); p.position.set(100 + (i % 3) * 18, 0, -24 + Math.floor(i / 3) * 34); p.rotation.y = Math.PI; world.add(p); apron.push(p); }
const rollout = fighter(M.olive); world.add(rollout);
// hangars + warehouses on the airfield
{ const hg = mint('aircraft-hangar', { z: 34 }); hg.position.set(122, 0, 46); hg.rotation.y = Math.PI; world.add(hg);
  const hg2 = mint('aircraft-hangar', { z: 34 }); hg2.position.set(162, 0, -40); world.add(hg2);
  for (const [x, z, r_] of [[70, -70, 0], [-90, 60, Math.PI], [-80, -75, 0.3]]) { const wh = mint('low-poly-warehouse', { x: 30 }); wh.position.set(x, 0, z); wh.rotation.y = r_; world.add(wh); } }

// ---------- the fake town on the roof ----------
const town = new THREE.Group(); town.position.y = RH; world.add(town);
const TY = 0.02;
// lawns everywhere, streets on top
plane(FX1 - FX0, FZ1 - FZ0, M.lawn, 0, TY, 0, 5, town);
const street = (w, d, x, z) => { plane(w, d, M.asphalt, x, TY + 0.03, z, 6, town); };
street(FX1 - FX0, 6, 0, 0); street(6, FZ1 - FZ0, -24, 0); street(6, FZ1 - FZ0, 24, 0);
// centre dashes
for (let x = FX0 + 2; x < FX1 - 2; x += 4) if (Math.abs(x + 24) > 4 && Math.abs(x - 24) > 4) plane(1.6, 0.18, M.white, x, TY + 0.05, 0, 2, town);
// sidewalks
for (const z of [-3.6, 3.6]) plane(FX1 - FX0, 1.2, M.concrete, 0, TY + 0.04, z, 2, town);
// hatch frame around the hole (looks like a garden shed foundation)
for (const [w, d, x, z] of [[8.6, 0.3, 0, HOLE.z0 - 0.15], [8.6, 0.3, 0, HOLE.z1 + 0.15], [0.3, 8.6, HOLE.x0 - 0.15, 11], [0.3, 8.6, HOLE.x1 + 0.15, 11]]) add(tbox(w, 0.4, d, 1), M.door, x, 0.2, z, town);
const houses = [];
const SID = [M.sidY, M.sidB, M.sidW, M.sidP, M.sidG], SHN = [M.shingle, M.shingleB, M.shingleG];
const HOUSES = ['cartoon-suburban-house', 'simple-house', 'low-poly-suburban-house', 'one-story-small-house', 'low-poly-cottage'];
const house = (x, z, w, d, h, rot, i, parent = town) => {
  const g = mint(HOUSES[i % HOUSES.length], { x: w + 1.4, y: h * 1.9, z: d + 1.2 }); g.position.set(x, 0, z); g.rotation.y = rot; parent.add(g);
  if (parent === town) houses.push(g); return g;
};
// two rows along the main street, facing it
const rh = P.rng(12); let hi = 0;
for (const zs of [-1, 1]) for (let x = FX0 + 6; x < FX1 - 3; x += 10.5) {
  if (Math.abs(x + 24) < 5 || Math.abs(x - 24) < 5) continue;
  if (zs > 0 && Math.abs(x) < 13) continue; // the hatch + the spy-shot camera
  house(x + (rh() - 0.5) * 1.5, zs * (10 + rh() * 1.5), 6 + rh() * 1.6, 5 + rh() * 1.2, 3.2 + rh() * 0.9, zs > 0 ? Math.PI : 0, hi++);
}
// back rows
for (const zs of [-1, 1]) for (let x = FX0 + 8; x < FX1 - 3; x += 13) { if (Math.abs(x + 24) < 5 || Math.abs(x - 24) < 5) continue; house(x, zs * 27, 6.5, 5.5, 3.4, zs > 0 ? Math.PI : 0, hi++); }
// trees
const TREES = ['low-poly-oak-tree', 'cartoon-oak-tree', 'low-poly-maple-tree', 'low-poly-oak-tree'];
let treeI = 0;
const tree = (x, z, s = 1, parent = town) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); parent.add(g);
  const t = mint(TREES[treeI++ % TREES.length], { y: 5.2 }); t.rotation.y = treeI * 1.7; g.add(t); return g; };
const bush = (x, z, s = 1, parent = town) => { const b = mint('low-poly-bush', { y: 1.1 * s }); b.position.set(x, 0, z); b.rotation.y = x * 3.1; parent.add(b); return b; };
const rt = P.rng(44);
for (let i = 0; i < 40; i++) { const x = FX0 + 3 + rt() * (FX1 - FX0 - 6), z = (rt() < 0.5 ? -1 : 1) * (5 + rt() * 26); if (Math.abs(x + 24) < 4.5 || Math.abs(x - 24) < 4.5) continue; if (houses.some((h) => Math.hypot(h.position.x - x, h.position.z - z) < 4.8)) continue; if (Math.abs(x) < 6 && z > 5 && z < 17) continue; if (x > 25 && x < 37 && z > -24 && z < -13) continue; if (x > -11 && x < -3 && z > 4 && z < 9) continue; if (x > -36 && x < -24 && z > -10 && z < 0) continue; tree(x, z, 0.8 + rt() * 0.5); }
// street trees along the sidewalk
for (let x = FX0 + 4; x < FX1 - 2; x += 7) for (const z of [-4.6, 4.6]) if (Math.abs(x + 24) > 4.5 && Math.abs(x - 24) > 4.5 && rt() < 0.6) { if (x > -37 && x < -24 && z < 0) continue; tree(x + rt(), z, 0.6); }
// white picket fences in front of the houses (mint fence sections)
for (const zs of [-1, 1]) for (let x = FX0 + 2.6; x < FX1 - 1; x += 3.0) { if (Math.abs(x + 24) < 4.6 || Math.abs(x - 24) < 4.6) continue; if (zs > 0 && Math.abs(x) < 5) continue; if (zs < 0 && x > -35 && x < -25) continue;
  const fe = mint('white-picket-fence-section', { y: 1.0 }, { sx: 3.02 / 1.41, cast: false }); fe.position.set(x, 0, zs * 5.0); town.add(fe); }
// bushes along the fences, mailboxes + hydrants by the street
{ const rb = P.rng(61);
  for (let x = FX0 + 3; x < FX1 - 2; x += 5.2) for (const zs of [-1, 1]) { if (Math.abs(x + 24) < 5 || Math.abs(x - 24) < 5 || rb() < 0.45) continue; if (x > -11 && x < -3 && zs > 0) continue; if (Math.abs(x) < 6 && zs > 0) continue; if (zs < 0 && x > -37 && x < -24) continue; bush(x + rb(), zs * (6.0 + rb() * 0.6), 0.8 + rb() * 0.5); }
  for (const h of houses) { if (Math.abs(h.position.z) > 15) continue; const zs = Math.sign(h.position.z); if (rb() < 0.35) continue; if (zs < 0 && h.position.x > -38 && h.position.x < -24) continue;
    const mb = mint('rural-metal-mailbox', { y: 1.25 }); mb.position.set(h.position.x + 2.4, 0, zs * 4.45); mb.rotation.y = zs > 0 ? Math.PI / 2 : -Math.PI / 2; town.add(mb); }
  for (const [x, z] of [[-40.5, 3.4], [-8.5, -3.4], [30.5, 3.4], [-45, -3.4]]) { const hy = mint('low-poly-fire-hydrant', { y: 0.85 }); hy.position.set(x, 0, z); town.add(hy); }
  for (const [x, z] of [[-17, -3.5], [10.5, 3.5], [40.5, -3.5]]) { const tc = mint('galvanized-metal-trash-can', { y: 1.0 }); tc.position.set(x, 0, z); town.add(tc); }
  const mw = mint('red-push-lawn-mower', { z: 1.6 }); mw.position.set(-36.5, 0, -6.6); mw.rotation.y = 2.2; town.add(mw); }
// toy cars (light plywood props)
const car = (col, i) => { const n = i % 2 || i === 9 ? 'cartoon-vintage-car' : 'low-poly-vintage-car';
  const g = mint(n, i === 9 ? { z: 3.3, y: 1.6 } : { z: 4.2, y: 2.0 }, { yaw: Math.PI / 2, tint: col }); return g; };
const cars = [];
[['#ffffff', 14, 1.8, 0], ['#ffd2c8', -34, -1.8, Math.PI], ['#ffffff', 36, 1.8, 0], ['#d0f0ff', -40, -1.8, Math.PI], ['#fff1c8', 18, 1.8, 0]].forEach(([c, x, z, r], i) => { const k = car(c, i === 4 ? 9 : i); k.position.set(x, 0, z); k.rotation.y = r; town.add(k); cars.push(k); });
const toyCar = cars[4]; // the one a worker lifts
// laundry line behind a house
const lineG = new THREE.Group(); lineG.position.set(31, 0, -16.5); town.add(lineG);
for (const x of [-3.5, 3.5]) add(new THREE.CylinderGeometry(0.07, 0.07, 2.3, 8), M.white, x, 1.15, 0, lineG);
const rope = add(new THREE.CylinderGeometry(0.015, 0.015, 7, 4), M.black, 0, 2.15, 0, lineG, { cast: false }); rope.rotation.z = Math.PI / 2;
const laundry = []; const LCOL = ['#e15b5b', '#f4f1ea', '#5b8fe1', '#f2c14e', '#8fd18a'];
for (let i = 0; i < 5; i++) { const m = add(new THREE.PlaneGeometry(0.8, 1.0, 4, 4), toon({ color: LCOL[i], side: THREE.DoubleSide }), -2.6 + i * 1.3, 1.65, 0, lineG); m.userData.base = m.geometry.attributes.position.array.slice(); laundry.push(m); }
// a bench + street lamps
{ const be = mint('wooden-park-bench', { x: 2.0 }); be.position.set(32.7, 0, -15.0); be.rotation.y = Math.PI; town.add(be); }
for (let x = FX0 + 9; x < FX1; x += 14) for (const z of [4.3]) { if (Math.abs(x) < 6 || Math.abs(x - 15) < 2) continue; const lp = mint('low-poly-street-lamp', { y: 4.0 }); lp.position.set(x, 0, z); town.add(lp); }
// the tree the set designer "plants" in shot 2
const newTree = tree(-6.1, 6.6, 0.01);

// ---------- the real town around the factory + far hills ----------
{ const r = P.rng(77);
  for (let i = 0; i < 46; i++) { const a = r() * Math.PI * 2, d = 90 + r() * 240, x = Math.cos(a) * d, z = Math.sin(a) * d; if (x > 60 && x < 200 && Math.abs(z) < 90) continue;
    house(x, z, 7 + r() * 2, 6, 3.6, r() * 6, i, world); }
  for (let i = 0; i < 80; i++) { const a = r() * Math.PI * 2, d = 70 + r() * 300, x = Math.cos(a) * d, z = Math.sin(a) * d; if (x > 60 && x < 200 && Math.abs(z) < 90) continue; tree(x, z, 1 + r() * 0.6, world); }
  for (let i = 0; i < 16; i++) { const a = r() * Math.PI * 2, d = 520 + r() * 300; const h = add(new THREE.SphereGeometry(70 + r() * 60, 20, 10), i % 2 ? M.hill : M.hillFar, Math.cos(a) * d, -20, Math.sin(a) * d, world, { cast: false }); h.scale.y = 0.45 + r() * 0.3; }
  for (let i = 0; i < 12; i++) { const a = r() * Math.PI * 2, d = 1000 + r() * 300, hh = 180 + r() * 140; add(new THREE.ConeGeometry(160 + r() * 80, hh, 7), M.mount, Math.cos(a) * d, hh / 2 - 10, Math.sin(a) * d, world, { cast: false }); }
}
// clouds: painted billboards far away (no fog, no ink)
const clouds = [];
{ const r = P.rng(90);
  for (let i = 0; i < 18; i++) {
    const c = document.createElement('canvas'); c.width = 600; c.height = 400; const pen = new T.Pen(c.getContext('2d')); pen.ol = 0;
    pen.g.translate(300, 200); pen.g.scale(1.4, 1.2); pen.g.translate(-300, -200); T.fxCloud(pen, i + 1);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.667), new THREE.MeshBasicMaterial({ map: P.tex(c), transparent: true, fog: false, depthWrite: false }));
    const a = r() * Math.PI * 2, d = 900 + r() * 400; m.position.set(Math.cos(a) * d, 200 + r() * 260, Math.sin(a) * d); m.scale.setScalar(260 + r() * 200);
    m.userData.ndSkip = true; m.renderOrder = -1; scene.add(m); clouds.push(m);
  } }
// the enemy recon plane
const spy = recon(); scene.add(spy);

// ---------- cards ----------
const CW = 1500, CH = 2500, CM = 2.25;
const cardGeo = new THREE.PlaneGeometry(CM * 0.6, CM); cardGeo.translate(0, CM / 2 - CM * 0.025, 0);
const blobTex = P.tex(P.radial('20,14,30', 0.6));
class Card {
  constructor() {
    [this.c, this.g] = cv(CW, CH);
    this.t = new THREE.CanvasTexture(this.c); this.t.colorSpace = THREE.SRGBColorSpace; this.t.anisotropy = 4;
    this.mat = new THREE.MeshBasicMaterial({ map: this.t, transparent: true, alphaTest: 0.02, side: THREE.DoubleSide, fog: true });
    this.mesh = new THREE.Mesh(cardGeo, this.mat); this.mesh.userData.nd = cardNd(this.t); this.mesh.castShadow = true;
    this.mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: this.t, alphaTest: 0.5 });
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, fog: true }));
    this.blob.rotation.x = -Math.PI / 2; this.blob.userData.ndSkip = true; this.blob.renderOrder = 1;
    scene.add(this.mesh); scene.add(this.blob); this.key = ''; this.mesh.visible = this.blob.visible = false;
  }
  draw(key, fn) {
    if (key === this.key) return; this.key = key;
    const g = this.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, CW, CH); g.setTransform(CW / 600, 0, 0, CH / 1000, 0, 0);
    const p = new T.Pen(g); fn(p); this.t.needsUpdate = true;
  }
}
const cards = []; const getCard = (i) => cards[i] || (cards[i] = new Card());

// ---------- render targets & post ----------
const rtColor = new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType });
const rtNd = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const rtInk = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
const fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fsGeo = new THREE.PlaneGeometry(2, 2);
const fs = (mat) => { const s = new THREE.Scene(); s.add(new THREE.Mesh(fsGeo, mat)); return s; };
const inkU = { col: { value: rtColor.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, px: { value: 1.6 }, fogCol: { value: new THREE.Color() },
  sat: { value: 1.08 }, lift: { value: new THREE.Color(0, 0, 0) }, gain: { value: new THREE.Color(1, 1, 1) }, vig: { value: 0.22 }, flash: { value: 0 } };
const inkScene = fs(new THREE.ShaderMaterial({ uniforms: inkU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D col, nd; uniform vec2 res; uniform float px, sat, vig, flash; uniform vec3 fogCol, lift, gain; varying vec2 vUv;
  float edgeAt(vec2 uv, float r){
    vec4 c = texture2D(nd, uv); if (dot(c.rgb,c.rgb) < .01) return 0.; float d = c.a; vec3 n = c.rgb*2.-1.;
    float e = 0.; float rr = r * clamp(7./d, .62, 1.25);
    for (int i=0;i<16;i++){ float a = float(i)*.785398 + (i>7 ? .39 : 0.); float k = i>7 ? .5 : 1.;
      vec2 o = vec2(cos(a), sin(a))*rr*k/res; vec4 s = texture2D(nd, uv+o);
      float ds = s.a; bool card = dot(s.rgb,s.rgb) < .01;
      if (card && ds > 0.) continue;
      if (card) ds = 1e4;
      vec3 ns = s.rgb*2.-1.;
      e = max(e, smoothstep(.006, .02, (ds - d)/d));
      if (!card && abs(ds-d)/d < .06) e = max(e, smoothstep(.88, .72, dot(n, ns)) * .9);
    }
    return e * (1. - smoothstep(140., 520., d)*.8);
  }
  void main(){
    vec3 c = texture2D(col, vUv).rgb;
    float e = edgeAt(vUv, px);
    c = mix(c, vec3(.012,.01,.014), e);
    float l = dot(c, vec3(.299,.587,.114)); c = mix(vec3(l), c, sat);
    c = c*gain + lift;
    vec2 q = vUv-.5; c *= 1. - vig*dot(q*vec2(1.,.75), q*vec2(1.,.75))*2.2;
    c = mix(c, vec3(1.), flash);
    gl_FragColor = vec4(c,1.); }` }));
const dofU = { src: { value: rtInk.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, focus: { value: 5 }, cinf: { value: 0 }, near: { value: 1 } };
const dofScene = fs(new THREE.ShaderMaterial({ uniforms: dofU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D src, nd; uniform vec2 res; uniform float focus, cinf, near; varying vec2 vUv;
  float coc(vec2 uv){ float d = texture2D(nd, uv).a; if (d <= 0.) d = 2000.; float k = 1. - focus/d; return k > 0. ? cinf*k : min(-k*cinf*near, cinf*1.4); }
  void main(){
    float c0 = coc(vUv);
    if (cinf < .5 || c0 < .6) { gl_FragColor = linearToOutputTexel(vec4(texture2D(src, vUv).rgb, 1.)); return; }
    vec3 acc = vec3(0.); float wsum = 0.;
    for (int i=0;i<48;i++){ float fi = float(i); float r = sqrt((fi+.5)/48.); float a = fi*2.39996;
      vec2 o = vec2(cos(a), sin(a))*r*c0/res; float cs = coc(vUv+o);
      float w = smoothstep(r*c0-1.5, r*c0+.5, cs + .5);
      acc += texture2D(src, vUv+o).rgb*w; wsum += w; }
    gl_FragColor = linearToOutputTexel(vec4(acc/max(wsum,1e-3), 1.)); }` }));
dofScene.children[0].material.toneMapped = false;

// ---------- per-frame state ----------
const tmpV = new THREE.Vector3();
function applyLight(L) {
  hemi.color.set(L.sky); hemi.groundColor.set(L.ground); hemi.intensity = L.hemi;
  sun.color.set(L.sun); sun.intensity = L.sunI;
  scene.fog.color.set(L.fog); scene.fog.near = L.fogNear; scene.fog.far = L.fogFar;
  skyU.top.value.set(L.skyTop); skyU.hor.value.set(L.skyHor); skyU.sunCol.value.set(L.sunDisc || '#000'); skyU.sunSize.value = L.sunSize || 0;
  inkU.sat.value = L.sat; inkU.gain.value.set(L.gain || '#ffffff'); inkU.lift.value.set(L.lift || '#000000');
  for (const l of hallLights) l.intensity = L.hall || 0;
}
function placeSun(L, focus) {
  const az = rx(L.az), el = rx(L.el); tmpV.set(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  skyU.sunDir.value.copy(tmpV);
  sun.position.copy(focus).addScaledVector(tmpV, 120); sun.target.position.copy(focus);
  const ext = L.shadowExt || 30, sc = sun.shadow.camera; sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = 300; sc.updateProjectionMatrix();
}

function worldState(S, f) {
  // propellers
  for (const p of hallPlanes) p.userData.prop.visible = false;
  for (const p of apron) p.userData.prop.visible = true; rollout.userData.prop.visible = true;
  hallPlanes[2].userData.prop.rotation.x = f * 0.9; // the hook plane is running
  for (const p of apron) p.userData.prop.rotation.x = f * 0.7;
  // the planted tree pops up (shot 2)
  const k = S.treeGrow ?? 1; newTree.scale.setScalar(Math.max(0.01, k)); newTree.visible = k > 0.02;
  // toy car lifted (shot 3)
  const lift = S.carLift || 0; toyCar.position.y = lift * 1.25; toyCar.rotation.z = lift * 0.35; toyCar.rotation.x = lift * 0.08;
  // laundry: pieces appear one by one and flap
  laundry.forEach((m, i) => { m.visible = i < (S.laundry ?? 5); const pa = m.geometry.attributes.position, b = m.userData.base;
    for (let j = 0; j < pa.count; j++) { const x = b[j * 3], y = b[j * 3 + 1]; pa.setZ(j, Math.sin(f * 0.16 + x * 3 + i) * 0.07 * (0.5 - y)); } pa.needsUpdate = true; });
  // the plane rolling out of the hangar (last shot)
  rollout.visible = S.rollout != null; if (S.rollout != null) { rollout.position.set(36 + S.rollout * 40, 0, 2); rollout.rotation.y = 0; rollout.userData.prop.rotation.x = f * 0.9; }
  // recon plane
  const pl = planeAt(f); spy.visible = !!pl.on; spy.position.set(...pl.pos); spy.rotation.set(0, PLANE_YAW, pl.bank || 0);
  for (const pr of spy.userData.props) pr.rotation.x = f * 0.8;
}

function drawActors(list, cam) {
  cards.forEach((c) => { c.mesh.visible = c.blob.visible = false; });
  list.forEach((a, i) => {
    const c = getCard(i);
    c.draw(a.key, a.draw);
    c.mesh.visible = true; c.mesh.position.set(a.x, a.y, a.z);
    const s = a.s || 1; c.mesh.scale.set(s * (a.flip ? -1 : 1), s, s);
    c.mesh.rotation.set(0, Math.atan2(cam.position.x - a.x, cam.position.z - a.z) + (a.yaw || 0), a.roll || 0);
    c.mat.color.set(a.tint || '#ffffff'); c.mat.opacity = a.alpha ?? 1;
    c.mesh.castShadow = a.shadow !== false;
    c.mesh.renderOrder = a.order || 2;
    if (a.blob !== false) { c.blob.visible = true; c.blob.position.set(a.x, (a.ground ?? a.y) + 0.03, a.z); c.blob.scale.set(0.95 * s, 0.6 * s, 1); }
  });
}

const swapForNd = (on) => {
  scene.traverse((o) => {
    if (!o.isMesh) return;
    if (on) {
      o.userData.mat0 = o.material;
      if (o.userData.ndSkip) { o.userData.vis0 = o.visible; o.visible = false; return; }
      if (o === sky || o.userData.sky) { o.userData.vis0 = o.visible; o.visible = false; return; }
      o.material = o.userData.nd || ndMat;
    } else {
      o.material = o.userData.mat0; if (o.userData.vis0 !== undefined) { o.visible = o.userData.vis0; delete o.userData.vis0; }
    }
  });
};

window.renderFrame = (f) => {
  const S = shotAt(f), L = lightFor(S, f), C = camAt(f);
  applyLight(L);
  camera.position.set(...C.pos); camera.up.set(0, 1, 0); camera.lookAt(...C.look); camera.rotateZ(rx(C.roll || 0));
  camera.fov = C.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  const W_ = worldAt(f); worldState(W_, f);
  placeSun(L, new THREE.Vector3(...(C.shadowAt || C.look)));
  drawActors([...actorsAt(f, T), ...fxAt(f, T)], camera);
  sky.position.copy(camera.position);
  for (const c of clouds) c.quaternion.copy(camera.quaternion);
  renderer.setRenderTarget(rtColor); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(scene, camera);
  const fog = scene.fog; scene.fog = null; const sm = renderer.shadowMap.enabled; renderer.shadowMap.enabled = false; renderer.shadowMap.autoUpdate = false;
  swapForNd(true); renderer.setRenderTarget(rtNd); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, camera); swapForNd(false);
  scene.fog = fog; renderer.shadowMap.enabled = sm; renderer.shadowMap.autoUpdate = true;
  const D = dofAt(f);
  inkU.px.value = 2.5 * PXK; inkU.flash.value = C.flash || 0; inkU.vig.value = L.vig ?? 0.22;
  renderer.setRenderTarget(rtInk); renderer.render(inkScene, fsCam);
  dofU.focus.value = D.focus; dofU.cinf.value = D.cinf * PXK; dofU.near.value = D.near ?? 1;
  renderer.setRenderTarget(null); renderer.render(dofScene, fsCam);
  return true;
};
window.TOTAL = TOTAL;
window.ready = true;
