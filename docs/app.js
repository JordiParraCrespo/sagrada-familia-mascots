import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import * as GL from './shaders.js';

const $ = id => document.getElementById(id), {Vector3, Vector4, Matrix4} = THREE;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = Math.min(innerWidth, innerHeight) < 560 || matchMedia('(pointer: coarse)').matches;

// ---------- download, with progress by bytes. Telephones lose their connection now and then: every file gets three tries
const patient = async f => { for (let n = 0; ; n++) try { return await f(); } catch (e) { if (n > 1) throw e; await new Promise(r => setTimeout(r, 1500 * 3 ** n)); } };
let got = 0, total = 1;
const say = t => { $('msg').textContent = t; };
const text = (name, count, mine = 0) => patient(async () => {
  got -= mine; mine = 0; // what a broken try had brought does not count
  const r = await fetch(name); if (!r.ok) throw new Error(name + ' ' + r.status);
  if (!count) return r.text();
  const rd = r.body.getReader(), dec = new TextDecoder(); let s = '';
  for (;;) {
    const {done, value} = await rd.read(); if (done) break;
    s += dec.decode(value, {stream: true}); got += value.length; mine += value.length;
    $('bar').style.width = Math.min(100, 100 * got / total) + '%'; say(`Delivering stone, ${(got / 1e6).toFixed(0)} of ${(total / 1e6).toFixed(0)} MB`);
  }
  return s;
});
const picture = src => patient(() => new THREE.TextureLoader().loadAsync(src));
const json = async (name, count) => JSON.parse(await text(name, count));
async function image(src, most = 9999, exact = false) { // on phones pictures are halved to save memory
  const t = await picture(src), k = Math.min(1, most / t.image.width); if (k === 1) return t;
  const c = document.createElement('canvas'); c.width = Math.round(t.image.width * k); c.height = Math.round(t.image.height * k); const x = c.getContext('2d'); x.imageSmoothingEnabled = !exact; x.imageSmoothingQuality = 'high'; x.drawImage(t.image, 0, 0, c.width, c.height); t.image = c;
  t.onUpdate = () => { c.width = c.height = 0; t.onUpdate = null; }; return t; // the graphics card has it now
}
function crop(t, from, width, height = t.image.height) { // keeps an upright strip of a picture
  const i = t.image, c = document.createElement('canvas'); c.width = width; c.height = height; c.getContext('2d').drawImage(i, from, 0, width, height, 0, 0, width, height); t.image = c;
  t.onUpdate = () => { c.width = c.height = 0; t.onUpdate = null; };
}

// ---------- geometry: every value is stored as the difference from the one before it
function bytes(s) { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < a.length; i++) a[i] = b.charCodeAt(i); return a; }
const corner = new Vector3();
function unpack(r, bones, scales) {
  const a = bytes(r.v), n = r.n, pos = new Uint16Array(n * 4), tone = new Uint8Array(n * 4); let o = 0;
  const wide = (out, step, at) => { let v = 0; for (let i = 0; i < n; i++) { v = (v + a[o + i] + (a[o + n + i] << 8)) & 65535; out[i * step + at] = v; } o += 2 * n; };
  const byte = (out, step, at) => { let v = 0; for (let i = 0; i < n; i++) { v = (v + a[o + i]) & 255; out[i * step + at] = v; } o += n; };
  for (let k = 0; k < 3; k++) wide(pos, 4, k);
  for (let k = 0; k < 4; k++) byte(tone, 4, k);
  const g = new THREE.BufferGeometry();
  if (bones) {
    wide(pos, 4, 3); const nor = new Uint8Array(n * 4), rope = r.w && bytes(r.w); for (let k = 0; k < 3; k++) byte(nor, 4, k);
    for (let i = 0; i < n; i++) {
      const b = pos[i * 4 + 3], m = (b - 4) >> 3; let w = b < 4 ? 0 : 127 * Math.min(1, scales[m]); // size of the mascot
      if (b > 3 && (b - 4) % 8 === 5) { corner.set(...[0, 1, 2].map(k => r.lo[k] + pos[i * 4 + k] / 65535 * r.s[k])).applyMatrix4(crew[m].inv[5]); w = 127 * Math.sign(corner.x) * (.1 + .9 * Math.min(1, Math.max(0, corner.z / 1.4 + .5))); } // which eye, and how high up in it
      nor[i * 4 + 3] = rope ? rope[i] : Math.round(w) & 255; // thin bars, pipes and ropes: how thick they are
    }
    g.setAttribute('nrm', new THREE.BufferAttribute(new Int8Array(nor.buffer), 4, true));
  }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 4, true)); g.setAttribute('tone', new THREE.BufferAttribute(tone, 4, true));
  const c = bytes(r.i), m = r.t * 3, idx = new Uint16Array(m); let top = 0;
  for (let i = 0; i < m; i++) { const d = c[i] + (c[m + i] << 8); idx[i] = top - d; if (!d) top++; }
  g.setIndex(new THREE.BufferAttribute(idx, 1)); g.boundingSphere = new THREE.Sphere(new Vector3(.5, .5, .5), .87);
  return g;
}

// average direction of the faces round each corner, so that carved stone looks rounded
function rounded(g, s) {
  const p = g.attributes.position.array, q = g.index.array, n = new Float32Array(p.length), out = new Int8Array(p.length), [x, y, z] = s;
  for (let i = 0; i < q.length; i += 3) {
    const a = q[i] * 4, b = q[i + 1] * 4, c = q[i + 2] * 4;
    const ux = (p[b] - p[a]) * x, uy = (p[b + 1] - p[a + 1]) * y, uz = (p[b + 2] - p[a + 2]) * z, vx = (p[c] - p[a]) * x, vy = (p[c + 1] - p[a + 1]) * y, vz = (p[c + 2] - p[a + 2]) * z;
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    for (const k of [a, b, c]) { n[k] += nx; n[k + 1] += ny; n[k + 2] += nz; }
  }
  for (let i = 0; i < n.length; i += 4) { const l = 127 / (Math.hypot(n[i], n[i + 1], n[i + 2]) || 1); for (let k = 0; k < 3; k++) out[i + k] = Math.round(n[i + k] * l); }
  g.setAttribute('nrm', new THREE.BufferAttribute(out, 4, true)); return g;
}

// ---------- without live 3D the page is an album of its photographs
let album = async why => {
  album = () => {}; // once is enough
  $('hint').textContent = why + ', so here are the photographs.'; $('load').hidden = true; canvas.hidden = true;
  const {views} = await json('scene.json'), still = $('still'), nav = $('nav').cloneNode(false); $('nav').replaceWith(nav);
  const show = v => {
    still.src = `photo-${v.id !== 'plaza' ? v.plate : innerWidth / innerHeight > 2 / 3 ? 'heroW' : 'hero'}.jpg`; still.alt = v.name + ', photograph'; still.classList.add('on');
    for (const b of nav.children) b.setAttribute('aria-pressed', b.dataset.v === v.id);
  };
  nav.innerHTML = views.map(v => `<button data-v="${v.id}">${v.name}</button>`).join('');
  nav.addEventListener('click', e => { const v = views.find(v => v.id === e.target.dataset.v); if (v) { show(v); history.replaceState(null, '', '#' + v.id); } });
  show(views.find(v => v.id === location.hash.slice(1)) || views[0]);
};
const giveUp = why => album(why)?.catch(() => { $('load').hidden = false; $('bar').parentNode.hidden = true; say('The page could not load. Please try again later.'); });

// ---------- renderer
const canvas = $('c'); let renderer, lost = false;
try { renderer = new THREE.WebGLRenderer({canvas, antialias: small, powerPreference: 'high-performance'}); } catch (e) { giveUp('This browser cannot show live 3D'); await new Promise(() => {}); }
canvas.addEventListener('webglcontextlost', () => { lost = true; giveUp('The live 3D view has stopped'); });
renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.autoClear = false;
const gl = renderer.getContext(), first = gl.getExtension('WEBGL_provoking_vertex'); first?.provokingVertexWEBGL(first.FIRST_VERTEX_CONVENTION_WEBGL); // Apple's chips are slow the other way round
let ratio = Math.min(devicePixelRatio, 2);
const scene = new THREE.Scene(); scene.matrixWorldAutoUpdate = false;
const camera = new THREE.PerspectiveCamera(50, 1, .5, 60000); camera.up.set(0, 0, 1);
const controls = new OrbitControls(camera, canvas);
Object.assign(controls, {enableDamping: true, dampingFactor: .06, zoomSpeed: .7, rotateSpeed: .45, enablePan: false});

// uniforms shared by all materials
const U = {uBare: {value: 0}, uSH: {value: []}, uSun: {value: new Vector3()}, uSunE: {value: new Vector3()}, uBeta: {value: 0}, uClear: {value: 0}, uFacing: {value: 0}, uDeep: {value: 0}, uCool: {value: .6}, uExp: {value: 1}, tAir: {value: null}, tTone: {value: null}, uGain: {value: 1}, uSeed: {value: 0}, uOpen: {value: 0}, uGlare: {value: new Vector4()}, uLens: {value: new Vector3(0, 0, 1000)}, uEdge: {value: new Vector4()}, uClip: {value: -1e9}, uFoc: {value: 1000}, tShade: {value: null}, uShade: {value: new Vector4(1e9, 1e9, 1, 1)}, tFloor: {value: null}, uFloor: {value: new Vector4(1e9, 1e9, 1, 1)}, uNear: {value: new Vector4()}, uShore: {value: [new Vector4(), new Vector4(), new Vector4()]}, tGround: {value: null}, uGround: {value: new Vector4(0, 0, 0, 0)}, tYard: {value: null}, uYard: {value: new Vector4(0, 0, 0, 0)}, uPond: {value: 0},
  mP: {value: Array.from({length: GL.COUNT}, () => new Matrix4())}, pP: {value: Array.from({length: GL.COUNT}, () => new Vector4())}, qP: {value: Array.from({length: GL.COUNT}, () => new Vector4())}, tBone: {value: null}, tTurn: {value: null}, tPlush: {value: null}, uRest: {value: 0}, uTime: {value: 0}, uBreeze: {value: 0}, uToss: {value: new Vector4()}};
const noDepth = new THREE.DepthTexture(1, 1); noDepth.compareFunction = THREE.LessEqualCompare; noDepth.needsUpdate = true; // stands in until a photograph has loaded
for (let i = 0; i < GL.COUNT; i++) { U['tP' + i] = {value: null}; U['tD' + i] = {value: noDepth}; }
const material = (defines, extra) => new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, uniforms: U, defines: small ? {...defines, TOUCH: 1} : defines, vertexShader: GL.VERT, fragmentShader: GL.FRAG, side: THREE.DoubleSide, ...extra});
const KINDS = {stone: {SMOOTH: 1}, crew: {BONES: 1}, blocks: {BLOCK: 1}};
const MAT = {}; for (const k in KINDS) MAT[k] = [material(KINDS[k]), material(KINDS[k], {fragmentShader: GL.DEPTH_FRAG})];
const solids = [], BARS = [material({...KINDS.crew, THICK: 1}, {side: THREE.FrontSide}), material({...KINDS.crew, THIN: 1}, {side: THREE.FrontSide, transparent: true, depthWrite: false})]; // everything that hides something else; and what bars, pipes and ropes are drawn with: where they are thinner than a pixel they blend in last
function solid(g, kind, r) {
  const o = new THREE.Mesh(g, MAT[kind][0]); o.position.set(...r.lo); o.scale.set(...r.s); o.updateMatrix(); o.matrixWorld.copy(o.matrix); o.matrixAutoUpdate = false; o.kind = kind;
  solids.push(o); scene.add(o); return o;
}

// First only how far away everything solid is, which costs little: after that no hidden surface is coloured in vain. It is laid down a trace
// further back than it is, by far more than two programs can differ in their rounding: the colours that follow must never fail against it
const skeleton = new THREE.Scene(), PRE = {}; skeleton.matrixWorldAutoUpdate = false; for (const k in KINDS) PRE[k] = material(KINDS[k], {fragmentShader: GL.DEPTH_FRAG, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 40});
let depthFirst = !small;
const bare = () => { for (const o of solids) if (!o.wet) { const m = new THREE.Mesh(o.geometry, PRE[o.kind]); m.matrixAutoUpdate = false; m.matrix.copy(o.matrix); m.matrixWorld.copy(o.matrix); m.frustumCulled = o.frustumCulled; o.bare = m; skeleton.add(m); } };
const layers = L => L.map(h => material({BONES: 1, FUZZ: 1}, {fragmentShader: GL.FUZZ_FRAG, uniforms: {...U, uShell: {value: h}}, alphaToCoverage: true, side: THREE.FrontSide}));
const FUZZ = layers(small ? [.020, .046] : [.012, .024, .037, .052, .072]), FINE = layers(small ? [.007, .015, .024, .034, .046] : [.006, .018, .030, .044, .062]), CARVER = 150; // the carver is seen from close by: twice as many layers (on phones, layers of its own), or its outline would climb in steps
const fuzz = [], coats = [], unmirrored = [], bars = [], SHEER = [{start: 0, count: Infinity, materialIndex: 1}], BOTH = [{start: 0, count: Infinity, materialIndex: 0}, ...SHEER];
function plush(o) { // sorts the faces of the felt by mascot
  const a = o.geometry.attributes, p = a.position.array, c = a.tone.array, q = o.geometry.index.array, own = new Map(), felt = v => p[v * 4 + 3] > 3 && (c[v * 4] & 3) === 2 && (c[v * 4 + 1] & 3) === 1 && (c[v * 4 + 2] & 3) === 3;
  for (let i = 0; i < q.length; i += 3) if (felt(q[i]) && felt(q[i + 1]) && felt(q[i + 2])) { const m = p[q[i] * 4 + 3] - 4 >> 3; if (!own.has(m)) own.set(m, []); own.get(m).push(q[i], q[i + 1], q[i + 2]); }
  for (const [m, l] of own) own.set(m, new Uint16Array(l));
  for (const L of [FUZZ, FINE]) {
    const mine = [...own].filter(([m]) => L === FUZZ ? !small || m !== CARVER : m === CARVER); if (!mine.length || !L.length) continue;
    const g = new THREE.BufferGeometry(); for (const n in a) g.setAttribute(n, a[n]); g.setIndex(new THREE.BufferAttribute(new Uint16Array(mine.reduce((n, [, l]) => n + l.length, 0)), 1)); g.boundingSphere = o.geometry.boundingSphere; g.setDrawRange(0, 0);
    const all = L.map(m => { const f = new THREE.Mesh(g, m); f.matrixAutoUpdate = false; f.matrix.copy(o.matrix); f.matrixWorld.copy(o.matrix); f.renderOrder = 20; f.layers.mask = 0; fuzz.push(f); unmirrored.push(f); scene.add(f); return f; }); coats.push({g, mine, all, now: ''});
  }
}
const ball = new THREE.Sphere(), shaggy = [];
function comb() { // only mascots near enough for their pile to show are drawn a second time and more
  shaggy.length = 0;
  for (const m of crew) { if (m.gone) continue; ball.center.copy(m.c); if (m.g) ball.center.applyMatrix4(cranes[m.g - 1]); ball.radius = 6 * m.s; if (.036 * m.s * U.uFoc.value > .5 * camera.position.distanceTo(ball.center) - 3 * m.s && frustum.intersectsSphere(ball)) shaggy.push(m.id); }
  for (const c of coats) {
    const L = c.mine.filter(([m]) => shaggy.includes(m)), now = L.map(([m]) => m).join(); if (now === c.now) continue; c.now = now; let n = 0;
    for (const [, l] of L) { c.g.index.array.set(l, n); n += l.length; }
    c.g.setDrawRange(0, n); if (n) { c.g.index.clearUpdateRanges(); c.g.index.addUpdateRange(0, n); c.g.index.needsUpdate = true; } for (const f of c.all) f.layers.mask = n ? 1 : 0;
  }
}

// ---------- the city: thousands of blocks, only those in view are drawn
const street = []; // people and traffic: in the pictures from high above and, once the visitors have come (man.strollers), in those taken from the square
let man, blocks = {}, blockList = [], trees, feet, treeList = [], treesNear = [];
const frustum = new THREE.Frustum(), pv = new Matrix4(), sorted = new Vector3(1e9, 0, 0);
function cull(cam) {
  pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); frustum.setFromProjectionMatrix(pv);
  const P = frustum.planes, inside = (x, y, z, r) => { for (let i = 0; i < 6; i++) { const p = P[i]; if (p.normal.x * x + p.normal.y * y + p.normal.z * z + p.constant < -r) return false; } return true; };
  const c = cam.position;
  if (treesNear.length !== treeList.length) treesNear = [...treeList]; // a list of its own: the portraits below count trees in the first one
  if (cam !== dcam && c.distanceToSquared(sorted) > 64) { sorted.copy(c); for (const l of [blockList, treesNear]) { for (const q of l) q.d = (q.x - c.x) ** 2 + (q.y - c.y) ** 2; l.sort((a, b) => a.d - b.d); } } // nearest first: what they hide need not be coloured
  const busy = cam === dcam ? dcam.busy : c.z > 95 || !!man?.strollers && c.y < -70; for (const o of street) { o.visible = busy; if (o.bare) o.bare.visible = busy; }
  for (const k in blocks) blocks[k].n = 0;
  for (const b of blockList) if (inside(b.x, b.y, 14, 92)) { const m = blocks[b.k], a = m.inst.array, o = m.n++ * 4; a[o] = b.x; a[o + 1] = b.y; a[o + 2] = b.a; a[o + 3] = b.bit; }
  for (const k in blocks) { const m = blocks[k]; m.geometry.instanceCount = m.n; m.visible = m.n > 0; m.inst.clearUpdateRanges(); m.inst.addUpdateRange(0, m.n * 4); m.inst.needsUpdate = true; }
  if (!trees) return;
  let n = 0; const A = trees.inst.array, K = trees.sort.array;
  for (const t of treesNear) {
    const far = (t.x - c.x) ** 2 + (t.y - c.y) ** 2; if (t.street && far > 810000 || !inside(t.x, t.y, 4, t.r)) continue;
    if (t.sun) t.k[2] = t.dim + (t.sun - t.dim) * U.uPond.value;
    A.set(t.i, n * 4); K.set(t.k, n * 4); n++;
  }
  trees.geometry.instanceCount = feet.geometry.instanceCount = n; for (const a of [trees.inst, trees.sort]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; }
}

// ---------- photographs projected onto the model
const uEye = {value: [0, 1, 2].map(() => new Vector3())}, uCut = {value: [0, 0, 0]}; let cards = null, asides = []; // the places from which there are portraits of the trees, and which of these have been loaded
const plates = {}, dcam = new THREE.PerspectiveCamera(); dcam.matrixAutoUpdate = false;
function lens(cam, l, r, b, t, n, f) { cam.projectionMatrix.makePerspective(l * n, r * n, t * n, b * n, n, f); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); }
function aim(d, n) { // stands the helper camera where a photograph was taken; returns the direction it looks in
  const [a0, a1, a2, b0, b1, b2, c0, c1, c2] = d.R, hy = 1 / (d.f * d.a);
  dcam.matrixWorld.set(a0, b0, -c0, d.p[0], a1, b1, -c1, d.p[1], a2, b2, -c2, d.p[2], 0, 0, 0, 1); dcam.matrixWorldInverse.copy(dcam.matrixWorld).invert(); dcam.position.set(...d.p); dcam.matrixWorldAutoUpdate = false;
  lens(dcam, -.5 / d.f, .5 / d.f, -(1 - d.cy) * hy, d.cy * hy, n, 60000); return [c0, c1, c2];
}
const BARE = /^$/; // taken before the scaffolds filled with buckets, bricks and tarpaulins
async function addPlate(name) {
  const d = man.plates[name]; if (!d || plates[name]) return; plates[name] = {busy: true};
  const t = await image(`${man.pre || 'p-'}${name}.webp`, !small || man.plates[name].part ? 9999 : man.views.some(v => v.plate === name || v.tall === name) ? 1800 : 1300);
  t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4;
  // where this camera sees which surface first, drawn from the model itself
  const W = Math.min(d.w, small ? 900 : 2400, renderer.capabilities.maxTextureSize), H = Math.round(W / d.a), dt = new THREE.DepthTexture(W, H, THREE.FloatType); dt.compareFunction = THREE.LessEqualCompare; dt.minFilter = dt.magFilter = THREE.LinearFilter;
  const rt = new THREE.WebGLRenderTarget(W, H, {depthTexture: dt, format: THREE.RedFormat, type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter});
  const [c0, c1, c2] = aim(d, d.near), was = U.uBare.value; U.uBare.value = +BARE.test(name);
  dcam.busy = /^(crown|aerial|ring|city)/.test(name) || !!man?.strollers && /^(hero|raft|fac)/.test(name); const seen = scene.children.map(o => o.visible); cull(dcam); U.uRest.value = 1;
  for (const o of scene.children) if (!solids.includes(o)) o.visible = false; else o.material = MAT[o.kind][1];
  renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, dcam); renderer.setRenderTarget(null);
  scene.children.forEach((o, i) => { o.visible = seen[i]; if (o.kind) o.material = o.wet || MAT[o.kind][0]; }); U.uRest.value = 0; U.uBare.value = was; stale = true;
  plates[name] = {name, t, d: dt, free() { t.dispose(); dt.dispose(); rt.dispose(); delete plates[name]; }, m: new Matrix4().multiplyMatrices(dcam.projectionMatrix, dcam.matrixWorldInverse), p: new Vector3(...d.p), dir: new Vector3(c0, c1, c2), foc: d.f * t.image.width, close: .8 / d.near, back: d.back ? d.near : 0, reach: name.startsWith('mas') ? 45 : 1e9, w: 0}; // close-ups are for close by
}
// a coarser photograph makes way at once for a finer one from the same spot
const outdo = () => { const L = Object.values(plates).filter(p => p.t); for (const p of L) p.dull = L.some(q => !man.plates[q.name].part && q.foc > p.foc * 1.05 && q.p.distanceToSquared(p.p) < 1e-4); }; // (one through a long lens shows a part only)
const hang = name => addPlate(name).then(outdo).catch(() => { const d = man.plates[name]; delete plates[name]; d.missed = (d.missed || 0) + 1; if (d.missed > 5) delete man.plates[name]; else d.after = performance.now() + 2e4 * d.missed; }); // did not arrive: the others first, then once more
// Used are those photographs that together show most of what the viewer sees. Points are laid over the picture, on the subject and on the
// ground behind it; the best photograph comes first, then whichever adds most to what the others already show. They fade in and out
const eye = new Vector3(), look = new Vector3(), slots = Array(GL.COUNT).fill(null), GX = 9, GY = 6, spot = new Float32Array(GX * GY * 2 * 4), shown = new Float32Array(GX * GY * 2);
let snap = true, chosen = 0, many = GL.COUNT;
function choose(cam) {
  const L = Object.values(plates).filter(p => p.t), now = performance.now(), step = snap ? 1 : Math.min(1, (now - chosen) / 350); chosen = now; snap = false;
  for (let i = 0; i < 8; i++) clear[i] = clouds[i] ? Math.min(1, clear[i] + step) : 0;
  eye.copy(cam.position); look.copy(controls.target).sub(eye); const D = Math.max(3, look.length()); look.normalize();
  const m = cam.projectionMatrixInverse.elements, w = cam.matrixWorld.elements, n = spot.length / 4, {wall, backs, shore} = VIEWS[view]; let o = 0; // wall: how far away the backdrop of this place stands, if it has one; backs: how much photographs of the backdrop alone count for it
  for (let y = 0; y < GY; y++) for (let x = 0; x < GX; x++) {
    const u = (x + .5) / GX * 2 - 1, v = (y + .5) / GY * 2 - 1, a = m[0] * u + m[8] + m[12], b = m[5] * v + m[9] + m[13], l = 1 / Math.hypot(a, b, 1); // a ray through the picture
    const dx = (w[0] * a + w[4] * b - w[8]) * l, dy = (w[1] * a + w[5] * b - w[9]) * l, dz = (w[2] * a + w[6] * b - w[10]) * l, ground = dz < -.01 ? Math.min(wall || 2500, eye.z / -dz) : wall || 2500;
    for (const [t, k] of [[D, 1 - .7 * Math.max(Math.abs(u), Math.abs(v))], [Math.max(D, ground), dz > .05 && !wall ? .15 : .8]]) { spot[o++] = eye.x + dx * t; spot[o++] = eye.y + dy * t; spot[o++] = eye.z + dz * t; spot[o++] = k; }
  }
  for (const p of L) {
    const far = eye.distanceTo(p.p), e = p.m.elements, near = far > p.reach; p.pen = far / (D * .9 + 1) + .9 * (1 - look.dot(p.dir)) + (near ? 6 : 0); p.see ??= new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const x = spot[i * 4], y = spot[i * 4 + 1], z = spot[i * 4 + 2], c = e[3] * x + e[7] * y + e[11] * z + e[15]; let q = 0;
      if (c > p.back && !near) {
        const h = (e[0] * x + e[4] * y + e[8] * z + e[12]) / c, v = (e[1] * x + e[5] * y + e[9] * z + e[13]) / c, edge = 1 - Math.max(Math.abs(h), Math.abs(v));
        if (edge > 0) {
          const ax = x - p.p.x, ay = y - p.p.y, az = z - p.p.z, bx = x - eye.x, by = y - eye.y, bz = z - eye.z, la = Math.hypot(ax, ay, az), lb = Math.hypot(bx, by, bz);
          const turn = 2 * (1 - (ax * bx + ay * by + az * bz) / (la * lb + 1e-6)), sharp = Math.min(1, p.foc / la / (U.uFoc.value / lb) * 1.4); // squared angle between the two lines of sight
          q = Math.min(1, edge * 8) * Math.sqrt(sharp) / (1 + turn * 7) * spot[i * 4 + 3];
          if (backs && i & 1) q *= p.back ? backs : Math.min(1, Math.max(.1, Math.hypot(h, v) * 2.5 - .7)); // the subject in the middle of a photograph hides the backdrop
        }
      }
      p.see[i] = q;
    }
  }
  shown.fill(1); const want = [];
  while (want.length < Math.min(many, L.length)) {
    let best = null, most = -1; for (const p of L) if (!want.includes(p)) { let s = 0; for (let i = 0; i < n; i++) s += p.see[i] * shown[i]; if (slots.includes(p) && !p.dull) s *= 1.12; s -= p.pen * 1e-3; if (s > most) { most = s; best = p; } }
    want.push(best); for (let i = 0; i < n; i++) shown[i] *= 1 - .6 * Math.min(1, best.see[i] / (spot[i * 4 + 3] + 1e-6)); // what is seen from two sides has fewer hidden corners
    for (const p of L) if (p !== best && !p.back && p.foc < best.foc * 1.05 && p.p.distanceToSquared(best.p) < 1e-4) for (let i = 0; i < n; i++) p.see[i] = Math.max(0, p.see[i] - best.see[i]); // from the same spot and less sharp: nothing new
  }
  // and those through a long lens from the nearest place (a phone takes one of them): nothing else shows the crew on the water as sharply
  const tele = L.filter(p => man.plates[p.name].part && rank(p.name) < 50 && eye.distanceTo(p.p) < 14 && !L.some(q => !man.plates[q.name].part && q.foc > p.foc && q.p.distanceToSquared(p.p) < 1e-4)).sort((a, b) => eye.distanceToSquared(a.p) - eye.distanceToSquared(b.p) || a.foc - b.foc);
  const long = tele.filter(p => p.p.distanceToSquared(tele[0].p) < 1e-4).slice(0, many > 4 ? 2 : 1), add = p => { if (want.includes(p)) return; if (want.length >= many) want.splice(want.findLastIndex(q => !long.includes(q)), 1); want.push(p); };
  long.forEach(add);
  if (shore) { const b = L.filter(p => p.back && eye.distanceTo(p.p) < 40).sort((a, b) => eye.distanceToSquared(a.p) - eye.distanceToSquared(b.p))[0]; if (b) add(b); } // the nearest photograph of the far shore alone is always among them: it shows what the crew on the water hides in all the others
  // for the photographs at the pond the houses behind the viewer cast no shadow: where these are in use, the ground seen from above does not fit
  const pondside = want.slice(0, 3).filter(p => /^(hero|raft)/.test(p.name)).length > 1; U.uPond.value += Math.max(-step, Math.min(step, pondside - U.uPond.value));
  U.uBare.value = +(want.slice(0, 3).filter(p => BARE.test(p.name)).length > 1);
  slots.forEach((p, i) => { if (p && (plates[p.name] !== p || !want.includes(p) && (p.on -= step) <= 0)) slots[i] = null; });
  for (const p of want) { if (!slots.includes(p)) { const i = slots.indexOf(null); if (i < 0) continue; slots[i] = p; p.on = 0; } p.on = Math.min(1, p.on + step); }
  [...slots].sort((a, b) => (a ? a.pen : 1e9) - (b ? b.pen : 1e9)).forEach((p, i) => { // the best one first: where it settles the matter, the others are not looked at
    const P = U.pP.value[i], q = p || L[0]; if (!p) P.w = 0; if (q) { U['tP' + i].value = q.t; U['tD' + i].value = q.d; } if (!p) return;
    P.set(p.p.x, p.p.y, p.p.z, p.on * p.on * (3 - 2 * p.on)); U.qP.value[i].set(p.foc, Math.min(1.5, p.pen * .12), p.close, p.back); U.mP.value[i].copy(p.m);
  });
}

// ---------- the crew: each mascot has eight moving parts, stored as rows of a texture
const T = (x, y, z) => new Matrix4().makeTranslation(x, y, z), RX = a => new Matrix4().makeRotationX(a), RY = a => new Matrix4().makeRotationY(a), RZ = a => new Matrix4().makeRotationZ(a);
const mul = (...m) => m.reduce((a, b) => a.multiply(b), new Matrix4());
const lift = a => { const u = Math.min(1, Math.max(0, a / 1.2)); return u * u * (3 - 2 * u); };
let crew = [], boneData, clock = 0;
function parts(m, q) { // matrices of body, four legs, eyes and two arms, in the mascot's own units
  const sit = m.pose === 'sit' || m.pose === 'wave_sit', [r, l, fr, fl] = q.a, B = mul(T(0, 0, q.hop + (sit ? -1.45 : 0)), RZ(q.turn), RX(m.lean + q.lean), RY(m.tilt + q.tilt), new Matrix4().makeScale(1 + q.sq / 2, 1 + q.sq / 2, 1 - q.sq)), out = [B];
  [-3.35, -1.85, 1.85, 3.35].forEach((x, i) => { const f = m.step * (i % 2 ? 1 : -1); const h = m.legs && m.legs[i].map(v => v * Math.PI / 180); out.push(h ? mul(B, T(x * .985, -1.62, 1.78), RY(x > 0 ? -h[1] : h[1]), RX(-h[0] + 1.6 * q.kick * Math.sin(q.w * 2.3 + i * 1.9)), RZ(h[2])) : sit ? mul(B, T(x, -1.9, 1.75), RX((-68 + 6 * Math.sin(x * 5)) * Math.PI / 180 + q.kick * Math.sin(q.w * 1.7 + i * 1.9))) : mul(T(0, 0, q.hop), T(x, -f * .5, 1.5), RX(f))); });
  out.push(mul(B, T(0, 0, 4.75)));
  const a = lift(r), b = lift(l);
  out.push(mul(B, T(3.75 + .55 * a, -.3 - .35 * fr, 3.6 + a), RY(-r), RZ(-fr)), mul(B, T(-3.75 - .55 * b, -.3 - .35 * fl, 3.6 + b), RY(l), RZ(Math.PI), RZ(fl), T(q.push, 0, 0)));
  return out;
}
const REST = m => ({a: m.a, hop: 0, lean: 0, tilt: 0, kick: 0, push: 0, lid: 0, w: 0, sq: 0, turn: 0}); // sq: how far the stuffing is pressed down
// Nobody works like a clock. Strokes come in bouts of uneven length with a rest in between, eyes blink at odd moments, and now and then
// a worker looks round. All of it follows from the time alone, so any moment can be drawn without knowing the one before
const dice = (a, b) => { const x = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return x - Math.floor(x); }, ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const stage = (u, a, b, soft) => ease((u - a) / soft) * ease((b - u) / soft), jolt = (t, slow, fast) => t < 0 ? 0 : Math.exp(-slow * t) * Math.sin(fast * t); // jolt: what soft stuffing does after a knock
const STROKE = {hammer: [1.02, 5, 9.6], sledge: [1.5, 4, 12.6], chisel: [.56, 7, 8.1]}; // seconds for one stroke, how many at least, seconds until the next bout
function strokes(m, w) { // up: how far the tool is raised; ago: seconds since the last blow, n: its number; rest: 1 in the pause
  const [d, few, R] = STROKE[m.prop === 'sledge' ? 'sledge' : m.pose], c = Math.floor(w / R), u = w - c * R, many = few + Math.floor(dice(c, m.id) * 4), i = Math.min(many, Math.floor(u / d)), x = u / d - i, hit = .73, last = i < many && x >= hit ? i : i - 1;
  const ago = last < 0 ? 9 : u - (last + hit) * d, high = .86 + .22 * dice(c * 16 + i, m.id); let up = 0;
  if (i < many && x < hit) up = high * (x < .54 ? ease(x / .54) : 1 - Math.max(0, (x - .56) / (hit - .56)) ** 1.6); // slowly up, a moment at the top, and down it falls
  return {up: Math.max(0, up) + .09 * Math.exp(-11 * ago) * Math.abs(Math.sin(17 * ago)), ago, n: c * 16 + last, rest: stage(u, many * d, R, .5)};
}
function hops(t, n, fly, wait, high, give) { // n hops: how high, how far pressed down, and whether in the air
  const P = fly + wait, i = Math.floor(t / P); if (t < 0 || i >= n) return [0, give * .8 * jolt(t - n * P, 6, 16), 0];
  const x = t - i * P; if (x < wait) return [0, give * Math.sin(Math.PI * x / wait) ** (i || x > wait / 2 ? 1 : 2), 0]; const y = (x - wait) / fly; return [4 * high * y * (1 - y), -.022 * Math.sin(2 * Math.PI * y) ** 2, 1];
}
function glance(m, w, wide) { // to one side for a while, then back or to the other
  const D = 4.7 + 2.3 * dice(m.id, 3), c = Math.floor(w / D), to = j => { const v = dice(j, m.id + .5); return v < .42 ? 0 : (v < .71 ? -1 : 1) * (.4 + 2 * (v % .29)); }; return wide * (to(c - 1) + (to(c) - to(c - 1)) * ease((w - c * D) / .85));
}
function blink(m, w) { // a quarter of a second: shut quickly, opened more slowly
  const c = Math.floor(w / 3.1), v = dice(c, m.id + .25); if (v < .14) return 0; let u = w - c * 3.1 - .2 - 2.1 * dice(c, m.id + .75); if (v > .85 && u > .36) u -= .36; // now and then twice in a row
  return u < 0 || u > .27 ? 0 : u < .08 ? u / .08 : u < .12 ? 1 : (.27 - u) / .15;
}
function act(m, t) {
  const w = t + m.ph, q = REST(m), S = Math.sin, wet = m.p[2] < 0, sits = m.pose.includes('sit'); let [r, l, fr, fl] = m.a; if (!t) return q; q.w = w; // standing still they are as in the photographs
  q.sq = .0035 * S(w * 1.9); q.tilt = .007 * S(w * .83) + .006 * S(w * .47 + 1.7); r += .012 * S(w * 1.3); l += .012 * S(w * 1.1 + 1) + .008 * S(w * .61);
  if (m.pose === 'hammer' || m.pose === 'chisel') {
    const z = strokes(m, w), fine = m.pose === 'chisel', hard = fine ? .011 : m.prop === 'sledge' ? .024 : .014, k = z.up; q.sq += hard * jolt(z.ago, 8, 24);
    if (fine) { r = m.a[0] - .10 + .24 * k - .14 * z.rest; q.push = -.15 * Math.min(1, k) - .42 * z.rest; q.tilt = q.tilt * .4 + .011 * k; q.lean = .02 * z.rest * S(w * .9); } // draws the chisel back a little and drives it into the stone as the hammer comes down; in the pause it is taken off the stone
    else { r = m.a[0] - .55 + .75 * k; q.lean = .035 - .05 * k + .012 * jolt(z.ago, 6, 14); l += .05 * jolt(z.ago, 5, 13); }
    q.turn = glance(m, w, fine ? .04 : .07) * z.rest;
  } else if (m.prop === 'radio') { // small circles with the raised hand: the sign for the crane to hoist. An arm held out: stop
    const u = w % 10.5, k = stage(u, 0, 7, .6); r += -.42 * (1 - k) + .05 * k * S(w * 4.1); fr += .12 * k * Math.cos(w * 4.1); q.lean = -.02 * k; q.turn = glance(m, w, .04);
  } else if (m.pose === 'wave' || m.pose === 'wave_sit') {
    const D = 8.3, c = Math.floor(w / D), u = w - c * D, k = stage(u, .2, 3.6 + 1.4 * dice(c, m.id), .75); r += -.55 * (1 - k) + .20 * k * S(u * 5.3); q.tilt -= .012 * k; q.turn = glance(m, w, .08);
  } else if (m.pose === 'cheer') {
    const D = 6.4, c = Math.floor(w / D), u = w - c * D, n = 3 + Math.floor(1.99 * dice(c, m.id)), [h, s, air] = hops(u, n, .3, .34, .5, .055), k = stage(u, 0, n * .64 + .3, .35); q.hop = h; q.sq += s;
    r += -.34 * (1 - k) + .15 * k * S(u * 9.8); l += -.34 * (1 - k) + .15 * k * S(u * 9.8 + .3); q.turn = glance(m, w, .06) * (1 - k);
  } else if (m.pose === 'pull') { const u = w % 4.6, k = ease(u / .7) * (1 - ease((u - 1.9) / 1.8)); q.lean = .045 * (1 - 2 * k); q.sq += .01 * k; }
  else if (m.pose === 'carry') { // from one foot to the other, and every so often the load is hitched up
    const D = 8 + 3 * dice(m.id, 7), c = Math.floor(w / D), z = w - c * D - 5 * dice(c, m.id), j = jolt(z, 4.5, 9); q.tilt += .010 * S(w * .74 + 2) + .005 * S(w * 1.31); q.sq += .032 * j; r += .02 * j; l += .02 * j; q.turn = glance(m, w, .05);
  } else if (m.pose === 'reach') { const k = ease(.5 + .9 * S(w * .8)); q.lean = .022 * k; q.sq += .006 * k; r += .02 * k; l += .02 * k; }
  else if (sits) { // a bite or a sip, then some chewing
    const D = 8.6 + 2 * dice(m.id, 5), u = w % D, k = stage(u, .3, 2.2, .6); r += .16 * k; l += .12 * k; q.lean = .035 * k; q.sq += .006 * stage(u, 2, 5.4, .4) * S(u * 13); q.turn = glance(m, w, .06) * (1 - k);
  } else if (m.prop === 'plan') { const k = ease(.5 + 1.6 * S(w * .62)); q.lean = .035 * k - .02; r += .03 * k; l += .03 * k; q.turn = glance(m, w, .09) * (1 - k); } // on the sheet, then up at the building
  else { // spreads mortar, rolls paint, turns a nut; and steps back in thought between times
    const g = wet ? 0 : stage(w % 7.4, .2, 4.2 + 1.6 * dice(Math.floor(w / 7.4), m.id), .5), b = m.prop === 'roller' ? 2.7 : 4.3; r += (m.prop === 'roller' ? .15 : .085) * g * S(w * b); fr += .09 * g * Math.cos(w * b); q.tilt += .007 * g * S(w * b - .6); q.lean = .02 * g; q.turn = glance(m, w, .08) * (1 - g);
  }
  if (wet) { q.hop += .10 * S(w * 1.15) + .05 * S(w * .67 + 1); q.tilt += .012 * S(w * .9 + 2); } // afloat
  if (sits) q.kick = .13 * (.3 + .7 * ease(.5 + .8 * S(w * .23)));
  const joy = 2.3 - (m.joy - t); if (joy > 0 && joy < 2.6) { // tapped by the visitor: three hops with both arms up
    const k = stage(joy, 0, 2.5, .22), [h, s] = hops(joy, 3, .5, .2, sits || wet ? .4 : 1.4, .075), up = 1.05 + .2 * S(joy * 11); r += (up - r) * k; l += (up - l) * k; q.hop += h; q.sq += s; q.turn *= 1 - k;
  }
  q.lid = blink(m, w); q.a = [r, l, fr, fl]; return q;
}
const SWAY = [[.006, .35], [.018, .33], [.16, .13]], cranes = [new Matrix4(), new Matrix4(), new Matrix4()], tmp = new Matrix4();
const setBone = (i, m) => { const e = m.elements, o = i * 12; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) boneData[o + r * 4 + c] = e[c * 4 + r]; };
function moveCrew(t) {
  Object.values(man.piv).forEach((p, i) => { const [a, s] = SWAY[i]; cranes[i] = mul(T(...p), RZ(a * Math.sin(t * s)), T(-p[0], -p[1], -p[2])); setBone(1 + i, cranes[i]); });
  crew.forEach((m, i) => { const q = act(m, t), A = parts(m, q); boneData[boneData.length - 3072 + i * 4] = q.lid; for (let k = 0; k < 8; k++) { tmp.multiplyMatrices(m.W, A[k]).multiply(m.inv[k]); if (m.g) tmp.premultiply(cranes[m.g - 1]); setBone(4 + i * 8 + k, tmp); } });
  U.tBone.value.needsUpdate = true;
}

// the sample of the plush comes as one grey picture of four squares: brightness under three lights, and the height of the pile
function plushSample(img) {
  const n = img.width / 2, c = document.createElement('canvas'); c.width = c.height = 2 * n; const x = c.getContext('2d', {willReadFrequently: true}); x.drawImage(img, 0, 0);
  const a = x.getImageData(0, 0, 2 * n, 2 * n).data, d = new Uint8Array(n * n * 4), square = Uint8Array.from({length: 256}, (_, v) => Math.round(v * v / 255)); c.width = c.height = 0;
  for (let k = 0; k < 4; k++) for (let y = 0; y < n; y++) for (let i = 0, f = ((y + (k >> 1) * n) * 2 * n + (k & 1) * n) * 4 + 1, t = (n - 1 - y) * n * 4 + k; i < n; i++, f += 4, t += 4) d[t] = k < 3 ? square[a[f]] : a[f];
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}

// ---------- sky and pond
// The clouds in full sharpness: eight pictures round the horizon. Those in view are fetched once the photographs of a place hang
const clouds = Array(8).fill(null), clear = Array(8).fill(0), failed = new Set();
function overhead() { // which of them the camera sees, the middle one first
  const e = camera.matrixWorld.elements, a = Math.atan2(-e[9], -e[8]) / .7853982, L = []; // the camera looks along its own -z
  const half = Math.atan(Math.tan(camera.fov * Math.PI / 360) * camera.aspect) / .7853982 / Math.max(.5, Math.hypot(e[8], e[9])) + .8;
  for (let i = 0; i < 8; i++) { const d = Math.abs(((i + .5 - a) % 8 + 12) % 8 - 4); L.push([d, i, d < half]); }
  return L.sort((x, y) => x[0] - y[0]);
}
const cloudy = () => overhead().find(([, i, seen]) => seen && !clouds[i] && !failed.has(i));
async function cloud(i) {
  try { const t = await image(`sky-${i}.jpg`, small ? 1026 : 9999); t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; clouds[i] = t; clear[i] = 0; } catch (e) { failed.add(i); console.warn('no clouds', e.message || e.type); }
  const L = overhead().filter(([, k]) => clouds[k]); for (const [, k, seen] of L.slice(small ? 3 : 6)) if (!seen) { clouds[k].dispose(); clouds[k] = null; } // enough of them for looking round
}
function skyMesh(t) {
  skyMesh.of = t;
  const m = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)), new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.SKY_VERT, fragmentShader: GL.SKY_FRAG, uniforms: {tSky: {value: t}, tFine: {value: clouds}, uFine: {value: clear}, tAir: U.tAir, uInv: {value: new Matrix4()}, uGain: U.uGain, uSeed: U.uSeed, uOpen: U.uOpen, uGlare: U.uGlare, uLens: U.uLens, uEdge: U.uEdge, uSun: U.uSun}, depthWrite: false, depthFunc: THREE.LessEqualDepth}));
  m.frustumCulled = false; m.renderOrder = 50; const v = new Matrix4();
  m.onBeforeRender = (r, s, cam) => { v.copy(cam.matrixWorldInverse).setPosition(0, 0, 0); m.material.uniforms.uInv.value.copy(v).invert().multiply(cam.projectionMatrixInverse); m.material.uniformsNeedUpdate = true; };
  return m;
}
// The sun in the lens. How much of it, and of the bright sky close round it, is not hidden by a tower or a tree, the graphics card
// counts on seven small discs that are never drawn. The more there is, the stronger the glow; and the camera closes down a little
const discs = [], toSun = new Vector3(), ray3 = new Vector3(); let glow = 0, asking = false; // asking: the picture for the viewer is being drawn, not a mirror image or a depth map
function sunDiscs() {
  const s = U.uSun.value, l = Math.hypot(s.x, s.y); toSun.set(s.x / l * .97494, s.y / l * .97494, .22246); // where the photographed sky has its sun
  const a = new Vector3(-toSun.y, toSun.x, 0).normalize(), b = new Vector3().crossVectors(toSun, a), g = new THREE.CircleGeometry(400, 10), m = new THREE.MeshBasicMaterial({colorWrite: false, depthWrite: false, side: THREE.DoubleSide});
  for (let i = 0; i < 7; i++) {
    const o = new THREE.Mesh(g, m), q = gl.createQuery(), t = i * Math.PI / 3, r = i ? .06 : 0; o.dir = toSun.clone().addScaledVector(a, r * Math.cos(t)).addScaledVector(b, r * Math.sin(t)).normalize(); o.renderOrder = 49; // after all that is solid, before the sky
    let step = 0, open = 0; o.frustumCulled = o.matrixAutoUpdate = o.matrixWorldAutoUpdate = o.visible = false;
    o.onBeforeRender = () => { if (!step && asking) { gl.beginQuery(gl.ANY_SAMPLES_PASSED, q); step = 1; } };
    o.onAfterRender = () => { if (step === 1) { gl.endQuery(gl.ANY_SAMPLES_PASSED); step = 2; } };
    o.open = () => { if (step === 2 && gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) { open = gl.getQueryParameter(q, gl.QUERY_RESULT) ? 1 : 0; step = 0; } return open; };
    discs.push(o); unmirrored.push(o); scene.add(o);
  }
}
function towardsSun() {
  const e = camera.projectionMatrix.elements, w = innerWidth * ratio / 2, h = innerHeight * ratio / 2, L = U.uLens.value.set((1 - e[8]) * w, (1 - e[9]) * h, e[0] * w), v = ray3.copy(toSun).transformDirection(camera.matrixWorldInverse);
  const cx = (w - L.x) / L.z, cy = (h - L.y) / L.z, s = (v.x * cx + v.y * cy - v.z) / Math.hypot(cx, cy, 1), k = Math.min(1, Math.max(0, (s - .62) / .33)); // how squarely the picture faces the sun
  // With the sun at the back of the camera every face is lit from the front: the lens is closed a little, or all of it would go pale, and the print gets some contrast back
  let q = Math.min(1, Math.max(0, (-s - .79) / .15)); q = q * q * (3 - 2 * q); const F = k * k * (3 - 2 * k), deep = U.uDeep.value = F * Math.min(1, U.uClear.value / .55); // over the roofs and into the sun: there a camera leaves the shade dark, and what the sun touches shines
  U.uEdge.value.set(w, h, 1 / (w * w + h * h), .13 * q + (small ? .09 : .15) * deep);
  const open_ = (view === 'city' ? .9 : view === 'crown' || view === 'beam' ? .45 : 0) * (1 - k) - (small ? .04 : .14) * deep; U.uOpen.value = calm || Math.abs(open_ - U.uOpen.value) < .004 ? open_ : U.uOpen.value + (open_ - U.uOpen.value) * .07; // looking down into the streets, a camera opens up their shade
  U.uCool.value = .88 - .33 * F; // towards a low sun the shade is full of warm light from the air and the houses all round
  const thin = view === 'city' ? .55 : 0; U.uClear.value = calm || Math.abs(thin - U.uClear.value) < .004 ? thin : U.uClear.value + (thin - U.uClear.value) * .07; // the pictures from the air have half of the near haze taken out
  U.uGlare.value.set(v.x, v.y, -v.z, 0); let open = 0;
  if (s > .3) for (const o of discs) { o.visible = true; o.matrixWorld.lookAt(o.dir, scene.position, camera.up).setPosition(camera.position.x + o.dir.x * 5e4, camera.position.y + o.dir.y * 5e4, camera.position.z + o.dir.z * 5e4); open += o.open() * (o === discs[0] ? .5 : .5 / 6); } else for (const o of discs) o.visible = false;
  glow += (open - glow) * (calm ? 1 : .12); U.uGlare.value.w = glow; U.uFacing.value = F * (1 - 2.2 * U.uDeep.value); U.uGain.value *= (1 - (.21 - .10 * U.uDeep.value) * F) * (1 - .22 * q);
}
let lawn = null, pond, mirror; const cutOff = new Vector4(), cutTurn = new Matrix4(), mcam = new THREE.PerspectiveCamera(); mcam.matrixAutoUpdate = mcam.matrixWorldAutoUpdate = false;
function water(r) {
  const n = 64, d = new Uint8Array(n * n * 4); let s = 7; for (let i = 0; i < d.length; i++) { s = s * 16807 % 2147483647; d[i] = s >> 8 & 255; }
  const still = new Vector4(0, 0, 1, 1); if (man.still) { const [x0, y0, x1, y1, m] = man.still, b = atob(m); still.set(x0, y0, 1 / (x1 - x0), 1 / (y1 - y0)); for (let i = 0; i < n * n; i++) d[i * 4 + 3] = b.charCodeAt(i); } else for (let i = 0; i < n * n; i++) d[i * 4 + 3] = 0; // where the water lies calm: along the bank and between the lily pads
  const nt = new THREE.DataTexture(d, n, n); nt.wrapS = nt.wrapT = THREE.RepeatWrapping; nt.magFilter = THREE.LinearFilter; nt.minFilter = THREE.LinearMipmapLinearFilter; nt.generateMipmaps = true; nt.needsUpdate = true;
  mirror = new THREE.WebGLRenderTarget(8, 8, {samples: small ? 0 : 2, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter});
  const g = unpack(r); pond = solid(g, 'stone', r); pond.level = r.lo[2];
  const P = g.attributes.position, ix = g.index; pond.shore = Float32Array.from({length: ix.count * 2}, (_, i) => { corner.fromBufferAttribute(P, ix.getX(i >> 1)).applyMatrix4(pond.matrixWorld); return i & 1 ? corner.y : corner.x; }); // the corners of its triangles
  pond.wet = new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.WATER_VERT, fragmentShader: GL.WATER_FRAG, side: THREE.DoubleSide, uniforms: {...U, tMirror: {value: mirror.texture}, tNoise: {value: nt}, uStill: {value: still}, uNear: {value: 0}, uDeep: {value: 0}, uRes: {value: new THREE.Vector2()}}}); pond.material = pond.wet;
  // the graphics card reports, a few frames late, whether any of the pond could be seen
  const q = gl.createQuery(); let step = 0, old = false; pond.seen = true; pond.renderOrder = 1; // after the trees that may hide it
  pond.onBeforeRender = () => { if (!step && asking) { gl.beginQuery(gl.ANY_SAMPLES_PASSED, q); step = 1; } };
  pond.onAfterRender = () => { if (step === 1) { gl.endQuery(gl.ANY_SAMPLES_PASSED); step = 2; } };
  pond.ask = () => { if (step === 2 && gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) { if (!old) pond.seen = !!gl.getQueryParameter(q, gl.QUERY_RESULT); step = 0; old = false; } return pond.seen; };
  pond.moved = () => { pond.seen = true; old = step > 0; }; // an answer about the place just left does not count
}
// which part of the picture the water fills: only there is its mirror image drawn, and a little round it, as far as the waves can reach
function strip() {
  const S = pond.shore, e = pv.elements, z = pond.level, B = [2, -2, 2, -2], near = .3; let reach = 1e9;
  const see = (x, y, w) => { x /= w; y /= w; if (x < B[0]) B[0] = x; if (x > B[1]) B[1] = x; if (y < B[2]) B[2] = y; if (y > B[3]) B[3] = y; };
  for (let i = 0; i < S.length; i += 6) {
    let a, b, c; for (let k = 0; k <= 3; k++) {
      const o = i + k % 3 * 2, X = S[o], Y = S[o + 1], x = e[0] * X + e[4] * Y + e[8] * z + e[12], y = e[1] * X + e[5] * Y + e[9] * z + e[13], w = e[3] * X + e[7] * Y + e[11] * z + e[15];
      if (w > near) { see(x, y, w); reach = Math.min(reach, w); }
      if (k && w > near !== c > near) { const t = (near - c) / (w - c); see(a + (x - a) * t, b + (y - b) * t, near); reach = near; }
      a = x; b = y; c = w;
    }
  }
  const far = Math.min(1, Math.max(.12, 26 / reach)), mx = .012 + .06 * far, my = .012 + .17 * far, W = mirror.width, H = mirror.height, fit = (v, n) => Math.min(n, Math.max(0, v));
  const x0 = fit(Math.floor((B[0] / 2 + .5 - mx) * W), W), x1 = fit(Math.ceil((B[1] / 2 + .5 + mx) * W), W), y0 = fit(Math.floor((B[2] / 2 + .5 - my) * H), H), y1 = fit(Math.ceil((B[3] / 2 + .5 + my) * H), H);
  pond.wet.uniforms.uDeep.value = my; mirror.scissorTest = true; mirror.scissor.set(x0, y0, x1 - x0, y1 - y0); return x1 > x0 && y1 > y0;
}
function reflect() {
  if (!pond.ask()) return;
  pv.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); frustum.setFromProjectionMatrix(pv); if (!frustum.intersectsObject(pond) || camera.position.z < pond.level || !strip()) return;
  const h = pond.level; mcam.matrixWorld.makeScale(1, 1, -1).setPosition(0, 0, 2 * h).multiply(camera.matrixWorld); mcam.matrixWorldInverse.copy(mcam.matrixWorld).invert(); mcam.projectionMatrix.copy(camera.projectionMatrix); mcam.projectionMatrixInverse.copy(camera.projectionMatrixInverse); mcam.position.set(camera.position.x, camera.position.y, 2 * h - camera.position.z);
  const e = mcam.projectionMatrix.elements, c = cutOff.set(0, 0, 1, .02 - h).applyMatrix4(cutTurn.copy(mcam.matrixWorld).transpose()); // the water's surface becomes the near plane (Lengyel's oblique frustum)
  c.multiplyScalar(2 / (c.x * (Math.sign(c.x) + e[8]) / e[0] + c.y * (Math.sign(c.y) + e[9]) / e[5] - c.z + c.w * (1 + e[10]) / e[14])); e[2] = c.x; e[6] = c.y; e[10] = c.z + 1; e[14] = c.w;
  pond.visible = false; const seen = unmirrored.map(f => f.visible); for (const f of unmirrored) f.visible = false; U.uClip.value = h - .02; const g = U.uGain.value; U.uGain.value = 1; U.uSeed.value = -1; const had = uCut.value; uCut.value = [0, 0, 0]; const on = U.pP.value.map(p => p.w); for (let i = 3; i < on.length; i++) U.pP.value[i].w = 0; // three photographs are enough for a picture that the waves blur
  renderer.setRenderTarget(mirror); renderer.clear(); renderer.render(scene, mcam); renderer.setRenderTarget(null); on.forEach((w, i) => { U.pP.value[i].w = w; }); U.uClip.value = -1e9; U.uGain.value = g; uCut.value = had; pond.visible = true; unmirrored.forEach((f, i) => { f.visible = seen[i]; });
}

// ---------- small signs of life
// Chips and a breath of dust fly off the stone each time the mason's hammer comes down on the chisel
let chips = null;
function chipping() {
  if (!man.chisel) return; const tip = new Vector3(...man.chisel), m = crew.reduce((a, b) => a.c.distanceTo(tip) < b.c.distanceTo(tip) ? a : b);
  const N = 58, g = new THREE.InstancedBufferGeometry(), sd = Float32Array.from({length: N * 4}, (_, i) => (.5 + (i >> 2) * [.7548777, .5698403, .6180340, .3819660][i & 3]) % 1 + (i >= 176 && (i & 3) === 3 ? 1 : 0)); // the last fourteen are the haze that stays in the air
  g.instanceCount = N;
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, -.5, .5, -.5, .5, .5, -.5, .5]), 2)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('seed', new THREE.InstancedBufferAttribute(sd, 4)); g.boundingSphere = new THREE.Sphere(tip.clone(), 3);
  chips = new THREE.Mesh(g, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.CHIP_VERT, fragmentShader: GL.CHIP_FRAG, side: THREE.DoubleSide, transparent: true, depthWrite: false, uniforms: {...U, uTip: {value: tip}, uBlow: {value: new THREE.Vector2()}}}));
  chips.frustumCulled = false; chips.who = m; scene.add(chips); unmirrored.push(chips);
}
function chip() {
  const u = chips.material.uniforms, z = strokes(chips.who, clock + chips.who.ph); chips.visible = !calm && camera.position.distanceTo(u.uTip.value) < 16; u.uBlow.value.set(Math.min(z.ago, 9), z.n % 97); // the same blows as in act()
}
// Gulls: across a wing, along the body, thickness, and whether it is a wing; in half spans. One in [radius, height, speed, moment, centre x, centre y, half a span]
const GULLS = [[46, 128, 9.5, .13, 4, -8, .66], [58, 141, 10.5, .31, -6, -4, .68], [64, 119, -9.8, .52, 8, 0, .64], [52, 152, 10, .71, 0, 6, .66], [74, 134, -11, .87, -4, -10, .7], [38, 41, 9, .22, -6, -128, .66], [47, 52, -9.6, .64, 10, -118, .67], [90, 96, 11.5, .44, 0, 20, .68], [82, 163, -10.4, .05, 6, 4, .66]];
function gulls() {
  const V = [], I = [], S = [[.05, .13, -.17], [.2, .16, -.15], [.42, .2, -.1], [.62, .13, -.11], [.82, .02, -.14], [.93, -.07, -.16], [1, -.17, -.18]];
  for (const e of [-1, 1]) { const o = V.length / 4; for (const [x, a, b] of S) V.push(e * x, a, .012, 1, e * x, a * .45 + b * .55, .03 * (1.05 - x), 1, e * x, b, 0, 1); for (let i = 0; i < S.length - 1; i++) for (let k = 0; k < 2; k++) { const q = o + i * 3 + k; I.push(q, q + 3, q + 1, q + 1, q + 3, q + 4); } }
  const B = [[.5, .006, .006, -.01], [.44, .022, .024, .0], [.36, .05, .055, .012], [.27, .056, .06, .008], [.1, .088, .085, 0], [-.1, .08, .075, 0], [-.27, .045, .035, .004], [-.33, .06, .012, .006], [-.44, .1, .004, .006]], o = V.length / 4, n = 8; // beak, head, body, tail
  for (const [y, w, h, z] of B) for (let k = 0; k < n; k++) V.push(w * Math.cos(k / n * 2 * Math.PI), y, z + h * Math.sin(k / n * 2 * Math.PI), 0);
  for (let i = 0; i < B.length - 1; i++) for (let k = 0; k < n; k++) { const a = o + i * n + k, b = o + i * n + (k + 1) % n; I.push(a, b, a + n, b, b + n, a + n); }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(V), 4)); g.setIndex(I); g.instanceCount = GULLS.length;
  g.setAttribute('orbit', new THREE.InstancedBufferAttribute(new Float32Array(GULLS.flatMap(q => q.slice(0, 4))), 4)); g.setAttribute('place', new THREE.InstancedBufferAttribute(new Float32Array(GULLS.flatMap(q => q.slice(4))), 3));
  const m = new THREE.Mesh(g, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.BIRD_VERT, fragmentShader: GL.BIRD_FRAG, side: THREE.DoubleSide, uniforms: U})); m.frustumCulled = false; scene.add(m); unmirrored.push(m);
}

// ---------- the lens
// The mason is photographed from a few steps away with an open lens: what lies well behind him, or right before the camera, is a little out of focus.
// So is the city far below the lunch party and the top of the tower. The further away the subject, the less of its surroundings is
let open = null, blurs = !small, iris = -1; // how open it is just now; below nothing: to be set at once
const opening = () => { const v = VIEWS[view]; return blurs && v.open && !fly ? v.open * Math.min(1.5, Math.hypot(v.p[0] - v.t[0], v.p[1] - v.t[1], v.p[2] - v.t[2]) / camera.position.distanceTo(controls.target)) : 0; };
// The focus is where a photographer would put it: on the front of the mascot that stands out most, large and towards the middle of the picture
let sharpAt = 0; const place3 = new Vector3();
function focusOn(usual) {
  let best = 0, at = usual;
  for (const m of crew || []) {
    if (m.gone) continue; // sent home
    const far = place3.copy(m.c).distanceTo(camera.position); if (far > 1.6 * usual) continue;
    place3.project(camera); if (Math.abs(place3.x) > .92 || Math.abs(place3.y) > .9 || place3.z > 1) continue;
    const k = m.s / far * (1 - .45 * Math.hypot(place3.x, place3.y)); if (k > best) { best = k; at = Math.max(far - 2.3 * m.s, .5); }
  }
  return sharpAt = calm || !sharpAt || iris < .05 ? at : 1 / (1 / sharpAt + (1 / at - 1 / sharpAt) * .12);
}
// As long as the view hardly changes, picture is laid on picture, each a fraction of a pixel beside the last one: see REST_FRAG
let laid = 0; const SHIFT = Array.from({length: 16}, (_, i) => [2, 3].map(b => { let f = 1, r = 0; for (let n = i + 1; n; n = Math.floor(n / b)) r += (f /= b) * (n % b); return (r - .5) * .7; })); // evenly spread over most of a pixel
function openLens() {
  const w = Math.round(innerWidth * ratio), h = Math.round(innerHeight * ratio);
  if (!open) {
    const rt = new THREE.WebGLRenderTarget(w, h, {samples: 4, depthTexture: new THREE.DepthTexture(w, h, THREE.UnsignedIntType), minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter});
    const wet = new THREE.WebGLRenderTarget(w, h, {depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter});
    const sheet = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    const pass = (fragmentShader, uniforms) => { const m = new THREE.Mesh(sheet, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.SKY_VERT, fragmentShader, depthTest: false, depthWrite: false, uniforms})), s = new THREE.Scene(); m.frustumCulled = false; return s.add(m); };
    const deep = ['EXT_color_buffer_float', 'EXT_color_buffer_half_float'].some(e => renderer.extensions.has(e)), layer = () => new THREE.WebGLRenderTarget(w, h, {depthBuffer: false, type: deep ? THREE.HalfFloatType : THREE.UnsignedByteType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter});
    const u = {tPicture: {value: rt.texture}, tDepth: {value: rt.depthTexture}, uTurn: {value: 0}, uOpen: {value: new Vector4()}};
    const w2 = {tPicture: u.tPicture, tDepth: u.tDepth, uBack: {value: new Matrix4()}};
    open = {rt, wet, u, back: w2.uBack.value, gather: pass(GL.LENS_FRAG, u), sweep: pass(GL.SWEEP_FRAG, w2), r: {tPicture: {value: null}, tDepth: u.tDepth, tPast: {value: null}, uBack: {value: new Matrix4()}, uAt: {value: new Matrix4()}, uPool: {value: new Vector4()}, uNew: {value: new Vector3()}}, d: {tLaid: {value: null}, uCrisp: {value: new THREE.Vector2()}, tShade: {value: null}, uShade: {value: 0}, uDeep: U.uDeep, uCool: U.uCool}, layers: [layer(), layer()], pv: new Matrix4()};
    const eighth = () => new THREE.WebGLRenderTarget(Math.ceil(w / 8), Math.ceil(h / 8), {depthBuffer: false, format: THREE.RGFormat, type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter});
    open.e = {tFrom: {value: null}, uStep: {value: new Vector4()}}; open.m = {tLaid: open.d.tLaid, uSmall: {value: new THREE.Vector2()}}; open.eighths = deep ? [eighth(), eighth()] : null;
    const halo = () => new THREE.WebGLRenderTarget(Math.ceil(w / 8), Math.ceil(h / 8), {depthBuffer: false, type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter}); open.halos = deep ? [halo(), halo(), halo()] : null; Object.assign(open.d, {tNear: {value: null}, tWide: {value: null}, uSpill: {value: 0}});
    { // how does this graphics card turn opacity into quarters of a pixel? One rounds, another counts full quarters, a third full fifths: see TOSS
      const t = new THREE.WebGLRenderTarget(4, 4, {samples: 4, depthBuffer: false}), s = pass(GL.QUARTERS_FRAG, {}), x = new Uint8Array(64); s.children[0].material.alphaToCoverage = true;
      renderer.setRenderTarget(t); renderer.clear(); renderer.render(s, camera); renderer.readRenderTargetPixels(t, 0, 0, 4, 4, x); renderer.setRenderTarget(null); t.dispose();
      const mean = c => x.reduce((a, v, i) => i % 4 === c ? a + v : a, 0) / 8 / 255; U.uToss.value.set(0, ...(mean(0) > .06 ? [1, .25, -.125] : mean(1) > .9 ? [.8, .2, 0] : [1, .25, 0]));
    }
    open.rest = pass(GL.REST_FRAG, open.r); open.develop = pass(GL.DEVELOP_FRAG, open.d); open.dim = pass(GL.DIM_FRAG, open.m); open.even = pass(GL.EVEN_FRAG, open.e); open.bright = pass(GL.BRIGHT_FRAG, open.m); open.spread = pass(GL.SPREAD_FRAG, open.e);
    if (pond) { const S = pond.shore, X = S.filter((_, i) => !(i & 1)), Y = S.filter((_, i) => i & 1), [a, b, c, d] = [Math.min(...X), Math.max(...X), Math.min(...Y), Math.max(...Y)]; open.r.uPool.value.set((a + b) / 2, (c + d) / 2, 2 / (b - a), 2 / (d - c)); }
    for (let i = 0; i < 9 && gl.getError(); i++); // older complaints are not about this
  }
  if (open.rt.width !== w || open.rt.height !== h) { for (const t of [open.rt, open.wet, ...open.layers]) t.setSize(w, h); for (const t of [...open.eighths || [], ...open.halos || []]) t.setSize(Math.ceil(w / 8), Math.ceil(h / 8)); open.tried = laid = 0; for (let i = 0; i < 9 && gl.getError(); i++); }
  return open;
}

// How bright it is round about every place, for the opening of the shade: see DIM_FRAG
function surroundings({eighths, dim, even, m, e, d}) {
  if (!eighths) return; const [a, b] = eighths, {width: w, height: h} = a, far = h / 100, once = (from, to, z, fit) => { e.tFrom.value = from.texture; e.uStep.value.set(1 / w, 1 / h, z, fit); renderer.setRenderTarget(to); renderer.render(even, camera); };
  m.uSmall.value.set(1 / w, 1 / h); renderer.setRenderTarget(a); renderer.render(dim, camera);
  once(a, b, far, 0); once(b, a, -far, 1); once(a, b, far, 0); once(b, a, -far, 0); d.tShade.value = a.texture; d.uShade.value = 1;
}

// The light that strays from a bright sky over the edges in front of it: see BRIGHT_FRAG
const SPILL = 1;
function stray({halos, bright, spread, m, e, d}) {
  if (!halos || !SPILL) return; const [a, b, c] = halos, {width: w, height: h} = a, once = (from, to, z) => { e.tFrom.value = from.texture; e.uStep.value.set(1 / w, 1 / h, z, 0); renderer.setRenderTarget(to); renderer.render(spread, camera); };
  m.uSmall.value.set(1 / w, 1 / h); renderer.setRenderTarget(a); renderer.render(bright, camera);
  once(a, b, .4 * h / 200); once(b, c, -.4 * h / 200); once(c, b, h / 90); once(b, a, -h / 90); once(a, b, h / 90); once(b, a, -h / 90); d.tNear.value = c.texture; d.tWide.value = a.texture; d.uSpill.value = SPILL;
}

// ---------- build
// has the graphics card's programs built side by side instead of one after another, where the browser can
const prepare = async o => { if (gl.getExtension('KHR_parallel_shader_compile')) await renderer.compileAsync(o, camera, scene).catch(() => {}); };
let stale = true, order = [];
async function start() {
  man = await json('scene.json'); VIEWS = Object.fromEntries(man.views.map(v => [v.id, v])); buttons();
  view = VIEWS[location.hash.slice(1)] ? location.hash.slice(1) : 'plaza'; U.uClear.value = view === 'city' ? .55 : 0;
  const F = Object.keys(man.files); total = F.reduce((s, f) => s + man.files[f], 0);
  const [files, sky, side, top, fur, leaves] = await Promise.all([Promise.all(F.map(f => json(f, true))), image('sky.jpg', small ? 4096 : 9999), image('trees-side.webp', small ? 2048 : 9999), image('trees-top.webp'), image('plush.webp'), image('leaves.webp')]);
  leaves.wrapS = leaves.wrapT = THREE.RepeatWrapping;
  say('Setting the last stones'); await new Promise(r => setTimeout(r, 30));
  U.uSH.value = man.sh.map(c => new Vector3(...c)); U.uSun.value.set(...man.sun); U.uSunE.value.set(...man.sunE); U.uBeta.value = man.beta; U.uExp.value = man.exp;
  // far haze scatters sunlight forward: towards the sun it is two times as bright as elsewhere, and warmer
  const sunward = (c, i) => { const t = ((i + .5) / man.rim.length - Math.atan2(man.sun[1], man.sun[0]) / 6.2831853 + 2.5) % 1 - .5, g = Math.exp(-((t * 360 / 30) ** 2)); return [c[0] * (1 + 1.25 * g), c[1] * (1 + 1.12 * g), c[2] * (1 + .85 * g)]; };
  const air = new Float32Array(man.air.length * 8); [...man.air, ...man.rim.map(sunward)].forEach((c, i) => air.set([...c, 1], i * 4)); // the haze close by, and what the distance fades into
  const at = U.tAir.value = new THREE.DataTexture(air, man.air.length, 2, THREE.RGBAFormat, THREE.FloatType); at.wrapS = THREE.RepeatWrapping; at.magFilter = at.minFilter = renderer.extensions.has('OES_texture_float_linear') ? THREE.LinearFilter : THREE.NearestFilter; at.needsUpdate = true;
  const l3 = bytes(man.lut), l4 = new Uint8Array(33 ** 3 * 4); for (let i = 0; i < 33 ** 3; i++) { l4.set(l3.subarray(i * 3, i * 3 + 3), i * 4); l4[i * 4 + 3] = 255; }
  const lt = U.tTone.value = new THREE.Data3DTexture(l4, 33, 33, 33); lt.magFilter = lt.minFilter = THREE.LinearFilter; lt.needsUpdate = true;
  crew = man.crew.map((m, i) => { const W = mul(T(...m.p), RZ(m.yaw), new Matrix4().makeScale(m.s, m.s, m.s)), Wi = W.clone().invert(); return {...m, W, id: i, ph: i * .618 % 1 * 9 + i * 1.37, joy: -9, inv: parts(m, REST(m)).map(A => A.invert().multiply(Wi)), c: new Vector3(m.p[0], m.p[1], m.p[2] + 4 * m.s)}; });
  boneData = new Float32Array(256 * 3 * 4 * (Math.ceil((4 + crew.length * 8) / 256) + 1)); for (let i = 0; i < boneData.length / 12; i++) setBone(i, tmp.identity());
  crew.forEach((m, i) => { corner.set(-1.5, 0, 0).transformDirection(m.W).multiplyScalar(1.5 * m.s); boneData.set([0, ...corner.toArray()], boneData.length - 3072 + i * 4); }); // last row: the eyelids
  U.tBone.value = new THREE.DataTexture(boneData, 768, boneData.length / 3072, THREE.RGBAFormat, THREE.FloatType); U.tBone.value.needsUpdate = true;
  // how every part of a mascot is turned and where it is, so that its plush lies the right way round: rotation; origin and size
  const turn = new Float32Array(512 * 4 * Math.ceil((4 + crew.length * 8) / 256)), q = new THREE.Quaternion(), at0 = new Vector3(), size0 = new Vector3();
  crew.forEach((m, i) => m.inv.forEach((v, k) => { tmp.copy(v).invert().decompose(at0, q, size0); turn.set([...q.toArray(), at0.x + i * .37 % 1, at0.y + i * .59 % 1, at0.z + i * .83 % 1, m.s], (4 + i * 8 + k) * 8); }));
  U.tTurn.value = new THREE.DataTexture(turn, 512, turn.length / 2048, THREE.RGBAFormat, THREE.FloatType); U.tTurn.value.needsUpdate = true; U.tPlush.value = plushSample(fur.image);
  const sizes = man.crew.map(m => m.s);
  F.forEach((f, i) => {
    for (const r of files[i]) {
      if (r.k === 'pond') { water(r); continue; }
      if (f !== 'blocks.json') { const c = f.startsWith('crew'), g = unpack(r, c, sizes), o = solid(c ? g : rounded(g, r.s), c ? 'crew' : 'stone', r); if (r.w) { o.material = o.wet = BARS; o.thick = Math.max(...bytes(r.w)) * .0008; o.size = Math.hypot(...r.s) / 2 + 2; o.mid = new Vector3(...r.lo).addScaledVector(new Vector3(...r.s), .5); bars.push(o); } else if (c) plush(o); else if (f === 'folk.json') street.push(o); continue; }
      const g = unpack(r), ig = new THREE.InstancedBufferGeometry(), n = man.blocks.filter(b => b[0] === r.k).length || 1; ig.index = g.index; Object.assign(ig.attributes, g.attributes);
      const a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); a.setUsage(THREE.DynamicDrawUsage); ig.setAttribute('inst', a); const o = blocks[r.k] = solid(ig, 'blocks', r); o.inst = a; o.frustumCulled = false;
    }
  });
  const H = Math.PI / 2, mod4 = t => ((Math.round(t) % 4) + 4) % 4;
  blockList = man.blocks.filter(b => blocks[b[0]]).map(([k, x, y, t]) => ({k, x, y, a: t * H, bit: mod4(t)}));
  let s = 11; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  const shade = bytes(man.shade), lit = man.lit ? bytes(man.lit) : []; // sunlight reaching each tree; and by the pond, where the photographs leave out the shadow of the houses behind the viewer
  // portraits of the trees round the plaza: taken from the front, and from either side
  const from = man.cutout ? [man.cutout, ...(man.asides || [])] : [], has = n => has.of.get(n) || 0; has.of = new Map(); from.forEach((d, i) => { for (const n of d.seen) has.of.set(n, has(n) | 1 << i); });
  const twin = new Set(), stands = new Map(); // some trees are listed twice; the second one stays away, unless a photograph has given it leaves of its own
  man.trees.forEach(([type, x, y], n) => { const k = type + ' ' + Math.round(x / 1.5) + ' ' + Math.round(y / 1.5), o = stands.get(k); if (o === undefined) stands.set(k, n); else if (Math.hypot(x - man.trees[o][1], y - man.trees[o][2]) < .4) { if (!has(n)) twin.add(n); else if (!has(o)) { twin.add(o); stands.set(k, n); } } });
  const tree = (type, x, y, z, sc, street) => {
    const n = treeList.length, turn = Math.floor(rnd() * 3) - 1 + 10 * has(n), own = .80 + .24 * rnd(), bright = v => own * (.42 + .58 * v / 255), dim = bright(shade[n]);
    treeList.push({x, y, r: man.treeSize[type][0] * sc, street, i: [x, y, z, sc], k: [type, turn, dim, rnd()], dim, sun: lit[n] > shade[n] + 8 ? bright(lit[n]) : 0});
  };
  man.trees.forEach(([type, x, y, z, sc], n) => tree(type, x, y, z, twin.has(n) ? 0 : sc, false));
  const plant = (b, list, z) => { for (const [x, y, h] of list || []) { const c = Math.cos(b.a), q = Math.sin(b.a), ty = rnd() < .5 ? 0 : 1; tree(ty, b.x + x * c - y * q, b.y + x * q + y * c, z, h / man.treeSize[ty][1], true); } };
  for (const b of blockList) if (b.k[0] === 'M') plant(b, man.streetTrees[b.k], 0);
  for (const b of blockList) plant(b, man.gardens[b.k], 3.7); // the gardens in the middle of the blocks, above the ground floors
  for (const [type, x, y, z, sc] of man.grove || []) tree(type, x, y, z, sc, true); // along the pavement behind the church
  for (const t of [side, top]) { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; }
  const tg = new THREE.InstancedBufferGeometry(); tg.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, -.5, .5, -.5, .5, .5, -.5, .5]), 2)); tg.setIndex([0, 1, 2, 0, 2, 3]);
  const ti = new THREE.InstancedBufferAttribute(new Float32Array(treeList.length * 4), 4), tk = new THREE.InstancedBufferAttribute(new Float32Array(treeList.length * 4), 4); tg.setAttribute('inst', ti); tg.setAttribute('kind', tk); tg.boundingSphere = new THREE.Sphere(new Vector3(), 1e6);
  const tm = new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.TREE_VERT, fragmentShader: GL.TREE_FRAG, side: THREE.DoubleSide, alphaToCoverage: true, uniforms: {...U, tSide: {value: side}, tLeaf: {value: leaves}, tTop: {value: top}, uSize: {value: man.treeSize.map(q => new THREE.Vector2(...q))}, uEye, uCut}});
  trees = new THREE.Mesh(tg, tm); trees.frustumCulled = false; trees.inst = ti; trees.sort = tk; scene.add(trees);
  const fg = new THREE.InstancedBufferGeometry(); for (const k of ['position', 'inst', 'kind']) fg.setAttribute(k, tg.attributes[k]); fg.setIndex(tg.index); fg.boundingSphere = tg.boundingSphere;
  feet = new THREE.Mesh(fg, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.FOOT_VERT, fragmentShader: GL.FOOT_FRAG, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8, uniforms: {...U, uSize: tm.uniforms.uSize}})); feet.frustumCulled = false; scene.add(feet); unmirrored.push(feet);
  const nearest = t => { t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; }, none = () => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; };
  const upright = async (at, d, wide, c, w, cw, ww, sides = []) => { // one upright card for each tree of a portrait; sides: more sharp pictures from the same place, to the left and to the right
    const pic = [0, 1].flatMap(i => sides[i] ? [sides[i].c, sides[i].w] : [none(), none()]); for (const t of [c, w, cw, ww, ...pic]) t.colorSpace = THREE.NoColorSpace; for (const t of [w, ww, pic[1], pic[3]]) nearest(t); for (const t of [c, cw, pic[0], pic[2]]) t.anisotropy = 4;
    const frame = v => v ? new Vector4(v.x[0], 1 / (v.x[1] - v.x[0]), v.y[0], 1 / (v.y[1] - v.y[0])) : new Vector4(0, 0, 0, 0);
    const g = new THREE.InstancedBufferGeometry(), S = d.seen, a = new Float32Array(S.length * 4), b = new Float32Array(S.length * 4); g.setAttribute('position', tg.attributes.position); g.setIndex(tg.index); g.boundingSphere = tg.boundingSphere;
    S.forEach((i, n) => { const t = treeList[i]; a.set(t.i, n * 4); b.set([t.k[0], n + 1, t.sun || t.dim, has(i)], n * 4); }); g.setAttribute('inst', new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute('which', new THREE.InstancedBufferAttribute(b, 4)); g.instanceCount = S.length;
    uEye.value[at].set(...d.p);
    const m = new THREE.Mesh(g, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.CARD_VERT, fragmentShader: GL.CARD_FRAG, side: THREE.DoubleSide, alphaToCoverage: true, uniforms: {tCut: {value: c}, tWhich: {value: w}, tSide: {value: side}, tLeaf: {value: leaves}, tWide: {value: cw}, tWideWhich: {value: ww}, tLeft: {value: pic[0]}, tLeftWhich: {value: pic[1]}, tRight: {value: pic[2]}, tRightWhich: {value: pic[3]}, uWide: {value: [wide, sides[0], sides[1]].map(frame)}, uAxis: {value: [d.wide, sides[0], sides[1]].map(v => new THREE.Vector2(...(v ? v.f : [1, 0])))}, uSpan: {value: d.lon ? new Vector4(d.lon[0], d.lon[1] - d.lon[0], d.lat[0], d.lat[1] - d.lat[0]) : new Vector4(-9, 1, -9, 1)}, uMine: {value: at}, uEye, uCut, uToss: U.uToss, uBreeze: U.uBreeze, uSize: tm.uniforms.uSize, uGain: U.uGain, uSeed: U.uSeed, uOpen: U.uOpen, uGlare: U.uGlare, uLens: U.uLens, uEdge: U.uEdge, uClip: U.uClip}}));
    m.frustumCulled = false; await prepare(m); scene.add(m); unmirrored.push(m); uCut.value = uCut.value.map((v, i) => i === at ? 1 : v); stale = true;
  };
  const middle = (c, w, wide) => { // more than this phones never show of a panorama: the far sides, and the ground at the photographer's feet
    const W = c.image.width, H = c.image.height, from = Math.round(W * .5 - W * .4 / wide.x[1]), n = W - 2 * from, h = Math.min(H, Math.round(H * (wide.y[1] + .4) / (wide.y[1] - wide.y[0])));
    if (from > 0) { for (const t of [c, w]) crop(t, from, n, h); wide.x = wide.x.map(v => v * n / W); wide.y = [wide.y[1] - (wide.y[1] - wide.y[0]) * h / H, wide.y[1]]; }
  };
  if (from.length) cards = async () => { // the portrait from the front has a panorama for what lies beyond the sharp picture
    const d = man.cutout, wide = {x: [...d.wide.x], y: d.wide.y}, [c, w, cw, ww] = await Promise.all([image('trees-plaza.webp', small ? 1536 : 9999), image('trees-plaza-which.png'), image('trees-wide.webp'), image('trees-wide-which.png')]);
    if (small) middle(cw, ww, wide);
    const sides = small ? [] : await Promise.all((d.sides || []).map(async v => { const [c, w] = await Promise.all([image(v.file + '.webp'), image(v.file + '-which.png')]); return {...v, c, w}; }));
    await upright(0, d, wide, c, w, cw, ww, sides);
  };
  asides = from.slice(1).map((d, i) => async () => {
    const wide = {...d.wide}, [cw, ww] = await Promise.all([image(d.file + '.webp'), image(d.file + '-which.png')]);
    if (small) middle(cw, ww, wide); ww.format = THREE.RedFormat; // fewer than 256 trees: one byte is enough for their numbers
    await upright(i + 1, d, wide, none(), none(), cw, ww);
  });
  // patches of lawn in a square that travels ahead of the viewer; the page works without them
    const lay = async () => {
      const W = man.lawn, near = small ? 1100 : 3000, N = near + (small ? 700 : 2400), field = small ? 14 : 24, gg = new THREE.InstancedBufferGeometry(), sd = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) sd.set([(.5 + i * .7548776662) % 1, (.5 + i * .5698402910) % 1, (i * .618034) % 1], i * 3);
    gg.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); gg.setIndex([0, 1, 2, 0, 2, 3]); gg.setAttribute('seed', new THREE.InstancedBufferAttribute(sd, 3)); gg.instanceCount = N;
    const [gt, lm] = await Promise.all([image('lawn.webp'), image('lawn-map.png')]); for (const t of [gt, lm]) t.colorSpace = THREE.NoColorSpace; gt.anisotropy = 4; lm.generateMipmaps = false; lm.minFilter = THREE.LinearFilter;
    lawn = new THREE.Mesh(gg, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.GRASS_VERT, fragmentShader: GL.GRASS_FRAG, side: THREE.DoubleSide, transparent: true, depthWrite: false, uniforms: {...U, tGrass: {value: gt}, tLawn: {value: lm}, uLawn: {value: new Vector4(W.x[0], W.y[0], W.x[1] - W.x[0], W.y[1] - W.y[0])}, uField: {value: new Vector3(field, small ? 7 : 9, near)}, uPatch: {value: W.patch.map(q => new THREE.Vector2(...q))}, uGrass: {value: new Vector3(...W.mean)}}}));
    lawn.frustumCulled = false; lawn.near = q => q.z < 9 && q.x > W.x[0] - field && q.x < W.x[1] + field && q.y > W.y[0] - field && q.y < W.y[1] + field; scene.add(lawn); unmirrored.push(lawn);
  };
  await lay().catch(e => console.warn('no lawn', e.message || e.type));
  if (man.cast) await image('cast.png').then(t => { t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; U.tShade.value = t; U.uShade.value.set(...man.cast); }).catch(e => console.warn('no shadow map', e.message || e.type));
  sky.colorSpace = THREE.NoColorSpace; sky.wrapS = THREE.RepeatWrapping; sky.generateMipmaps = false; sky.minFilter = THREE.LinearFilter; scene.add(skyMesh(sky)); sunDiscs(); chipping(); gulls();
  bare(); const built = prepare(scene); // while the first photographs arrive

  say('Hanging the photographs'); order = queue(); for (const n of order.slice(0, 2)) await hang(n); if (cards && view === 'plaza') { await cards().catch(plain); cards = null; }
  await built; size(); go(view, true); moveCrew(calm ? 0 : .001); frame(0);
  $('load').hidden = true; $('poster').classList.add('off'); self.ready = true;
  for (;;) {
    order = queue(); while (order.length && Object.keys(plates).length >= ROOM) { const out = Object.values(plates).filter(p => p.t).sort((a, b) => rank(b.name) - rank(a.name))[0]; if (!out || rank(out.name) <= rank(order[0])) order = []; else out.free(); }
    if (ground && !soon()) { const f = ground; ground = null; await f().catch(e => console.warn('no ground', e.message || e.type)); } // once the photographs of this place hang
    if (shore && !ground && (view === 'plaza' || !order.length)) { const f = shore; shore = null; await f().catch(e => console.warn('no shore', e.message || e.type)); }
    if (panes && !ground && (view === 'city' || view === 'crown' || !order.length)) { const f = panes; panes = null; await f().catch(e => console.warn('plain windows', e.message || e.type)); }
    if (yards && !ground && (view === 'city' || view === 'crown' || !order.length)) { const f = yards; yards = null; await f().catch(e => console.warn('no roofs', e.message || e.type)); }
    if (roads && !ground && (view === 'city' || view === 'crown' || !order.length)) { const f = roads; roads = null; await f().catch(e => console.warn('no traffic', e.message || e.type)); }
    if (folks && !ground && (view !== 'mason' || !order.length)) { const f = folks; folks = null; await f().catch(e => console.warn('nobody on foot', e.message || e.type)); }
    if (floor && (view === 'mason' || !order.length)) { const f = floor; floor = null; await f().catch(e => console.warn('no floor', e.message || e.type)); }
    if (cards && !order.length) { const c = cards; cards = null; await c().catch(plain); }
    if (asides.length && view === 'plaza' && !order.length) await asides.shift()().catch(plain);
    const above = soon() ? null : cloudy(); if (above) await cloud(above[1]); // before the photographs of the other places
    self.done = !order.length && !cloudy() && !(asides.length && view === 'plaza');
    if (order.length) await hang(order[0]);
    await new Promise(r => setTimeout(r, order.length || above ? 60 : 500));
  }
}
// park, streets and square from straight above, put together from all photographs: their light without the haze, and in alpha how well it is known
const plain = e => console.warn('no portraits of the trees', e.message || e.type); // the general pictures of the trees do as well
let ground = async () => { const t = await image('ground.webp', small ? 1024 : 9999); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 8; U.tGround.value = t; U.uGround.value.set(...man.ground); stale = true; };
// roofs, courtyards and streets in the middle of the city, from straight above as well: alpha tells how high each of them lies
// the panes of the cross mirror the city and the sky as seen from where the viewer is
let panes = async () => {
  if (!man.panes) return; const [n, a, b] = man.panes, t = await image('around.webp', small ? 2048 : 9999), d = new Int16Array(bytes(a).buffer), p = new Float32Array(n * 3), q = new Float32Array(n * 3), o = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) { p[i * 3 + k] = d[i * 10 + k] / 1000 + (k === 2 ? 160 : 0); q[i * 3 + k] = d[i * 10 + 3 + k] / 32000; } for (let k = 0; k < 4; k++) o[i * 4 + k] = d[i * 10 + 6 + k] / 32000; }
  t.colorSpace = THREE.NoColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8;
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('turned', new THREE.BufferAttribute(q, 3)); g.setAttribute('open', new THREE.BufferAttribute(o, 4)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bytes(b).buffer), 1));
  const m = new THREE.Mesh(g, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.PANE_VERT, fragmentShader: GL.PANE_FRAG, side: THREE.DoubleSide, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -6, uniforms: {...U, tSky: {value: skyMesh.of}, tAround: {value: t}}}));
  m.matrixAutoUpdate = false; scene.add(m); unmirrored.push(m); stale = true;
};
let yards = async () => { if (!man.city) return; const t = await image('city.webp', small ? 1024 : 9999); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; U.tYard.value = t; U.uYard.value.set(...man.city); stale = true; };
// the bare ground of the building site, for what the mascots and their blocks hide in every other photograph
let floor = async () => {
  const t = await picture('floor.webp'), i = t.image, n = i.width, more = i.height - n - 576;
  if (small || i.height > renderer.capabilities.maxTextureSize) { // the ground at half its size, the two samples of gravel below it as they are
    const c = document.createElement('canvas'), h = n >> 1, m = more >> 1, x = c.getContext('2d'); c.width = h; c.height = h + m + 576;
    x.drawImage(i, 0, 0, n, n + more, 0, 0, h, h + m); x.drawImage(i, 0, n + more, h, 576, 0, h + m, h, 576);
    t.image = c; t.onUpdate = () => { c.width = c.height = 0; t.onUpdate = null; };
  }
  t.colorSpace = THREE.NoColorSpace; t.anisotropy = 8; lie.site = t; lie.near = more > 1 && man.near; lie.now = null; stale = true;
};
// the trodden places at the water's edge from straight above. No viewer sees them and the building site from nearby at once, so the two sheets take turns in one place
let shore = async () => { if (!man.shore) return; const t = await image('shore.webp', small ? 1350 : 9999); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 8; lie.shore = t; lie.now = null; stale = true; };
const lie = {site: null, shore: null, near: null, now: null};
function lay() {
  const k = camera.position.y < -122 && lie.shore ? 'shore' : lie.site ? 'site' : null; if (k === lie.now) return; lie.now = k; U.tFloor.value = k && lie[k];
  if (k === 'site') U.uFloor.value.set(...man.floor); else U.uFloor.value.set(1e9, 1e9, 1, 1);
  if (k === 'site' && lie.near) U.uNear.value.set(...lie.near); else U.uNear.value.set(0, 0, 0, 0);
  U.uShore.value.forEach((v, i) => k === 'shore' ? v.set(...man.shore.slice(i * 4, i * 4 + 4), 0, 0) : v.set(0, 0, 0, 0));
}
// The traffic: every street has two lanes, people keep right, and the lights are set so that the groups of cars of both directions pass the crossings in turn. Nobody ever has to stop,
// so where each of them is follows from the time alone
let traffic = null, roads = async () => {
  const J = await json('traffic.json'), g = new THREE.Group(), kinds = J.models.map(pair => pair.map((m, far) => {
    const n = m.n, v = new Uint16Array(bytes(m.v).buffer), b = bytes(m.m), p = new Uint16Array(n * 4), q = bytes(m.q), nor = new Int8Array(n * 4), G = new THREE.InstancedBufferGeometry();
    for (let i = 0; i < n; i++) { p.set([v[i * 3], v[i * 3 + 1], v[i * 3 + 2], b[i]], i * 4); nor.set([q[i * 3] << 24 >> 24, q[i * 3 + 1] << 24 >> 24, q[i * 3 + 2] << 24 >> 24], i * 4); }
    G.setAttribute('position', new THREE.BufferAttribute(p, 4, true)); G.setAttribute('nrm', new THREE.BufferAttribute(nor, 4, true)); G.setAttribute('tint', new THREE.BufferAttribute(bytes(m.c), 4, true)); G.setIndex(new THREE.BufferAttribute(new Uint16Array(bytes(m.i).buffer), 1));
    const o = new THREE.Mesh(G, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.CAR_VERT, fragmentShader: GL.CAR_FRAG, uniforms: {...U, uLow: {value: new Vector3(...m.lo)}, uSize: {value: new Vector3(...m.s)}, uAxle: {value: new Vector3(...m.ax, m.rw || 1)}}}));
    o.room = far ? 240 : 110; o.all = m; return o;
  }));
  const flows = (o, names, room) => { o.lists = names.map(([k, w]) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(room * w), w); a.setUsage(THREE.DynamicDrawUsage); o.geometry.setAttribute(k, a); return a; }); o.room = room; o.n = 0; o.frustumCulled = false; o.visible = false; o.geometry.boundingSphere = new THREE.Sphere(new Vector3(), 1e6); g.add(o); return o; };
  for (const pair of kinds) for (const o of pair) flows(o, [['at', 4], ['how', 4], ['more', 4]], o.room);
  const sq = new THREE.InstancedBufferGeometry(); sq.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 1, -1, 1, 1, -1, 1]), 2)); sq.setIndex([0, 1, 2, 0, 2, 3]);
  const under = flows(new THREE.Mesh(sq, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.UNDER_VERT, fragmentShader: GL.UNDER_FRAG, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8, uniforms: {...U}})), [['at', 4], ['box', 4], ['lit', 2]], 1200);
  const row = (v, k) => v && [...v].map(c => (c === ']' ? 52 : c.charCodeAt(0) - 40) / 50 * k), lanes = J.lanes.map(([axis, at, d, sky, sun, up]) => ({ns: axis === 'x', at, d, sky: row(sky, 1), sun: row(sun, 1), up: row(up, .5)}));
  const own = k => k === 'taxi' || k === 'bus' || k.startsWith('scoot'), cars = J.cars.map(([n, s, o, k, c], i) => ({l: lanes[n], s, o, k: kinds[k], c: own(J.kinds[k]) ? [1, 1, 1] : J.paint[c], u: i * .618 % 1, r: kinds[k][0].all.half + .3}));
  const F = new THREE.Frustum(), R = J.reach, put = (o, ...v) => { if (o.n >= o.room) return; o.lists.forEach((a, i) => a.array.set(v[i], o.n * a.itemSize)); o.n++; };
  g.move = t => {
    const c = camera.position, P = F.setFromProjectionMatrix(pv).planes, step = U.uFoc.value * 4.5 / 30, sharp = step * (small ? 1.25 : 2), most = small ? 700 : 1e9, all = [under, ...kinds.flat()]; for (const o of all) o.n = 0;
    for (const m of cars) {
      const l = m.l, on = J.v * t + 1.3 * Math.sin(t * .11 + m.u * 40); let s = (m.s + l.d * on + R) % (2 * R); if (s < 0) s += 2 * R; s -= R;
      const w = l.at + m.o + .1 * Math.sin(t * .35 + m.u * 90), x = l.ns ? w : s, y = l.ns ? s : w, far = Math.hypot(x - c.x, y - c.y, c.z); if (far > most) continue;
      let out = false; for (let i = 0; i < 5 && !out; i++) { const p = P[i]; out = p.normal.x * x + p.normal.y * y + p.normal.z * 1.2 + p.constant < -m.r; } if (out) continue;
      const q = (s + R) / J.step, i = Math.min(Math.floor(q), l.sky.length - 2), f = q - i, sky = l.sky[i] * (1 - f) + l.sky[i + 1] * f, sun = l.sun[i] * (1 - f) + l.sun[i + 1] * f, z = l.up ? l.up[i] * (1 - f) + l.up[i + 1] * f : 0, size = Math.min(1, (R - Math.abs(s)) / 12), o = m.k[far < sharp ? 0 : 1], a = l.ns ? [x, y, 0, l.d] : [x, y, l.d, 0];
      put(o, a, [...m.c, sky], [sun, on % (o.all.rw * 2 * Math.PI || 1), size, z]); const fade = far / step; if (fade < 4) { const k = size * Math.min(1, 4 - fade); put(under, a, [o.all.half, o.all.wide, .88 * k, z], [sun * k, o.all.lo[2] + o.all.s[2]]); }
    }
    for (const o of all) { o.visible = o.n > 0; o.geometry.instanceCount = o.n; if (o.n) for (const a of o.lists) { a.clearUpdateRanges(); a.addUpdateRange(0, o.n * a.itemSize); a.needsUpdate = true; } }
  };
  g.cars = cars; g.move(clock); await prepare(g); scene.add(g); unmirrored.push(g); traffic = g; stale = true;
};
// People on foot: round the house blocks, along the path round the pond and back. Everybody in a lane walks at the same speed, a lane bends round whoever stands in it, and how far somebody
// has walked says which foot is where, so this follows from the time alone as well
let crowd = null, folks = async () => {
  const [J, lit] = await Promise.all([json('people.json'), image('feet.webp')]), g = new THREE.Group(), whole = {...U, uStep: {value: J.steps.map(v => new Vector3(...v))}, uWay: {value: J.styles.map(v => new Vector3(...v))}, tFeet: {value: lit}, uFeet: {value: new THREE.Vector4(...J.feet)}};
  lit.colorSpace = THREE.NoColorSpace; lit.generateMipmaps = false; lit.minFilter = THREE.LinearFilter;
  const list = (o, names, room) => { o.lists = names.map(k => { const a = new THREE.InstancedBufferAttribute(new Float32Array(room * 4), 4); a.setUsage(THREE.DynamicDrawUsage); o.geometry.setAttribute(k, a); return a; }); o.room = room; o.n = 0; o.frustumCulled = false; o.visible = false; o.geometry.boundingSphere = new THREE.Sphere(new Vector3(), 1e6); g.add(o); return o; };
  const four = v => Array.from({length: v.length / 4}, (_, i) => new THREE.Vector4(...v.slice(i * 4, i * 4 + 4)));
  const figures = J.figures.map(m => {
    const own = {uLimb: {value: four(m.j)}, uAcross: {value: four(m.x)}, uBody: {value: new THREE.Vector2(m.k, m.g)}};
    return {...m, own, near: m.lods.map(l => {
      const G = new THREE.InstancedBufferGeometry(), put = (k, a) => G.setAttribute(k, new THREE.BufferAttribute(a, 4, true));
      put('position', new Uint16Array(bytes(l.v).buffer)); put('nrm', new Int8Array(bytes(l.q).buffer)); put('tint', bytes(l.c)); put('bend', bytes(l.w)); G.setIndex(new THREE.BufferAttribute(new Uint16Array(bytes(l.i).buffer), 1));
      return list(new THREE.Mesh(G, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.WALK_VERT, fragmentShader: GL.WALK_FRAG, side: THREE.DoubleSide, uniforms: {...whole, ...own, uLow: {value: new Vector3(...l.lo)}, uSize: {value: new Vector3(...l.s)}}})), ['at', 'how', 'top', 'low'], 90);
    })};
  });
  const shade = figures.map(m => { // the shadow of each kind of figure needs its own joints
    const q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 1, -1, 1, 1, -1, 1]), 2)); q.setIndex([0, 1, 2, 0, 2, 3]);
    const o = list(new THREE.Mesh(q, new THREE.RawShaderMaterial({glslVersion: THREE.GLSL3, vertexShader: GL.SHADE_VERT, fragmentShader: GL.SHADE_FRAG, side: THREE.DoubleSide, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8,
      blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, uniforms: {...whole, ...m.own}})), ['at', 'how', 'top'], 90); unmirrored.push(o); return o;
  });
  const rounds = J.rounds.map(r => r.lanes.map((b, k) => {
    const p = new Int16Array(bytes(b).buffer), n = p.length / 2, x = new Float32Array(n + 3), y = new Float32Array(n + 3), l = new Float32Array(n + 1), sky = bytes(r.sky[k]); // the first point comes last, and comes first, once more
    for (let i = 0; i < n + 3; i++) { const j = (i + n - 1) % n; x[i] = r.c[0] + p[j * 2] / 200; y[i] = r.c[1] + p[j * 2 + 1] / 200; }
    for (let i = 0; i < n; i++) l[i + 1] = l[i] + Math.hypot(x[i + 2] - x[i + 1], y[i + 2] - y[i + 1]);
    return {x, y, l, n, sky, z: r.z, dir: r.dir[k], v: r.v[k], long: l[n]};
  }));
  const all = J.people.map(([r, k, u, f, top, low, size], i) => { const L = rounds[r][k], m = figures[f], way = L.v < 1.12 || m.child ? 1 : 0, laps = Math.round(L.long / (J.styles[way][0] * m.g * size)); return {L, u, m, shade: shade[f], way, size, laps, at: i * .618 % 1, top: J.tops[top], low: J.legs[low]}; });
  const F = new THREE.Frustum(), most = small ? 130 : 1e9, put = (o, ...v) => { if (o.n >= o.room) return; for (let i = 0; i < v.length; i++) o.lists[i].array.set(v[i], o.n * 4); o.n++; }, every = [...shade, ...figures.flatMap(m => m.near)];
  g.move = t => {
    const c = camera.position, P = F.setFromProjectionMatrix(pv).planes, foc = U.uFoc.value * 1.75; for (const o of every) o.n = 0;
    for (const w of all) {
      const L = w.L; let u = w.u + L.dir * L.v * t / L.long; u -= Math.floor(u); const e = Math.min(u * L.n, L.n - 1e-4), i = Math.floor(e), f = e - i, X = L.x, Y = L.y, far = Math.hypot(X[i + 1] - c.x, Y[i + 1] - c.y, c.z); if (far > most) continue;
      let out = 1e9; for (let k = 0; k < 5; k++) { const p = P[k]; out = Math.min(out, p.normal.x * X[i + 1] + p.normal.y * Y[i + 1] + p.normal.z + p.constant); } if (out < -7) continue;
      const a0 = X[i], a1 = X[i + 1], a2 = X[i + 2], a3 = X[i + 3], b0 = Y[i], b1 = Y[i + 1], b2 = Y[i + 2], b3 = Y[i + 3], f2 = f * f, f3 = f2 * f; // a smooth line through the points
      const x = .5 * (2 * a1 + (a2 - a0) * f + (2 * a0 - 5 * a1 + 4 * a2 - a3) * f2 + (3 * a1 - a0 - 3 * a2 + a3) * f3), y = .5 * (2 * b1 + (b2 - b0) * f + (2 * b0 - 5 * b1 + 4 * b2 - b3) * f2 + (3 * b1 - b0 - 3 * b2 + b3) * f3);
      let dx = (a2 - a0) * (1 - f) + (a3 - a1) * f, dy = (b2 - b0) * (1 - f) + (b3 - b1) * f; const d = L.dir / Math.hypot(dx, dy); dx *= d; dy *= d;
      const been = L.l[i] + (L.l[i + 1] - L.l[i]) * f, phase = (w.at + w.laps * (L.dir > 0 ? been : L.long - been) / L.long) % 1, sky = L.sky[Math.min(i >> 2, L.sky.length - 1)] / 255, at = [x, y, dx, dy], how = [phase, w.way, w.size, L.z], top = [...w.top, sky], px = foc / far;
      if (out > -1.3) put(w.m.near[px > (small ? 60 : 44) ? 0 : px > 13 ? 1 : 2], at, how, top, [...w.low, 0]); if (px > 7) put(w.shade, at, how, top);
    }
    for (const o of every) { o.visible = o.n > 0; o.geometry.instanceCount = o.n; if (o.n) for (const a of o.lists) { a.clearUpdateRanges(); a.addUpdateRange(0, o.n * 4); a.needsUpdate = true; } }
  };
  if (small) unmirrored.push(g); g.all = all; g.move(clock); await prepare(g); scene.add(g); crowd = g; stale = true;
};
// photographs around the current view first, then the main one of every other view, then (not on phones) the rest, as long as there is room
const ROOM = small ? 16 : 22;
// Screens held upright show more above and below than the wide photographs do: for them every place has an upright one from the same spot,
// and more of them from either side or all the way round. These come first there; then those from above and of the ground alone, and the wide ones last
// (on phones not at all, where one can walk all the way round: the upright ones do, and memory is short)
// Very sharp screens get finer main photographs, from the very same spots, in place of the usual ones
const tall = () => innerWidth < innerHeight, fine = v => !small && innerWidth * Math.min(devicePixelRatio, 2) > 2500 && man.plates[v.plate + 'X'], main = v => tall() && man.plates[v.tall] ? v.tall : fine(v) ? v.plate + 'X' : v.plate;
const uprights = v => tall() && v.ups || [], round = v => uprights(v).length > 4;
const rank = n => { const v = VIEWS[view], u = uprights(v).indexOf(n), i = v.set.indexOf(n); return n === main(v) ? -1 : u >= 0 ? u / 10 : i >= 0 ? round(v) && /^(crown\d?|aerial|ring\d+)$/.test(n) ? small ? 99 : 24 + i : 1 + i : man.views.some(v => main(v) === n) ? 50 : 99; };
// where one can walk all the way round, those taken nearest to where the viewer stands come first (phones have no room for all of them: there the order is fixed)
const from = new Vector3(), need = n => { const r = rank(n); return small || VIEWS[view].az || r < 0 || r > 49 ? r : 49 - 49 * Math.exp(-from.set(...man.plates[n].p).distanceTo(fly?.p || camera.position) / 200); };
const soon = () => rank(order[0]) < 50 && [...VIEWS[view].set, ...uprights(VIEWS[view])].filter(n => plates[n]?.t).length < 8; // eight of them are enough to begin with: then clouds, streets and people
function queue() {
  const others = [...(tall() ? man.wide : man.views.flatMap(v => [v.tall, ...v.ups || []]).filter(n => !man.views.some(v => v.set.includes(n)))), ...man.views.map(v => main(v) === v.plate + 'X' ? v.plate : v.plate + 'X')];
  return Object.keys(man.plates).filter(n => !plates[n] && !(man.plates[n].after > performance.now()) && !others.includes(n) && (!small || rank(n) < 99 && !man.plates[n].fine)).sort((a, b) => need(a) - need(b));
}

// ---------- camera moves
let VIEWS = {}, view = 'plaza', fly = null, touched = false, frameOf = {b: -.4, top: .4, hx: .3, tx: .6, sx: 0, g: 1}, base = null;
const R = Math.PI / 180;
function limits(v) {
  controls.minDistance = v.dist[0]; controls.maxDistance = v.dist[1]; controls.minPolarAngle = v.polar[0] * R; controls.maxPolarAngle = v.polar[1] * R;
  const a = Math.atan2(v.p[0] - v.t[0], -(v.p[1] - v.t[1])); // OrbitControls measures azimuth from -y when z is up
  controls.minAzimuthAngle = v.az ? a + v.az[0] * R : -Infinity; controls.maxAzimuthAngle = v.az ? a + v.az[1] * R : Infinity;
}
function go(k, now) {
  view = k; const v = VIEWS[k], p = new Vector3(...v.p), t = new Vector3(...v.t), f = {b: v.b, top: v.top, hx: v.hx, tx: v.tx, sx: v.sx || 0, g: v.g};
  for (const b of $('nav').querySelectorAll('[data-v]')) { b.setAttribute('aria-pressed', b.dataset.v === k); b.classList.remove('wait'); }
  $('photo').hidden = !man.stills.includes(shotName()); if ($('still').classList.contains('on')) $('photo').hidden ? hideStill() : showStill();
  touched = false; base = {p, t, a: 0}; stuck = false; beats = []; span = 0; opened = null;
  laid = 0; if (now) { snap = true; iris = -1; return land({v, p, t, f}); }
  const ph = main(v); if (!plates[ph]) hang(ph); // ahead of everything still in the queue
  controls.enabled = false; fly = {t0: performance.now(), hold: ph, p0: camera.position.clone(), q0: controls.target.clone(), f0: frameOf, p, t, f, v, arc: Math.min(45, p.distanceTo(camera.position) * .16)};
}
function along(u) { // where the camera is after this share of its flight
  const e = u * u * u * (u * (u * 6 - 15) + 10), a = fly;
  camera.position.lerpVectors(a.p0, a.p, e); camera.position.z += a.arc * Math.sin(Math.PI * e); controls.target.lerpVectors(a.q0, a.t, e); camera.lookAt(controls.target);
  frameOf = Object.fromEntries(Object.keys(a.f).map(k => [k, a.f0[k] + (a.f[k] - a.f0[k]) * e]));
}
const FLIGHT = 3400, SHUTTER = 16; // milliseconds
let opened = null; // what the lens saw when the shutter opened, for the blur of quick moves
function shoot(u) {
  if (blurs && u < 1) { along(Math.max(0, u - SHUTTER / FLIGHT)); camera.updateMatrixWorld(); project(); opened = new Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); }
  along(u);
}
function land({v, p, t, f}) { opened = null; limits(v); camera.position.copy(p); controls.target.copy(t); frameOf = f; controls.enabled = true; controls.update(); fly = null; pond?.moved(); base.a = 0; base.t0 = clock; stale = true; }
function project() { // lens with rise, as on a view camera: verticals stay vertical
  const {b, top, hx, tx, sx} = frameOf, a = innerWidth / innerHeight, s = tall() ? sx : 0; let H = top - b, m = (b + top) / 2;
  if (a * H / 2 < hx) H = 2 * hx / a; else if (view !== 'plaza' && a * H / 2 > tx) H = 2 * tx / a;
  if (H > top - b) m += (H - top + b) * .25; // tall screens gain more sky than ground, and may look a little to one side
  const w = a * H / 2, n = Math.max(.3, Math.min(4, camera.position.distanceTo(controls.target) * .05));
  lens(camera, s - w, s + w, m - H / 2, m + H / 2, n, 60000); camera.fov = 2 * Math.atan(H / 2) / R; U.uFoc.value = innerHeight * ratio / H; U.uGain.value = frameOf.g;
}
const shotName = () => view === 'plaza' ? (innerWidth / innerHeight > 2 / 3 ? 'heroW' : 'hero') : VIEWS[view].plate;
function showStill() { const s = $('still'); s.src = `photo-${shotName()}.jpg`; s.alt = VIEWS[view].name + ', full-quality still'; s.classList.add('on'); $('photo').setAttribute('aria-pressed', true); }
function hideStill() { $('still').classList.remove('on'); $('photo').setAttribute('aria-pressed', false); }
let paused = calm; const label = () => { $('motion').textContent = paused ? 'Resume work' : 'Pause work'; };
function buttons() {
  $('nav').innerHTML = man.views.map(v => `<button id="v-${v.id}" data-v="${v.id}" aria-pressed="false">${v.name}</button>`).join('') + '<span class="gap"></span><button id="motion">Pause work</button><button id="photo" aria-pressed="false">Photo</button>';
  label(); $('motion').onclick = () => { paused = !paused; label(); }; $('photo').onclick = () => $('still').classList.contains('on') ? hideStill() : showStill();
}
$('nav').addEventListener('click', e => { const k = e.target.dataset.v; if (k && self.ready) { go(k); history.replaceState(null, '', '#' + k); } });
addEventListener('hashchange', () => { const k = location.hash.slice(1); if (VIEWS[k] && self.ready && k !== view) go(k); });

let down = null; const ray = new THREE.Raycaster();
const grab = () => { if (!fly) touched = true; };
canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; grab(); });
canvas.addEventListener('wheel', grab, {passive: true});
canvas.addEventListener('pointerup', e => {
  if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return;
  const P = new Vector3(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2, .5).unproject(camera).sub(camera.position).normalize(); let best = null, bd = 1e9;
  for (const m of crew) { if (m.gone) continue; const c = m.g ? m.c.clone().applyMatrix4(cranes[m.g - 1]) : m.c, v = c.clone().sub(camera.position), d = v.dot(P); if (d > 0 && v.lengthSq() - d * d < (4.6 * m.s) ** 2 && d < bd) { bd = d; best = m; } }
  if (best) { best.joy = clock + 2.3; if (paused) { paused = false; label(); } }
});

// ---------- loop
let last = 0, fc = 0; const was = new Matrix4();
// Slower machines get fewer pixels for as long as that helps, then no loose fibres. Full sharpness comes back when there is time to spare
const most = Math.min(devicePixelRatio, small ? 2.5 : 2), least = Math.min(ratio, Math.max(.7, ratio / (small ? 2.7 : 2))); let beats = [], span = 0, tried = null, stuck = false, easy = 0, ups = 0;
function steady(raw) {
  beats.push(raw); span += raw; if (span < 1.2 || beats.length < 6) return;
  const t = beats.sort((a, b) => a - b)[Math.floor(beats.length * .35)], /* not the middle one: random stutters alone must not count as slow */ was = tried, set = r => { ratio = r; many = r < most ? 4 : GL.COUNT; size(); }; beats = []; span = 0; tried = null;
  if (was && t > was.t * (.65 + .35 * (ratio / was.r) ** 2) && t > 1 / 30) { stuck = true; set(was.r); return; } // it hardly helped: the pixels are not what takes the time
  if (t > 1 / 26) {
    easy = 0; if (!stuck && ratio > least) { tried = {t, r: ratio}; set(Math.max(least, ratio * Math.max(.6, Math.min(.8, Math.sqrt(1 / 30 / t))))); } else for (const f of fuzz) f.visible = false;
  } else if (t < 1 / 50 && ratio < most && ++easy > 4 + 12 * ups) { easy = 0; ups++; set(Math.min(most, ratio * 1.25)); }
}
function size() { renderer.setPixelRatio(ratio); renderer.setSize(innerWidth, innerHeight, false); const k = small ? .4 : .5, w = Math.round(innerWidth * ratio * k), h = Math.round(innerHeight * ratio * k); if (mirror) mirror.setSize(w, h); if (pond) pond.wet.uniforms.uRes.value.set(innerWidth * ratio, innerHeight * ratio); stale = true; }
addEventListener('resize', () => self.ready && size());
function frame(now) {
  if (lost) return; requestAnimationFrame(frame); const raw = (now - last) / 1000, dt = Math.min(.05, Math.max(0, raw)); last = now; fc++;
  if (document.hidden || $('still').classList.contains('on') && fc % 30) return;
  if (fc > 40 && !self.fixed) steady(raw);
  if (fly?.hold) { // set off once the main photograph of the place has arrived, or after five seconds
    const b = $('v-' + view), wait = !!man.plates[fly.hold] && !plates[fly.hold]?.t && now - fly.t0 < 5000; b.classList.toggle('wait', wait);
    if (!wait) { fly.hold = null; fly.t0 = now; if (calm) { snap = true; iris = -1; land(fly); } }
  } else if (fly) {
    const u = Math.min(1, (now - fly.t0) / FLIGHT); shoot(u); if (u === 1) land(fly);
  } else if (!touched && !paused && !calm) { // a slow sideways drift, so that the picture shows its depth
    const a = 1.5 * R * Math.sin((clock - (base.t0 || 0)) * .3), x = base.p.x - base.t.x, y = base.p.y - base.t.y, c = Math.cos(a), s = Math.sin(a);
    camera.position.set(base.t.x + x * c - y * s, base.t.y + x * s + y * c, base.p.z); camera.lookAt(controls.target);
  } else controls.update();
  if (!paused) { clock += dt; U.uBreeze.value += Math.min(dt, .022); /* where frames are slow the leaves sway more slowly: they would smear in the pictures laid on top of each other */ if (!small || fc % 2) moveCrew(clock); }
  if (iris >= 0) iris += (opening() - iris) * (1 - Math.exp(-dt * (fly ? 14 : 2.5))); // it closes when the camera sets off, and opens again at the new place
  draw();
}
function draw() {
  U.uToss.value.x = 0; camera.updateMatrixWorld(); project(); towardsSun(); pv.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
  if (stale || !pv.equals(was)) { was.copy(pv); cull(camera); stale = false; }
  comb(); for (const o of bars) o.geometry.groups = o.thick * U.uFoc.value > .6 * (camera.position.distanceTo(o.mid) - o.size) ? BOTH : SHEER; // far away none of them is as wide as a pixel
  if (traffic) traffic.move(clock); if (crowd) crowd.move(clock);
  choose(camera); lay(); if (lawn) lawn.visible = lawn.near(camera.position);
  if (pond) { const u = pond.wet.uniforms; const h = plates.heroC?.p ? Math.min(camera.position.distanceTo(plates.heroC.p), 9) : 9; u.uNear.value = Math.max(0, 1 - h / 1.6); reflect(); }
  const lens = blurs ? openLens() : null, grain = calm ? 0 : fc % 97, P = camera.projectionMatrix.elements, [px, py] = [P[8], P[9]]; if (fly || !lens) laid = 0;
  U.uToss.value.x = lens && !fly ? laid % 64 + 1 : 0; U.uTime.value = clock; U.uSeed.value = lens ? 1000 : grain; if (chips) chip(); // with a lens the grain is added last
  if (iris < 0) iris = opening(); const wide = iris > .02, soft = wide || !!opened; // out of focus, or on the move
  if (lens) renderer.setRenderTarget(lens.rt);
  if (laid) { const [x, y] = SHIFT[laid % 16]; P[8] += x * 2 / lens.rt.width; P[9] += y * 2 / lens.rt.height; }
  renderer.clear(); if (depthFirst) renderer.render(skeleton, camera); asking = true; renderer.render(scene, camera); asking = false; P[8] = px; P[9] = py;
  if (lens) {
    if (wide) { const e = camera.projectionMatrix.elements; lens.u.uOpen.value.set(e[10], e[14], focusOn(camera.position.distanceTo(controls.target) * (VIEWS[view].focus || 1)), iris * innerHeight * ratio / 1000); lens.u.uTurn.value = laid * .618 % 1; } // a disc of light with a radius of iris * (1 - focus / distance), in thousandths of the picture's height
    else if (opened) lens.back.multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse).premultiply(opened);
    if (soft) { renderer.setRenderTarget(lens.wet); renderer.render(wide ? lens.gather : lens.sweep, camera); }
    const {r, d, layers: [now, then]} = lens; r.tPicture.value = (soft ? lens.wet : lens.rt).texture; r.tPast.value = then.texture; r.uNew.value.set(Math.max(1 / (laid + 1), .07), soft ? 1 : 0, pond ? pond.level : -99);
    r.uAt.value.multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse); r.uBack.value.multiplyMatrices(lens.pv, r.uAt.value); lens.pv.copy(pv);
    renderer.setRenderTarget(now); renderer.render(lens.rest, camera); lens.layers.reverse();
    d.tLaid.value = now.texture; d.uCrisp.value.set(.2 * Math.min(1, laid / 6), grain); surroundings(lens); stray(lens); renderer.setRenderTarget(null); renderer.render(lens.develop, camera); laid++;
    if (!lens.tried) { // the first time, and after each change of size: has the graphics card taken it? If not, everything stays in focus
      let bad = 0; while (bad < 9 && gl.getError()) bad++; for (const t of [lens.rt, now]) { renderer.setRenderTarget(t); if (bad || gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) blurs = false; }
      for (const t of lens.eighths || []) { renderer.setRenderTarget(t); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { lens.eighths = null; lens.d.uShade.value = 0; } }
      for (const t of lens.halos || []) { renderer.setRenderTarget(t); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { lens.halos = null; lens.d.uSpill.value = 0; } }
      renderer.setRenderTarget(null); lens.tried = 1; if (!blurs) return draw();
    }
  }
  gl.colorMask(false, false, false, true); gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 1]); gl.colorMask(true, true, true, true); // leaves and fibres have soft edges; without this the page's background would show through them
}
self.dbg = {touch: small, camera, controls, renderer, scene, plates, U, crew: () => crew, clock: () => clock, go: k => { go(k, true); touched = true; }, set: r => { ratio = r; self.fixed = true; size(); }, draw: () => { iris = -1; laid = 0; draw(); }, rest: n => { for (let i = 0; i < n; i++) draw(); return laid; }, step: dt => { clock += dt; U.uBreeze.value += dt; moveCrew(clock); draw(); }, moveCrew, way: (k, u) => { go(k); fly.hold = null; shoot(u); iris = 0; laid = 0; draw(); }, at: t => { clock = U.uBreeze.value = t; moveCrew(t); iris = -1; laid = 0; draw(); }, depthFirst: on => { depthFirst = on; }, blurs: on => { blurs = on; iris = -1; }, VIEWS: () => VIEWS, steady, ratio: () => [ratio, most, least, stuck, fuzz.every(f => f.visible)], pond: () => pond, traffic: () => traffic, crowd: () => crowd};
start().catch(e => { console.error(e); lost = true; giveUp('The live 3D view could not start'); });
