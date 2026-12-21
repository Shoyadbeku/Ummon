import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { GLTFLoader } from './lib/jsm/GLTFLoader.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, lightFor, actorsAt, worldAt, fxAt, SHORE } from './story.js';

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
const nightLights = [];
// ---------- world: a small island beach at the sea ----------
const world = new THREE.Group(); scene.add(world);
const sandT = (() => { const [c, g] = cv(256, 256), r = P.rng(8); g.fillStyle = '#e3c992'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1600; i++) { g.fillStyle = hsl(38 + r() * 10, 40 + r() * 20, 62 + r() * 22, 0.55); g.fillRect(r() * 256, r() * 256, 2, 2); }
  for (let i = 0; i < 14; i++) { g.strokeStyle = hsl(36, 35, 70, 0.35); g.lineWidth = 3; g.beginPath(); const y = r() * 256; g.moveTo(0, y); g.bezierCurveTo(80, y - 10, 170, y + 12, 256, y); g.stroke(); }
  for (let i = 0; i < 40; i++) { g.fillStyle = hsl(30, 20, 45 + r() * 20, 0.7); g.beginPath(); g.ellipse(r() * 256, r() * 256, 1.5 + r() * 2, 1 + r() * 1.5, r() * 3, 0, 7); g.fill(); } return c; })();
const waterT = (() => { const [c, g] = cv(512, 512), r = P.rng(12); const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#2f8fb8'); gr.addColorStop(1, '#2a82ae'); g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 90; i++) { const x = r() * 512, y = r() * 512, w = 30 + r() * 60; g.strokeStyle = `rgba(190,235,250,${0.35 + r() * 0.35})`; g.lineWidth = 3 + r() * 3; g.lineCap = 'round';
    g.beginPath(); g.moveTo(x - w / 2, y); g.quadraticCurveTo(x, y - 8, x + w / 2, y); g.stroke(); }
  for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(20,70,110,0.25)'; g.beginPath(); g.ellipse(r() * 512, r() * 512, 30 + r() * 50, 8 + r() * 10, 0, 0, 7); g.fill(); } return c; })();
const foamT = (() => { const [c, g] = cv(512, 128), r = P.rng(4); g.clearRect(0, 0, 512, 128);
  for (let i = 0; i < 260; i++) { const x = r() * 512, y = 30 + Math.pow(r(), 1.6) * 80; g.fillStyle = `rgba(255,255,255,${0.5 + r() * 0.5})`; g.beginPath(); g.ellipse(x, y, 6 + r() * 16, 3 + r() * 5, 0, 0, 7); g.fill(); }
  g.fillStyle = 'rgba(255,255,255,0.95)'; g.beginPath(); g.moveTo(0, 32); for (let x = 0; x <= 512; x += 16) g.lineTo(x, 24 + 8 * Math.sin(x * 0.07) + r() * 6); g.lineTo(512, 44); g.lineTo(0, 44); g.fill(); return c; })();
M.sand = texM(sandT, 1, 1); M.wetsand = texM(sandT, 1, 1, '#b9a27a'); M.mound = texM(P.grass(21), 1, 1, '#d8f0c0');
const waterTex = P.tex(waterT, 1, 1); M.water = toon({ map: waterTex, color: '#ffffff' });
const foamTex = P.tex(foamT, 1, 1); foamTex.wrapT = THREE.ClampToEdgeWrapping;
M.foam = new THREE.MeshBasicMaterial({ map: foamTex, transparent: true, depthWrite: false, fog: true });
plane(2400, 2400, M.sand, 0, 0, 0, 5, world);
plane(400, 8, M.wetsand, 0, 0.012, SHORE - 2.5, 5, world);
const sea = plane(2600, 1300, M.water, 0, 0.05, SHORE + 650, 14, world);
sea.userData.nd = new THREE.ShaderMaterial({ vertexShader: `void main(){ gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `void main(){ gl_FragColor = vec4(0.); }` });
const foams = [0, 1].map((k) => { const m = plane(400, 3, M.foam, 0, 0.07 + k * 0.01, SHORE, 1, world); m.material = M.foam.clone(); m.material.map = foamTex.clone(); m.material.map.repeat.set(30 + k * 7, 1); m.material.map.needsUpdate = true; m.userData.ndSkip = true; m.castShadow = false; m.renderOrder = 1; return m; });

// ---------- props from mint ----------
const put = (n, fit, x, z, yaw = 0, opts = {}, parent = world) => { const o = mint(n, fit, opts); o.position.set(x, opts.y || 0, z); o.rotation.y = yaw; parent.add(o); return o; };
const R = P.rng(51);
// grassy higher ground inland (primitive mounds) with pines, cherry trees, a torii and houses
for (const [x, z, r, h] of [[-30, -46, 26, 0.22], [4, -54, 30, 0.2], [36, -44, 24, 0.24], [-62, -30, 22, 0.3], [64, -28, 22, 0.3]]) { const m = add(new THREE.SphereGeometry(r, 40, 16, 0, Math.PI * 2, 0, Math.PI / 2), M.mound, x, -0.2, z, world); m.scale.y = h; }
put('red-japanese-torii-gate', { x: 7 }, 13, -16, -0.25);
put('stone-pagoda-lantern', { y: 2 }, 9.5, -14, 0.3); put('stone-pagoda-lantern', { y: 2 }, 16.8, -17.5, -0.4);
put('japanese-tea-house', { x: 10 }, 26, -30, -0.5); put('japanese-thatched-farmhouse', { x: 11 }, -28, -34, 0.5); put('low-poly-japanese-house', { x: 10 }, 6, -42, 0.1);
for (const [x, z, s, r] of [[-6, -22, 7, 0.4], [-18, -26, 8, 2.1], [22, -20, 6.5, 1.2], [40, -24, 8, 0.5], [-40, -20, 7.5, 2.8], [2, -30, 7, 1.7], [-52, -12, 7, 0.2], [52, -10, 7.5, 2.2]]) put('japanese-black-pine-tree', { y: s }, x, z, r);
for (const [x, z, s, r] of [[-12, -30, 7, 0.3], [32, -36, 8, 1.2], [-36, -40, 7, 2]]) put('cherry-blossom-tree', { y: s }, x, z, r);
for (const [x, z, s] of [[-22, -18, 5], [-25, -20, 6], [30, -15, 5.5], [33, -18, 6]]) put('bamboo-grove-cluster', { y: s }, x, z, R() * 6);
// rocky points on both sides of the bay
for (const [x, z, s, n, r] of [[-30, 2, 9, 'granite-cliff-rock', 0.3], [-36, 8, 7, 'granite-cliff-rock', 1.4], [34, 4, 10, 'granite-cliff-rock', 2.0], [40, 10, 7, 'granite-cliff-rock', 0.8],
  [-22, 4, 3, 'low-poly-grey-rock', 0.5], [24, 6, 3.4, 'stylized-cartoon-rock', 1.1], [-9, 9, 1.4, 'stylized-cartoon-rock', 2.2], [11, 9.5, 1.2, 'low-poly-grey-rock', 0.4], [-14, 3, 1.8, 'low-poly-rock-pile', 0.1], [17, 1, 2, 'low-poly-rock-pile', 1.3]]) put(n, n === 'low-poly-rock-pile' ? { x: s } : { y: s }, x, z, r);
for (const [x, z, r] of [[-5.5, 4.5, 0.3]]) put('driftwood-branch', { x: 1.6 }, x, z, r);
for (const [x, z, r] of [[-3.2, 2.8, 0.4], [5.2, 5.4, 2.0], [-7.6, 1.2, 1.1], [2.4, -3.6, 2.7]]) put('spiral-seashell', { x: 0.22 }, x, z, r);
for (const [x, z, r] of [[-23, 3.6, 2.6], [12.2, 9.2, -0.6]]) put('seagull', { y: 0.45 }, x, z + 0.5, r, { y: x < 0 ? 2.8 : 1.15 });
// spectators' enclosure: bamboo fence, banners and lanterns on poles, a taiko drum
for (let i = 0; i < 6; i++) put('bamboo-fence-panel', { x: 2.6 }, -17 + i * 2.5, -8.2 + i * 0.25, -0.1);
const poleM = toon({ color: '#5a3a22' });
for (const [x, z] of [[-18.5, -9.5], [-11, -8.6], [-3.6, -7.6]]) { add(new THREE.CylinderGeometry(0.07, 0.08, 4.6, 8), poleM, x, 2.3, z, world); put('medieval-banner-flag', { y: 2.2 }, x + 0.05, z, -0.1, { y: 2.2 }); }
for (const [x, z] of [[-14.8, -9], [-7.2, -8.1]]) { add(new THREE.CylinderGeometry(0.05, 0.06, 3.2, 8), poleM, x, 1.6, z, world); put('red-paper-lantern', { y: 0.7 }, x, z, 0, { y: 2.3 }); }
put('taiko-drum', { y: 1.4 }, -20.5, -7.4, 0.9);
put('wooden-bench', { x: 2.4 }, -12.5, -10.4, -0.1); put('coiled-hemp-rope', { x: 0.9 }, 3.8, 6.2, 0.4);
// distant islands and mountains over the sea, far hills inland
for (let i = 0; i < 7; i++) { const x = -500 + i * 170 + R() * 60, z = 380 + R() * 260, r = 40 + R() * 50; const h = add(new THREE.SphereGeometry(r, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), M.hillFar, x, -2, z, world, { cast: false }); h.scale.y = 0.5 + R() * 0.4; }
for (let i = 0; i < 12; i++) { const a = Math.PI + R() * Math.PI, d = 600 + R() * 400; const h = add(new THREE.SphereGeometry(70 + R() * 60, 20, 10), i % 2 ? M.hill : M.hillFar, Math.cos(a) * d, -20, Math.sin(a) * d, world, { cast: false }); h.scale.y = 0.45 + R() * 0.3; }
for (let i = 0; i < 0; i++) { const a = Math.PI + 0.2 + R() * (Math.PI - 0.4), d = 1050 + R() * 250, hh = 220 + R() * 160; add(new THREE.ConeGeometry(160 + R() * 80, hh, 7), M.mount, Math.cos(a) * d, hh / 2 - 10, Math.sin(a) * d, world, { cast: false }); }
for (let i = 0; i < 60; i++) { const a = Math.PI + R() * Math.PI, d = 60 + R() * 140, x = Math.cos(a) * d, z = Math.sin(a) * d * 0.6 - 30; if (z > -45) continue; put(i % 4 ? 'japanese-black-pine-tree' : 'cherry-blossom-tree', { y: 7 + R() * 5 }, x, z, R() * 6); }

// ground detail: instanced beach grass on the dunes and pebbles on the sand
const ndInst = new THREE.ShaderMaterial({
  vertexShader: `varying float vD; void main(){ vec4 mv = modelViewMatrix*instanceMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying float vD; void main(){ gl_FragColor = vec4(0.5,1.,0.5, vD); }`, side: THREE.DoubleSide });
{ const DR = P.rng(77), dm = new THREE.Object3D(), spots = [];
  const zone = (n, x0, x1, z0, z1, ok) => { for (let i = 0; i < n; i++) { const x = x0 + DR() * (x1 - x0), z = z0 + DR() * (z1 - z0); if (!ok || ok(x, z)) spots.push([x, z]); } };
  zone(5000, -60, 60, -40, -8); zone(900, -45, 45, -8, -3, (x) => Math.abs(x) > 8); zone(500, -30, -10, -7, 1); zone(400, 12, 30, -6, 2);
  const GR = ['#8aa53e', '#a4b552', '#6f9136'].map((c) => toon({ color: c }));
  const tuft = new THREE.ConeGeometry(0.04, 1, 4); tuft.translate(0, 0.5, 0);
  for (let k = 0; k < 3; k++) {
    const list = spots.filter((_, i) => i % 3 === k), im = new THREE.InstancedMesh(tuft, GR[k], list.length * 4);
    list.forEach(([x, z], i) => { for (let j = 0; j < 4; j++) {
      dm.position.set(x + (DR() - 0.5) * 0.22, 0, z + (DR() - 0.5) * 0.22); dm.rotation.set((DR() - 0.5) * 0.8, DR() * 6, (DR() - 0.5) * 0.8);
      const h = 0.3 + DR() * 0.4; dm.scale.set(1, h, 1); dm.updateMatrix(); im.setMatrixAt(i * 4 + j, dm.matrix); } });
    im.userData.nd = ndInst; im.frustumCulled = false; world.add(im); }
  const peb = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.06, 0), toon({ color: '#ffffff' }), 1800), PC = ['#b9aa94', '#8d8478', '#d8cdb8', '#a08a70'];
  for (let i = 0; i < 1800; i++) { const x = (DR() - 0.5) * 60, z = -8 + DR() * 15; dm.position.set(x, 0.02, z); dm.rotation.set(DR() * 3, DR() * 3, DR() * 3); const s = 0.5 + DR() * 1.4; dm.scale.set(s, s * 0.6, s); dm.updateMatrix(); peb.setMatrixAt(i, dm.matrix); peb.setColorAt(i, new THREE.Color(PC[i % 4])); }
  peb.frustumCulled = false; world.add(peb); }
// clouds
const clouds = [];
{ const r = P.rng(90);
  for (let i = 0; i < 18; i++) {
    const c = document.createElement('canvas'); c.width = 600; c.height = 400; const pen = new T.Pen(c.getContext('2d')); pen.ol = 0;
    pen.g.translate(300, 200); pen.g.scale(1.4, 1.2); pen.g.translate(-300, -200); T.fxCloud(pen, i + 1);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.667), new THREE.MeshBasicMaterial({ map: P.tex(c), transparent: true, fog: false, depthWrite: false }));
    const a = r() * Math.PI * 2, d = 900 + r() * 400; m.position.set(Math.cos(a) * d, 200 + r() * 260, Math.sin(a) * d); m.scale.setScalar(260 + r() * 200);
    m.userData.ndSkip = true; m.renderOrder = -1; scene.add(m); clouds.push(m);
  } }
// the hero's boat (with its own scull) and a boatman card rides in it
const boat = put('wooden-sampan-boat', { z: 6.2 }, 0, 40, 0);
// boat wake (V of foam trailing from the stern) and bow foam: painted canvases, a few variants that boil frame to frame
const wakeTex = [0, 1, 2, 3].map((k) => { const [c, g] = cv(256, 1024), r = P.rng(31 + k * 7); g.clearRect(0, 0, 256, 1024);
  for (let y = 0; y < 1024; y += 2) { const a = Math.pow(1 - y / 1024, 1.6), w = 18 + y * 0.105;
    for (const sd of [-1, 1]) for (let j = 0; j < 2; j++) { if (r() > 0.75) continue; g.fillStyle = `rgba(255,255,255,${a * (0.55 + r() * 0.45)})`; g.beginPath(); g.ellipse(128 + sd * (w + (r() - 0.5) * 10), y, 3 + r() * 6 * (1 + y / 600), 2 + r() * 3, 0, 0, 7); g.fill(); }
    if (r() < 0.6) { const cw = 10 + y * 0.03; g.fillStyle = `rgba(235,250,255,${a * 0.5 * r()})`; g.beginPath(); g.ellipse(128 + (r() - 0.5) * cw * 2, y, 3 + r() * 8, 2 + r() * 4, 0, 0, 7); g.fill(); } }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; });
const bowTex = [0, 1, 2, 3].map((k) => { const [c, g] = cv(256, 256), r = P.rng(71 + k * 5); g.clearRect(0, 0, 256, 256);
  for (let i = 0; i < 320; i++) { const a = r() * Math.PI, rr = 70 + r() * 40 + (r() < 0.3 ? r() * 30 : 0), x = 128 + Math.cos(a) * rr, y = 150 - Math.sin(a) * rr * 0.9;
    g.fillStyle = `rgba(255,255,255,${0.5 + r() * 0.5})`; g.beginPath(); g.ellipse(x, y, 3 + r() * 7, 2 + r() * 4, 0, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; });
const foamMesh = (w, l, tex) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, l), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, fog: true }));
  m.rotation.x = -Math.PI / 2; m.userData.ndSkip = true; m.renderOrder = 1; scene.add(m); return m; };
const wake = foamMesh(9, 26, wakeTex[0]), bowFoam = foamMesh(3.2, 3.2, bowTex[0]);
// weapons and props that live in the world or in the characters' hands (mint models re-oriented along +Y, handle at 0)
const longAxis = (g, flip) => { g.updateMatrixWorld(true); const pts = []; const inv = g.matrixWorld.clone().invert();
  g.traverse((o) => { if (!o.isMesh) return; const pa = o.geometry.attributes.position, mw = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), v = new THREE.Vector3(); for (let i = 0; i < pa.count; i += 7) { v.fromBufferAttribute(pa, i).applyMatrix4(mw); pts.push(v.clone()); } });
  const c = new THREE.Vector3(); pts.forEach((p) => c.add(p)); c.divideScalar(pts.length); let best = null, bl = -1;
  for (let i = 0; i < 200; i++) { const a = pts[(i * 37) % pts.length], b = pts[(i * 91 + 13) % pts.length], d = a.distanceTo(b); if (d > bl) { bl = d; best = new THREE.Vector3().subVectors(b, a).normalize(); } }
  // refine by power iteration on the covariance
  let v = best.clone(); for (let it = 0; it < 12; it++) { const n = new THREE.Vector3(); for (const p of pts) { const q = p.clone().sub(c); n.addScaledVector(q, q.dot(v)); } v = n.normalize(); }
  if (flip) v.negate(); let mn = Infinity, mx = -Infinity; for (const p of pts) { const t = p.clone().sub(c).dot(v); mn = Math.min(mn, t); mx = Math.max(mx, t); }
  return { v, c, mn, mx }; };
const HELD = {};
const makeProp = (name, len, flip, roll = 0) => { const raw = mint(name, { max: 1 }); const { v, c, mn, mx } = longAxis(raw, flip);
  const k = len / (mx - mn); const inner = new THREE.Group(); inner.add(raw); raw.position.sub(c); raw.position.addScaledVector(v, -mn);
  const wrap = new THREE.Group(); wrap.add(inner); inner.quaternion.setFromUnitVectors(v, new THREE.Vector3(0, 1, 0)); inner.rotateOnWorldAxis(new THREE.Vector3(0, 1, 0), roll);
  // after aligning, handle end sits at y=0
  wrap.scale.setScalar(k); wrap.userData.len = len; scene.add(wrap); wrap.visible = false; return wrap; };
const PROPDEF = { paddle: ['wooden-canoe-paddle', 1.98, true], katana: ['katana-sword', 1.84, false], hourglass: ['sand-hourglass', 0.32, false] };
const propPool = {}; const getProp = (n, i) => { const p = propPool[n] || (propPool[n] = []); if (!p[i]) { const [m, l, fl] = PROPDEF[n]; p[i] = makeProp(m, l, fl); } return p[i]; };
const groundPaddle = getProp('paddle', 5), groundKatana = getProp('katana', 5);

function worldState(W_, f) {
  const W = W_;
  waterTex.offset.set(f * 0.0009, -f * 0.0016);
  foams.forEach((m, k) => { const t = Math.sin(f * 0.045 + k * 2.1); m.position.z = SHORE - 0.6 + t * 0.9 + k * 0.5; m.material.opacity = 0.75 - 0.25 * k + 0.2 * t; m.material.map.offset.x = f * 0.0004 * (k ? -1 : 1); });
  boat.visible = !!W.boat;
  if (W.boat) { const B = W.boat, sp = B.speed || 0, wav = 1 + sp * 10;
    boat.position.set(B.pos[0], 0.02 + 0.06 * wav * Math.sin(f * 0.13) + (B.lift || 0), B.pos[2]);
    boat.rotation.set(0.03 * wav * Math.sin(f * 0.11) - sp * 0.6 - (B.pitch || 0), B.yaw, 0.03 * wav * Math.sin(f * 0.07 + 1));
    const k = Math.min(1, sp * 14); wake.visible = bowFoam.visible = k > 0.02;
    if (k > 0.02) { wake.material.map = wakeTex[Math.floor(f / 2) % 4]; wake.material.opacity = k; wake.position.set(B.pos[0], 0.075, B.pos[2] + 2.6 + 13); wake.scale.set(0.7 + 0.3 * k, 1, 1);
      bowFoam.material.map = bowTex[Math.floor(f / 2) % 4]; bowFoam.material.opacity = Math.min(1, k * 1.2); bowFoam.position.set(B.pos[0], 0.08, B.pos[2] - 2.75); bowFoam.scale.set(0.9 + 0.2 * Math.sin(f * 0.5), 1, 0.9 + 0.2 * Math.sin(f * 0.6)); } }
  else wake.visible = bowFoam.visible = false;
  for (const [p, d] of [[groundPaddle, W.gPaddle], [groundKatana, W.gKatana]]) { p.visible = !!d; if (d) { p.position.set(...d.pos); p.quaternion.setFromEuler(new THREE.Euler(...d.rot, 'YXZ')); } }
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
    c = min(c, vec3(1.));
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

const propUse = {};
function drawActors(list, cam) {
  cards.forEach((c) => { c.mesh.visible = c.blob.visible = false; });
  for (const n in propPool) propPool[n].forEach((p, i) => { if (i < 5) p.visible = false; }); for (const n in propUse) delete propUse[n];
  list.forEach((a, i) => {
    const c = getCard(i);
    c.draw(a.key, a.draw);
    c.mesh.visible = true; c.mesh.position.set(a.x, a.y, a.z);
    const s = a.s || 1; c.mesh.scale.set(s * (a.flip ? -1 : 1), s, s);
    c.mesh.rotation.set(0, Math.atan2(cam.position.x - a.x, cam.position.z - a.z) + (a.yaw || 0), a.roll || 0);
    c.mat.color.set(a.tint || '#ffffff'); c.mat.opacity = a.alpha ?? 1;
    c.mesh.castShadow = a.shadow !== false;
    c.mesh.renderOrder = a.order || 2;
    if (a.held) a.held.forEach((h, k) => {
      const pr = getProp(h.p, propUse[h.p] = (propUse[h.p] ?? -1) + 1), ry = c.mesh.rotation.y, fl = a.flip ? -1 : 1, U = 0.00225 * s;
      const right = new THREE.Vector3(Math.cos(ry), 0, -Math.sin(ry)), nrm = new THREE.Vector3(Math.sin(ry), 0, Math.cos(ry)), up = new THREE.Vector3(0, 1, 0);
      const hand = new THREE.Vector3(a.x, a.y, a.z).addScaledVector(right, h.hx * U * fl).addScaledVector(up, -h.hy * U).addScaledVector(nrm, h.dz ?? 0.07);
      const an = (h.ang ?? 90) * Math.PI / 180, dir = new THREE.Vector3().addScaledVector(right, Math.cos(an) * fl).addScaledVector(up, Math.sin(an)).addScaledVector(nrm, h.tilt ?? 0).normalize();
      pr.visible = true; pr.quaternion.setFromUnitVectors(up, dir); if (h.roll) pr.rotateOnAxis(up, h.roll);
      pr.position.copy(hand).addScaledVector(dir, -(h.grip ?? 0.1) * pr.userData.len);
    });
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
