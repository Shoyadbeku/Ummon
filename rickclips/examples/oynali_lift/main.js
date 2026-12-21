import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { GLTFLoader } from './lib/jsm/GLTFLoader.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, lightFor, actorsAt, worldAt, fxAt, TOWER, LOB, CAB, SHF, MR, E1X, E2X, EZ, PHONE, PIGEONS } from './story.js';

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
// practical lights (lobby ceiling, cabin panel, shaft work lamps, street lamps): intensity = L.pl * k
const nightLights = [];
const pLight = (x, y, z, c, r, k = 1) => { const l = new THREE.PointLight(c, 0, r, 1.4); l.position.set(x, y, z); l.userData.k = k; scene.add(l); nightLights.push(l); return l; };

// ---------- world ----------
const world = new THREE.Group(); scene.add(world);
const put = (n, fit, x, z, yaw = 0, opts = {}, parent = world) => { const o = mint(n, fit, opts); o.position.set(x, opts.y || 0, z); o.rotation.y = yaw; parent.add(o); return o; };
const noCast = (o) => { o.traverse((q) => { if (q.isMesh) q.castShadow = false; }); return o; };
const ink = (o) => o; // readability marker

// own painted textures for the interiors
const marble = (() => { const [c, g] = cv(512, 512), r = P.rng(31);
  for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const dark = (x + y) % 2; g.fillStyle = dark ? '#8f7a68' : '#efe6d6'; g.fillRect(x * 128, y * 128, 128, 128);
    for (let i = 0; i < 5; i++) { g.strokeStyle = dark ? 'rgba(60,45,35,0.35)' : 'rgba(150,130,110,0.35)'; g.lineWidth = 1 + r() * 2; g.beginPath(); let px = x * 128 + r() * 128, py = y * 128; g.moveTo(px, py);
      for (let k = 0; k < 6; k++) { px += (r() - 0.5) * 40; py += 22; g.lineTo(px, py); } g.stroke(); } }
  g.strokeStyle = 'rgba(70,55,45,0.6)'; g.lineWidth = 3; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, 512); g.stroke(); g.beginPath(); g.moveTo(0, i * 128); g.lineTo(512, i * 128); g.stroke(); } return c; })();
const panelWood = (() => { const [c, g] = cv(256, 512), r = P.rng(12); g.fillStyle = '#a8724a'; g.fillRect(0, 0, 256, 512);
  for (let i = 0; i < 60; i++) { g.strokeStyle = `rgba(90,50,25,${0.12 + r() * 0.15})`; g.lineWidth = 1 + r() * 2; const x = r() * 256; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + 10, 170, x - 10, 340, x + 6, 512); g.stroke(); }
  g.fillStyle = 'rgba(60,30,15,0.55)'; g.fillRect(0, 0, 6, 512); g.fillRect(250, 0, 6, 512); g.fillStyle = 'rgba(255,230,200,0.18)'; g.fillRect(8, 0, 4, 512); return c; })();
const steelBrush = (() => { const [c, g] = cv(256, 256), r = P.rng(17); g.fillStyle = '#c3c9cf'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '80,90,100'},${0.05 + r() * 0.08})`; g.fillRect(0, r() * 256, 256, 1 + r() * 2); }
  g.fillStyle = 'rgba(60,66,74,0.6)'; g.fillRect(0, 0, 4, 256); g.fillRect(126, 0, 4, 256); return c; })();
const rubber = (() => { const [c, g] = cv(128, 128); g.fillStyle = '#3d4048'; g.fillRect(0, 0, 128, 128);
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = 'rgba(120,126,136,0.55)'; g.beginPath(); g.ellipse(x * 16 + 8, y * 16 + 8, 5, 2.2, ((x + y) % 2) * Math.PI / 2, 0, 7); g.fill(); } return c; })();
const wallpaper = (() => { const [c, g] = cv(256, 256); g.fillStyle = '#e9dcc0'; g.fillRect(0, 0, 256, 256);
  for (let x = 0; x < 256; x += 32) { g.fillStyle = 'rgba(180,150,100,0.35)'; g.fillRect(x, 0, 10, 256); } for (let y = 0; y < 256; y += 64) for (let x = 0; x < 256; x += 32) { g.fillStyle = 'rgba(190,140,80,0.35)'; g.beginPath(); g.arc(x + 21, y + 32, 4, 0, 7); g.fill(); } return c; })();
const gravel = (() => { const [c, g] = cv(256, 256), r = P.rng(41); g.fillStyle = '#9c968c'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2200; i++) { g.fillStyle = hsl(30, 6, 40 + r() * 35, 0.6); g.beginPath(); g.arc(r() * 256, r() * 256, 1 + r() * 2.2, 0, 7); g.fill(); } return c; })();
const sidewalk = (() => { const [c, g] = cv(256, 256), r = P.rng(6); g.fillStyle = '#c9c2b6'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 500; i++) { g.fillStyle = hsl(36, 8, 60 + r() * 20, 0.4); g.fillRect(r() * 256, r() * 256, 2, 2); }
  g.strokeStyle = 'rgba(90,80,70,0.55)'; g.lineWidth = 3; g.strokeRect(1, 1, 126, 126); g.strokeRect(129, 1, 126, 126); g.strokeRect(1, 129, 126, 126); g.strokeRect(129, 129, 126, 126); return c; })();
Object.assign(M, { marble: texM(marble, 1, 1), panel: texM(panelWood, 1, 1), steelB: texM(steelBrush, 1, 1), rubber: texM(rubber, 1, 1), paper: texM(wallpaper, 1, 1),
  gravel: texM(gravel, 1, 1), walk: texM(sidewalk, 1, 1), brickS: texM(brick(4, 14), 1, 1), brickD: texM(brick(9, 20), 1, 1, '#c8b8a8'),
  brass: toon({ color: '#d9a944' }), ceil: toon({ color: '#f3ede2' }), steelL: toon({ color: '#d4d9de' }), darkGap: toon({ color: '#1e1c22' }),
  lit: new THREE.MeshBasicMaterial({ color: '#ffd36a' }), unlit: toon({ color: '#3a3430' }), panelLight: new THREE.MeshBasicMaterial({ color: '#fff6df' }),
  cable: toon({ color: '#2c2c30' }), white2: toon({ color: '#f7f4ee' }), line: toon({ color: '#f3f0e6' }), lineY: toon({ color: '#f0c43a' }), rug: toon({ color: '#9e3b3b' }), rugB: toon({ color: '#d9b44a' }) });
const wallBox = (w, h, d, mat, x, y, z, parent, t = 2, cast = false) => { const m = add(tbox(w, h, d, t), mat, x, y, z, parent, { cast }); return m; };

// ===== SET 1: CITY STREET + the skyscraper (origin) =====
const city = new THREE.Group(); world.add(city);
plane(1600, 1600, M.concrete, 0, -0.02, 0, 8, city);
plane(900, 14, M.asphalt, 0, 0.0, 0, 6, city);
for (const s of [-1, 1]) { const w = add(tbox(900, 0.16, 7, 3), M.walk, 0, 0.08, s * 10.5, city, { cast: false }); }
for (let x = -440; x < 440; x += 6) plane(3, 0.22, M.line, x, 0.01, 0, 1, city);
for (const s of [-1, 1]) plane(900, 0.18, M.lineY, 0, 0.012, s * 6.6, 1, city);
// the hero skyscraper with a plaza in front of it
const tower = put('art-deco-skyscraper', { y: 160 }, TOWER.x, TOWER.z, 0, {}, city);
add(tbox(40, 0.2, 26, 4), M.walk, 0, 0.1, -27, city, { cast: false });
for (const x of [-9, 9]) put('concrete-street-planter', { y: 1.6 }, x, -16.5, 0, {}, city);
// street furniture
for (let x = -150; x <= 150; x += 22) { put('modern-led-street-light', { y: 7 }, x, 13.4, Math.PI / 2, {}, city); put('modern-led-street-light', { y: 7 }, x + 11, -13.4, -Math.PI / 2, {}, city); }
for (let x = -140; x <= 140; x += 17) { if (Math.abs(x) < 20) continue; put(['cartoon-oak-tree', 'low-poly-maple-tree'][(x / 17 | 0) & 1], { y: 7.5 }, x + 5, -11.8, x, {}, city); put('low-poly-maple-tree', { y: 7 }, x - 3, 11.8, x * 2, {}, city); }
put('post-street-clock', { y: 4.2 }, 13, -11.6, 0, {}, city); put('street-newsstand-kiosk', { y: 3 }, -16, -11.2, 0.2, {}, city);
put('metal-street-trash-can', { y: 1.2 }, 7, -11.2, 0, {}, city); put('low-poly-fire-hydrant', { y: 0.8 }, -6, -11.4, 0, { y: 0.16 }, city);
for (const x of [-4, -2, 2, 4]) put('steel-street-bollard', { y: 1.0 }, x, -14.2, 0, { y: 0.16 }, city);
put('wooden-park-bench', { x: 2.2 }, -11, -12.6, 0, { y: 0.16 }, city);
// pigeons on the plaza
const pigeons = PIGEONS.map(([x, z, r]) => put('city-pigeon', { y: 0.32 }, x, z, r, { y: 0.2 }, city));
// neighbours on both sides of the avenue and a far skyline
{ const NB = ['new-york-city-building', 'brick-apartment-building', 'city-block-corner-building', 'mid-rise-office-building', 'glass-office-building', 'modern-commercial-building', 'victorian-commercial-building', 'realistic-city-building'];
  const R = P.rng(5); let i = 0;
  for (const s of [-1, 1]) for (let x = -260; x <= 260; x += 26) { if (s < 0 && Math.abs(x) < 30) continue; const n = NB[i++ % NB.length], h = 22 + R() * 26;
    put(n, { y: h, x: 24 }, x + (R() - 0.5) * 4, s * (28 + R() * 3), s > 0 ? Math.PI : 0, {}, city); }
  const SK = ['modern-office-skyscraper', 'glass-skyscraper-tower', 'low-poly-skyscraper'];
  for (let k = 0; k < 26; k++) { const a = R() * Math.PI * 2, d = 120 + R() * 260; put(SK[k % 3], { y: 70 + R() * 90 }, Math.cos(a) * d, Math.sin(a) * d - 40, R() * 6, {}, city); } }
// traffic: lane cars, laid out on a loop in worldState
const CARS = ['cartoon-taxi', 'yellow-taxi-cab', 'blue-city-car', 'black-city-taxi', 'red-city-bus', 'cartoon-taxi', 'yellow-taxi-cab', 'blue-city-car'];
const cars = CARS.map((n, i) => put(n, n === 'red-city-bus' ? { z: 11 } : { z: 4.6 }, 0, i % 2 ? 3.4 : -3.4, 0, {}, city));
for (let x = -150; x <= 160; x += 22) pLight(x, 6.4, 12.2, '#ffd9a0', 22, 1.0);

// ===== SET 2: LOBBY (x = 400) =====
const lobby = new THREE.Group(); lobby.position.set(LOB.x, 0, LOB.z); world.add(lobby);
plane(18, 14, M.marble, 0, 0.01, 0, 2.4, lobby);
wallBox(18, 0.2, 14, M.ceil, 0, 5.7, 0, lobby);
for (const [x, z] of [[-5, -3], [0, -3], [5, -3], [-5, 3], [0, 3], [5, 3]]) { const d = add(new THREE.CircleGeometry(0.32, 20), M.panelLight, x, 5.59, z, lobby, { cast: false }); d.rotation.x = Math.PI / 2; d.userData.ndSkip = true; }
// back wall with two elevator openings at x = -2.4 / +2.4 (1.8 wide, 2.6 tall)
wallBox(5.7, 5.6, 0.3, M.panel, -6.15, 2.8, EZ, lobby, 1.2); wallBox(3.0, 5.6, 0.3, M.panel, 0, 2.8, EZ, lobby, 1.2); wallBox(5.7, 5.6, 0.3, M.panel, 6.15, 2.8, EZ, lobby, 1.2);
for (const x of [E1X, E2X]) wallBox(1.8, 3.0, 0.3, M.panel, x, 4.1, EZ, lobby, 1.2);
wallBox(18, 0.25, 0.36, M.door, 0, 0.12, EZ + 0.02, lobby); // skirting
const lobbyDoors = {}, arrows = {};
for (const [key, x] of [['e1', E1X], ['e2', E2X]]) {
  for (const s of [-1, 1]) add(box(0.2, 2.8, 0.42), M.steel, x + s * 1.0, 1.4, EZ + 0.04, lobby);
  add(box(2.2, 0.28, 0.42), M.steel, x, 2.74, EZ + 0.04, lobby);
  const dl = add(box(0.92, 2.6, 0.07), M.steelB, x - 0.45, 1.3, EZ, lobby), dr = add(box(0.92, 2.6, 0.07), M.steelB, x + 0.45, 1.3, EZ, lobby);
  lobbyDoors[key] = [dl, dr, x];
  const ind = add(new THREE.CircleGeometry(0.3, 28), M.black, x, 3.3, EZ + 0.16, lobby, { cast: false });
  add(new THREE.TorusGeometry(0.31, 0.04, 8, 28), M.brass, x, 3.3, EZ + 0.17, lobby, { cast: false });
  const tri = new THREE.Shape(); tri.moveTo(0, 0.16); tri.lineTo(0.14, -0.08); tri.lineTo(-0.14, -0.08); tri.closePath();
  const ar = add(new THREE.ShapeGeometry(tri), M.unlit, x, 3.3, EZ + 0.18, lobby, { cast: false }); arrows[key] = ar;
  add(box(0.22, 0.42, 0.05), M.steel, x + 1.38, 1.25, EZ + 0.17, lobby);
  for (const dy of [0.08, -0.08]) add(new THREE.CircleGeometry(0.05, 16), M.lit, x + 1.38, 1.25 + dy, EZ + 0.2, lobby, { cast: false });
}
// side & front walls (no shadows: the light comes in from the street side)
wallBox(0.3, 5.6, 14, M.paper, -9, 2.8, 0, lobby, 1.6); wallBox(0.3, 5.6, 14, M.paper, 9, 2.8, 0, lobby, 1.6);
wallBox(18, 5.6, 0.3, M.paper, 0, 2.8, 7, lobby, 1.6);
for (const s of [-1, 1]) wallBox(0.32, 0.25, 14, M.door, s * 8.98, 0.12, 0, lobby);
put('sliding-glass-door', { x: 4 }, 0, 6.8, Math.PI, { cast: false }, lobby);
// furniture
put('reception-desk', { y: 1.15 }, 6.6, 1.6, -Math.PI / 2, {}, lobby);
put('executive-leather-office-chair', { y: 1.25 }, 7.9, 1.6, -Math.PI / 2, {}, lobby);
const phone = put('office-desk-phone', { x: 0.42 }, PHONE[0], PHONE[2], -Math.PI / 2, { y: PHONE[1] }, lobby);
put('office-filing-cabinet', { y: 1.4 }, 8.4, -2.6, -Math.PI / 2, {}, lobby);
put('black-leather-sofa', { x: 2.6 }, -8.3, -0.6, Math.PI / 2, {}, lobby);
put('office-water-cooler', { y: 1.6 }, -8.3, -4.6, Math.PI / 2, {}, lobby);
for (const [x, z] of [[-8.1, -6.2], [8.1, -6.2], [-8.1, 5.9]]) put('potted-kentia-palm', { y: 2.6 }, x, z, x, {}, lobby);
put('potted-monstera-plant', { y: 1.4 }, -8.2, 1.9, 0.4, {}, lobby); put('potted-monstera-plant', { y: 1.3 }, 8.2, 4.3, 2.1, {}, lobby);
put('round-classroom-wall-clock', { x: 0.9 }, 0, 3.25, 0, { y: 3.25 - 0.45 }, lobby).position.z = EZ + 0.2;
{ const r = add(box(3.4, 0.02, 4.6), M.rug, -6.4, 0.02, -0.6, lobby, { cast: false }); add(box(3.0, 0.025, 4.2), M.rugB, -6.4, 0.02, -0.6, lobby, { cast: false }); add(box(2.7, 0.03, 3.9), M.rug, -6.4, 0.02, -0.6, lobby, { cast: false }); }
for (const [x, z] of [[-5, -3], [0, -3], [5, -3], [0, 3]]) pLight(LOB.x + x, 5.0, LOB.z + z, '#ffe4bc', 14, 1);

// ===== the elevator cabin (built twice: real + mirror image) =====
const CW_ = 2.6, CD = 2.4, CHh = 2.7;
const makeCabin = (opts = {}) => {
  const g = new THREE.Group();
  wallBox(CW_ + 0.1, 0.1, CD + 0.1, M.rubber, 0, -0.05, 0, g, 0.6);
  for (const s of [-1, 1]) { wallBox(0.06, CHh, CD, M.steelB, s * CW_ / 2, CHh / 2, 0, g, 1.3); wallBox(0.07, 1.0, CD, M.panel, s * (CW_ / 2 - 0.01), 0.5, 0, g, 0.6);
    const rail = add(new THREE.CylinderGeometry(0.03, 0.03, CD - 0.4, 10), M.brass, s * (CW_ / 2 - 0.09), 0.95, 0, g); rail.rotation.x = Math.PI / 2;
    for (const z of [-0.8, 0.8]) add(box(0.09, 0.03, 0.03), M.brass, s * (CW_ / 2 - 0.05), 0.95, z, g); }
  if (!opts.noBack) wallBox(CW_, CHh, 0.06, M.steelB, 0, CHh / 2, -CD / 2, g, 1.3);
  wallBox(CW_ + 0.1, 0.08, CD + 0.1, M.ceil, 0, CHh + 0.04, 0, g);
  const pl = add(box(1.5, 0.02, 1.3), M.panelLight, 0, CHh - 0.01, 0, g, { cast: false }); pl.userData.ndSkip = true;
  // front wall with the doors
  const front = new THREE.Group(); g.add(front);
  for (const s of [-1, 1]) wallBox(0.42, CHh, 0.08, M.steelB, s * (CW_ / 2 - 0.21), CHh / 2, CD / 2, front, 1.3);
  wallBox(CW_, 0.4, 0.08, M.steelB, 0, CHh - 0.2, CD / 2, front, 1.3);
  const dl = add(box(0.9, 2.3, 0.05), M.steelL, -0.45, 1.15, CD / 2 - 0.02, front), dr = add(box(0.9, 2.3, 0.05), M.steelL, 0.45, 1.15, CD / 2 - 0.02, front);
  add(box(0.16, 0.5, 0.03), M.steel, CW_ / 2 - 0.22, 1.25, CD / 2 - 0.06, front);
  for (let i = 0; i < 4; i++) add(new THREE.CircleGeometry(0.03, 12), M.lit, CW_ / 2 - 0.22, 1.08 + i * 0.11, CD / 2 - 0.08, front, { cast: false }).rotation.y = Math.PI;
  g.userData.front = front; g.userData.doors = [dl, dr];
  if (opts.mirror) { // the big mirror: brass frame + glass (the room behind it is the mirrored copy)
    const fr = new THREE.Group(); g.add(fr);
    add(box(2.34, 0.07, 0.06), M.brass, 0, 0.26, -CD / 2 + 0.04, fr); add(box(2.34, 0.07, 0.06), M.brass, 0, 2.54, -CD / 2 + 0.04, fr);
    for (const s of [-1, 1]) add(box(0.07, 2.35, 0.06), M.brass, s * 1.14, 1.4, -CD / 2 + 0.04, fr);
    g.userData.frame = fr;
  }
  g.traverse((q) => { if (q.isMesh) q.castShadow = false; });
  return g;
};
const glassTex = (() => { const [c, g] = cv(256, 256); const gr = g.createLinearGradient(0, 0, 256, 256); gr.addColorStop(0, 'rgba(235,248,255,0.10)'); gr.addColorStop(0.32, 'rgba(235,248,255,0.04)');
  gr.addColorStop(0.38, 'rgba(255,255,255,0.24)'); gr.addColorStop(0.44, 'rgba(255,255,255,0.05)'); gr.addColorStop(0.52, 'rgba(255,255,255,0.16)'); gr.addColorStop(0.56, 'rgba(235,248,255,0.04)'); gr.addColorStop(1, 'rgba(210,235,250,0.16)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); return c; })();
const mirrorGlass = (w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: P.tex(glassTex), transparent: true, depthWrite: false, fog: false, color: '#ffffff' }));
  m.userData.ndSkip = true; m.renderOrder = 3; return m; };
const sheenGlass = (w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), toon({ color: '#b9d8e6' })); const s = mirrorGlass(w, h); s.position.z = 0.002; m.add(s); return m; };

// SET 3: CABIN interior with the mirror + its reflection (x = -400)
const cabSet = new THREE.Group(); cabSet.position.set(CAB.x, 0, CAB.z); world.add(cabSet);
const cab = makeCabin({ mirror: true, noBack: true }); cabSet.add(cab);
const cabR = makeCabin({ noBack: true }); cabR.scale.z = -1; cabR.position.z = -CD; cabSet.add(cabR); // mirrored room behind the glass
const glass = mirrorGlass(2.24, 2.26); glass.position.set(0, 1.4, -CD / 2 + 0.035); cabSet.add(glass);
// landing outside the cabin door (and its mirror image, seen through the open doors in the glass)
const land = new THREE.Group(); cabSet.add(land);
plane(9, 6, M.marble, 0, 0.0, CD / 2 + 3.1, 2.4, land);
for (const s of [-1, 1]) wallBox(3.4, 3.8, 0.24, M.panel, s * 2.6, 1.9, CD / 2 + 0.16, land, 1.2);
wallBox(2.0, 1.0, 0.24, M.panel, 0, 3.3, CD / 2 + 0.16, land, 1.2);
for (const s of [-1, 1]) add(box(0.16, 2.8, 0.34), M.steel, s * 0.95, 1.4, CD / 2 + 0.18, land);
add(box(2.06, 0.24, 0.34), M.steel, 0, 2.82, CD / 2 + 0.18, land);
wallBox(9, 3.8, 0.24, M.paper, 0, 1.9, CD / 2 + 5.4, land, 1.6, false);
put('potted-kentia-palm', { y: 2.4 }, 2.3, CD / 2 + 1.0, 1, {}, land); put('potted-monstera-plant', { y: 1.2 }, -2.0, CD / 2 + 0.9, 0.4, {}, land);
put('black-leather-sofa', { x: 2.4 }, 0, CD / 2 + 4.8, Math.PI, {}, land);
{ const lr = land.clone(true); lr.scale.z = -1; lr.position.z = -CD; cabSet.add(lr); }
pLight(CAB.x, 2.45, CAB.z + 0.1, '#fff1d6', 6, 1.0); pLight(CAB.x, 2.4, CAB.z - CD - 0.1, '#fff1d6', 6, 0.8);

// the cabin stub behind lobby door E1 (gets the mirror on install day)
const stub = makeCabin({ mirror: true }); stub.position.set(E1X, 0, EZ - 0.15 - CD / 2); stub.remove(stub.userData.front); lobby.add(stub);
const stubGlass = sheenGlass(2.24, 2.26); stubGlass.position.set(0, 1.4, -CD / 2 + 0.04); stub.add(stubGlass);
pLight(LOB.x + E1X, 2.4, EZ - 1.3, '#fff1d6', 5, 0.9);

// ===== SET 4: SHAFT (x = -200) =====
const shaft = new THREE.Group(); shaft.position.set(SHF.x, 0, SHF.z); world.add(shaft);
const SH_H = 90;
wallBox(3.6, SH_H, 0.3, M.brickS, 0, SH_H / 2, -1.7, shaft, 2.4); for (const s of [-1, 1]) wallBox(0.3, SH_H, 3.4, M.brickS, s * 1.8, SH_H / 2, 0, shaft, 2.4);
for (let y = 4; y < SH_H; y += 4) { wallBox(4.4, 0.45, 0.5, M.concrete, 0, y, 1.75, shaft, 2); for (const s of [-1, 1]) wallBox(1.2, 0.45, 3.6, M.concrete, s * 2.4, y, 0, shaft, 2); }
for (const s of [-1, 1]) wallBox(0.08, SH_H, 0.12, M.steelD, s * 1.55, SH_H / 2, -0.2, shaft, 2);
wallBox(4.4, 40, 3.6, M.brickD, 0, -20, 0, shaft, 2);
const shCab = put('passenger-elevator-cabin', { y: 2.8 }, 0, -0.1, 0, { tint: '#ffe9c8', emissive: '#2a2622' }, shaft);
const cables = [-0.3, -0.1, 0.1, 0.3].map((x) => { const c = add(new THREE.CylinderGeometry(0.025, 0.025, 1, 6), M.cable, x, 0, -0.1, shaft); return c; });
const cwt = add(tbox(0.9, 2.2, 0.4, 1), M.steelD, -1.1, 10, -1.35, shaft);
for (let y = 6; y < SH_H; y += 12) pLight(SHF.x + 1.4, y, SHF.z + 1.2, '#ffd08a', 10, 1);

// ===== SET 5: MACHINE ROOM on the roof (x = 200) =====
const mroom = new THREE.Group(); mroom.position.set(MR.x, 0, MR.z); world.add(mroom);
plane(60, 60, M.gravel, 0, 0.0, 0, 3, mroom);
for (const s of [-1, 1]) { wallBox(60, 1.1, 0.4, M.concrete, 0, 0.55, s * 30, mroom, 2, true); wallBox(0.4, 1.1, 60, M.concrete, s * 30, 0.55, 0, mroom, 2, true); }
wallBox(13, 4.4, 0.35, M.brickS, 0, 2.2, -4.5, mroom, 2.2, true); for (const s of [-1, 1]) wallBox(0.35, 4.4, 5, M.brickS, s * 6.5, 2.2, -2.0, mroom, 2.2, true);
wallBox(13.4, 0.3, 6, M.concrete, 0, 4.55, -2.0, mroom, 2, false);
add(box(1.6, 0.05, 1.2), M.darkGap, 2.6, 0.02, -2.2, mroom, { cast: false });
const motor = put('electric-motor', { y: 1.5 }, -1.0, -2.0, Math.PI / 2, {}, mroom);
const gearPivot = new THREE.Group(); gearPivot.position.set(1.2, 1.25, -2.2); gearPivot.rotation.y = Math.PI / 2; mroom.add(gearPivot);
const gearSpin = new THREE.Group(); gearPivot.add(gearSpin); { const gm = mint('steel-gear-wheel', { y: 2.3 }); gm.position.y = -1.15; gearSpin.add(gm); }
const mcables = [-0.2, 0.2].map((dz) => { const c = add(new THREE.CylinderGeometry(0.035, 0.035, 2.4, 6), M.cable, 2.6, 1.2, -2.2 + dz, mroom); return c; });
put('pulley-system', { y: 2.4 }, 4.1, -3.0, 0.4, {}, mroom);
put('engine-hoist-crane', { y: 2.6 }, -4.3, -1.2, 0.8, {}, mroom);
put('red-metal-toolbox', { x: 0.8 }, -2.6, 0.6, 0.3, {}, mroom); put('red-oil-drum', { y: 1.1 }, 5.2, -0.6, 0, {}, mroom); put('red-oil-drum', { y: 1.1 }, 5.8, 0.4, 0.6, {}, mroom);
put('wooden-crate', { x: 1.1 }, -5.4, 1.4, 0.3, {}, mroom); put('step-ladder', { y: 2.2 }, 5.6, -3.4, -0.3, {}, mroom);
// neighbouring rooftops far below and around (we are high up)
{ const SK = ['modern-office-skyscraper', 'glass-skyscraper-tower', 'low-poly-skyscraper', 'art-deco-skyscraper'], R = P.rng(73);
  for (let k = 0; k < 18; k++) { const a = (k / 18) * Math.PI * 2 + R() * 0.2, d = 70 + R() * 160, h = 120 + R() * 90; const o = put(SK[k % 4], { y: h }, Math.cos(a) * d, Math.sin(a) * d, R() * 6, {}, mroom); o.position.y = -h * (0.55 + R() * 0.25); } }

// clouds
const clouds = [];
{ const r = P.rng(90);
  for (let i = 0; i < 20; i++) {
    const c = document.createElement('canvas'); c.width = 600; c.height = 400; const pen = new T.Pen(c.getContext('2d')); pen.ol = 0;
    pen.g.translate(300, 200); pen.g.scale(1.4, 1.2); pen.g.translate(-300, -200); T.fxCloud(pen, i + 1);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.667), new THREE.MeshBasicMaterial({ map: P.tex(c), transparent: true, fog: false, depthWrite: false }));
    const a = r() * Math.PI * 2, d = 900 + r() * 400; m.position.set(Math.cos(a) * d, 180 + r() * 300, Math.sin(a) * d); m.scale.setScalar(260 + r() * 200);
    m.userData.ndSkip = true; m.renderOrder = -1; m.userData.a = a; m.userData.d = d; scene.add(m); clouds.push(m);
  } }

// the big mirror being carried in (mint full-length floor mirror)
const carryMirror = put('full-length-floor-mirror', { y: 2.3 }, 0, 0, 0, {}, lobby);

function worldState(W, f) {
  // traffic loop along the avenue
  cars.forEach((c, i) => { const dir = i % 2 ? -1 : 1, sp = (c === cars[4] ? 0.32 : 0.5) * (W.traffic || 1), L = 520;
    let x = ((i * 67 + f * sp * (W.trafficK || 1) + (W.carT || 0) * 40) % L + L) % L - 260; if (i === 0) x = W.hookCar ?? x; c.position.x = dir > 0 ? x : -x; c.rotation.y = dir > 0 ? Math.PI / 2 : -Math.PI / 2; });
  pigeons.forEach((p, i) => { p.position.y = 0.2 + (W.pigeonsUp ? Math.max(0, W.pigeonsUp * (6 + i * 1.5)) : 0); p.rotation.y = PIGEONS[i][2] + 0.25 * Math.sin(f * 0.12 + i * 2); });
  // lobby elevator doors + arrows
  for (const k of ['e1', 'e2']) { const [dl, dr, x] = lobbyDoors[k], o = W.doors?.[k] || 0; dl.position.x = x - 0.45 - 0.9 * o; dr.position.x = x + 0.45 + 0.9 * o; arrows[k].material = W.arrow?.[k] ? M.lit : M.unlit; }
  stub.userData.frame.visible = stubGlass.visible = !!W.lobbyMirror;
  carryMirror.visible = !!W.carry; if (W.carry) { carryMirror.position.set(...W.carry.pos); carryMirror.rotation.set(0, W.carry.yaw, W.carry.roll || 0); }
  // cabin set: doors and the front wall (hidden when the camera stands where it would be)
  const cd = W.cabDoors || 0; cab.userData.doors[0].position.x = -0.45 - 0.86 * cd; cab.userData.doors[1].position.x = 0.45 + 0.86 * cd;
  cabR.userData.doors[0].position.x = -0.45 - 0.86 * cd; cabR.userData.doors[1].position.x = 0.45 + 0.86 * cd;
  cab.userData.front.visible = W.cabFront !== false;
  // shaft cabin
  const cy = W.shaftY ?? 8; shCab.position.y = cy; shCab.rotation.z = W.shaftShake ? 0.004 * Math.sin(f * 2.3) : 0;
  cables.forEach((c) => { const top = SH_H, bot = cy + 2.8, len = top - bot; c.scale.y = len; c.position.y = bot + len / 2; });
  cwt.position.y = Math.max(1.2, SH_H - 6 - cy * 0.9);
  // machine room: gear turns, motor rattles
  gearSpin.rotation.z = -(W.gear ?? f * 0.01); motor.position.y = W.rattle ? 0.03 * Math.abs(Math.sin(f * 1.9)) : 0; motor.rotation.z = W.rattle ? 0.01 * Math.sin(f * 2.7) : 0;
  mcables.forEach((c, i) => { c.position.y = 1.2 + 0.03 * Math.sin((W.gear ?? 0) * 6 + i); });
  phone.position.y = PHONE[1] + (W.ring ? 0.035 * Math.abs(Math.sin(f * 2.2)) : 0); phone.rotation.z = W.ring ? 0.05 * Math.sin(f * 2.2) : 0;
  for (const c of clouds) { const a = c.userData.a + (W.cloudT || 0) * 0.002; c.position.x = Math.cos(a) * c.userData.d; c.position.z = Math.sin(a) * c.userData.d; }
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
  nightLights.forEach((l) => { l.intensity = (L.pl || 0) * l.userData.k; });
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
