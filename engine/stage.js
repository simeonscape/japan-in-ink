// Stickman Shorts Maker: 3D stage. Draws one frame of an episode at time t (seconds).
// Flat 2D stickman cards stand inside lit three.js worlds; captions are a 2D overlay.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const Q = new URLSearchParams(location.search);
const SCALE = parseFloat(Q.get('scale') || '1');
const W = Math.round(1080 * SCALE), H = Math.round(1920 * SCALE);
const ep = await (await fetch(Q.get('ep') + '/episode.json')).json();
let PH = {}; try { const r = await fetch('/assets/polyhaven/manifest.json'); if (r.ok) PH = await r.json(); } catch (e) { PH = {}; }
const PHTEX = {}; const PHINFO = new Map(); { const L = new THREE.TextureLoader(); await Promise.all(Object.entries(PH).map(async ([k, v]) => { const load = (u, srgb) => u ? L.loadAsync(u).then(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; }).catch(() => null) : null; const [d, n, r] = await Promise.all([load(v.diff, true), load(v.nor), load(v.rough)]); if (d) PHTEX[k] = { d, n, r }; })); }
let words = null;
try { const r = await fetch(Q.get('ep') + '/words.json'); words = r.ok ? await r.json() : null; } catch (e) { words = null; }

// ---------- helpers ----------
const col = (c, d = '#888888') => new THREE.Color(c || d);
const rand = (seed) => { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };
const ease = (x) => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);
const lerp = (a, b, k) => a + (b - a) * k;
const hash = (str) => { let h = 2166136261; for (const ch of String(str)) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return h >>> 0; };

// ---------- word timing ----------
function tokenize(s) { return String(s || '').replace(/[“”]/g, '"').split(/\s+/).filter(Boolean); }
if (!words) { // fallback: estimate 215 wpm with pauses at punctuation
  words = []; let t = 0.05;
  for (const w of tokenize(ep.voiceover)) {
    const d = 0.11 + 0.034 * w.replace(/[^a-z0-9]/gi, '').length;
    words.push({ word: w, start: t, end: t + d }); t += d + (/[.!?]["”]?$/.test(w) ? 0.22 : /[,;:]$/.test(w) ? 0.08 : 0.01);
  }
}
const DURATION = (ep.duration || (words.length ? words[words.length - 1].end + 0.9 : 10));
window.EPISODE_DURATION = DURATION;
// shot start times: each shot covers its "words" count, in order
let wi = 0; const shots = ep.shots.map((s) => {
  const n = Math.max(1, tokenize(s.words).length); const start = words[Math.min(wi, words.length - 1)]?.start ?? 0; wi += n; return { ...s, start };
});
shots.forEach((s, i) => { s.end = i + 1 < shots.length ? shots[i + 1].start : DURATION; });
shots[0].start = 0;
// pacing: split any shot longer than MAX_SHOT seconds into quicker angles on the same subject (the format cuts about every second)
const MAX_SHOT = ep.max_shot_seconds || 1.15; const VARIANT = ['insert_closeup', 'orbit', 'low_wide_angle', 'push_in'];
for (let i = 0; i < shots.length; i++) { const s = shots[i]; const d = s.end - s.start; if (d <= MAX_SHOT * 1.35 || ['top_down_map', 'screen_ui'].includes(s.camera?.move)) continue;
  const parts = Math.ceil(d / MAX_SHOT), len = d / parts, out = [];
  for (let k = 0; k < parts; k++) { const c = { ...s, start: s.start + k * len, end: s.start + (k + 1) * len, fxStart: s.fxStart ?? s.start, part: k };
    if (k > 0) { const base = s.camera || {}; const mv = VARIANT[(hash(String(s.n)) + k) % VARIANT.length]; c.camera = { ...base, move: mv === base.move ? 'orbit' : mv, angle: (base.angle || 0) + (k % 2 ? 35 : -30), dist: Math.max(1.3, (base.dist || 4) * (mv === 'insert_closeup' ? 0.45 : 0.8)) }; c.sfx = []; c.cut = true; }
    out.push(c); }
  shots.splice(i, 1, ...out); i += parts - 1; }

// ---------- renderer ----------
const canvas = document.getElementById('gl');
canvas.width = W; canvas.height = H;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
renderer.localClippingEnabled = true;
const camera = new THREE.PerspectiveCamera(62, W / H, 0.05, 400);
const composer = new EffectComposer(renderer);
let scene = new THREE.Scene();
const renderPass = new RenderPass(scene, camera); composer.addPass(renderPass);
const gtao = new GTAOPass(scene, camera, W, H); gtao.output = GTAOPass.OUTPUT.Default; gtao.blendIntensity = 1.0;
gtao.updateGtaoMaterial({ radius: 0.6, distanceExponent: 1.5, thickness: 1.5, scale: 1.2, samples: 12 }); gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 12 });
// own G-buffer so the AO sees stickman cards as their silhouettes (alpha-tested), not as rectangles
const gbuf = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }); gbuf.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType);
gtao.setGBuffer(gbuf.depthTexture, gbuf.texture);
const nrmMat = new THREE.MeshNormalMaterial(); const nrmCache = new Map();
function renderGBuffer() {
  const saved = []; scene.traverse((o) => { if (o.isPoints || o.isLine || (o.isMesh && o.material && o.material.transparent && !o.userData.cardTex)) { saved.push([o, 'v', o.visible]); o.visible = false; return; }
    if (!o.isMesh) return; saved.push([o, 'm', o.material]);
    if (o.userData.cardTex) { if (!nrmCache.has(o)) nrmCache.set(o, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { tex: { value: o.userData.cardTex } }, vertexShader: 'varying vec2 vUv; varying vec3 vN; void main(){ vUv=uv; vN=normalize(normalMatrix*normal); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D tex; varying vec2 vUv; varying vec3 vN; void main(){ if(texture2D(tex,vUv).a<0.5) discard; vec3 n=gl_FrontFacing?vN:-vN; gl_FragColor=vec4(normalize(n)*0.5+0.5,1.);}' })); o.material = nrmCache.get(o); } else o.material = nrmMat; });
  const bg = scene.background, fog = scene.fog; scene.background = null; scene.fog = null;
  renderer.setRenderTarget(gbuf); renderer.setClearColor(0x7777ff, 1); renderer.clear(); renderer.render(scene, camera); renderer.setRenderTarget(null); renderer.setClearColor(0x000000, 1);
  scene.background = bg; scene.fog = fog; for (const [o, k, v] of saved) { if (k === 'v') o.visible = v; else o.material = v; }
}
composer.addPass(gtao);
const pmrem = new THREE.PMREMGenerator(renderer);
const bokeh = new BokehPass(scene, camera, { focus: 3, aperture: 0.0, maxblur: 0.006 }); composer.addPass(bokeh);
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.55, 0.6, 0.82); composer.addPass(bloom);
composer.addPass(new OutputPass());
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, lift: { value: 0.16 }, gain: { value: 0.80 }, sat: { value: 1.18 }, vig: { value: 0.22 }, fade: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float lift,gain,sat,vig,fade; varying vec2 vUv;
    void main(){ vec3 c=texture2D(tDiffuse,vUv).rgb; float l=dot(c,vec3(.299,.587,.114)); c=mix(vec3(l),c,sat);
      c=lift+c*gain; float d=distance(vUv,vec2(.5)); c*=1.-vig*smoothstep(.35,.85,d); c=mix(c,vec3(1.),fade); gl_FragColor=vec4(c,1.);}`
});
composer.addPass(grade);
composer.addPass(new SMAAPass(W, H));

// ---------- procedural textures ----------
const texCache = {};
function groundTex(type, color) {
  const key = type + color; if (texCache[key]) return texCache[key];
  if (PHTEX[type]) { const p = PHTEX[type]; PHINFO.set(p.d.source, { nor: p.n, rough: p.r }); const t = p.d.clone(); t.needsUpdate = true; return (texCache[key] = t); }
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  const base = col(color, { grass: '#5d9b3a', sand: '#d9a066', gravel: '#9b8a7a', stone: '#8d8f96', brick: '#a5553f', tiles: '#d8d2c4', checker: '#eeeeee', wood: '#8a5a33', metal: '#6f7782', snow: '#eef4fb', dirt: '#7a5636', water: '#2f7fb5', floor: '#b9b2a6', carpet: '#9e2b2b', space: '#1a1d26' }[type] || '#999');
  const r = rand(hash(key)); g.fillStyle = '#' + base.getHexString(); g.fillRect(0, 0, 512, 512);
  const shade = (k) => { const x = base.clone().multiplyScalar(k); return '#' + x.getHexString(); };
  if (type === 'checker') { g.fillStyle = '#1c1c1c'; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) if ((i + j) % 2) g.fillRect(i * 64, j * 64, 64, 64); }
  else if (type === 'tiles' || type === 'floor') { g.strokeStyle = shade(0.75); g.lineWidth = 4; for (let i = 0; i <= 512; i += 128) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 512); g.moveTo(0, i); g.lineTo(512, i); g.stroke(); } }
  else if (type === 'brick') { g.fillStyle = shade(0.7); for (let y = 0; y < 512; y += 48) { g.fillRect(0, y, 512, 5); for (let x = (y / 48) % 2 ? 0 : 48; x < 512; x += 96) g.fillRect(x, y, 5, 48); } }
  else if (type === 'wood') { for (let y = 0; y < 512; y += 64) { g.fillStyle = shade(0.8 + r() * 0.3); g.fillRect(0, y, 512, 60); g.fillStyle = shade(0.55); g.fillRect(0, y + 60, 512, 4); } }
  else if (type === 'grass') { for (let i = 0; i < 9000; i++) { g.fillStyle = shade(0.75 + r() * 0.5); g.fillRect(r() * 512, r() * 512, 2, 6 + r() * 6); } }
  else if (type === 'gravel' || type === 'dirt' || type === 'sand' || type === 'stone' || type === 'snow') {
    const n = type === 'gravel' ? 2600 : 1400; for (let i = 0; i < n; i++) { g.fillStyle = shade(0.7 + r() * 0.6); const s = type === 'gravel' ? 3 + r() * 8 : 1 + r() * 4; g.beginPath(); g.ellipse(r() * 512, r() * 512, s, s * 0.75, r() * 3, 0, 7); g.fill(); }
  } else if (type === 'metal') { for (let i = 0; i < 300; i++) { g.fillStyle = shade(0.9 + r() * 0.2); g.fillRect(0, r() * 512, 512, 1); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return (texCache[key] = t);
}
function textTex(text, o = {}) {
  const c = document.createElement('canvas'); c.width = o.w || 512; c.height = o.h || 256; const g = c.getContext('2d');
  g.fillStyle = o.bg || '#f3ead7'; g.fillRect(0, 0, c.width, c.height);
  if (o.border !== false) { g.strokeStyle = o.fg || '#222'; g.lineWidth = 10; g.strokeRect(8, 8, c.width - 16, c.height - 16); }
  g.fillStyle = o.fg || '#222'; g.textAlign = 'center'; g.textBaseline = 'middle';
  const lines = String(text).toUpperCase().split('\\n').flatMap(l => l.split('\n'));
  let fs = o.size || Math.min(110, c.height / (lines.length + 0.6)); g.font = `${fs}px "Caption", Impact, sans-serif`;
  const maxW = Math.max(...lines.map(l => g.measureText(l).width)); if (maxW > c.width * 0.88) { fs *= c.width * 0.88 / maxW; g.font = `${fs}px "Caption", Impact, sans-serif`; }
  lines.forEach((l, i) => g.fillText(l, c.width / 2, c.height / 2 + (i - (lines.length - 1) / 2) * fs * 1.1));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const std = (color, o = {}) => { const ph = o.map ? PHINFO.get(o.map.source) : null; const m = new THREE.MeshStandardMaterial({ color: ph ? col(color).lerp(new THREE.Color(1, 1, 1), 0.6) : col(color), roughness: o.rough ?? 0.85, metalness: o.metal ?? 0, emissive: o.emissive ? col(o.emissive) : 0x000000, emissiveIntensity: o.ei ?? 1, map: o.map || null, transparent: !!o.transparent, opacity: o.opacity ?? 1, side: o.side ?? THREE.FrontSide }); if (ph) { if (ph.nor) { m.normalMap = ph.nor.clone(); m.normalMap.repeat = o.map.repeat; m.normalScale.set(0.8, 0.8); } if (ph.rough) { m.roughnessMap = ph.rough.clone(); m.roughnessMap.repeat = o.map.repeat; m.roughness = 1; } } return m; };

// ---------- set objects ----------
function mesh(geo, mat, cast = true) { const m = new THREE.Mesh(geo, mat); m.castShadow = cast; m.receiveShadow = true; return m; }
const BUILD = {
  box: (o) => mesh(new RoundedBoxGeometry(o.w || 1, o.h || 1, o.d || 1, 3, Math.min(o.w || 1, o.h || 1, o.d || 1) * (o.bevel ?? 0.06)), std(o.color, { map: o.texture ? groundTex(o.texture, o.color) : null })),
  cylinder: (o) => mesh(new THREE.CylinderGeometry(o.r ?? 0.5, o.r2 ?? o.r ?? 0.5, o.h || 1, 24), std(o.color)),
  sphere: (o) => mesh(new THREE.SphereGeometry(o.r || 0.5, 24, 16), std(o.color, { rough: o.rough, metal: o.metal })),
  cone: (o) => mesh(new THREE.ConeGeometry(o.r || 0.5, o.h || 1, 24), std(o.color)),
  wall: (o) => { const m = mesh(new THREE.BoxGeometry(o.w || 10, o.h || 4, o.d || 0.4), std(o.color || '#a5553f', { map: groundTex(o.texture || 'brick', o.color) })); m.material.map = m.material.map.clone(); m.material.map.repeat.set((o.w || 10) / 3, (o.h || 4) / 3); m.material.map.needsUpdate = true; m.position.y = (o.h || 4) / 2; return m; },
  rock: (o) => { const g = new THREE.DodecahedronGeometry(o.r || 1, 1); const p = g.attributes.position, r = rand(hash(JSON.stringify(o))); for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) * (0.8 + r() * 0.4), p.getY(i) * (0.7 + r() * 0.5), p.getZ(i) * (0.8 + r() * 0.4)); g.computeVertexNormals(); const m = mesh(g, std(o.color || '#8c6b55', { rough: 1 })); m.material.flatShading = true; return m; },
  cliff: (o) => { const grp = new THREE.Group(); const r = rand(hash(JSON.stringify(o))); const n = o.n || 8; for (let i = 0; i < n; i++) { const h = (o.h || 12) * (0.7 + r() * 0.5); const b = mesh(new THREE.BoxGeometry((o.w || 20) / n * 1.15, h, (o.d || 4) * (0.8 + r() * 0.5)), std(i % 2 ? o.color || '#b4492f' : o.color2 || o.color || '#c4583a', { rough: 1 })); b.position.set(-((o.w || 20) / 2) + (i + 0.5) * (o.w || 20) / n, h / 2, r() * 0.8); grp.add(b); for (let k = 0; k < 3; k++) { const s = mesh(new THREE.BoxGeometry((o.w || 20) / n * 1.18, 0.18, (o.d || 4) * 1.05), std(o.color2 || '#e07a4a')); s.position.set(b.position.x, h * (0.25 + k * 0.25), b.position.z); grp.add(s); } } return grp; },
  mountain: (o) => { const m = mesh(new THREE.ConeGeometry(o.r || 15, o.h || 20, 7), std(o.color || '#6a7a8a', { rough: 1 }), false); m.material.flatShading = true; m.position.y = (o.h || 20) / 2; return m; },
  tree: (o) => { const grp = new THREE.Group(); const s = o.scale || 1; const tr = mesh(new THREE.CylinderGeometry(0.16 * s, 0.3 * s, 2.6 * s, 12), std('#5a3b22', { map: groundTex('wood', '#5a3b22') })); tr.position.y = 1.3 * s; grp.add(tr);
    const r = rand(hash(JSON.stringify(o))); const leaf = col(o.color || '#4f8f2f');
    for (let i = 0; i < 26; i++) { const c = leaf.clone().offsetHSL((r() - 0.5) * 0.04, (r() - 0.5) * 0.1, (r() - 0.5) * 0.14); const b = mesh(new THREE.IcosahedronGeometry((0.45 + r() * 0.45) * s, 2), std('#' + c.getHexString(), { rough: 0.8 }));
      const a = r() * Math.PI * 2, rr = Math.sqrt(r()) * 1.3 * s; b.position.set(Math.cos(a) * rr, (2.5 + r() * 1.9) * s, Math.sin(a) * rr); grp.add(b); }
    grp.userData.noScale = true; return grp; },
  house: (o) => { const grp = new THREE.Group(); const w = o.w || 4, h = o.h || 3, d = o.d || 4; const b = mesh(new THREE.BoxGeometry(w, h, d), std(o.color || '#e8dcc4', { map: o.texture ? groundTex(o.texture, o.color) : null })); b.position.y = h / 2; grp.add(b); const roof = mesh(new THREE.ConeGeometry(Math.max(w, d) * 0.78, h * 0.6, 4), std(o.color2 || '#8a3b2a')); roof.rotation.y = Math.PI / 4; roof.position.y = h + h * 0.3; grp.add(roof); const win = mesh(new THREE.PlaneGeometry(w * 0.22, h * 0.25), std('#ffd27a', { emissive: o.lit ? '#ffb347' : '#000', ei: 1.5 }), false); win.position.set(-w * 0.2, h * 0.6, d / 2 + 0.01); grp.add(win); const win2 = win.clone(); win2.position.x = w * 0.2; grp.add(win2); const door = mesh(new THREE.PlaneGeometry(w * 0.2, h * 0.45), std('#4a2e1b'), false); door.position.set(0, h * 0.225, d / 2 + 0.01); grp.add(door); return grp; },
  tower: (o) => { const grp = new THREE.Group(); const h = o.h || 8, r = o.r || 1.6; const b = mesh(new THREE.CylinderGeometry(r, r * 1.05, h, 16), std(o.color || '#9a9a9e', { map: groundTex('stone', o.color || '#9a9a9e') })); b.position.y = h / 2; grp.add(b); const roof = mesh(new THREE.ConeGeometry(r * 1.25, r * 1.6, 16), std(o.color2 || '#b3412f')); roof.position.y = h + r * 0.8; grp.add(roof); return grp; },
  rail_track: (o) => { const grp = new THREE.Group(); const L = o.length || 40; for (let z = -L / 2; z < L / 2; z += 0.6) { const tie = mesh(new THREE.BoxGeometry(2.2, 0.12, 0.25), std('#6b4a32')); tie.position.set(0, 0.06, z); grp.add(tie); } [-0.72, 0.72].forEach(x => { const rl = mesh(new THREE.BoxGeometry(0.1, 0.14, L), std('#b8b8c0', { metal: 0.8, rough: 0.3 })); rl.position.set(x, 0.19, 0); grp.add(rl); }); return grp; },
  road: (o) => { const grp = new THREE.Group(); const L = o.length || 80; const r = mesh(new THREE.PlaneGeometry(o.w || 6, L), std('#3c3f45', { rough: 0.95 }), false); r.rotation.x = -Math.PI / 2; r.position.y = 0.01; grp.add(r); for (let z = -L / 2; z < L / 2; z += 4) { const l = mesh(new THREE.PlaneGeometry(0.18, 2), std('#f2f2f2'), false); l.rotation.x = -Math.PI / 2; l.position.set(0, 0.02, z); grp.add(l); } return grp; },
  water: (o) => { const m = mesh(new THREE.PlaneGeometry(o.w || 200, o.d || 200), std(o.color || '#2f7fb5', { rough: 0.15, metal: 0.4 }), false); m.rotation.x = -Math.PI / 2; m.position.y = o.y ?? 0.02; return m; },
  crate: (o) => mesh(new RoundedBoxGeometry(o.s || 0.8, o.s || 0.8, o.s || 0.8, 3, (o.s || 0.8) * 0.05), std(o.color || '#a0703f', { map: groundTex('wood', o.color || '#a0703f') })),
  barrel: (o) => mesh(new THREE.CylinderGeometry(0.4, 0.4, 1, 16), std(o.color || '#7a4a26')),
  table: (o) => { const grp = new THREE.Group(); const top = mesh(new THREE.BoxGeometry(o.w || 2, 0.1, o.d || 1), std(o.color || '#8a5a33', { map: groundTex('wood', o.color || '#8a5a33') })); top.position.y = 0.9; grp.add(top); [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b]) => { const l = mesh(new THREE.BoxGeometry(0.08, 0.9, 0.08), std('#5a3b22')); l.position.set(a * ((o.w || 2) / 2 - 0.1), 0.45, b * ((o.d || 1) / 2 - 0.1)); grp.add(l); }); return grp; },
  cart: (o) => { const grp = new THREE.Group(); const b = mesh(new THREE.BoxGeometry(o.w || 2, 0.6, o.d || 1.2), std(o.color || '#a0703f', { map: groundTex('wood', o.color || '#a0703f') })); b.position.y = 0.8; grp.add(b); [-1, 1].forEach(s => { const wh = mesh(new THREE.TorusGeometry(0.45, 0.08, 8, 20), std('#3b2a1c')); wh.position.set(s * ((o.w || 2) / 2), 0.45, 0); wh.rotation.y = Math.PI / 2; grp.add(wh); }); return grp; },
  lantern: (o) => { const grp = new THREE.Group(); const g = mesh(new THREE.SphereGeometry(0.16, 12, 8), std('#ffd27a', { emissive: o.color || '#ffb347', ei: 3 }), false); grp.add(g); const L = new THREE.PointLight(col(o.color || '#ffb347'), o.intensity ?? 6, o.range || 8, 2); grp.add(L); return grp; },
  torch: (o) => { const grp = new THREE.Group(); const s = mesh(new THREE.CylinderGeometry(0.05, 0.07, 1.4, 8), std('#5a3b22')); s.position.y = 0.7; grp.add(s); const L = new THREE.PointLight(col('#ff9a3c'), 8, 9, 2); L.position.y = 1.55; grp.add(L); grp.userData.fire = [0, 1.5, 0]; return grp; },
  sign: (o) => { const grp = new THREE.Group(); const w = o.w || 2, h = o.h || 1; const p = mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: textTex(o.text || '', { bg: o.bg || '#f3ead7', fg: o.fg || '#2a2018' }), roughness: 0.9, side: THREE.DoubleSide })); p.position.y = o.pole === false ? 0 : (o.y0 ?? 1.6) + h / 2; grp.add(p); if (o.pole !== false) { const pole = mesh(new THREE.CylinderGeometry(0.05, 0.05, (o.y0 ?? 1.6) + 0.1, 8), std('#5a3b22')); pole.position.y = ((o.y0 ?? 1.6) + 0.1) / 2; grp.add(pole); } return grp; },
  screen: (o) => { const grp = new THREE.Group(); const w = o.w || 2.4, h = o.h || 1.4; const fr = mesh(new THREE.BoxGeometry(w + 0.15, h + 0.15, 0.12), std('#22252b')); grp.add(fr); const p = mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: textTex(o.text || '', { bg: o.bg || '#0b1a2a', fg: o.fg || '#ff4d4d', border: false }), emissive: 0xffffff, emissiveMap: textTex(o.text || '', { bg: o.bg || '#0b1a2a', fg: o.fg || '#ff4d4d', border: false }), emissiveIntensity: 0.45 }), false); p.position.z = 0.07; grp.add(p); grp.position.y = o.y ?? 1.8; return grp; },
  newspaper: (o) => { const p = mesh(new THREE.PlaneGeometry(o.w || 0.9, o.h || 1.2), new THREE.MeshStandardMaterial({ map: textTex(o.text || 'EXTRA!', { w: 384, h: 512, bg: '#efe6d0', fg: '#1d1d1d' }), side: THREE.DoubleSide, roughness: 1 })); p.position.y = o.y ?? 1.3; return p; },
  pipe: (o) => mesh(new THREE.CylinderGeometry(o.r || 0.15, o.r || 0.15, o.h || 3, 12), std(o.color || '#888', { metal: 0.7, rough: 0.35 })),
  fence: (o) => { const grp = new THREE.Group(); const L = o.length || 10; for (let x = -L / 2; x <= L / 2; x += 1.2) { const p = mesh(new THREE.BoxGeometry(0.1, 1.1, 0.1), std(o.color || '#6b4a32')); p.position.set(x, 0.55, 0); grp.add(p); } [0.4, 0.85].forEach(y => { const b = mesh(new THREE.BoxGeometry(L, 0.06, 0.06), std(o.color || '#6b4a32')); b.position.y = y; grp.add(b); }); return grp; },
  flag: (o) => { const grp = new THREE.Group(); const p = mesh(new THREE.CylinderGeometry(0.04, 0.04, o.h || 3, 8), std('#ddd')); p.position.y = (o.h || 3) / 2; grp.add(p); const f = mesh(new THREE.PlaneGeometry(1.2, 0.7), std(o.color || '#2d5bd7', { side: THREE.DoubleSide })); f.position.set(0.62, (o.h || 3) - 0.4, 0); grp.add(f); return grp; },
  window_light: (o) => { const grp = new THREE.Group(); const p = mesh(new THREE.PlaneGeometry(o.w || 1.2, o.h || 1.4), std('#fff6dc', { emissive: '#fff1c4', ei: 2.5 }), false); grp.add(p); grp.position.y = o.y ?? 2.2; return grp; },
  ship_hull: (o) => { const grp = new THREE.Group(); const L = o.length || 16; const b = mesh(new THREE.CylinderGeometry(o.r || 2, o.r || 2, L, 24, 1, false), std(o.color || '#2a2f3a', { metal: 0.5, rough: 0.4 })); b.rotation.z = Math.PI / 2; grp.add(b); const st = mesh(new THREE.CylinderGeometry((o.r || 2) * 1.01, (o.r || 2) * 1.01, L * 0.98, 24, 1, true), std(o.color2 || '#f08a1c', { side: THREE.DoubleSide })); st.rotation.z = Math.PI / 2; st.scale.set(1, 1, 1); grp.add(st); st.visible = false; for (let i = 0; i < 8; i++) { const w = mesh(new THREE.BoxGeometry(0.5, 0.6, 0.1), std('#ffd27a', { emissive: '#ffb347', ei: 2 }), false); w.position.set(-L / 2 + 1.5 + i * (L - 3) / 7, 0.4, o.r || 2); grp.add(w); } grp.position.y = o.y ?? 3; return grp; },
  cow: (o) => { const grp = new THREE.Group(); const c = o.color || '#f4efe6', sp = o.spots || '#2b2421';
    const body = mesh(new THREE.CapsuleGeometry(0.55, 1.3, 6, 14), std(c)); body.rotation.z = Math.PI / 2; body.position.y = 1.15; grp.add(body);
    const r = rand(hash(JSON.stringify(o))); for (let i = 0; i < 5; i++) { const s = mesh(new THREE.SphereGeometry(0.22 + r() * 0.15, 12, 8), std(sp), false); s.scale.set(1, 1, 0.25); const a = r() * Math.PI; s.position.set(-0.8 + r() * 1.4, 1.15 + Math.cos(a) * 0.5, Math.sin(a) > 0.5 ? 0.53 : -0.53); grp.add(s); }
    const head = mesh(new THREE.BoxGeometry(0.55, 0.5, 0.5), std(c)); head.position.set(1.25, 1.55, 0); grp.add(head);
    const snout = mesh(new THREE.BoxGeometry(0.2, 0.32, 0.42), std('#e9a3a3')); snout.position.set(1.55, 1.45, 0); grp.add(snout);
    [-1, 1].forEach(z => { const e = mesh(new THREE.SphereGeometry(0.06, 8, 6), std('#111'), false); e.position.set(1.48, 1.68, z * 0.15); grp.add(e); const h = mesh(new THREE.ConeGeometry(0.06, 0.25, 8), std('#e8dcc0')); h.position.set(1.2, 1.88, z * 0.2); grp.add(h); });
    [[-0.7, -0.3], [-0.7, 0.3], [0.7, -0.3], [0.7, 0.3]].forEach(([x, z]) => { const l = mesh(new THREE.CylinderGeometry(0.09, 0.08, 0.8, 8), std(c)); l.position.set(x, 0.4, z); grp.add(l); });
    const tail = mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.7, 6), std(c)); tail.position.set(-1.15, 1.0, 0.42); tail.rotation.x = 0.35; grp.add(tail);
    if (o.mark === 'eyes' || o.mark === 'cross') { const cv = document.createElement('canvas'); cv.width = 256; cv.height = 128; const g = cv.getContext('2d'); g.lineCap = 'round';
      if (o.mark === 'eyes') { [64, 192].forEach(x => { g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x, 64, 52, 40, 0, 0, 7); g.fill(); g.lineWidth = 9; g.strokeStyle = '#111'; g.stroke(); g.fillStyle = '#111'; g.beginPath(); g.arc(x + 6, 66, 20, 0, 7); g.fill(); }); }
      else { g.strokeStyle = '#111'; g.lineWidth = 16; [64, 192].forEach(x => { g.beginPath(); g.moveTo(x - 30, 34); g.lineTo(x + 30, 94); g.moveTo(x + 30, 34); g.lineTo(x - 30, 94); g.stroke(); }); }
      const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; const p = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.48), new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: 0.9 })); p.position.set(-1.21, 1.2, 0); p.rotation.y = -Math.PI / 2; grp.add(p); }
    grp.userData.focusLocal = [-1.25, 1.2, 0]; return grp; },
  bush: (o) => { const grp = new THREE.Group(); const r = rand(hash(JSON.stringify(o))); for (let i = 0; i < 6; i++) { const b = mesh(new THREE.IcosahedronGeometry(0.5 + r() * 0.4, 1), std(i % 2 ? o.color || '#5e7f2d' : '#7a9a3a')); b.material.flatShading = true; b.position.set((r() - 0.5) * 1.6, 0.4 + r() * 0.4, (r() - 0.5) * 1.6); grp.add(b); } return grp; },
  acacia: (o) => { const grp = new THREE.Group(); const s = o.scale || 1; const r = rand(hash(JSON.stringify(o)));
    const tr = mesh(new THREE.CylinderGeometry(0.1 * s, 0.2 * s, 3.0 * s, 10), std('#5a3b22', { map: groundTex('wood', '#5a3b22') })); tr.position.y = 1.5 * s; tr.rotation.z = 0.1; grp.add(tr);
    for (let k = 0; k < 4; k++) { const a = k / 4 * Math.PI * 2 + r(); const br = mesh(new THREE.CylinderGeometry(0.04 * s, 0.08 * s, 1.6 * s, 6), std('#5a3b22')); br.position.set(Math.cos(a) * 0.5 * s, 3.1 * s, Math.sin(a) * 0.5 * s); br.rotation.set(Math.sin(a) * 0.8, 0, -Math.cos(a) * 0.8); grp.add(br); }
    const leaf = col(o.color || '#6d8a2e'); for (let i = 0; i < 22; i++) { const c = leaf.clone().offsetHSL((r() - 0.5) * 0.04, 0, (r() - 0.5) * 0.12); const b = mesh(new THREE.IcosahedronGeometry((0.55 + r() * 0.4) * s, 2), std('#' + c.getHexString(), { rough: 0.85 })); const a = r() * Math.PI * 2, rr = Math.sqrt(r()) * 2.2 * s; b.scale.y = 0.45; b.position.set(Math.cos(a) * rr, (3.6 + r() * 0.35) * s, Math.sin(a) * rr); grp.add(b); }
    grp.userData.noScale = true; return grp; },
  campfire: (o) => { const grp = new THREE.Group(); for (let i = 0; i < 4; i++) { const l = mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.9, 6), std('#4a2e1b')); l.rotation.z = Math.PI / 2; l.rotation.y = i * Math.PI / 4; l.position.y = 0.08; grp.add(l); } const f = mesh(new THREE.ConeGeometry(0.3, 0.8, 10), std('#ffb347', { emissive: '#ff7a1c', ei: 3 }), false); f.position.y = 0.45; grp.add(f); const L = new THREE.PointLight(col('#ff8a3c'), 14, 12, 1.8); L.position.y = 0.9; L.castShadow = true; grp.add(L); return grp; },
};
function buildObject(o) {
  const f = BUILD[o.type] || BUILD.box; const m = f(o);
  m.position.x += o.x || 0; m.position.z += o.z || 0; m.position.y += o.y || 0;
  if (o.rot) m.rotation.y = o.rot * Math.PI / 180;
  if (o.scale && !m.userData.noScale) m.scale.multiplyScalar(o.scale);
  m.userData.name = o.name; m.userData.spec = o;
  return m;
}

// ---------- grass: thousands of instanced blades, denser near the action ----------
function grassField(o) {
  const n = o.count || 60000, R = o.radius || 16, c0 = o.center || [0, 0];
  const blade = new THREE.PlaneGeometry(0.03, 0.2, 1, 3); blade.translate(0, 0.1, 0);
  const pos = blade.attributes.position; for (let i = 0; i < pos.count; i++) { const y = pos.getY(i); pos.setX(i, pos.getX(i) * (1 - y / 0.21)); pos.setZ(i, (y * y) * 0.9); }
  blade.computeVertexNormals();
  const base = col(o.color || '#5d9b3a'); const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75, side: THREE.DoubleSide });
  const im = new THREE.InstancedMesh(blade, mat, n); im.receiveShadow = true; im.castShadow = false;
  const r = rand(hash('grass' + R + c0)), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), c = new THREE.Color();
  for (let i = 0; i < n; i++) { const a = r() * Math.PI * 2, d = Math.pow(r(), 0.7) * R;
    e.set((r() - 0.5) * 0.5, r() * Math.PI * 2, (r() - 0.5) * 0.5); q.setFromEuler(e); const sc = 0.6 + r() * 0.8;
    m4.compose(new THREE.Vector3(c0[0] + Math.cos(a) * d, 0, c0[1] + Math.sin(a) * d), q, new THREE.Vector3(sc, sc * (0.6 + r() * 0.7) * (o.height || 1), sc)); im.setMatrixAt(i, m4);
    c.copy(base).offsetHSL((r() - 0.5) * 0.06, (r() - 0.5) * 0.15, (r() - 0.5) * 0.18); im.setColorAt(i, c); }
  return im;
}

// ---------- sky ----------
function skyDome(sky = {}) {
  const g = new THREE.SphereGeometry(300, 32, 16);
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: col(sky.top || '#3a6fd8') }, hor: { value: col(sky.horizon || '#bfe0ff') }, bot: { value: col(sky.bottom || sky.horizon || '#e9d7b0') }, sunDir: { value: new THREE.Vector3(...(sky.sun_dir || [-0.6, 0.35, -0.7])).normalize() }, sunCol: { value: col(sky.sun_color || '#fff2c9') }, sun: { value: sky.sun === false ? 0 : 1 } },
    vertexShader: 'varying vec3 vW; void main(){ vW=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform vec3 top,hor,bot,sunDir,sunCol; uniform float sun; varying vec3 vW;
      void main(){ float y=vW.y; vec3 c= y>0. ? mix(hor,top,pow(clamp(y,0.,1.),.55)) : mix(hor,bot,clamp(-y*4.,0.,1.));
        float s=max(dot(vW,sunDir),0.); c+=sun*sunCol*(pow(s,600.)*2.5+pow(s,12.)*.35); gl_FragColor=vec4(c,1.);}`
  });
  const dome = new THREE.Mesh(g, m); dome.renderOrder = -1;
  const grp = new THREE.Group(); grp.add(dome);
  if (sky.stars) { const n = 1500, p = new Float32Array(n * 3), r = rand(7); for (let i = 0; i < n; i++) { const v = new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).normalize().multiplyScalar(280); p.set([v.x, v.y, v.z], i * 3); } const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(p, 3)); grp.add(new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xffffff, size: 1.3, sizeAttenuation: false, fog: false }))); }
  if (sky.clouds !== false && !sky.stars) { const r = rand(11); for (let i = 0; i < 14; i++) { const c = new THREE.Group(); for (let k = 0; k < 5; k++) { const s = new THREE.Mesh(new THREE.SphereGeometry(6 + r() * 6, 12, 8), new THREE.MeshBasicMaterial({ color: col(sky.cloud || '#ffffff'), transparent: true, opacity: 0.85, fog: false })); s.position.set(k * 7 - 14, r() * 3, r() * 4); s.scale.y = 0.45; c.add(s); } const a = r() * Math.PI * 2; c.position.set(Math.cos(a) * 180, 45 + r() * 35, Math.sin(a) * 180); c.lookAt(0, c.position.y, 0); grp.add(c); } }
  return grp;
}

// ---------- lights ----------
function lightRig(mood, sky = {}) {
  const g = new THREE.Group(); const presets = {
    low_side_sun: { hemi: ['#bcd8ff', '#8a6a4a', 0.9], sun: ['#fff0d0', 3.2, [-12, 9, 6]], amb: 0.15 },
    sunset: { hemi: ['#ffb38a', '#4a3050', 0.8], sun: ['#ffb070', 3.0, [-14, 5, -6]], amb: 0.12 },
    overcast: { hemi: ['#dde6f0', '#7a7a70', 1.6], sun: ['#ffffff', 0.8, [-4, 12, 4]], amb: 0.3 },
    single_lamp_cone_with_dust: { hemi: ['#4a3a30', '#1a1410', 0.25], spot: ['#ffd9a0', 60, [0, 5.5, 0.5]], amb: 0.05 },
    window_shafts: { hemi: ['#9fc0e0', '#40505a', 0.55], sun: ['#fff4dc', 3.5, [-8, 7, 8]], amb: 0.1 },
    campfire_night: { hemi: ['#26386a', '#0c0d18', 0.45], sun: ['#8fb0ff', 0.6, [8, 12, -6]], fire: ['#ff8a3c', 18, [0, 0.8, 0]], amb: 0.06 },
    cold_interior: { hemi: ['#cfe6f5', '#5a6a78', 1.1], sun: ['#e8f4ff', 1.6, [-3, 10, 5]], amb: 0.25 },
    interior_warm: { hemi: ['#ffe2bf', '#5a4030', 0.9], sun: ['#ffd8a8', 1.8, [-4, 8, 4]], amb: 0.2 },
    starlight: { hemi: ['#3a4a7a', '#05060a', 0.35], sun: ['#ffffff', 2.6, [-10, 4, 6]], amb: 0.05 },
  }; const p = presets[mood] || presets.low_side_sun;
  g.add(new THREE.HemisphereLight(col(p.hemi[0]), col(p.hemi[1]), p.hemi[2]));
  g.add(new THREE.AmbientLight(0xffffff, p.amb));
  const shadowed = (L, size = 18) => { L.castShadow = true; L.shadow.mapSize.set(2048, 2048); L.shadow.bias = -0.0004; L.shadow.normalBias = 0.02; L.shadow.radius = 6; if (L.shadow.camera.isOrthographicCamera) { Object.assign(L.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: 0.5, far: 80 }); } return L; };
  if (p.sun) { const L = shadowed(new THREE.DirectionalLight(col(p.sun[0]), p.sun[1])); L.position.set(...p.sun[2]); g.add(L); g.add(L.target); g.userData.sun = L; }
  if (p.spot) { const L = new THREE.SpotLight(col(p.spot[0]), p.spot[1], 16, 0.42, 0.55, 1.6); L.position.set(...p.spot[2]); shadowed(L); g.add(L); g.add(L.target); g.userData.spot = L;
    const cone = new THREE.Mesh(new THREE.ConeGeometry(2.3, 5.5, 32, 1, true), new THREE.MeshBasicMaterial({ color: col(p.spot[0]), transparent: true, opacity: 0.07, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending })); cone.position.set(p.spot[2][0], p.spot[2][1] - 2.75, p.spot[2][2]); g.add(cone); g.userData.cone = cone; }
  if (p.fire) { const L = new THREE.PointLight(col(p.fire[0]), p.fire[1], 14, 1.8); L.position.set(...p.fire[2]); L.castShadow = true; L.shadow.mapSize.set(1024, 1024); g.add(L); g.userData.fire = L; }
  return g;
}

// ---------- stickman cards ----------
const CW = 512, CH = 1024;
function drawStickman(g, spec, pose, expr, t, speaking, facing) {
  g.clearRect(0, 0, CW, CH); g.save(); if (facing === 'left') { g.translate(CW, 0); g.scale(-1, 1); }
  const bob = Math.sin(t * 8.5 + (spec.phase || 0)) * 6, sway = Math.sin(t * 4.2 + (spec.phase || 0)) * 0.05;
  const k = spec.size || 1; const hx = 256, hy = 270 + bob, hr = 150 * (spec.head || 1);
  const ink = '#111', lw = 15;
  g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = ink;
  const hipY = 700 + bob * 0.5, shY = 470 + bob;
  // pose angles (deg from straight down) for [leftArm, leftFore, rightArm, rightFore, leftLeg, rightLeg]
  const cyc = Math.sin(t * 9), P = {
    stand: [12, 8, -12, -8, 6, -6], walk: [25 * cyc, 10, -25 * cyc, -10, -22 * cyc, 22 * cyc], run: [55 * cyc, 70, -55 * cyc, -70, -40 * cyc, 40 * cyc],
    point: [15, 8, -95, -95, 6, -6], shrug: [55, -60, -55, 60, 6, -6], cheer: [160, 175, -160, -175, 10, -10], cower: [60, 140, -60, -140, 25, -25],
    hold: [20, 10, -70, -40, 6, -6], hands_on_hips: [40, -80, -40, 80, 8, -8], think: [15, 8, -40, -150, 6, -6], sit: [20, 10, -20, -10, 80, 80], wave: [12, 8, -150, -150 + 25 * Math.sin(t * 12), 6, -6],
  }[pose] || [12, 8, -12, -8, 6, -6];
  const limb = (x, y, a1, len1, a2, len2) => { const r1 = a1 * Math.PI / 180, r2 = a2 * Math.PI / 180; const x1 = x + Math.sin(r1) * len1, y1 = y + Math.cos(r1) * len1; const x2 = x1 + Math.sin(r2) * len2, y2 = y1 + Math.cos(r2) * len2; g.beginPath(); g.moveTo(x, y); g.lineTo(x1, y1); g.lineTo(x2, y2); g.stroke(); return [x2, y2]; };
  g.lineWidth = lw;
  // legs
  limb(hx - 30, hipY, P[4], 150, P[4] * 0.4, 150); limb(hx + 30, hipY, P[5], 150, P[5] * 0.4, 150);
  // torso: rounded body with colour
  g.save(); g.translate(hx, (shY + hipY) / 2); g.rotate(sway * 0.3);
  const tw = 190 * (spec.width || 1), th = hipY - shY + 50; g.fillStyle = spec.body || '#2f9e8f';
  roundRect(g, -tw / 2, -th / 2, tw, th, 70); g.fill(); g.lineWidth = 12; g.stroke();
  if (spec.detail === 'tie') { g.fillStyle = spec.detail_color || '#8a4a1c'; g.beginPath(); g.moveTo(-14, -th / 2 + 6); g.lineTo(14, -th / 2 + 6); g.lineTo(20, 40); g.lineTo(0, 70); g.lineTo(-20, 40); g.closePath(); g.fill(); g.lineWidth = 6; g.stroke(); }
  if (spec.detail === 'buttons') { g.fillStyle = '#111'; [-40, 0, 40].forEach(y => { g.beginPath(); g.arc(0, y, 8, 0, 7); g.fill(); }); }
  if (spec.detail === 'stripes') { g.strokeStyle = spec.detail_color || '#ffffff'; g.lineWidth = 10; for (let y = -th / 2 + 40; y < th / 2 - 20; y += 34) { g.beginPath(); g.moveTo(-tw / 2 + 12, y); g.lineTo(tw / 2 - 12, y); g.stroke(); } g.strokeStyle = ink; }
  if (spec.detail === 'scarf') { g.fillStyle = spec.detail_color || '#e0412f'; roundRect(g, -tw / 2 + 10, -th / 2 - 6, tw - 20, 34, 16); g.fill(); g.lineWidth = 7; g.stroke(); g.beginPath(); g.moveTo(-tw / 2 + 20, -th / 2 + 14); g.quadraticCurveTo(-tw / 2 - 60, -th / 2 + 30 + Math.sin(t * 7) * 10, -tw / 2 - 120, -th / 2 + 10 + Math.sin(t * 7 + 1) * 14); g.lineTo(-tw / 2 - 90, -th / 2 + 50); g.quadraticCurveTo(-tw / 2 - 40, -th / 2 + 50, -tw / 2 + 20, -th / 2 + 30); g.closePath(); g.fill(); g.stroke(); }
  g.restore(); g.lineWidth = lw; g.strokeStyle = ink;
  // arms
  const hand1 = limb(hx - tw / 2 + 25, shY + 20, P[0], 125, P[1], 120), hand2 = limb(hx + tw / 2 - 25, shY + 20, P[2], 125, P[3], 120);
  // head (a mane sits behind it)
  if (spec.hat === 'mane') { g.fillStyle = spec.hat_color || '#b5651d'; g.beginPath(); for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI * 2, rr = hr * (i % 2 ? 1.25 : 1.5); g.lineTo(hx + Math.cos(a) * rr, hy + Math.sin(a) * rr); } g.closePath(); g.fill(); g.lineWidth = 12; g.stroke(); }
  g.fillStyle = expr === 'furious' ? '#e8553a' : spec.skin || '#ffffff'; g.beginPath(); g.arc(hx, hy, hr, 0, 7); g.fill(); g.lineWidth = 14; g.stroke();
  drawFace(g, hx, hy, hr, expr, t, speaking); drawHat(g, spec, hx, hy, hr);
  if (expr === 'scared' || spec.sweat) { g.fillStyle = '#7fd3ff'; g.beginPath(); const sy = hy - hr * 0.4 + ((t * 60) % 40); g.moveTo(hx + hr * 0.9, sy); g.quadraticCurveTo(hx + hr * 1.05, sy + 40, hx + hr * 0.9, sy + 50); g.quadraticCurveTo(hx + hr * 0.75, sy + 40, hx + hr * 0.9, sy); g.fill(); g.lineWidth = 5; g.stroke(); }
  if (expr === 'furious') { g.fillStyle = 'rgba(255,255,255,.92)'; [[-1, 0], [1, 0.4]].forEach(([s, ph]) => { const p = ((t * 1.6 + ph) % 1); g.globalAlpha = 1 - p; g.beginPath(); g.arc(hx + s * hr * 0.9, hy - hr * 0.9 - p * 80, 24 + p * 30, 0, 7); g.fill(); g.globalAlpha = 1; }); }
  if (spec.hold) drawHeld(g, spec.hold, hand2[0], hand2[1]);
  g.restore();
}
function roundRect(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function drawFace(g, x, y, r, expr, t, speaking) {
  g.fillStyle = '#111'; g.strokeStyle = '#111'; g.lineWidth = 9;
  const blink = (t % 3.7) < 0.12; const ex = r * 0.33, ey = y - r * 0.08;
  const eye = (cx, w, h) => { g.beginPath(); g.ellipse(cx, ey, w, blink ? 2 : h, 0, 0, 7); g.fill(); };
  if (expr === 'shocked' || expr === 'scared') { g.fillStyle = '#fff'; [-1, 1].forEach(s => { g.beginPath(); g.arc(x + s * ex, ey, r * 0.2, 0, 7); g.fill(); g.stroke(); }); g.fillStyle = '#111'; [-1, 1].forEach(s => { g.beginPath(); g.arc(x + s * ex, ey, r * 0.07, 0, 7); g.fill(); }); }
  else if (expr === 'smug' || expr === 'sleepy') { [-1, 1].forEach(s => { g.beginPath(); g.moveTo(x + s * ex - r * 0.14, ey); g.lineTo(x + s * ex + r * 0.14, ey); g.stroke(); g.beginPath(); g.ellipse(x + s * ex + r * 0.03, ey + 6, r * 0.09, r * 0.05, 0, 0, Math.PI); g.fill(); }); }
  else if (expr === 'laughing') { [-1, 1].forEach(s => { g.beginPath(); g.arc(x + s * ex, ey + 8, r * 0.1, Math.PI, 0); g.stroke(); }); }
  else { eye(x - ex, r * 0.075, r * 0.11); eye(x + ex, r * 0.075, r * 0.11); }
  // brows
  const bro = { furious: [0.5, -0.5], smug: [0.15, -0.3], proud: [-0.15, 0.15], shocked: [-0.25, 0.25], scared: [-0.4, 0.4], neutral: [0, 0], laughing: [-0.1, 0.1], sleepy: [0, 0], determined: [0.35, -0.35] }[expr] || [0, 0];
  g.lineWidth = 10; [-1, 1].forEach((s, i) => { g.beginPath(); const by = ey - r * 0.32; g.moveTo(x + s * ex - r * 0.16, by + (s < 0 ? -bro[0] : bro[1]) * r * 0.12 * -1); g.lineTo(x + s * ex + r * 0.16, by + (s < 0 ? bro[0] : -bro[1]) * r * 0.12 * -1); g.stroke(); });
  // mouth
  const my = y + r * 0.42, open = speaking ? Math.abs(Math.sin(t * 18)) : 0; g.lineWidth = 9;
  if (expr === 'shocked' || expr === 'scared') { g.fillStyle = '#5a1414'; g.beginPath(); g.ellipse(x, my, r * 0.12, r * (0.1 + 0.08 * open), 0, 0, 7); g.fill(); g.stroke(); }
  else if (expr === 'furious') { g.fillStyle = '#fff'; roundRect(g, x - r * 0.3, my - r * 0.1, r * 0.6, r * 0.22, 10); g.fill(); g.stroke(); for (let i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(x + i * r * 0.1, my - r * 0.1); g.lineTo(x + i * r * 0.1, my + r * 0.12); g.stroke(); } }
  else if (expr === 'laughing' || expr === 'proud' || open > 0.5) { g.fillStyle = '#5a1414'; g.beginPath(); g.arc(x, my - r * 0.05, r * (0.22 + 0.05 * open), 0, Math.PI); g.closePath(); g.fill(); g.stroke(); }
  else if (expr === 'smug') { g.beginPath(); g.moveTo(x - r * 0.2, my); g.quadraticCurveTo(x + r * 0.05, my + r * 0.12, x + r * 0.28, my - r * 0.08); g.stroke(); }
  else if (expr === 'sad') { g.beginPath(); g.arc(x, my + r * 0.15, r * 0.18, Math.PI * 1.15, Math.PI * 1.85); g.stroke(); }
  else { g.beginPath(); g.arc(x, my - r * 0.12, r * 0.2, Math.PI * 0.2, Math.PI * 0.8); g.stroke(); }
}
function drawHat(g, spec, x, y, r) {
  const c = spec.hat_color || '#333', hat = spec.hat || 'none'; g.fillStyle = c; g.strokeStyle = '#111'; g.lineWidth = 10;
  const shape = (fn) => { g.beginPath(); fn(); g.fill(); g.stroke(); };
  if (hat === 'tophat') { shape(() => roundRect(g, x - r * 0.62, y - r * 1.75, r * 1.24, r * 1.0, 10)); shape(() => g.ellipse(x, y - r * 0.78, r * 0.95, r * 0.15, 0, 0, 7)); }
  else if (hat === 'bowler') { shape(() => { g.arc(x, y - r * 0.72, r * 0.68, Math.PI, 0); g.closePath(); }); shape(() => g.ellipse(x, y - r * 0.72, r * 0.98, r * 0.14, 0, 0, 7)); }
  else if (hat === 'cap') { shape(() => { g.arc(x, y - r * 0.55, r * 0.92, Math.PI * 1.05, Math.PI * 1.95); g.closePath(); }); shape(() => g.ellipse(x + r * 0.55, y - r * 0.62, r * 0.6, r * 0.12, 0.08, 0, 7)); }
  else if (hat === 'helmet') { shape(() => { g.arc(x, y - r * 0.25, r * 1.02, Math.PI * 1.02, Math.PI * 1.98); g.closePath(); }); g.fillStyle = spec.plume || '#c0392b'; shape(() => g.ellipse(x, y - r * 1.25, r * 0.18, r * 0.3, 0, 0, 7)); }
  else if (hat === 'hardhat') { shape(() => { g.arc(x, y - r * 0.4, r * 0.95, Math.PI, 0); g.closePath(); }); shape(() => g.ellipse(x, y - r * 0.42, r * 1.1, r * 0.12, 0, 0, 7)); }
  else if (hat === 'cowboy') { shape(() => g.ellipse(x, y - r * 0.7, r * 1.35, r * 0.2, 0, 0, 7)); shape(() => roundRect(g, x - r * 0.55, y - r * 1.3, r * 1.1, r * 0.62, 30)); }
  else if (hat === 'crown') { shape(() => { g.moveTo(x - r * 0.7, y - r * 0.75); g.lineTo(x - r * 0.7, y - r * 1.35); g.lineTo(x - r * 0.35, y - r * 1.0); g.lineTo(x, y - r * 1.45); g.lineTo(x + r * 0.35, y - r * 1.0); g.lineTo(x + r * 0.7, y - r * 1.35); g.lineTo(x + r * 0.7, y - r * 0.75); g.closePath(); }); }
  else if (hat === 'hood') { shape(() => { g.arc(x, y, r * 1.12, Math.PI * 0.85, Math.PI * 2.15); g.arc(x, y + r * 0.05, r * 0.82, Math.PI * 2.1, Math.PI * 0.9, true); g.closePath(); }); }
  else if (hat === 'beret') { shape(() => g.ellipse(x - r * 0.15, y - r * 0.82, r * 0.85, r * 0.3, -0.15, 0, 7)); }
  else if (hat === 'sailor') { g.fillStyle = '#fff'; shape(() => { g.arc(x, y - r * 0.7, r * 0.6, Math.PI, 0); g.closePath(); }); shape(() => g.ellipse(x, y - r * 0.7, r * 0.85, r * 0.16, 0, 0, 7)); }
  else if (hat === 'topknot') { g.fillStyle = '#111'; shape(() => g.arc(x, y - r * 1.1, r * 0.22, 0, 7)); }
  else if (hat === 'hair') { g.fillStyle = spec.hat_color || '#5a3418'; shape(() => { g.arc(x, y - r * 0.1, r * 1.0, Math.PI * 1.05, Math.PI * 1.95); g.quadraticCurveTo(x, y - r * 0.55, x - r * 0.95, y - r * 0.3); g.closePath(); }); }
  else if (hat === 'curly') { g.fillStyle = spec.hat_color || '#b5532a'; for (let i = 0; i < 7; i++) shape(() => g.arc(x - r * 0.75 + i * r * 0.25, y - r * 0.75 - Math.sin(i / 6 * Math.PI) * r * 0.25, r * 0.24, 0, 7)); }
}
function drawHeld(g, what, x, y) {
  g.strokeStyle = '#111'; g.lineWidth = 8;
  const items = { hourglass: () => { g.fillStyle = '#f4b63f'; g.beginPath(); g.moveTo(x - 35, y - 60); g.lineTo(x + 35, y - 60); g.lineTo(x, y); g.lineTo(x + 35, y + 60); g.lineTo(x - 35, y + 60); g.lineTo(x, y); g.closePath(); g.fill(); g.stroke(); },
    paper: () => { g.fillStyle = '#efe6d0'; g.fillRect(x - 50, y - 70, 100, 130); g.strokeRect(x - 50, y - 70, 100, 130); },
    hammer: () => { g.fillStyle = '#6b4a32'; g.fillRect(x - 8, y - 90, 16, 120); g.fillStyle = '#777'; g.fillRect(x - 40, y - 110, 80, 36); g.strokeRect(x - 40, y - 110, 80, 36); },
    stopwatch: () => { g.fillStyle = '#eee'; g.beginPath(); g.arc(x, y - 30, 38, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.moveTo(x, y - 30); g.lineTo(x + 18, y - 50); g.stroke(); },
    torch: () => { g.fillStyle = '#6b4a32'; g.fillRect(x - 8, y - 70, 16, 100); g.fillStyle = '#ff9a3c'; g.beginPath(); g.ellipse(x, y - 95, 26, 40, 0, 0, 7); g.fill(); },
    bag: () => { g.fillStyle = '#c9a25e'; g.beginPath(); g.ellipse(x, y + 30, 50, 55, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#111'; g.font = '50px sans-serif'; g.fillText('$', x - 14, y + 48); } };
  (items[what] || (() => { }))();
}
class Card {
  constructor(id, spec) {
    this.spec = { phase: (hash(id) % 100) / 15, ...spec }; this.c = document.createElement('canvas'); this.c.width = CW; this.c.height = CH; this.g = this.c.getContext('2d');
    this.tex = new THREE.CanvasTexture(this.c); this.tex.colorSpace = THREE.SRGBColorSpace;
    const mat = new THREE.MeshStandardMaterial({ map: this.tex, emissiveMap: this.tex, emissive: 0xffffff, emissiveIntensity: spec.glow ?? 0.32, alphaTest: 0.5, roughness: 0.9, side: THREE.DoubleSide });
    const h = 2.0 * (spec.height || 1); this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(h / 2, h), mat); this.mesh.geometry.translate(0, h / 2, 0);
    this.mesh.castShadow = true; this.mesh.receiveShadow = false; this.mesh.userData.cardTex = this.tex;
    this.mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: this.tex, alphaTest: 0.5 });
  }
  update(pose, expr, t, speaking, facing) { drawStickman(this.g, this.spec, pose, expr, t, speaking, facing); this.tex.needsUpdate = true; }
}

// ---------- effects (stateless: positions are a function of time) ----------
const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
function particles(n, color, size, additive = true, opacity = 1) {
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  const m = new THREE.PointsMaterial({ color: col(color), size, map: dot, transparent: true, opacity, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending });
  const p = new THREE.Points(geo, m); p.frustumCulled = false; return p;
}
const FX = {
  dust: { n: 120, color: '#d8c3a0', size: 0.12, add: false, op: 0.55, f: (r, i, a, o) => [o[0] + (r[0] - 0.5) * 5, o[1] + 0.3 + r[1] * 3 + Math.sin(a * 0.7 + i) * 0.2, o[2] + (r[2] - 0.5) * 5] , life: 9 },
  dust_puff: { n: 90, color: '#cdb28a', size: 0.45, add: false, op: 0.5, f: (r, i, a, o) => { const k = 1 - Math.exp(-a * 3); return [o[0] + (r[0] - 0.5) * 3 * k, o[1] + 0.1 + r[1] * 0.8 * k, o[2] + (r[2] - 0.5) * 3 * k]; }, life: 2.2, once: true },
  sparks: { n: 160, color: '#ffb347', size: 0.08, f: (r, i, a, o) => [o[0] + (r[0] - 0.5) * 4 * a, o[1] + 0.5 + (2 + r[1] * 3) * a - 4.9 * a * a, o[2] + (r[2] - 0.5) * 4 * a], life: 0.9 },
  fire: { n: 220, color: '#ff8a2c', size: 0.35, f: (r, i, a, o) => [o[0] + (r[0] - 0.5) * 0.6 * (1 - a), o[1] + a * 1.8, o[2] + (r[2] - 0.5) * 0.6 * (1 - a)], life: 0.8 },
  smoke: { n: 120, color: '#6d6d6d', size: 1.1, add: false, op: 0.35, f: (r, i, a, o) => [o[0] + (r[0] - 0.5) * a * 2, o[1] + 1 + a * 4, o[2] + (r[2] - 0.5) * a * 2], life: 3 },
  rain: { n: 1500, color: '#bcd3ff', size: 0.05, add: false, op: 0.6, f: (r, i, a, o) => [o[0] + (r[0] - 0.5) * 30, o[1] + 14 - a * 20, o[2] + (r[2] - 0.5) * 30], life: 0.7 },
  snow: { n: 900, color: '#ffffff', size: 0.09, add: false, op: 0.9, f: (r, i, a, o) => [o[0] + (r[0] - 0.5) * 24 + Math.sin(a * 3 + i) * 0.3, o[1] + 10 - a * 10, o[2] + (r[2] - 0.5) * 24], life: 5 },
  glitter: { n: 400, color: '#e8f4ff', size: 0.07, f: (r, i, a, o) => [o[0] + (r[0] - 0.5) * 8, o[1] + (r[1] - 0.2) * 5, o[2] + (r[2] - 0.5) * 8], life: 1.5 },
  explosion: { n: 500, color: '#ffb347', size: 0.7, f: (r, i, a, o) => { const d = new THREE.Vector3(r[0] - 0.5, Math.abs(r[1] - 0.3) + 0.2, r[2] - 0.5).normalize(); const s = 9 * (1 - Math.exp(-a * 4)); return [o[0] + d.x * s, o[1] + d.y * s + a * 2, o[2] + d.z * s]; }, life: 2.4, once: true },
};
function makeFX(type, origin, t0) {
  const d = FX[type]; if (!d) return null; const p = particles(d.n, d.color, d.size, d.add !== false, d.op ?? 1); const seeds = []; const r = rand(hash(type + origin));
  for (let i = 0; i < d.n; i++) seeds.push([r(), r(), r(), r()]);
  p.userData.tick = (t) => { const pos = p.geometry.attributes.position; const lt = t - t0; for (let i = 0; i < d.n; i++) { let a = d.once ? lt - seeds[i][3] * 0.25 : ((lt / d.life + seeds[i][3]) % 1) * d.life; if (d.once && (a < 0 || a > d.life)) { pos.setXYZ(i, 0, -999, 0); continue; } const v = d.f(seeds[i], i, d.once ? a : a / d.life * (type === 'dust' ? d.life : 1), origin); pos.setXYZ(i, v[0], v[1], v[2]); } pos.needsUpdate = true; if (d.once) p.material.opacity = (d.op ?? 1) * Math.max(0, 1 - lt / d.life); };
  if (type === 'explosion') { const core = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), new THREE.MeshBasicMaterial({ color: col('#ffd27a'), transparent: true })); core.position.set(...origin); const grp = new THREE.Group(); grp.add(p, core); const L = new THREE.PointLight(col('#ff9a3c'), 0, 40, 1.5); L.position.set(...origin); grp.add(L);
    grp.userData.tick = (t) => { p.userData.tick(t); const lt = t - t0; const k = Math.max(0, lt); core.scale.setScalar(0.2 + 6 * (1 - Math.exp(-k * 3))); core.material.opacity = Math.max(0, 1 - k / 1.6); core.material.color.setHSL(0.09 - 0.05 * Math.min(1, k), 1, 0.6); L.intensity = 400 * Math.max(0, 1 - k / 1.2); }; return grp; }
  return p;
}

// ---------- world assembly per shot ----------
const cards = {}; for (const [id, spec] of Object.entries(ep.characters || {})) cards[id] = new Card(id, spec);
const setCache = {};
function getSet(id) {
  if (setCache[id]) return setCache[id]; const s = (ep.sets || {})[id] || { sky: {}, ground: { type: 'grass' }, objects: [] };
  const grp = new THREE.Group(); grp.add(skyDome(s.sky || {}));
  const gt = s.ground || {}; const size = gt.size || 120; const tex = groundTex(gt.type || 'grass', gt.color).clone(); tex.needsUpdate = true; tex.repeat.set(size / (gt.tile || 3), size / (gt.tile || 3));
  if (gt.type !== 'none') { const ground = mesh(new THREE.PlaneGeometry(size, size), std(gt.color || '#ffffff', { map: tex, rough: gt.type === 'water' ? 0.2 : 0.95 }), false); ground.material.color.set(0xffffff); ground.rotation.x = -Math.PI / 2; ground.userData.cuttable = true; grp.add(ground); }
  if (gt.type === 'grass' && gt.blades !== false) grp.add(grassField(gt));
  for (const o of s.objects || []) if (o.type === 'grass_patch') grp.add(grassField({ ...o, radius: o.r || 4, center: [o.x || 0, o.z || 0] }));
  const named = {}; for (const o of s.objects || []) { const m = buildObject(o); grp.add(m); if (o.name) named[o.name] = m; if (m.userData.fire) { /* torch flames */ } }
  setCache[id] = { grp, spec: s, named }; return setCache[id];
}
let current = { set: null, light: null, fx: [], shot: -1 };
function focusPoint(shot, setObj) {
  const f = shot.camera?.focus;
  if (Array.isArray(f)) return new THREE.Vector3(...f);
  const ch = (shot.characters || []).find(c => c.id === f) || (shot.characters || [])[0];
  if (f && setObj.named[f]) { const o = setObj.named[f]; setObj.grp.updateMatrixWorld(true); if (o.userData.focusLocal) return o.localToWorld(new THREE.Vector3(...o.userData.focusLocal)); const v = new THREE.Vector3(); o.getWorldPosition(v); v.y += o.userData.spec?.focus_y ?? o.userData.focus_y ?? 0.8; return v; }
  if (ch) return new THREE.Vector3(ch.x || 0, 1.3 * (ep.characters?.[ch.id]?.height || 1), ch.z || 0);
  return new THREE.Vector3(0, 1.2, 0);
}
function cameraFor(shot, k, setObj) {
  const c = shot.camera || {}; const move = c.move || 'push_in'; const T = focusPoint(shot, setObj);
  const ang = (c.angle || 0) * Math.PI / 180; const dist = c.dist || 4.2; let fov = c.fov || 62; let from, to, look = T.clone(); let lookTo = null;
  const at = (a, d, h) => new THREE.Vector3(T.x + Math.sin(a) * d, h, T.z + Math.cos(a) * d);
  switch (move) {
    case 'pull_back_reveal': from = at(ang, dist * 0.45, T.y + 0.1); to = at(ang, dist * 2.6, T.y + 2.8); break;
    case 'orbit': from = at(ang - 0.7, dist * 1.1, T.y + 0.5); to = at(ang + 0.6, dist * 0.9, T.y + 0.7); break;
    case 'fly_through': { const dir = new THREE.Vector3(Math.sin(ang), 0, Math.cos(ang)); from = T.clone().addScaledVector(dir, dist * 2.4).setY(c.height ?? 0.45); to = T.clone().addScaledVector(dir, -dist * 0.4).setY(c.height ?? 0.45); look = null; fov = 70; break; }
    case 'low_wide_angle': from = at(ang + 0.15, dist * 0.7, 0.35); to = at(ang - 0.1, dist * 0.6, 0.4); fov = 78; look = T.clone().setY(T.y + 0.4); break;
    case 'insert_closeup': from = at(ang, c.dist || 1.3, T.y + 0.15); to = at(ang + 0.12, (c.dist || 1.3) * 0.75, T.y + 0.05); fov = 42; break;
    case 'top_down_map': from = new THREE.Vector3(T.x, c.height || 22, T.z + 0.01); to = new THREE.Vector3(T.x, (c.height || 22) * 0.75, T.z + 0.01); fov = 55; break;
    case 'cross_section_cutaway': from = at(ang, dist * 1.3, T.y + 0.3); to = at(ang, dist * 1.05, T.y + 0.2); fov = 55; break;
    case 'screen_ui': from = at(ang, (c.dist || 4.4) * 1.15, T.y); to = at(ang, (c.dist || 4.4) * 0.9, T.y); fov = 50; break;
    case 'whip': from = at(ang + 1.2, dist, T.y + 0.5); to = at(ang, dist * 0.9, T.y + 0.4); break;
    default: from = at(ang, dist * 1.55, T.y + 0.45); to = at(ang, dist * 0.72, T.y + 0.15);
  }
  const e = 1 - Math.pow(1 - Math.min(1, Math.max(0, k)), 2.6); const p = from.clone().lerp(to, e);
  if (!look) { const dir = to.clone().sub(from).normalize(); look = p.clone().addScaledVector(dir, 5); }
  return { p, look, fov, move, T };
}
function applyShot(i, t) {
  const shot = shots[i]; const k = (t - shot.start) / Math.max(0.01, shot.end - shot.start); const setObj = getSet(shot.set);
  if (current.shot !== i) {
    scene = new THREE.Scene(); renderPass.scene = scene; bokeh.scene = scene; gtao.scene = scene;
    scene.add(setObj.grp);
    const mood = shot.light || setObj.spec.light || 'low_side_sun';
    const rig = lightRig(mood, setObj.spec.sky); scene.add(rig); current.rig = rig;
    const sky = setObj.spec.sky || {}; const fogc = col(setObj.spec.fog || sky.horizon || '#c9d8e8');
    scene.fog = new THREE.FogExp2(fogc, setObj.spec.fog_density ?? 0.012);
    if (!setObj.env) { const es = new THREE.Scene(); es.add(skyDome({ ...(setObj.spec.sky || {}), clouds: false })); setObj.env = pmrem.fromScene(es, 0.02).texture; }
    scene.environment = setObj.env; scene.environmentIntensity = setObj.spec.env_intensity ?? 0.55;
    for (const ch of shot.characters || []) { const cd = cards[ch.id]; if (!cd) continue; scene.add(cd.mesh); cd.mesh.position.set(ch.x || 0, ch.y || 0, ch.z || 0); }
    for (const o of shot.props || []) scene.add(buildObject(o));
    current.fx = []; for (const fx of shot.effects || []) { const typ = typeof fx === 'string' ? fx : fx.type; const at = typeof fx === 'object' && fx.at ? fx.at : (() => { const f = focusPoint(shot, setObj); return [f.x, (typ === 'rain' || typ === 'snow') ? 0 : f.y - 1.2, f.z]; })(); const delay = typeof fx === 'object' ? (fx.delay || 0) : 0; const m = makeFX(typ, at, (shot.fxStart ?? shot.start) + delay); if (m) { scene.add(m); current.fx.push(m); } }
    const tf = setObj.grp.children; tf.forEach(o => o.traverse(x => { if (x.isMesh && x.material && x.userData.cuttable !== undefined) x.material.clippingPlanes = []; }));
    current.shot = i;
  }
  const cam = cameraFor(shot, k, setObj);
  // continuity: if the previous shot used the same set, glide from its last pose for 0.3 s
  const prev = shots[i - 1]; const blend = 0.12;
  if (prev && prev.set === shot.set && t - shot.start < blend && !shot.cut && !shot.part) { const pc = cameraFor(prev, 1, setObj); const b = ease((t - shot.start) / blend); cam.p = pc.p.clone().lerp(cam.p, b); cam.look = pc.look.clone().lerp(cam.look, b); cam.fov = lerp(pc.fov, cam.fov, b); }
  { const kt = (t - shot.start) / 0.2; if (kt < 1) cam.fov *= 1 + 0.12 * Math.pow(1 - kt, 2); } // punch-in on each new angle
  camera.position.copy(cam.p); camera.fov = cam.fov; camera.updateProjectionMatrix(); camera.lookAt(cam.look);
  if (shot.camera?.shake || (shot.effects || []).some(f => (f.type || f) === 'explosion')) { const s = 0.06 * Math.max(0, 1 - (t - shot.start)); camera.position.x += Math.sin(t * 61) * s; camera.position.y += Math.sin(t * 47) * s; }
  // cutaway: clip ground in front of the focus
  const cut = cam.move === 'cross_section_cutaway'; const plane = new THREE.Plane(new THREE.Vector3(-Math.sin((shot.camera?.angle || 0) * Math.PI / 180), 0, -Math.cos((shot.camera?.angle || 0) * Math.PI / 180)), 0); plane.constant = -plane.normal.dot(cam.T) + 0.5;
  setObj.grp.traverse(x => { if (x.isMesh && x.userData.cuttable) x.material.clippingPlanes = cut ? [plane] : []; });
  // depth of field on close-ups only
  bokeh.enabled = cam.move === 'insert_closeup' || cam.move === 'screen_ui'; bokeh.uniforms.focus.value = cam.p.distanceTo(cam.T); bokeh.uniforms.aperture.value = 0.0025;
  // characters face camera (yaw only) and animate
  for (const ch of shot.characters || []) { const cd = cards[ch.id]; if (!cd) continue; const m = cd.mesh; m.rotation.set(0, Math.atan2(camera.position.x - m.position.x, camera.position.z - m.position.z), 0);
    if (ch.walk_to) { const kk = ease(k); m.position.x = lerp(ch.x || 0, ch.walk_to[0], kk); m.position.z = lerp(ch.z || 0, ch.walk_to[1], kk); }
    const speaking = ch.speaking || false; cd.update(ch.pose || 'stand', ch.expression || 'neutral', t, speaking, ch.facing); }
  // light flicker and moving sun for time-lapse feel
  if (current.rig.userData.fire) current.rig.userData.fire.intensity = 16 + Math.sin(t * 23) * 2 + Math.sin(t * 37) * 2;
  for (const f of current.fx) f.userData.tick && f.userData.tick(t);
  grade.uniforms.fade.value = (shot.flash ? Math.max(0, 1 - (t - shot.start) * 4) : 0);
  return shot;
}

// ---------- captions overlay ----------
const ov = document.getElementById('ov'); ov.width = W; ov.height = H; const og = ov.getContext('2d');
const chunks = []; for (let i = 0; i < words.length;) { const a = words[i], b = words[i + 1]; const clean = (w) => w.word.replace(/^["“]|["”]$/g, ''); if (b && (clean(a) + clean(b)).length <= 9 && !/[.!?,]$/.test(a.word)) { chunks.push({ text: clean(a) + ' ' + clean(b), start: a.start }); i += 2; } else { chunks.push({ text: clean(a), start: a.start }); i += 1; } }
function drawCaption(t) {
  og.clearRect(0, 0, W, H); const shot = shots.find(s => t >= s.start && t < s.end) || shots[shots.length - 1];
  if (shot.overlay === 'speed_lines') { og.strokeStyle = 'rgba(255,255,255,.55)'; const r = rand(Math.floor(t * 30)); for (let i = 0; i < 40; i++) { const a = r() * Math.PI * 2, r0 = 0.35 + r() * 0.2; og.lineWidth = 2 + r() * 4; og.beginPath(); og.moveTo(W / 2 + Math.cos(a) * W * r0, H / 2 + Math.sin(a) * H * r0); og.lineTo(W / 2 + Math.cos(a) * W * 0.9, H / 2 + Math.sin(a) * H * 0.9); og.stroke(); } }
  if (shot.overlay === 'crack_lines') { og.strokeStyle = 'rgba(220,30,30,.85)'; og.lineWidth = 8 * SCALE; const r = rand(hash(shot.n)); for (let j = 0; j < 5; j++) { let x = W / 2, y = H * 0.45; og.beginPath(); og.moveTo(x, y); for (let s = 0; s < 6; s++) { x += (r() - 0.5) * W * 0.18; y += (r() - 0.4) * H * 0.08; og.lineTo(x, y); } og.stroke(); } }
  let c = null; for (const ch of chunks) if (ch.start <= t) c = ch; else break;
  if (!c || t > (words[words.length - 1]?.end ?? 0) + 0.3) return;
  const fs = Math.round(W * 0.075); og.font = `${fs}px "Caption"`; og.textAlign = 'center'; og.textBaseline = 'middle';
  const y = H * 0.70; og.lineJoin = 'round'; og.shadowColor = 'rgba(0,0,0,.45)'; og.shadowBlur = fs * 0.25; og.shadowOffsetY = fs * 0.06;
  og.lineWidth = fs * 0.16; og.strokeStyle = '#000'; og.strokeText(c.text, W / 2, y); og.shadowColor = 'transparent'; og.fillStyle = '#fff'; og.fillText(c.text, W / 2, y);
}

// ---------- public API ----------
window.draw = async (t) => {
  const i = shots.findIndex(s => t >= s.start && t < s.end); const idx = i === -1 ? shots.length - 1 : i;
  applyShot(idx, t); renderGBuffer(); composer.render(); drawCaption(t); return true;
};
// composite 3D + captions into one JPEG (base64) for the renderer
const outC = document.createElement('canvas'); outC.width = W; outC.height = H; const outG = outC.getContext('2d');
window.frame = async (t, q = 0.9) => { await window.draw(t); outG.drawImage(canvas, 0, 0); outG.drawImage(ov, 0, 0); return outC.toDataURL('image/jpeg', q).split(',')[1]; };
window.SHOTS = shots.map(s => ({ n: s.n, start: s.start, end: s.end, sfx: s.sfx || [], effects: s.part ? [] : (s.effects || []).map(e => e.type || e) }));
await document.fonts.load(`10px "Caption"`);
window.READY = true;
