import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { GLTFLoader } from './lib/jsm/GLTFLoader.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, lightFor, actorsAt, worldAt, fxAt, setGeom } from './story.js';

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
  if (opts.tint || opts.emissive) o.traverse((q) => { if (!q.isMesh) return; const key = q.material.uuid + opts.tint + opts.emissive;
    if (!tintCache.has(key)) { const t = q.material.clone(); if (opts.tint) t.color.multiply(new THREE.Color(opts.tint)); if (opts.emissive) t.emissive = new THREE.Color(opts.emissive); tintCache.set(key, t); } q.material = tintCache.get(key); });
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
// night lights: campfire + truck work lamps (only on at night)
const nightLights = [];
for (const [x, y, z, c, r] of [[-18, 1.2, 2, '#ff9a4a', 22], [6, 3.2, 4.5, '#ffe2b0', 18], [16, 3.2, -5.5, '#ffe2b0', 18]]) { const l = new THREE.PointLight(c, 0, r, 1.3); l.position.set(x, y, z); scene.add(l); nightLights.push(l); }
// ---------- world: a WWII bomber airfield ----------
const world = new THREE.Group(); scene.add(world);
const runwayT = (() => { const [c, g] = cv(512, 512), r = P.rng(31); g.fillStyle = '#8d8f93'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) { g.fillStyle = hsl(220, 5, 40 + r() * 30, 0.4); g.fillRect(r() * 512, r() * 512, 3, 3); }
  for (let i = 0; i < 14; i++) { g.fillStyle = hsl(30, 6, 36, 0.22); g.beginPath(); g.ellipse(r() * 512, r() * 512, 20 + r() * 50, 6 + r() * 12, 1.57, 0, 7); g.fill(); }
  g.fillStyle = '#f3f1ea'; g.fillRect(246, 60, 20, 300); g.fillRect(14, 0, 14, 512); g.fillRect(484, 0, 14, 512);
  g.fillStyle = 'rgba(30,30,30,0.25)'; for (let y = 0; y < 512; y += 128) g.fillRect(0, y, 512, 2); return c; })();
const apronT = (() => { const [c, g] = cv(256, 256), r = P.rng(12); g.fillStyle = '#a6a49c'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 900; i++) { g.fillStyle = hsl(40, 6, 50 + r() * 28, 0.4); g.fillRect(r() * 256, r() * 256, 2, 2); }
  for (let i = 0; i < 5; i++) { g.fillStyle = 'rgba(40,35,30,0.16)'; g.beginPath(); g.ellipse(r() * 256, r() * 256, 18 + r() * 30, 10 + r() * 16, r() * 3, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(60,55,50,0.6)'; g.lineWidth = 2; g.strokeRect(1, 1, 254, 254); return c; })();
const plateT = (() => { const [c, g] = cv(256, 256), r = P.rng(41); const gr = g.createLinearGradient(0, 0, 256, 256); gr.addColorStop(0, '#c9d0d6'); gr.addColorStop(0.5, '#9aa3ab'); gr.addColorStop(1, '#b7bec6');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(255,255,255,${r() * 0.12})`; g.fillRect(r() * 256, r() * 256, 18 + r() * 30, 1.5); }
  for (let i = 0; i < 8; i++) for (const [x, y] of [[14 + i * 32, 14], [14 + i * 32, 242], [14, 14 + i * 32], [242, 14 + i * 32]]) { g.fillStyle = '#5c646c'; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); g.fillStyle = '#e6eaee'; g.beginPath(); g.arc(x - 1.5, y - 1.5, 2.6, 0, 7); g.fill(); }
  g.strokeStyle = '#4c535a'; g.lineWidth = 6; g.strokeRect(3, 3, 250, 250); return c; })();
M.runway = texM(runwayT); M.apron = texM(apronT); M.plate = texM(plateT, 1, 1, '#ffffff'); M.dirt = texM(P.dirt ? P.dirt(7) : apronT);
plane(2600, 2600, M.grass, 0, 0, 0, 6, world);
plane(40, 900, M.runway, 0, 0.03, 0, 40, world);
plane(100, 340, M.apron, -62, 0.025, 10, 10, world);
plane(12, 60, M.apron, -10, 0.027, -60, 10, world); plane(12, 60, M.apron, -10, 0.027, 80, 10, world);
// parking spots: painted rings on the apron
const SPOTS = [-96, -64, -32, 0, 32, 64, 96, 128, 160];
{ const [c, g] = cv(256, 256); g.strokeStyle = '#f2c94c'; g.lineWidth = 9; g.beginPath(); g.arc(128, 128, 112, 0, 7); g.stroke(); g.fillStyle = '#f2c94c'; g.fillRect(122, 10, 12, 236);
  const rm = new THREE.MeshBasicMaterial({ map: P.tex(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  for (const z of SPOTS) { const m = add(new THREE.PlaneGeometry(14, 14), rm, -55, 0.05, z, world, { cast: false }); m.rotation.x = -Math.PI / 2; m.userData.ndSkip = true; } }
plane(100, 120, M.apron, -62, 0.025, 160 + 10, 10, world);

const put = (n, fit, x, z, yaw = 0, opts = {}, parent = world) => { const o = mint(n, fit, opts); o.position.set(x, opts.y || 0, z); o.rotation.y = yaw; parent.add(o); return o; };

// ---------- the bombers ----------
const BSPAN = 26, BOMB = 'vintage-four-engine-bomber';
const tpl = mint(BOMB, { x: BSPAN }); tpl.updateMatrixWorld(true);
const RC = new THREE.Raycaster();
const hitTpl = (o, d) => { RC.set(new THREE.Vector3(...o), new THREE.Vector3(...d)); return RC.intersectObject(tpl, true)[0]; };
// engines (nacelle fronts) and cockpit, measured on the model
const ENG = (() => { const pts = [];
  for (let x = -9; x <= 9; x += 0.1) for (let y = 2.2; y <= 4.2; y += 0.1) { if (Math.abs(x) < 1.6) continue; const h = hitTpl([x, y, 30], [0, 0, -1]); if (h && h.point.z > 4.1) pts.push(h.point); }
  const groups = [[], [], [], []]; pts.forEach((p) => { const i = p.x < -4.8 ? 0 : p.x < 0 ? 1 : p.x < 4.8 ? 2 : 3; groups[i].push(p); });
  return groups.map((G) => { const c = new THREE.Vector3(); G.forEach((p) => c.add(p)); c.divideScalar(Math.max(1, G.length)); c.z = Math.max(...G.map((p) => p.z)); return c; }); })();
const COCK = (() => { let best = null; for (let z = 6.2; z <= 8.6; z += 0.1) { const h = hitTpl([0, 40, z], [0, -1, 0]); if (h && (!best || h.point.y > best.y)) best = h.point.clone(); } return best; })();
window.GEOM = { ENG: ENG.map((v) => v.toArray().map((n) => +n.toFixed(2))), COCK: COCK.toArray().map((n) => +n.toFixed(2)) };
// bullet holes: torn metal around a dark core
const holeTex = (() => { const [c, g] = cv(128, 128), r = P.rng(5); g.translate(64, 64);
  // irregular torn rim (no regular star): random-radius jagged ring, darker shading on one side
  const N = 23, rim = []; for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2 + (r() - 0.5) * 0.12; rim.push([a, 40 + r() * 16 + (i % 3 === 0 ? 6 : 0)]); }
  g.beginPath(); rim.forEach(([a, rr], i) => (i ? g.lineTo : g.moveTo).call(g, Math.cos(a) * rr, Math.sin(a) * rr)); g.closePath();
  const gr = g.createLinearGradient(-50, -50, 50, 50); gr.addColorStop(0, '#e6e8ea'); gr.addColorStop(1, '#8e959b'); g.fillStyle = gr; g.fill(); g.lineWidth = 4; g.strokeStyle = '#2b2320'; g.stroke();
  g.beginPath(); for (let i = 0; i < 17; i++) { const a = i / 17 * Math.PI * 2, rr = 20 + r() * 12; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } g.closePath(); g.fillStyle = '#140f0e'; g.fill();
  g.strokeStyle = 'rgba(40,30,28,0.6)'; g.lineWidth = 3; for (let i = 0; i < 5; i++) { const a = r() * 6.28; g.beginPath(); g.moveTo(Math.cos(a) * 26, Math.sin(a) * 26); g.lineTo(Math.cos(a) * 50, Math.sin(a) * 50); g.stroke(); } return c; })();
const holeMat = new THREE.MeshBasicMaterial({ map: P.tex(holeTex), transparent: true, alphaTest: 0.3, polygonOffset: true, polygonOffsetFactor: -4, depthWrite: false });
const holeGeo = new THREE.PlaneGeometry(1, 1);
const HOLES = (seed, n = { wing: 70, tail: 22, fin: 10, body: 10 }) => { const r = P.rng(seed), out = [];
  const add_ = (h, s) => { if (!h) return; const nrm = h.face.normal.clone().transformDirection(h.object.matrixWorld); out.push({ p: h.point.clone().addScaledVector(nrm, 0.03), n: nrm, s, rot: r() * 6 }); };
  for (let i = 0; i < n.wing * 3 && out.length < n.wing; i++) { const sx = r() < 0.5 ? -1 : 1, x = sx * (2.3 + r() * 10.2), z = 0.3 + r() * 3.4, h = hitTpl([x, 30, z], [0, -1, 0]); if (h && h.point.y < 4.4) add_(h, 0.26 + r() * 0.18); }
  for (let i = 0; i < n.tail; i++) { const sx = r() < 0.5 ? -1 : 1, h = hitTpl([sx * (1.3 + r() * 3.2), 30, -5.3 - r() * 1.6], [0, -1, 0]); if (h) add_(h, 0.22 + r() * 0.14); }
  for (let i = 0; i < n.fin; i++) { const sx = i % 2 ? -1 : 1, h = hitTpl([sx * 20, 4.6 + r() * 2.4, -6.2 - r() * 2], [-sx, 0, 0]); if (h) add_(h, 0.22 + r() * 0.12); }
  for (let i = 0; i < n.body; i++) { const sx = i % 2 ? -1 : 1, h = hitTpl([sx * 20, 2.9 + r() * 1.0, -1 - r() * 4], [-sx, 0, 0]); if (h) add_(h, 0.22 + r() * 0.12); }
  return out; };
const holeMesh = (list) => { const im = new THREE.InstancedMesh(holeGeo, holeMat, list.length), dm = new THREE.Object3D(), Z = new THREE.Vector3(0, 0, 1);
  list.forEach((h, i) => { dm.position.copy(h.p); dm.quaternion.setFromUnitVectors(Z, h.n); dm.rotateZ(h.rot); dm.scale.setScalar(h.s); dm.updateMatrix(); im.setMatrixAt(i, dm.matrix); });
  im.userData.ndSkip = true; im.renderOrder = 3; im.castShadow = false; im.frustumCulled = false; return im; };
// spinning propeller blur discs
const propTex = (() => { const [c, g] = cv(256, 256); const gr = g.createRadialGradient(128, 128, 10, 128, 128, 126); gr.addColorStop(0, 'rgba(40,40,44,0.55)'); gr.addColorStop(0.7, 'rgba(60,60,66,0.28)'); gr.addColorStop(1, 'rgba(60,60,66,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  g.fillStyle = 'rgba(30,30,34,0.35)'; for (const a of [0, 2.09, 4.19]) { g.save(); g.translate(128, 128); g.rotate(a); g.beginPath(); g.ellipse(0, -62, 14, 60, 0, 0, 7); g.fill(); g.restore(); } return c; })();
const propMat = new THREE.MeshBasicMaterial({ map: P.tex(propTex), transparent: true, depthWrite: false, side: THREE.DoubleSide });
const bomber = (seed, holes = true) => { const g = mint(BOMB, { x: BSPAN }); const props = [];
  for (const e of ENG) { const d = new THREE.Mesh(new THREE.CircleGeometry(2.0, 32), propMat); d.position.set(e.x, e.y, e.z + 0.35); d.userData.ndSkip = true; d.visible = false; g.add(d); props.push(d); }
  if (holes) g.add(holeMesh(HOLES(seed))); g.userData.props = props; return g; };
// the hero bomber on the apron (nose to +x, toward the runway)
const HERO = [-55, 0, 0], heroB = bomber(3); heroB.position.set(...HERO); heroB.rotation.y = Math.PI / 2; world.add(heroB);
const toW = (v) => [HERO[0] + v.z, v.y, HERO[2] - v.x];
window.GEOM.ENGW = ENG.map((e) => toW(e).map((n) => +n.toFixed(2))); window.GEOM.COCKW = toW(COCK).map((n) => +n.toFixed(2));
setGeom(window.GEOM);
// the rest of the squadron on the apron (some spots stay empty)
const parked = [];
for (const [z, s] of [[-96, 11], [-64, 12], [-32, 13], [32, 14], [64, 15]]) { const b = bomber(s); b.position.set(-55, 0, z); b.rotation.y = Math.PI / 2; world.add(b); parked.push(b); }
// armour plates: wing slots (generals' plan) and an engine cowl (the mathematician's)
const wingHoles = HOLES(3).filter((h) => h.p.x < -2 && h.n.y > 0.8);
const PLATES = [];
{ const r = P.rng(8); const slots = [];
  for (const h of wingHoles) { if (slots.every((s) => Math.hypot(s.x - h.p.x, s.z - h.p.z) > 1.9)) slots.push(h.p.clone()); }
  slots.slice(0, 9).forEach((p, i) => { const m = add(new THREE.BoxGeometry(1.7, 0.07, 1.25), M.plate, 0, 0, 0, heroB, { cast: true }); m.userData.base = p.clone(); m.userData.yaw = (r() - 0.5) * 0.3; m.visible = false; PLATES.push(m); }); }
const cowls = ENG.map((e) => { const m = add(new THREE.CylinderGeometry(0.95, 0.95, 1.9, 24, 1, true, -Math.PI * 0.62, Math.PI * 1.24), M.plate, e.x, e.y + 0.05, e.z - 1.2, heroB, { cast: true }); m.rotation.x = Math.PI / 2; m.material = toon({ map: P.tex(plateT), side: THREE.DoubleSide }); m.visible = false; return m; });

// ---------- props from mint ----------
put('aircraft-hangar', { x: 46 }, -128, -50, Math.PI / 2); put('aircraft-hangar', { x: 46 }, -128, 40, Math.PI / 2);
put('military-barracks-building', { x: 34 }, -112, 130, Math.PI / 2); put('military-barracks-building', { x: 34 }, -112, -140, Math.PI / 2);
put('metal-water-tower', { y: 20 }, -96, -112, 0.3);
put('airport-windsock', { y: 5 }, 26, 30, -0.4); put('low-poly-wooden-watchtower', { y: 10 }, 30, -70, 0.3);
put('flag-on-pole', { y: 9 }, -92, 92, 0.4);
// ground crew clutter around the hero plane
put('chalkboard-easel', { y: 2.6 }, -40.5, -3.2, 1.15);
put('drafting-table', { x: 1.6 }, -42.4, -6.6, 0.9);
put('step-ladder', { y: 2.6 }, -51.5, 10.5, 0.4);
put('wooden-workbench', { x: 2.2 }, -44, 18.5, 1.3);
put('red-metal-toolbox', { x: 0.7 }, -44.2, 18.2, 0.4, { y: 0.92 }); put('metal-toolbox', { x: 0.6 }, -46.5, 13.5, 0.9);
for (const [x, z, r] of [[-47.5, 16.5, 0.2], [-47, 17.6, 1.1], [-58, 18, 0.4]]) put('red-oil-drum', { y: 1.1 }, x, z, r);
for (const [x, z, r] of [[-45.5, 15.2, 0.3], [-46.2, 15.6, 1.2]]) put('red-fuel-jerry-can', { y: 0.55 }, x, z, r);
for (const [x, z, r] of [[-60, -16, 0.3], [-62, -15, 1.0], [-61, -17.4, 0.6]]) put('wooden-crate', { x: 1.3 }, x, z, r);
put('army-cargo-truck', { z: 7.2 }, -70, 20, 0.3); put('vintage-army-4x4', { z: 4.2 }, -36, 24, -0.6);
for (let x = -150; x <= 60; x += 5.6) for (const z of [-200, 240]) put('wooden-post-and-rail-fence', { x: 5.8 }, x, z, 0);
for (let i = 0; i < 6; i++) put('sandbag-wall-barricade', { x: 4 }, 22 + (i % 2) * 6, -120 + i * 50, 1.57);
// ground detail: instanced grass tufts and little flowers (cheap, adds texture up close)
const ndInst = new THREE.ShaderMaterial({
  vertexShader: `varying float vD; void main(){ vec4 mv = modelViewMatrix*instanceMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying float vD; void main(){ gl_FragColor = vec4(0.5,1.,0.5, vD); }`, side: THREE.DoubleSide });
const paved = (x, z) => Math.abs(x) < 21 || (x > -113 && x < -11 && z > -161 && z < 231) || (Math.abs(x + 10) < 7 && (Math.abs(z + 60) < 31 || Math.abs(z - 80) < 31));
{ const DR = P.rng(77), dm = new THREE.Object3D();
  const spots = []; const zone = (n, x0, x1, z0, z1) => { for (let i = 0; i < n; i++) { const x = x0 + DR() * (x1 - x0), z = z0 + DR() * (z1 - z0); if (!paved(x, z)) spots.push([x, z]); } };
  zone(9000, -30, 60, -160, 260); zone(5000, -140, 60, -230, 300); zone(2500, 20, 120, 120, 340);
  const GR = ['#5f9a2e', '#7bb63a', '#4c8526'].map((c) => toon({ color: c }));
  const tuft = new THREE.ConeGeometry(0.05, 1, 4); tuft.translate(0, 0.5, 0);
  for (let k = 0; k < 3; k++) {
    const list = spots.filter((_, i) => i % 3 === k), im = new THREE.InstancedMesh(tuft, GR[k], list.length * 3);
    list.forEach(([x, z], i) => { for (let j = 0; j < 3; j++) {
      dm.position.set(x + (DR() - 0.5) * 0.18, 0, z + (DR() - 0.5) * 0.18); dm.rotation.set((DR() - 0.5) * 0.6, DR() * 6, (DR() - 0.5) * 0.6);
      const h = 0.22 + DR() * 0.3; dm.scale.set(1, h, 1); dm.updateMatrix(); im.setMatrixAt(i * 3 + j, dm.matrix); } });
    im.userData.nd = ndInst; im.frustumCulled = false; world.add(im); }
  const FL = ['#ffffff', '#ffd83a', '#e8505a', '#b58cf0'];
  const fl = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.045, 1), toon({ color: '#ffffff' }), 2600);
  for (let i = 0; i < 2600; i++) { const [x, z] = spots[Math.floor(DR() * spots.length)];
    dm.position.set(x + 0.2, 0.06 + DR() * 0.08, z + 0.15); dm.rotation.set(0, 0, 0); dm.scale.setScalar(0.8 + DR() * 0.6); dm.updateMatrix();
    fl.setMatrixAt(i, dm.matrix); fl.setColorAt(i, new THREE.Color(FL[i % 4])); }
  fl.userData.nd = ndInst; fl.frustumCulled = false; world.add(fl); }
// nature around the field
const R = P.rng(51);
const TREES = ['low-poly-pine-tree', 'pine-tree', 'cartoon-pine-tree', 'low-poly-birch-tree', 'low-poly-oak-tree', 'cartoon-oak-tree', 'low-poly-maple-tree'];
const clear = (x, z) => (x > -170 && x < 140 && z > -260 && z < 380);
for (let i = 0; i < 420; i++) { const a = R() * Math.PI * 2, d = 150 + R() * 380, x = Math.cos(a) * d - 20, z = Math.sin(a) * d + 40; if (clear(x, z)) continue; put(TREES[i % 7], { y: 8 + R() * 6 }, x, z, R() * 6); }
for (let i = 0; i < 60; i++) { const x = 30 + R() * 100, z = -200 + R() * 500; if (paved(x, z)) continue; put(i % 3 ? 'round-green-bush' : 'tall-wild-grass-clump', { y: 0.9 + R() * 0.8 }, x, z, R() * 6); }
for (let i = 0; i < 16; i++) { const x = 40 + R() * 120, z = -200 + R() * 500; put(i % 2 ? 'mossy-boulder' : 'low-poly-boulder-cluster', { x: 2 + R() * 3 }, x, z, R() * 6); }
put('red-wooden-barn', { x: 14 }, 260, 120, 0.6); put('low-poly-farmhouse', { x: 12 }, 290, 60, 0.2); put('low-poly-windmill', { y: 16 }, 230, -60, 0.8);
put('red-wooden-barn', { x: 12 }, -260, 300, 2.4); put('low-poly-farmhouse', { x: 12 }, -300, -220, 2.9);
for (let i = 0; i < 18; i++) { const a = R() * Math.PI * 2, d = 640 + R() * 300; const h = add(new THREE.SphereGeometry(80 + R() * 60, 20, 10), i % 2 ? M.hill : M.hillFar, Math.cos(a) * d, -20, Math.sin(a) * d, world, { cast: false }); h.scale.y = 0.45 + R() * 0.3; }
for (let i = 0; i < 12; i++) { const a = R() * Math.PI * 2, d = 1050 + R() * 300, hh = 180 + R() * 140; add(new THREE.ConeGeometry(160 + R() * 80, hh, 7), M.mount, Math.cos(a) * d, hh / 2 - 10, Math.sin(a) * d, world, { cast: false }); }
// clouds
const clouds = [];
{ const r = P.rng(90);
  for (let i = 0; i < 22; i++) {
    const c = document.createElement('canvas'); c.width = 600; c.height = 400; const pen = new T.Pen(c.getContext('2d')); pen.ol = 0;
    pen.g.translate(300, 200); pen.g.scale(1.4, 1.2); pen.g.translate(-300, -200); T.fxCloud(pen, i + 1);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.667), new THREE.MeshBasicMaterial({ map: P.tex(c), transparent: true, fog: false, depthWrite: false }));
    const a = r() * Math.PI * 2, d = 900 + r() * 400; m.position.set(Math.cos(a) * d, 200 + r() * 260, Math.sin(a) * d); m.scale.setScalar(260 + r() * 200);
    m.userData.ndSkip = true; m.renderOrder = -1; scene.add(m); clouds.push(m);
  } }
// flying bombers (returning formation, the survivor, the one that falls)
const flyers = [0, 1, 2, 3].map((i) => { const b = bomber(40 + i, i !== 3); b.visible = false; scene.add(b); return b; });

// ---------- the chalk drawing on the easel board ----------
const boardC = cv(1024, 1280), boardTex = new THREE.CanvasTexture(boardC[0]); boardTex.colorSpace = THREE.SRGBColorSpace; boardTex.anisotropy = 8;
const boardMesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1.25), new THREE.MeshBasicMaterial({ map: boardTex, transparent: true }));
boardMesh.userData.ndSkip = true; scene.add(boardMesh);
let boardKey = '';
const drawBoard = (B) => { const key = JSON.stringify(B); if (key === boardKey) return; boardKey = key; const g = boardC[1];
  g.clearRect(0, 0, 1024, 1280); g.save(); g.translate(512, 640); g.lineCap = g.lineJoin = 'round';
  const chalk = (w, col = 'rgba(245,245,238,0.95)') => { g.strokeStyle = col; g.lineWidth = w; g.stroke(); };
  // top-down bomber silhouette (nose up)
  g.beginPath(); g.ellipse(0, -20, 46, 330, 0, 0, Math.PI * 2); chalk(10);
  g.beginPath(); g.moveTo(-46, -120); g.lineTo(-460, -40); g.lineTo(-460, 20); g.lineTo(-46, 10); g.moveTo(46, -120); g.lineTo(460, -40); g.lineTo(460, 20); g.lineTo(46, 10); chalk(10);
  g.beginPath(); g.moveTo(-30, 230); g.lineTo(-190, 270); g.lineTo(-190, 300); g.lineTo(-24, 290); g.moveTo(30, 230); g.lineTo(190, 270); g.lineTo(190, 300); g.lineTo(24, 290); chalk(10);
  const EX = [-300, -150, 150, 300];
  for (const x of EX) { g.beginPath(); g.ellipse(x, -150, 22, 60, 0, 0, Math.PI * 2); chalk(8); }
  g.beginPath(); g.ellipse(0, -290, 26, 34, 0, 0, Math.PI * 2); chalk(7);
  // red dots where the returning planes were hit
  const r = P.rng(17); g.fillStyle = '#e8473d';
  for (let i = 0; i < 120 * B.dots; i++) { let x, y; const k = r(); if (k < 0.68) { x = (r() < 0.5 ? -1 : 1) * (70 + r() * 380); y = -100 + r() * 110 + Math.abs(x) * 0.12 - 20; if (EX.some((e) => Math.abs(e - x) < 40)) continue; }
    else if (k < 0.88) { x = (r() < 0.5 ? -1 : 1) * (40 + r() * 140); y = 250 + r() * 40; } else { x = (r() - 0.5) * 60; y = 80 + r() * 200; }
    g.beginPath(); g.arc(x, y, 11, 0, 7); g.fill(); }
  // the mathematician's circles around the clean engines and the cockpit
  const circ = (cx, cy, rx, ry, t) => { if (t <= 0) return; g.beginPath(); g.ellipse(cx, cy, rx, ry, -0.2, -1.2, -1.2 + Math.PI * 2.15 * t); chalk(12, 'rgba(255,214,74,0.98)'); };
  EX.forEach((x, i) => circ(x, -150, 64, 96, clamp01(B.circ * 5 - i)));
  circ(0, -290, 70, 74, clamp01(B.circ * 5 - 4));
  g.restore(); boardTex.needsUpdate = true; };
const clamp01 = (x) => Math.max(0, Math.min(1, x));
// easel board: find the panel face on the model and glue the chalk drawing on it
const easel = world.children.find((o) => o.userData.size && Math.abs(o.position.x + 40.5) < 0.01 && Math.abs(o.position.z + 3.2) < 0.01);
{ easel.updateMatrixWorld(true); const inv = easel.matrixWorld.clone().invert(), H = easel.userData.size.y; let pts = [];
  for (let y = 0.3 * H; y <= H; y += 0.02) for (let x = -1.4; x <= 1.4; x += 0.04) { const o = new THREE.Vector3(x, y, 4).applyMatrix4(easel.matrixWorld), d = new THREE.Vector3(0, 0, -1).transformDirection(easel.matrixWorld);
    RC.set(o, d); const h = RC.intersectObject(easel, true)[0]; if (h) pts.push(h.point.clone().applyMatrix4(inv)); }
  // front-most hit per row, then a line z(y) through the panel rows -> tilt; panel = hits near that plane
  const rows = new Map(); for (const p of pts) { const k = Math.round(p.y * 50); if (!rows.has(k) || p.z > rows.get(k).z) rows.set(k, p); }
  const R_ = [...rows.values()].filter((p) => p.y > 0.4 * H && p.y < 0.97 * H); const n = R_.length, my = R_.reduce((a, p) => a + p.y, 0) / n, mz = R_.reduce((a, p) => a + p.z, 0) / n;
  const sl = R_.reduce((a, p) => a + (p.y - my) * (p.z - mz), 0) / R_.reduce((a, p) => a + (p.y - my) ** 2, 0);
  const face = pts.filter((p) => Math.abs(p.z - (mz + sl * (p.y - my))) < 0.035), x0 = Math.min(...face.map((p) => p.x)), x1 = Math.max(...face.map((p) => p.x)), y0 = Math.min(...face.map((p) => p.y)), y1 = Math.max(...face.map((p) => p.y));
  window.GEOM.board = [x0, x1, y0, y1, mz, sl].map((n) => +n.toFixed(3));
  const w = (x1 - x0) * 0.92, hh = (y1 - y0) * 0.92, yc = (y0 + y1) / 2; boardMesh.scale.set(w, hh / 1.25 * Math.hypot(1, sl), 1); boardMesh.position.set((x0 + x1) / 2, yc, mz + sl * (yc - my) + 0.02); boardMesh.rotation.x = Math.atan(sl);
  easel.add(boardMesh); }

function worldState(S, f) {
  const W = worldAt(f);
  PLATES.forEach((m, i) => { const t = W.plates ? W.plates[i] ?? 0 : 0; m.visible = t > 0; if (t > 0) { const b = m.userData.base; m.position.set(b.x, b.y + 0.06 + 1.6 * (1 - t), b.z); m.rotation.set(0, m.userData.yaw + (1 - t) * 0.6, 0); } });
  cowls.forEach((m, i) => { const t = (W.cowl || [])[i] ?? 0; m.visible = t > 0; if (t > 0) { m.scale.setScalar(1 + 0.6 * (1 - t)); m.position.y = ENG[i].y + 0.05 + 1.4 * (1 - t); } });
  heroB.userData.props.forEach((p) => { p.visible = !!W.heroProps; p.rotation.z = f * 1.3; });
  flyers.forEach((b, i) => { const F = W.fly && W.fly[i]; b.visible = !!F; if (!F) return;
    b.position.set(...F.pos); b.rotation.set(F.pitch || 0, F.yaw || 0, F.roll || 0, 'YXZ'); b.userData.props.forEach((p, k) => { p.visible = !(F.deadEngine === k); p.rotation.z = f * 1.3 + k; }); });
  drawBoard(W.board || { dots: 1, circ: 0 });
}
// ---------- cards ----------
const CK = Math.min(2, Math.max(1, SC * 1.35)), CW = Math.round(1500 * CK), CH = Math.round(2500 * CK), CM = 2.25;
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
  sat: { value: 1.08 }, lift: { value: new THREE.Color(0, 0, 0) }, gain: { value: new THREE.Color(1, 1, 1) }, vig: { value: 0.22 }, flash: { value: 0 },
  tanH: { value: 0.36 }, aspect: { value: W / H }, aoI: { value: 0.6 }, rimCol: { value: new THREE.Color(1, 1, 1) }, rimI: { value: 0.28 }, bloomI: { value: 0.35 }, grade: { value: 1 } };
const inkScene = fs(new THREE.ShaderMaterial({ uniforms: inkU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D col, nd; uniform vec2 res; uniform float px, sat, vig, flash, tanH, aspect, aoI, rimI, bloomI, grade; uniform vec3 fogCol, lift, gain, rimCol; varying vec2 vUv;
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
  bool isTuft(vec4 c){ return c.g > .999 && abs(c.r-.5) < .002 && abs(c.b-.5) < .002; } // grass tufts: no AO
  vec3 vpos(vec2 uv, float d){ return vec3((uv*2.-1.)*vec2(tanH*aspect, tanH)*d, -d); }
  // screen-space ambient occlusion (normal-oriented, ~0.7 m world radius)
  float aoAt(vec2 uv){
    vec4 c = texture2D(nd, uv); if (dot(c.rgb,c.rgb) < .01 || isTuft(c)) return 0.;
    float d = c.a; if (d > 160.) return 0.;
    vec3 n = normalize(c.rgb*2.-1.); vec3 P = vpos(uv, d);
    float R = .7, rpx = R / (2.*tanH*d) * res.y; rpx = clamp(rpx, 3., res.y*.06);
    float occ = 0.; float ang = fract(sin(dot(uv*res, vec2(12.9898,78.233)))*43758.5453)*6.2832;
    for (int i=0;i<14;i++){ float t = (float(i)+.5)/14.; float a = ang + float(i)*2.3999;
      vec2 suv = uv + vec2(cos(a), sin(a))*rpx*t/res;
      vec4 s = texture2D(nd, suv); if (dot(s.rgb,s.rgb) < .01 || s.a <= 0. || isTuft(s)) continue;
      vec3 v = vpos(suv, s.a) - P; float l = length(v);
      occ += max(0., dot(n, v/l) - .12) * (1. - smoothstep(R*.5, R*1.6, l)); }
    return clamp(occ/14.*1.6, 0., 1.) * (1. - smoothstep(60., 160., d));
  }
  // rim light only on true silhouettes: something much farther (or sky) right behind the edge
  float rimAt(vec2 uv){ vec4 c = texture2D(nd, uv); if (dot(c.rgb,c.rgb) < .01 || c.a > 200.) return 0.;
    vec3 n = normalize(c.rgb*2.-1.); vec2 dir = length(n.xy) > .05 ? normalize(n.xy) : vec2(0., 1.);
    float sil = 0.;
    for (int i=1;i<=3;i++){ vec4 s = texture2D(nd, uv + dir*px*1.6*float(i)/res);
      bool sky = dot(s.rgb,s.rgb) < .01 && s.a <= 0.; if (sky || (dot(s.rgb,s.rgb) >= .01 && s.a > c.a*1.25 + .5)) sil = max(sil, 1. - float(i-1)*.3); }
    return sil * pow(1. - clamp(n.z, 0., 1.), 1.5) * (1. - smoothstep(60., 200., c.a)); }
  vec3 bloomAt(vec2 uv){ vec3 b = vec3(0.); float r = px*9.;
    for (int i=0;i<16;i++){ float a = float(i)*2.3999, t = sqrt((float(i)+.5)/16.);
      vec3 s = texture2D(col, uv + vec2(cos(a), sin(a))*r*t/res).rgb; b += max(s - .96, 0.); }
    return b/16.; }
  void main(){
    vec3 c = texture2D(col, vUv).rgb;
    c *= 1. - aoI * aoAt(vUv);
    c += rimCol * rimI * rimAt(vUv) * (.4 + .6*dot(c, vec3(.333)));
    c += bloomI * bloomAt(vUv) * 2.;
    float e = edgeAt(vUv, px);
    c = mix(c, vec3(.012,.01,.014), e);
    float l = dot(c, vec3(.299,.587,.114)); c = mix(vec3(l), c, sat);
    c = c*gain + lift;
    if (grade > 0.) { // gentle filmic S-curve + split toning (cool shadows, warm highlights)
      vec3 sc = c*c*(3.-2.*c); c = mix(c, sc, .14*grade);
      float lw = dot(c, vec3(.299,.587,.114));
      c += grade * lw*lw*vec3(.018,.007,-.012);
      c = mix(vec3(lw), c, 1. + .06*grade); }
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
  nightLights.forEach((l, i) => { l.intensity = (L.night || 0) * (i === 0 ? 2.2 : 1.4); });
}
function placeSun(L, focus) {
  const az = rx(L.az), el = rx(L.el); tmpV.set(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  skyU.sunDir.value.copy(tmpV);
  sun.position.copy(focus).addScaledVector(tmpV, 120); sun.target.position.copy(focus);
  const ext = L.shadowExt || 30, sc = sun.shadow.camera; sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = 300; sc.updateProjectionMatrix();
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
  inkU.tanH.value = Math.tan(camera.fov * Math.PI / 360); inkU.rimCol.value.set(L.sun || '#ffffff'); inkU.aoI.value = L.ao ?? 0.4; inkU.rimI.value = L.rim ?? 0.22; inkU.bloomI.value = L.bloom ?? 0.15;
  inkU.px.value = 2.5 * PXK; inkU.flash.value = C.flash || 0; inkU.vig.value = L.vig ?? 0.22;
  renderer.setRenderTarget(rtInk); renderer.render(inkScene, fsCam);
  dofU.focus.value = D.focus; dofU.cinf.value = D.cinf * 0.4 * PXK; dofU.near.value = D.near ?? 0.12;
  renderer.setRenderTarget(null); renderer.render(dofScene, fsCam);
  return true;
};
window.TOTAL = TOTAL;
const OS = (() => { const m = location.hash.match(/o([0-9.]+)/); return m ? +m[1] : SC; })();
window.grab = (q) => { if (Math.abs(OS - SC) < 1e-6) return canvas.toDataURL('image/jpeg', q);
  const o = document.createElement('canvas'); o.width = Math.round(2160 * OS); o.height = Math.round(3840 * OS);
  const g = o.getContext('2d'); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(canvas, 0, 0, o.width, o.height);
  return o.toDataURL('image/jpeg', q); };
window.ready = true;
