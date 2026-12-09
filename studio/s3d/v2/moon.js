// "How Long Would It Take to Walk to the Moon?" — sets, props and shots. Original cast: Pip.
import * as THREE from 'three';
import {lerp, clamp, ss, sss, V, rng, EASE, canvasTex} from './engine.js';
import {makeChar, poseAt, pose as poseRaw, outlined, BASE, starTex} from './char.js';
const pose = (...a) => Object.assign({}, BASE, poseRaw(...a));
import * as Wd from './world.js';
import {milkyWaySky} from './shots3.js';
import {lightBeam} from './shots_alien.js';
import {dustBurst} from './rail.js';
import {newScene, newCam, aim, toScreen, callout, pill, bigNumber, fmt} from './kit.js';
import {blobShadow} from './rig.js';
import {WORDS, S, END} from './timing_moon.js';
const TAU = Math.PI * 2;
const at = (li, re) => { const w = WORDS.find(w => w.l === li && re.test(w.w)); return w ? w.t : S[li]; };
const L = (li, re) => at(li, re) - S[li];
const head = (ch) => ch.head.getWorldPosition(new THREE.Vector3());
const LOOK = (cam, fp, x = {}) => ({ao: false, focus: cam.position.distanceTo(fp), aperture: 0.0014, maxblur: 0.007, bloom: 0.45, bloomThreshold: 1.3, bloomRadius: 0.55, exposure: 1.0, vig: 0.4, ...x});
const STAT_Y = 360;
const stat = (ctx, big, sub, a, o = {}) => bigNumber(ctx, big, 540, o.y || STAT_Y, {size: o.size || 128, a, sub, color: o.color || '#ffe15a', scale: 0.88 + 0.12 * EASE.back(clamp(a))});
function sfxWord(ctx, txt, x, y, a, {size = 92, col = '#ffffff', rot = -0.12} = {}) { if (a <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.rotate(rot); const s = 0.7 + 0.3 * EASE.back(clamp(a * 1.4)); ctx.scale(s, s); ctx.globalAlpha = clamp(a * 3) * (a > 0.75 ? (1 - a) * 4 : 1);
  ctx.font = `${size}px Pop`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.lineWidth = 18; ctx.strokeStyle = '#1a1418'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = col; ctx.fillText(txt, 0, 0); ctx.restore(); }

// ---------------------------------------------------------------- props
export function makePip(seed = 24) { const p = makeChar({seed}); p.sneakers = sneakers(p); return p; }
function sneakers(p) { const out = []; const wm = Wd.std(0xffffff, 0.5), rm = Wd.std(0xe8402a, 0.5), sm = Wd.std(0xd8d8d8, 0.7);
  p.legs.forEach(l => { const g = new THREE.Group(); g.position.set(0, -0.34, 0.06); l.knee.add(g);
    const up = outlined(new THREE.CapsuleGeometry(0.068, 0.13, 6, 14), wm, 0.012); up.rotation.x = Math.PI / 2; g.add(up);
    const sole = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.04, 0.29), sm); sole.position.set(0, -0.055, 0.0); g.add(sole);
    const st = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 6, 16, Math.PI), rm); st.rotation.y = Math.PI / 2; st.position.set(0.069, 0.0, 0.0); g.add(st);
    const st2 = st.clone(); st2.position.x = -0.069; g.add(st2);
    for (let i = 0; i < 3; i++) { const lace = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.012, 0.012), rm); lace.position.set(0, 0.066, 0.02 + i * 0.035); g.add(lace); }
    g.traverse(o => { if (o.isMesh) o.castShadow = true; }); out.push(g); });
  return out; }
function moonBall(R) { const m = Wd.planet(R, {seed: 17, ocean: [120, 120, 128], deep: [92, 92, 100], land: [196, 194, 188], land2: [150, 148, 146], snow: false, landAmt: 0.62, clouds: false, atmo: 0xdde6ff, atmoS: 0.45, w: 1024, env: 0.02});
  const mt = m.userData.mat; mt.emissiveMap = mt.map; mt.emissive = new THREE.Color(1, 1, 1); mt.emissiveIntensity = 0.55; m.traverse(o => { if (o.material) o.material.fog = false; }); m.userData.atm.visible = false;
  return m; }
function earthBall(R) { return Wd.planet(R, {seed: 3, w: 2048, atmoS: 1.5}); }
function cake(seed) { const g = new THREE.Group(); const r = rng(seed); const cols = [0xff8fb8, 0x8fd8ff, 0xffd36a, 0xb48fff, 0x9affb0];
  const c1 = cols[Math.floor(r() * cols.length)]; const b = outlined(new THREE.CylinderGeometry(0.3, 0.3, 0.22, 28), Wd.std(c1, 0.6), 0.012); b.position.y = 0.11; g.add(b);
  const ic = outlined(new THREE.CylinderGeometry(0.31, 0.31, 0.05, 28), Wd.std(0xfff8f0, 0.5), 0.01); ic.position.y = 0.23; g.add(ic);
  const top = outlined(new THREE.CylinderGeometry(0.2, 0.2, 0.16, 24), Wd.std(c1, 0.6), 0.01); top.position.y = 0.34; g.add(top);
  const cm = Wd.std(0xffffff, 0.5); const flames = [];
  for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + r(); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.14, 8), cm); c.position.set(Math.cos(a) * 0.1, 0.49, Math.sin(a) * 0.1); g.add(c);
    const f = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 8), new THREE.MeshBasicMaterial({color: 0xffd27a})); f.scale.y = 1.6; f.position.set(c.position.x, 0.59, c.position.z); g.add(f); const gl = Wd.glow(0xffb040, 0.3, 0.8); gl.position.copy(f.position); g.add(gl); flames.push(f, gl); }
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.02, 28), Wd.std(0xf0f0f0, 0.3)); g.add(plate);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.userData.tick = t => flames.forEach((f, i) => { f.scale.x = 1 + 0.15 * Math.sin(t * 17 + i); }); return g; }
export function car() { const g = new THREE.Group(); const red = Wd.std(0xe23a3a, 0.35, 0.1, {envMapIntensity: 0.8}); const dark = Wd.std(0x1f1d24, 0.6);
  const body = outlined(new THREE.CapsuleGeometry(0.55, 1.7, 8, 24), red, 0.02); body.rotation.x = Math.PI / 2; body.scale.set(1, 1, 0.55); body.position.y = 0.62; g.add(body);
  const hood = outlined(new THREE.BoxGeometry(1.1, 0.25, 1.0), red, 0.02); hood.position.set(0, 0.78, 0.75); g.add(hood);
  const glass = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.36, 0.06), Wd.std(0x9fd8ff, 0.05, 0.2, {transparent: true, opacity: 0.55})); glass.position.set(0, 1.05, 0.28); glass.rotation.x = -0.45; g.add(glass);
  const wheels = []; for (const [x, z] of [[-0.6, 0.75], [0.6, 0.75], [-0.6, -0.75], [0.6, -0.75]]) { const w = outlined(new THREE.CylinderGeometry(0.3, 0.3, 0.22, 24), dark, 0.015); w.rotation.z = Math.PI / 2; w.position.set(x, 0.3, z); g.add(w);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.24, 16), Wd.std(0xd8d8d8, 0.3, 0.7)); hub.rotation.z = Math.PI / 2; hub.position.copy(w.position); g.add(hub); wheels.push(w, hub); }
  const hl = []; for (const x of [-0.35, 0.35]) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 8), new THREE.MeshBasicMaterial({color: 0xfff6d0})); l.position.set(x, 0.72, 1.28); g.add(l); const gl = Wd.glow(0xfff0b0, 0.55, 0.6); gl.position.copy(l.position).add(V(0, 0, 0.05)); g.add(gl); hl.push(gl); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.userData.spin = (a) => wheels.forEach(w => w.rotation.x = a); return g; }
export function rocket() { const g = new THREE.Group(); const wm = Wd.std(0xf4f2ee, 0.4, 0.1), rm = Wd.std(0xe23a3a, 0.4), bm = Wd.std(0x2a2a34, 0.5);
  const b = outlined(new THREE.CylinderGeometry(0.55, 0.62, 4.2, 32), wm, 0.02); b.position.y = 2.5; g.add(b);
  const n = outlined(new THREE.ConeGeometry(0.55, 1.5, 32), rm, 0.02); n.position.y = 5.35; g.add(n);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.565, 0.565, 0.3, 32), bm); band.position.y = 3.6; g.add(band);
  const win = outlined(new THREE.CylinderGeometry(0.2, 0.2, 0.08, 24), Wd.std(0x6fc8ff, 0.1, 0.3, {emissive: 0x2a6aa0, emissiveIntensity: 0.6}), 0.02); win.rotation.x = Math.PI / 2; win.position.set(0, 4.3, 0.55); g.add(win);
  for (let i = 0; i < 4; i++) { const f = outlined(new THREE.BoxGeometry(0.08, 1.1, 0.8), rm, 0.012); const a = i / 4 * TAU; f.position.set(Math.sin(a) * 0.7, 0.85, Math.cos(a) * 0.7); f.rotation.y = a; g.add(f); }
  const noz = outlined(new THREE.CylinderGeometry(0.35, 0.5, 0.45, 24), bm, 0.015); noz.position.y = 0.2; g.add(noz);
  const flame = new THREE.Mesh(new THREE.ConeGeometry(0.42, 2.6, 24, 1, true), new THREE.MeshBasicMaterial({color: 0xffb040, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false})); flame.rotation.x = Math.PI; flame.position.y = -1.3; g.add(flame);
  const core = new THREE.Mesh(new THREE.ConeGeometry(0.22, 1.6, 16, 1, true), new THREE.MeshBasicMaterial({color: 0xfff4d0, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false})); core.rotation.x = Math.PI; core.position.y = -0.8; g.add(core);
  const fg = Wd.glow(0xff9a30, 5, 0.9); fg.position.y = -0.8; g.add(fg);
  g.traverse(o => { if (o.isMesh && o.material.blending !== THREE.AdditiveBlending) o.castShadow = true; });
  g.userData.fire = (k, t) => { [flame, core, fg].forEach(o => o.visible = k > 0.01); flame.scale.set(1 + 0.08 * Math.sin(t * 40), k * (1 + 0.12 * Math.sin(t * 31)), 1); core.scale.set(1, k, 1); fg.material.opacity = 0.9 * k; };
  return g; }

// ---------------------------------------------------------------- sets
const MOONP = V(-60, 120, -520), MOON_R = 46;
export function moonHill() {
  const scene = newScene({bg: 0x05081a, env: 0.08, fog: new THREE.Fog(0x0c1430, 45, 240)});
  scene.add(milkyWaySky(900)); const st = Wd.starPoints(3000, 850, 61, 2.3); scene.add(st);
  const moon = moonBall(MOON_R); moon.position.copy(MOONP); scene.add(moon); const mg = Wd.glow(0xdfe8ff, MOON_R * 5, 0.35); mg.position.copy(MOONP); scene.add(mg);
  const H = (x, z) => { const d = Math.hypot(x, z); return 1.6 * Math.exp(-d * d / 60) + 2 * (Wd.fbm(x * 0.03 + 10, z * 0.03 + 10, 3, 4) - 0.5) * Math.min(1, d / 12); };
  const ter = Wd.terrain(300, 160, H, (x, y, z) => { const n = Wd.fbm(x * 0.15, z * 0.15, 5, 3); return new THREE.Color(0.12 + n * 0.06, 0.24 + n * 0.1, 0.15); }, {flat: true}); scene.add(ter);
  const grass = Wd.grassField(14000, 22, H, {color: 0x24502e, tip: 0x5a8a6a, h: 0.22, seed: 4, exclude: (x, z) => x * x + z * z < 1.6}); scene.add(grass);
  const tr = rng(19); for (let i = 0; i < 12; i++) { const a = tr() * 6.28, d = 9 + tr() * 30; const x = Math.cos(a) * d, z = Math.sin(a) * d; const t = Wd.tree({trunk: 0x3a2a24, leaves: 0x1f4a32, leaves2: 0x1a3e2a, seed: i + 5, scale: 1.4 + tr() * 1.3}); t.position.set(x, H(x, z) - 0.1, z); scene.add(t); }
  const rk = Wd.rock(0.9, 0x5a5a6a, 7, 1, 0.55); rk.position.set(0, H(0, 0) - 0.15, 0); scene.add(rk);
  const ml = Wd.sunLight(scene, {color: 0xb8c8ff, intensity: 1.9, pos: [MOONP.x * 0.02 + 4, 9, -7], target: [0, 1, 0], size: 8}); scene.add(new THREE.HemisphereLight(0x5a6ab0, 0x101820, 0.75));
  const rim = new THREE.DirectionalLight(0x9fb8ff, 1.2); rim.position.set(-3, 4, -9); scene.add(rim);
  const flies = Wd.dust(140, V(24, 2.5, 18), 12, 0xd8ff70, 0.08); flies.position.set(0, H(0, 0) + 1, 0); scene.add(flies);
  const pip = makePip(); const h0 = H(0, 0) + 0.3; pip.root.position.set(0, h0, 0); scene.add(pip.root);
  return {scene, H, h0, pip, moon};
}
const ROAD_W = 4;
export function roadWorld({seed = 3} = {}) {
  const scene = newScene({bg: 0x05081a, env: 0.08, fog: new THREE.Fog(0x0c1430, 60, 380)});
  scene.add(milkyWaySky(1000)); scene.add(Wd.starPoints(3000, 950, 63, 2.3));
  const moon = moonBall(MOON_R * 1.3); const MP = V(8, 95, -700); moon.position.copy(MP); scene.add(moon); const mg = Wd.glow(0xdfe8ff, MOON_R * 6, 0.35); mg.position.copy(MP); scene.add(mg);
  const H = (x, z) => { const ax = Math.abs(x); const edge = ss(ROAD_W * 0.7, ROAD_W * 2.5, ax); return edge * (2.2 * (Wd.fbm(x * 0.03 + 3, z * 0.02, 5, 4) - 0.35) + 0.02 * ax) - 0.02; };
  const ter = Wd.terrain(500, 220, H, (x, y, z) => { const n = Wd.fbm(x * 0.12, z * 0.12, 6, 3); return new THREE.Color(0.11 + n * 0.06, 0.22 + n * 0.1, 0.14); }, {flat: true}); ter.position.z = -200; scene.add(ter);
  const roadTex = canvasTex(256, 512, (g, w, h) => { g.fillStyle = '#34343e'; g.fillRect(0, 0, w, h); const r = rng(5); for (let i = 0; i < 1600; i++) { g.fillStyle = r() < 0.5 ? '#2a2a32' : '#40404a'; g.fillRect(r() * w, r() * h, 2, 2); }
    g.fillStyle = '#f2c94e'; g.fillRect(w / 2 - 6, 0, 12, h * 0.55); g.fillStyle = '#e8e8e8'; g.fillRect(10, 0, 8, h); g.fillRect(w - 18, 0, 8, h); }, {repeat: [1, 90]});
  const road = new THREE.Mesh(new THREE.PlaneGeometry(ROAD_W * 2, 900), new THREE.MeshStandardMaterial({map: roadTex, roughness: 0.85})); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, -400); road.receiveShadow = true; scene.add(road);
  const r = rng(seed); for (let i = 0; i < 70; i++) { const side = r() < 0.5 ? -1 : 1; const x = side * (ROAD_W + 3 + r() * 30), z = 30 - r() * 520; const t = Wd.tree({trunk: 0x3a2a24, leaves: 0x1f4a32, leaves2: 0x1a3e2a, seed: i + 30, scale: 1.3 + r() * 1.4}); t.position.set(x, H(x, z) - 0.1, z); scene.add(t); }
  const posts = []; for (let z = 20; z > -400; z -= 14) for (const sx of [-1, 1]) { const p = outlined(new THREE.BoxGeometry(0.12, 0.9, 0.12), Wd.std(0xf0f0f0, 0.6), 0.01); p.position.set(sx * (ROAD_W + 0.5), 0.45, z); scene.add(p); const rf = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.12, 0.13), new THREE.MeshBasicMaterial({color: 0xff5a3a})); rf.position.set(sx * (ROAD_W + 0.5), 0.8, z); scene.add(rf); posts.push(p); }
  const ml = Wd.sunLight(scene, {color: 0xb8c8ff, intensity: 1.9, pos: [7, 10, -6], target: [0, 0, 0], size: 10}); scene.add(new THREE.HemisphereLight(0x5a6ab0, 0x101820, 0.8));
  const rim = new THREE.DirectionalLight(0x9fb8ff, 1.1); rim.position.set(-3, 4, -9); scene.add(rim);
  return {scene, H, moon, ml};
}
const EY = -12.5, MY = 11;
export function spaceSet() {
  const scene = newScene({bg: 0, env: 0.12}); scene.add(milkyWaySky(1500)); scene.add(Wd.starPoints(3500, 1400, 71, 2.3));
  const earth = earthBall(4); earth.position.set(0, EY, 0); scene.add(earth); const moon = moonBall(1.1); moon.position.set(2.5, MY, 0); scene.add(moon); const mgl = Wd.glow(0xdfe8ff, 6, 0.3); mgl.position.copy(moon.position); scene.add(mgl);
  const sunL = new THREE.DirectionalLight(0xfff4e0, 2.8); sunL.position.set(4, 5, 9); scene.add(sunL); scene.add(new THREE.AmbientLight(0x404070, 0.7));
  return {scene, earth, moon};
}

// ================================================================ 0. HOOK — behind Pip on the hill, crane up to the giant Moon
export function shotHook() {
  const W0 = moonHill(); const {scene, pip, h0} = W0; const cam = newCam(40, 0.05, 2000); const d = S[1];
  const tm = at(0, /^Moon/);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); W0.moon.userData.spin(lt, 0.004);
    pip.root.rotation.y = Math.PI + 0.12; const p = pose('curious', {headX: -0.55, eyeY: 0.04, mouth: 'o'}); p.rShF = 0.9 * ss(tm - 0.3, tm + 0.2, lt); p.rShR = 0.25; p.rEl = 0.2; pip.apply(lt, p);
    const k = sss(0, d, lt); aim(cam, V(lerp(1.3, 1.9, k), h0 + lerp(1.0, 1.4, k), lerp(4.2, 5.4, k)), V(lerp(-0.2, -1.6, k), h0 + lerp(1.9, 5.5, k), lerp(0, -10, k)), lerp(40, 48, k));
    return {look: LOOK(cam, head(pip), {aperture: 0.0016 * (1 - k), flash: 0.4 * (1 - ss(0, 0.15, lt))})}; }};
}
// ============================================================ 1. INTRO — Pip turns and waves; tilt down to the sneakers popping on
export function shotIntro() {
  const W0 = moonHill(); const {scene, pip, h0} = W0; const cam = newCam(38, 0.05, 2000); const d = S[2] - S[1];
  const tPip = L(1, /^Pip/), tLace = L(1, /^laced/), tSn = L(1, /^sneakers/); const sp = []; for (let i = 0; i < 2; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({map: starTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); scene.add(s); sp.push(s); }
  const PK = [[0, pose('curious', {headX: -0.3})], [tPip - 0.3, pose('happy')], [tPip, pose('wave', {mouth: 'open'})], [L(1, /^find/), pose('chin', {mouth: 'flat', browTilt: 0.15})], [tLace - 0.2, pose('happy', {spineX: 0.25, headX: 0.45, mouth: 'open'})], [tSn + 0.3, pose('hips', {squash: 0.92, lHip: 0.3, lKnee: 0.6, mouth: 'smirk'})], [tSn + 0.6, pose('cheer', {squash: 1.06, mouth: 'open'}), 'back'], [d, pose('cheer', {mouth: 'open'})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 3);
    const tu = sss(0, 0.6, lt); pip.root.rotation.y = lerp(Math.PI, 0.25, tu); const p = poseAt(PK, lt); if (lt > tPip && lt < tPip + 1.1) p.rShR += Math.sin(lt * 12) * 0.3; p.headY += (1 - tu) * 0.5; pip.apply(lt, p);
    const pop = EASE.back(clamp((lt - tLace) / 0.35)); pip.sneakers.forEach((s, i) => { const u = EASE.back(clamp((lt - tLace - i * 0.25) / 0.3)); s.scale.setScalar(Math.max(0.001, u)); s.visible = u > 0.01; });
    pip.root.updateMatrixWorld(true); sp.forEach((s, i) => { const fp = pip.sneakers[i].getWorldPosition(new THREE.Vector3()); const u = clamp((lt - tLace - i * 0.25) / 0.5); s.position.copy(fp).add(V(0.15, 0.15, 0.1)); s.scale.setScalar(0.5 * Math.sin(u * Math.PI)); s.material.rotation = lt * 3; s.visible = u > 0 && u < 1; });
    const down = sss(tLace - 0.5, tLace + 0.1, lt), up = sss(tSn + 0.2, tSn + 0.9, lt); const lookY = h0 + lerp(lerp(1.45, 0.25, down), 1.3, up);
    aim(cam, V(lerp(0.6, 0.9, down), h0 + lerp(lerp(1.5, 0.6, down), 1.2, up), lerp(3.6, 2.4, down) + up * 1.3), V(0, lookY, 0), lerp(38, 34, down));
    return {look: LOOK(cam, V(0, lookY, 0), {aperture: 0.002}), overlay: (ctx) => { const hp = toScreen(head(pip).add(V(0.5, 0.55, 0)), cam); pill(ctx, 'PIP', clamp(hp.x + 80, 160, 920), hp.y - 40, {size: 46, bg: '#7cff9a', a: ss(tPip, tPip + 0.2, lt) * (1 - ss(tLace - 0.6, tLace - 0.4, lt))}); }}; }};
}
// ============================================================ 2. DISTANCE — Earth and Moon in space, dashed path draws, number counts up
export function shotDistance() {
  const W0 = spaceSet(); const {scene, earth, moon} = W0; const cam = newCam(40, 0.05, 4000); const d = S[3] - S[2];
  const tn = L(2, /^239/), tm = L(2, /^miles/);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); earth.userData.spin(lt, 0.04); moon.userData.spin(lt, 0.02);
    const k = sss(0, d, lt); aim(cam, V(lerp(-3, 3, k), lerp(-2, 1, k), lerp(50, 46, k)), V(lerp(0.4, 1.2, k), -0.5, 0), 40);
    const es = toScreen(V(0, EY + 4.2, 0), cam), ms = toScreen(V(2.5, MY - 1.2, 0), cam);
    const draw = ss(0.3, tn + 1.0, lt); const n = Math.round(239000 * EASE.out(ss(tn - 0.1, tn + 1.4, lt)) / 100) * 100;
    return {look: LOOK(cam, V(0, 0, 0), {aperture: 0, bloom: 0.6, bloomThreshold: 1.1, flash: 0.45 * (1 - ss(0, 0.15, lt))}), overlay: (ctx) => {
      ctx.save(); ctx.strokeStyle = '#ffe15a'; ctx.lineWidth = 9; ctx.setLineDash([26, 18]); ctx.lineDashOffset = -lt * 60; ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 8; ctx.beginPath(); ctx.moveTo(es.x, es.y); ctx.lineTo(lerp(es.x, ms.x, draw), lerp(es.y, ms.y, draw)); ctx.stroke(); ctx.restore();
      callout(ctx, 'EARTH', toScreen(earth.position.clone().add(V(-3, 2.5, 0)), cam), 220, es.y - 60, ss(0.2, 0.45, lt), {size: 40, bg: '#7cd8ff'});
      callout(ctx, 'MOON', toScreen(moon.position.clone().add(V(-0.8, 0, 0)), cam), 260, toScreen(moon.position, cam).y + 40, ss(0.5, 0.75, lt), {size: 40});
      stat(ctx, fmt(n), 'MILES AWAY', ss(tn - 0.15, tn + 0.1, lt), {y: 800, color: n >= 239000 ? '#ffe15a' : '#ffffff'}); }}; }};
}
// ============================================================ 3. WALKING — tracking Pip down the endless moon road; beard grows; 9 YEARS
export function shotWalk() {
  const W0 = roadWorld({seed: 4}); const {scene} = W0; const cam = newCam(40, 0.05, 3000); const pip = makePip(); scene.add(pip.root); const sh = blobShadow(0.5, 0.35); scene.add(sh); const d = S[4] - S[3];
  const tSl = L(3, /^sleep/), tSn = L(3, /^snacks/), t9 = L(3, /^nine/);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    const sp = 1.25; const z = -lt * sp; pip.root.position.set(-1.2, 0.02, z); pip.root.rotation.y = Math.PI;
    const age = ss(t9 - 1.2, t9 + 0.4, lt); const tired = ss(tSl - 0.3, tSn + 0.5, lt);
    const p = pose('happy', {lidHalf: 0.55 * tired, mouth: tired > 0.5 ? 'flat' : 'smile', headX: 0.15 * tired, spineX: 0.12 * tired}); p.walk = lt * sp * Math.PI / 0.62; p.walkAmt = 1; p.beard = age * 0.8; p.gray = age * 0.7; pip.apply(lt, p);
    sh.position.set(-1.2, 0.04, z + 0.05);
    const k = sss(0, d, lt); const swing = sss(t9 - 0.8, t9 + 0.3, lt);
    aim(cam, V(lerp(lerp(2.6, 1.2, k), -0.4, swing), lerp(1.6, 1.3, k), z + lerp(lerp(3.2, 2.4, k), -5.2, swing)), V(-1.2, lerp(1.2, 1.55, swing), z - lerp(1.5, -0.2, swing)), lerp(42, 40, swing));
    return {look: LOOK(cam, head(pip), {aperture: 0.0016}), overlay: (ctx) => {
      const hp = toScreen(head(pip), cam);
      const a1 = ss(tSl - 0.1, tSl + 0.15, lt) * (1 - ss(t9 - 0.7, t9 - 0.4, lt)), a2 = ss(tSn - 0.1, tSn + 0.15, lt) * (1 - ss(t9 - 0.7, t9 - 0.4, lt));
      pill(ctx, 'NO SLEEP', 300, 470, {size: 50, bg: '#ff8fb8', a: a1, scale: 0.9 + 0.1 * EASE.back(a1)}); pill(ctx, 'NO SNACKS', 760, 600, {size: 50, bg: '#ffb04a', a: a2, scale: 0.9 + 0.1 * EASE.back(a2)});
      stat(ctx, '9 YEARS', 'of walking', ss(t9 - 0.1, t9 + 0.15, lt), {y: 400, size: 140}); }}; }};
}
// ============================================================ 4. BIRTHDAYS — bearded Pip in shock as 9 cakes pop up around him
export function shotBirthdays() {
  const W0 = roadWorld({seed: 5}); const {scene} = W0; const cam = newCam(40, 0.05, 3000); const pip = makePip(); scene.add(pip.root); pip.root.position.set(0, 0.02, 0); const d = S[5] - S[4];
  const cakes = []; for (let i = 0; i < 9; i++) { const c = cake(i + 3); const a = lerp(-1.15, 1.15, i / 8); c.position.set(Math.sin(a) * 2.3, 0.02, -Math.cos(a) * 1.2 + 0.6); scene.add(c); cakes.push(c); }
  const tN = L(4, /^nine/), tB = L(4, /^birthdays/);
  const PK = [[0, pose('shock', {beard: 0.8, gray: 0.7})], [L(4, /^years/), pose('shock', {beard: 0.8, gray: 0.7, squash: 1.05})], [tN - 0.2, pose('worried', {beard: 0.8, gray: 0.7, mouth: 'O'})], [tB + 0.3, pose('grab', {beard: 0.8, gray: 0.7}), 'back'], [d, pose('grab', {beard: 0.8, gray: 0.7})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); pip.root.rotation.y = 0; pip.apply(lt, poseAt(PK, lt));
    cakes.forEach((c, i) => { const u = EASE.back(clamp((lt - (tN - 0.05) - i * 0.15) / 0.3)); c.scale.setScalar(Math.max(0.001, u)); c.visible = u > 0.01; });
    const k = sss(0, d, lt); aim(cam, V(lerp(0.9, -0.6, k), lerp(1.5, 2.3, k), lerp(4.2, 6.2, k)), V(0, lerp(1.75, 1.55, k), 0), lerp(38, 42, k));
    const cnt = cakes.filter((c, i) => lt > tN - 0.05 + i * 0.15).length;
    return {look: LOOK(cam, head(pip), {aperture: 0.0014, flash: 0.4 * (1 - ss(0, 0.12, lt))}), overlay: (ctx) => { if (cnt > 0) stat(ctx, `${cnt}`, 'BIRTHDAYS MISSED', ss(tN - 0.1, tN + 0.1, lt), {y: 420, size: 150}); }}; }};
}
// ============================================================ 5. CAR — Pip drives the red car down the moon road; 5½ MONTHS
export function shotCar() {
  const W0 = roadWorld({seed: 6}); const {scene} = W0; const cam = newCam(40, 0.05, 3000); const cr = car(); scene.add(cr); const pip = makePip(); cr.add(pip.root); pip.root.position.set(0, 0.42, -0.15); pip.root.scale.setScalar(0.85); const d = S[6] - S[5];
  const tCar = L(5, /^car/), tHw = L(5, /^highway/), t5 = L(5, /^five/); const sh = blobShadow(1.4, 0.45); scene.add(sh);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    const go = ss(tCar - 0.4, tHw, lt); const vz = lerp(0, 22, go); const z = -(lt < tCar - 0.4 ? 0 : (lt - (tCar - 0.4)) * 11 * go); cr.position.set(1.2, 0.02 + Math.sin(lt * 30) * 0.01 * go, z); cr.rotation.set(-0.03 * ss(tCar - 0.4, tCar, lt) * (1 - ss(tCar, tCar + 0.4, lt)), Math.PI, 0); cr.userData.spin(-z / 0.3);
    sh.position.set(1.2, 0.03, z);
    const p = pose('happy', {lHip: 1.5, rHip: 1.5, lKnee: 1.5, rKnee: 1.5, lShF: 1.2, rShF: 1.2, lEl: 0.6, rEl: 0.6, lShR: 0.2, rShR: 0.2}); if (lt < tCar) Object.assign(p, {mouth: 'smirk'}); else Object.assign(p, {mouth: 'open', browUp: 0.05, eyeS: 1.1}); p.headX = -0.1 * go; pip.apply(lt, p);
    const k = sss(0, d, lt); const off = V(lerp(-4.2, -5.0, k), lerp(2.6, 2.0, k), lerp(-4.8, -2.5, k));
    aim(cam, V(1.2, 0, z).add(off), V(1.2, 1.6, z - 0.2), 40, 0.015 * Math.sin(lt * 25) * go);
    return {look: LOOK(cam, V(1.2, 1.1, z), {aperture: 0.0012, flash: 0.35 * (1 - ss(0, 0.12, lt))}), overlay: (ctx) => {
      if (go > 0.3) { ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = 5; const r = rng(Math.floor(lt * 20)); for (let i = 0; i < 9; i++) { const y = 200 + r() * 1500, x = r() * 1080, l = 120 + r() * 200; ctx.globalAlpha = 0.4 * go; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + l, y); ctx.stroke(); } ctx.restore(); }
      pill(ctx, '60 MPH', 540, 330, {size: 52, bg: '#7cd8ff', a: ss(tHw - 0.1, tHw + 0.15, lt) * (1 - ss(t5 - 0.4, t5 - 0.2, lt))});
      stat(ctx, '5½ MONTHS', 'of driving', ss(t5 - 0.1, t5 + 0.15, lt), {y: 300, size: 124}); }}; }};
}
// ============================================================ 6. ROCKET — "Still too long." Pip watches an Apollo-style rocket blast off the hill; 3 DAYS
export function shotRocket() {
  const W0 = moonHill(); const {scene, pip, h0, H} = W0; const cam = newCam(40, 0.05, 2000); const rk = rocket(); const RX = -5, RZ = -6; rk.position.set(RX, H(RX, RZ) - 0.1, RZ); scene.add(rk);
  const pad = outlined(new THREE.CylinderGeometry(1.4, 1.6, 0.3, 24), Wd.std(0x8a8a94, 0.6), 0.015); pad.position.set(RX, H(RX, RZ) - 0.05, RZ); scene.add(pad);
  const smoke = dustBurst(40, 0xe8e8f0, {size: 1.6, rise: 0.5, spread: 2.2, op: 0.8}); scene.add(smoke); const d = S[7] - S[6];
  const tA = L(6, /^Apollo/), t3 = L(6, /^three/); const lift = tA + 0.4; const sl = new THREE.PointLight(0xff9a40, 0, 30, 1.5); scene.add(sl);
  const PK = [[0, pose('shrug', {mouth: 'frown'})], [L(6, /^long/) + 0.3, pose('shrug', {mouth: 'flat'})], [tA, pose('curious', {headY: -0.5})], [lift + 0.3, pose('shock', {headY: -0.4, headX: -0.3}), 'back'], [t3, pose('cheer', {headX: -0.6, headY: -0.3, mouth: 'open'})], [d, pose('cheer', {headX: -0.7, headY: -0.3, mouth: 'open'})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 6);
    pip.root.rotation.y = -0.55; pip.apply(lt, poseAt(PK, lt));
    const fire = ss(tA - 0.2, tA + 0.2, lt); const up = Math.max(0, lt - lift); const ry = up * up * 3.2; rk.position.y = H(RX, RZ) - 0.1 + ry; rk.userData.fire(fire, lt); smoke.userData.at(V(RX, H(RX, RZ) + 0.2, RZ), clamp((lt - tA) / 2.2)); sl.intensity = 40 * fire; sl.position.set(RX, rk.position.y - 0.5, RZ);
    const shake = fire * 0.03 * (1 - ss(lift + 1.5, lift + 2.5, lt));
    const k = sss(0, tA, lt), tilt = sss(lift, d, lt); const rp = V(RX, rk.position.y + 2.5, RZ);
    aim(cam, V(lerp(1.6, 2.4, k) + shake * Math.sin(lt * 70), h0 + lerp(1.2, 0.8, k) + shake * Math.cos(lt * 60), lerp(3.2, 4.8, k)), V(lerp(0, -2.5, k), h0 + 1.3, lerp(0, -3, k)).lerp(rp, tilt * 0.8), lerp(40, 46, tilt));
    return {look: LOOK(cam, head(pip), {aperture: 0.0012 * (1 - tilt), bloom: 0.6, bloomThreshold: 1.0}), overlay: (ctx) => {
      if (fire > 0.5 && up < 1.2) sfxWord(ctx, 'WHOOSH!', 300, 1150, clamp(up / 1.2), {size: 110, col: '#ffb04a', rot: -0.15});
      stat(ctx, '3 DAYS', 'Apollo astronauts', ss(t3 - 0.1, t3 + 0.15, lt), {y: 420, size: 150}); }}; }};
}
// ============================================================ 7. LIGHT — a beam zips Earth to Moon; 1.3 SECONDS timer
export function shotLight() {
  const W0 = spaceSet();  const {scene, earth, moon} = W0; const cam = newCam(40, 0.05, 4000); const d = S[8] - S[7];
  const beam = lightBeam(30, 0.35); beam.rotation.z = Math.PI / 2; scene.add(beam); const head0 = Wd.glow(0xd8f2ff, 3, 1); scene.add(head0); const tL = L(7, /^Light/) + 0.05; const DUR = 1.28;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); earth.userData.spin(lt, 0.04); moon.userData.spin(lt, 0.02);
    const u = clamp((lt - tL) / DUR); const B0 = V(0, EY + 4, 0), B1 = V(2.5, MY - 1.1, 0); const hp = B0.clone().lerp(B1, u); const len = Math.max(0.01, hp.distanceTo(B0));
    beam.scale.set(len / 30, 1, 1); beam.position.copy(B0).lerp(hp, 0.5); beam.rotation.z = Math.atan2(B1.y - B0.y, B1.x - B0.x); beam.visible = u > 0; head0.position.copy(hp); head0.visible = u > 0 && u < 1;
    const hit = ss(tL + DUR, tL + DUR + 0.1, lt) * (1 - ss(tL + DUR + 0.2, tL + DUR + 0.9, lt));
    const k = sss(0, d, lt); aim(cam, V(lerp(4, -3, k), lerp(1, -1, k), lerp(48, 50, k)), V(1.2, -0.5, 0), 40);
    const secs = (u * DUR).toFixed(1);
    return {look: LOOK(cam, V(0, 0, 0), {aperture: 0, bloom: 0.8, bloomThreshold: 0.9, flash: 0.1 * hit}), overlay: (ctx) => {
      const ta = ss(tL - 0.2, tL, lt); stat(ctx, `${secs} SEC`, u >= 1 ? 'Earth → Moon at light speed' : 'light speed', ta, {y: 800, color: u >= 1 ? '#ffe15a' : '#ffffff', size: 140});
      if (lt < tL) { const ms = toScreen(V(0, EY + 4, 0), cam); callout(ctx, 'LIGHT?', ms, 800, ms.y - 140, ss(0.25, 0.5, lt), {size: 44}); } }}; }};
}
// ============================================================ 8. AGO — over Pip's shoulder, push in on the Moon: "1 SECOND AGO"
export function shotAgo() {
  const W0 = moonHill(); const {scene, pip, h0} = W0; const cam = newCam(40, 0.05, 2000); const d = S[9] - S[8];
  const tM = L(8, /^Moon/), tA = L(8, /^one/);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 9); W0.moon.userData.spin(lt, 0.004);
    pip.root.rotation.y = Math.PI + 0.1; pip.apply(lt, pose('curious', {headX: -0.5, eyeY: 0.04, mouth: lt > tA ? 'O' : 'o'}));
    const k = sss(0, d, lt); const lk = V(-0.4, h0 + 1.8, 0).lerp(V(-6, h0 + 13, -55), sss(0.3, d, lt));
    aim(cam, V(lerp(2.3, 1.4, k), h0 + lerp(1.3, 1.5, k), lerp(4.0, 2.8, k)), lk, lerp(44, 22, k));
    return {look: LOOK(cam, head(pip), {aperture: 0.002 * (1 - k)}), overlay: (ctx) => { const ms = toScreen(V(-60, 120, -520), cam);
      callout(ctx, '1 SECOND AGO', {...ms, y: ms.y + 60}, 540, Math.min(ms.y + 380, 1350), ss(tA - 0.1, tA + 0.2, lt), {size: 52, bg: '#ffe15a'}); }}; }};
}
// ============================================================ 9. OUTRO — Pip laughs, gives the Moon a big wave; pull back wide
export function shotOutro() {
  const W0 = moonHill(); const {scene, pip, h0} = W0; const cam = newCam(40, 0.05, 2000); const d = END - S[9];
  const tW = L(9, /^wave/), tF = L(9, /^Follow/);
  const PK = [[0, pose('happy', {mouth: 'open', squash: 0.96, spineX: 0.1})], [0.3, pose('happy', {mouth: 'open', squash: 1.03, headX: -0.15})], [0.6, pose('happy', {mouth: 'open', squash: 0.96, spineX: 0.12})], [tW - 0.2, pose('happy', {headX: -0.3})], [tW, pose('wave', {headX: -0.35, mouth: 'open'}), 'back'], [tF, pose('wave', {headX: -0.2, mouth: 'smile'})], [d, pose('cheer', {mouth: 'open'})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 12); W0.moon.userData.spin(lt, 0.004);
    pip.root.rotation.y = lerp(lerp(0.5, Math.PI - 0.6, sss(tW - 0.7, tW - 0.1, lt)), 0.15, sss(tF - 0.3, tF + 0.4, lt)); const p = poseAt(PK, lt); if (lt > tW) p.rShR += Math.sin(lt * 11) * 0.3; pip.apply(lt, p);
    const k = sss(0, d, lt); aim(cam, V(lerp(2.4, 1.0, k), h0 + lerp(1.5, 2.4, k), lerp(4.0, 6.8, k)), V(lerp(-0.6, -2.5, k), h0 + lerp(1.5, 3.2, k), lerp(0, -6, k)), lerp(40, 50, k));
    return {look: LOOK(cam, head(pip), {aperture: 0.0014 * (1 - k)}), overlay: (ctx) => {
      const a = ss(tF - 0.1, tF + 0.2, lt); pill(ctx, 'FOLLOW PIP FOR MORE', 540, 420, {size: 58, bg: '#ffe15a', a, scale: 0.9 + 0.1 * EASE.back(a)});
      const fa = ss(d - 0.5, d, lt); if (fa > 0) { ctx.save(); ctx.globalAlpha = fa; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 1080, 1920); ctx.restore(); } }}; }};
}
