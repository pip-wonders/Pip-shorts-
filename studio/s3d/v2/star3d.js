import * as THREE from 'three';
import {ENV, lerp, clamp, ss, sss, V, rng, canvasTex, EASE} from './engine.js';
import {makeChar, poseAt, pose, outlined, BLACK, OUTLINE} from './char.js';
import * as Wd from './world.js';
import {spaceBase} from './shots_alien.js';
import {newScene, newCam, aim, toScreen, callout, pill, bigNumber, fmt} from './kit.js';
import {garden, sunTex, helmet} from './apple.js';
import {WORDS, S, END} from './timing_star.js';
const TAU = Math.PI * 2;
const lineWord = (li, re) => { const w = WORDS.find(w => w.l === li && re.test(w.w)); return w ? w.t : S[li]; };
const logF = (a, b, k) => Math.exp(lerp(Math.log(a), Math.log(b), k));
const SPACE = (extra = {}) => ({ao: false, aperture: 0, bloom: 0.9, bloomThreshold: 0.85, bloomRadius: 0.7, exposure: 1.0, vig: 0.42, ...extra});

// ============================================================ stars & planets
const STAR = {
  sun: {c: 0xfff0b0, glow: 0xffc860, rim: 0xffb040, lump: 0}, arcturus: {c: 0xffb070, glow: 0xff9040, rim: 0xff8030, lump: 0.02},
  rigel: {c: 0x8ab4ff, glow: 0x7aa8ff, rim: 0x5a8aff, lump: 0}, betel: {c: 0xff7048, glow: 0xff5a30, rim: 0xff4020, lump: 0.08},
  st218: {c: 0xe84a34, glow: 0xff4020, rim: 0xd02a10, lump: 0.07},
};
let _sunT = null;
export function makeStar3(kind, {seg = 96, seed = 1} = {}) {
  const P = STAR[kind]; const g = new THREE.Group();
  if (!_sunT) _sunT = sunTex();
  const geo = new THREE.SphereGeometry(1, seg, seg / 2);
  if (P.lump) { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); const n = Wd.vnoise(v.x * 2.2 + v.z * 1.3 + seed, v.y * 2.4 + 3, seed); v.multiplyScalar(1 + P.lump * (n - 0.5)); p.setXYZ(i, v.x, v.y, v.z); } geo.computeVertexNormals(); }
  const m = new THREE.MeshBasicMaterial({map: _sunT, color: P.c}); const body = new THREE.Mesh(geo, m); g.add(body);
  // big dark convection cells for the supergiants
  if (P.lump) { const ct = canvasTex(512, 256, (cx, w, h) => { const id = cx.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const n = Wd.fbm(x / 70, y / 70, seed + 3, 4); const a = clamp((0.52 - n) * 4); const i = (y * w + x) * 4; id.data[i] = 40; id.data[i + 1] = 8; id.data[i + 2] = 4; id.data[i + 3] = a * 170; } cx.putImageData(id, 0, 0); });
    const cells = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({map: ct, transparent: true, depthWrite: false})); cells.scale.setScalar(1.002); g.add(cells); g.userData.cells = cells; }
  const rim = Wd.atmosphere(1, P.rim, 2.2, 1.6); rim.scale.setScalar(0.99); g.add(rim);
  const g1 = Wd.glow(P.glow, 3.0, 0.75), g2 = Wd.glow(P.glow, 6.0, 0.3); g.add(g1, g2);
  g.userData = {...g.userData, body, m, g1, g2, rim};
  g.userData.tick = t => { body.rotation.y = t * 0.02; if (g.userData.cells) g.userData.cells.rotation.y = t * 0.026; };
  return g;
}
export function jupiterTex() { return canvasTex(1024, 512, (cx, w, h) => { const id = cx.createImageData(w, h); const cs = [[232, 208, 168], [200, 152, 112], [240, 224, 192], [176, 122, 84], [216, 176, 136]];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const tw = Wd.fbm(x / 60, y / 14, 6, 4); const b = Math.sin(y * 0.075 + tw * 3.2); const k = (b * 0.5 + 0.5) * 3.999; const i0 = Math.floor(k), f = k - i0; const c0 = cs[i0], c1 = cs[Math.min(4, i0 + 1)];
    let c = [lerp(c0[0], c1[0], f), lerp(c0[1], c1[1], f), lerp(c0[2], c1[2], f)]; const dx = (x - 640) / 70, dy = (y - 320) / 34, d = dx * dx + dy * dy; if (d < 1) { const k2 = 1 - d; c = [lerp(c[0], 200, k2), lerp(c[1], 80, k2), lerp(c[2], 58, k2)]; }
    const i = (y * w + x) * 4; id.data[i] = c[0]; id.data[i + 1] = c[1]; id.data[i + 2] = c[2]; id.data[i + 3] = 255; } cx.putImageData(id, 0, 0); }); }
let _jt = null;
export function jupiter(R = 1) { if (!_jt) _jt = jupiterTex(); const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(R, 96, 48), new THREE.MeshStandardMaterial({map: _jt, roughness: 0.9, envMap: ENV, envMapIntensity: 0.04})); g.add(b);
  const o = new THREE.Mesh(new THREE.SphereGeometry(R, 48, 24), OUTLINE); o.scale.setScalar(1.012); g.add(o); g.add(Wd.atmosphere(R, 0xffd8a0, 2.6, 0.8)); g.userData.body = b; return g; }
export const earthP = (R = 1, o = {}) => Wd.planet(R, {seed: 3, w: 1024, ...o});

// seamless granulation texture (bright cells, dark lanes)
let _gt = null;
export function granTex() { if (_gt) return _gt.clone(); const P = 8; _gt = canvasTex(512, 512, (cx, w, h) => { const id = cx.createImageData(w, h);
  const tn = (x, y) => { const u = x / w * P, v = y / h * P; const a = Wd.fbm(u, v, 3, 4), b = Wd.fbm(u - P, v, 3, 4), c = Wd.fbm(u, v - P, 3, 4), d = Wd.fbm(u - P, v - P, 3, 4); const fx = x / w, fy = y / h; return lerp(lerp(a, b, fx), lerp(c, d, fx), fy); };
  const cell = (x, y) => { const u = x / w * 24, v = y / h * 24; let m = 9; const xi = Math.floor(u), yi = Math.floor(v); for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const cx_ = ((xi + i) % 24 + 24) % 24, cy_ = ((yi + j) % 24 + 24) % 24; const hx = Wd.vnoise(cx_ * 7.1, cy_ * 3.3, 1) , hy = Wd.vnoise(cx_ * 2.7, cy_ * 5.9, 2); const dx = xi + i + hx - u, dy = yi + j + hy - v; m = Math.min(m, dx * dx + dy * dy); } return Math.sqrt(m); };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = cell(x, y), n = tn(x, y); const v = clamp(1.15 - c * 1.1) * (0.75 + 0.5 * n); const i = (y * w + x) * 4;
    id.data[i] = 255 * clamp(0.55 + v * 0.55); id.data[i + 1] = 255 * clamp(0.18 + v * 0.5); id.data[i + 2] = 255 * clamp(0.05 + v * 0.18); id.data[i + 3] = 255; } cx.putImageData(id, 0, 0); }); return _gt; }
// ============================================================ HOOK + SURF: the surface of the biggest star
export function surfaceScene() {
  const scene = newScene({bg: 0x0a0306, env: 0.15, fog: new THREE.Fog(0x8a2a14, 30, 190)}); const bgG = new THREE.Group(); scene.add(bgG); spaceBase(bgG, {seed: 41, sky: 2500});
  const R = 300; const st = granTex(); st.wrapS = st.wrapT = THREE.RepeatWrapping; st.repeat.set(30, 15);
  const surf = new THREE.Mesh(new THREE.SphereGeometry(R, 160, 80), new THREE.MeshBasicMaterial({map: st, color: 0xffffff, fog: true})); surf.position.y = -R; surf.rotation.x = Math.PI / 2; scene.add(surf);
  const ct = canvasTex(512, 256, (cx, w, h) => { const id = cx.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const n = Wd.fbm(x / 40, y / 40, 9, 4); const a = clamp((0.5 - n) * 3.5); const i = (y * w + x) * 4; id.data[i] = 60; id.data[i + 1] = 6; id.data[i + 2] = 2; id.data[i + 3] = a * 200; } cx.putImageData(id, 0, 0); });
  ct.wrapS = ct.wrapT = THREE.RepeatWrapping; ct.repeat.set(10, 5); const cells = new THREE.Mesh(new THREE.SphereGeometry(R + 0.05, 160, 80), new THREE.MeshBasicMaterial({map: ct, transparent: true, depthWrite: false, fog: true})); cells.position.y = -R; cells.rotation.x = Math.PI / 2; scene.add(cells);
  const pm = new THREE.MeshBasicMaterial({color: 0xff8a40, fog: true}); const r = rng(11); const loops = [];
  for (let i = 0; i < 10; i++) { const l = new THREE.Mesh(new THREE.TorusGeometry(4 + r() * 7, 0.3 + r() * 0.5, 10, 40, Math.PI), pm); const x = -90 + i * 20 + r() * 8, z = -12 - r() * 50; l.position.set(x, -0.6, z); l.rotation.y = r() * 1.2 - 0.6; l.userData.x0 = x; scene.add(l); loops.push(l);
    const gl = Wd.glow(0xff7030, 14, 0.25); gl.position.set(0, 5, 0); l.add(gl); }
  const sp = []; for (let i = 0; i < 400; i++) sp.push((r() - 0.5) * 120, r() * 14, -r() * 60 + 5); const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3));
  const sparks = new THREE.Points(sg, new THREE.PointsMaterial({color: 0xffc070, size: 0.18, map: Wd.glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); scene.add(sparks);
  const L = new THREE.DirectionalLight(0xff8a5a, 2.6); L.position.set(0, -1, 0.6); scene.add(L); scene.add(new THREE.HemisphereLight(0x6070c0, 0xff5020, 1.2));
  const pip = makeChar({seed: 61}); scene.add(pip.root);
  // light board + trail
  const board = new THREE.Group(); scene.add(board);
  const core = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.1, 0.6), new THREE.MeshBasicMaterial({color: 0xfff6e0})); board.add(core); const bgl = Wd.glow(0xfff0c0, 3.2, 0.9); board.add(bgl);
  const trail = []; for (let i = 0; i < 30; i++) { const d = Wd.glow(i % 2 ? 0xfff0c0 : 0xffd080, 1.6 - i * 0.04, 0.85 - i * 0.026); scene.add(d); trail.push(d); }
  return {scene, surf, st, ct, cells, loops, sparks, pip, board, trail, bgG};
}
export function shotHook() {
  const X = surfaceScene(); const {scene, pip, board, trail} = X; const cam = newCam(36, 0.05, 6000); board.visible = false; trail.forEach(d => d.visible = false);
  pip.root.position.set(0, 3, 0); pip.root.rotation.y = 0.2; helmet(pip);
  const PK = [[0, pose('float', {mouth: 'O', eyeS: 1.25})], [1.2, pose('shock', {mouth: 'O', squash: 1.05})], [2.0, pose('shock', {mouth: 'O'})], [2.4, pose('pointFwd', {rShF: 2.6, rEl: 0.1, headX: -0.3, mouth: 'open'}), 'back'], [4, pose('pointFwd', {rShF: 2.6, rEl: 0.1, headX: -0.35, mouth: 'open'})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); X.st.offset.x = lt * 0.002; X.ct.offset.x = lt * 0.004; pip.root.position.y = 3 + Math.sin(lt * 1.4) * 0.12; pip.root.rotation.z = Math.sin(lt * 0.9) * 0.08; pip.apply(lt, poseAt(PK, lt));
    const k = Math.pow(ss(0.3, 3.6, lt), 1.8); aim(cam, V(lerp(0.8, 18, k), lerp(4.1, 16, k), lerp(4.6, 52, k)), V(0, lerp(4.0, -4, k), lerp(0, -30, k)), lerp(36, 46, k), lerp(-0.06, 0.08, k));
    const ps = toScreen(pip.root.position.clone().add(V(0, 1.2, 0)), cam);
    const overlay = (ctx) => { if (k > 0.45) callout(ctx, 'PIP', ps, ps.x + 200, ps.y - 220, ss(2.2, 2.6, lt), {size: 40}); };
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position), aperture: lerp(0.002, 0.0005, k), maxblur: 0.01, bloom: 1.0, bloomThreshold: 0.9, bloomRadius: 0.7, exposure: 1.0, vig: 0.45, flash: 0.5 * (1 - ss(0, 0.2, lt))}, overlay}; }};
}
export function shotSurf(t0f = 0, tot = 3.5) {
  return () => { const X = surfaceScene(); const {scene, pip, board, trail} = X; const cam = newCam(40, 0.05, 6000); board.add(pip.root); pip.root.position.y = 0.05;
    const hp = new THREE.Vector3();
    return {scene, cam, update(lt) { Wd.tickAll(scene, lt); const sp = 26; X.st.offset.x = lt * sp * 24 / (TAU * 300); X.ct.offset.x = lt * sp * 10 / (TAU * 300);
      X.loops.forEach(l => { l.position.x = ((l.userData.x0 - lt * sp + 1200) % 200) - 100; }); X.sparks.position.x = -((lt * sp * 0.6) % 60);
      board.position.set(0, 3 + Math.sin(lt * 3) * 0.15, 0); board.rotation.set(0, 0, Math.sin(lt * 2.2) * 0.06);
      trail.forEach((d, i) => d.position.set(-0.9 - i * 0.45, board.position.y + Math.sin((lt - i * 0.02) * 3) * 0.15, Math.sin(i * 1.7 + lt * 9) * 0.05));
      pip.root.rotation.y = 0.75; const p = pose('happy', {lShR: 1.3, rShR: 1.3, lEl: 0.3, rEl: 0.3, lHip: 0.4, lKnee: 0.6, rHip: -0.2, rKnee: 0.4, spineX: 0.12, mouth: 'open', headZ: Math.sin(lt * 5) * 0.08});
      p.lShR += Math.sin(lt * 7) * 0.15; pip.apply(lt, poseAt([[0, p]], 0)); if (pip.tuftPiv) pip.tuftPiv.rotation.z = -0.8 + Math.sin(lt * 30) * 0.12;
      aim(cam, V(lerp(4.2, 5.0, lt / 1.8), 5.0, 9.2), V(-0.5, 4.0, 0), 40, 0.05 + Math.sin(lt * 2) * 0.015);
      return {look: {ao: false, focus: cam.position.distanceTo(board.position), aperture: 0.0012, maxblur: 0.01, bloom: 1.1, bloomThreshold: 0.85, bloomRadius: 0.7, exposure: 1.0, vig: 0.45, flash: 0.4 * (1 - ss(0, 0.15, lt))},
        overlay: (ctx) => clock(ctx, (lt + t0f) / tot)}; }}; };
}
export function clock(ctx, prog) { const h = clamp(prog) * 8.7; const hh = Math.floor(h), mm = Math.floor((h - hh) * 60); pill(ctx, `${hh}h ${String(mm).padStart(2, '0')}m`, 540, 1560, {size: 60, bg: '#ffffff'}); }

// ============================================================ BACKYARD (Pip, ruler, crowd)
export function rulerMesh() { const t = canvasTex(64, 512, (cx, w, h) => { cx.fillStyle = '#f2c14e'; cx.fillRect(0, 0, w, h); cx.fillStyle = '#17141c'; for (let y = 0; y <= h; y += 16) cx.fillRect(0, y, y % 64 === 0 ? 36 : 18, 3); cx.font = 'bold 22px sans-serif'; cx.save(); cx.translate(52, h / 2); cx.rotate(-Math.PI / 2); cx.textAlign = 'center'; cx.fillText('1 METER', 0, 0); cx.restore(); });
  return outlined(new THREE.BoxGeometry(0.2, 1.9, 0.06), new THREE.MeshStandardMaterial({map: t, roughness: 0.5}), 0.012); }
export function crowd(n) {
  const mk = (geo, mat) => { const m = new THREE.InstancedMesh(geo, mat, n); m.castShadow = true; m.frustumCulled = false; return m; };
  const body = new THREE.CapsuleGeometry(0.3, 0.45, 4, 10); body.translate(0, 1.0, 0);
  const head = new THREE.SphereGeometry(0.5, 18, 12); head.translate(0, 1.85, 0);
  const hair = new THREE.SphereGeometry(0.51, 18, 8, 0, TAU, 0, 1.0); hair.translate(0, 1.87, -0.02);
  const legs = new THREE.CylinderGeometry(0.05, 0.05, 0.7, 6); legs.translate(0, 0.35, 0);
  const ms = [mk(body, new THREE.MeshStandardMaterial({color: 0x5b7cf0, roughness: 0.6})), mk(head, new THREE.MeshStandardMaterial({color: 0xf0ebe0, roughness: 0.5})), mk(hair, new THREE.MeshStandardMaterial({color: 0x7a4e2d, roughness: 0.7})), mk(legs, new THREE.MeshStandardMaterial({color: 0x1a1622}))];
  const g = new THREE.Group(); ms.forEach(m => g.add(m)); g.userData.ms = ms; return g;
}
export function yard({crowdN = 0} = {}) {
  const G = garden(false); G.grow(10, 0); const {scene, H} = G;
  const pip = makeChar({seed: 62}); const px = 1.8, pz = 1.6; const h = H(px, pz); pip.root.position.set(px, h, pz); scene.add(pip.root);
  const ruler = rulerMesh(); ruler.position.set(px + 0.75, h + 0.95, pz + 0.05); scene.add(ruler);
  let cr = null; if (crowdN) { cr = crowd(crowdN); scene.add(cr); }
  return {...G, pip, ruler, crowd: cr, px, pz, h};
}
export function shotIntro() {
  const Y = yard(); const {scene, pip, ruler, h, px, pz} = Y; const cam = newCam(38, 0.05, 2000); const d = S[2] - S[1];
  const PK = [[0, pose('wave', {mouth: 'open'})], [d * 0.4, pose('wave', {mouth: 'smile', rShR: 2.3})], [d * 0.5, pose('hips', {lShR: 1.35, lEl: 0.15, lShF: 0.1, headY: 0.45, mouth: 'smile'}), 'back'], [d, pose('hips', {lShR: 1.35, lEl: 0.15, lShF: 0.1, headY: 0.4, mouth: 'smile'})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); const p = poseAt(PK, lt); if (lt < d * 0.45) p.rShR += Math.sin(lt * 10) * 0.25; pip.apply(lt, p);
    const rk = EASE.back(clamp((lt - d * 0.45) / 0.35)); ruler.scale.set(1, Math.max(0.001, rk), 1); ruler.position.y = h + 0.95 * rk;
    const k = sss(0, d, lt); aim(cam, V(px + lerp(1.6, 1.0, k), h + lerp(1.2, 1.4, k), pz + lerp(4.8, 4.0, k)), V(px + 0.35, h + lerp(1.25, 1.1, k), pz), 38);
    const rt = toScreen(V(px + 0.75, h + 1.9, pz), cam);
    return {look: {ao: true, focus: cam.position.distanceTo(pip.root.position), aperture: 0.0016, maxblur: 0.01, bloom: 0.5, bloomThreshold: 1.5, bloomRadius: 0.5, exposure: 1.0, vig: 0.35, flash: 0.5 * (1 - ss(0, 0.2, lt))},
      overlay: (ctx) => callout(ctx, '1 METER', rt, Math.min(900, rt.x + 160), rt.y - 120, ss(d * 0.55, d * 0.75, lt), {size: 44})}; }};
}
export function shotCrowd() {
  const N = 260; const Y = yard({crowdN: N}); const {scene, pip, ruler, h, px, pz, H} = Y; const cam = newCam(40, 0.05, 3000); const d = 2.56;
  const dir = V(0.72, 0, -0.69).normalize(); const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.atan2(dir.x, dir.z), 0)), Sc = new THREE.Vector3(), P0 = new THREE.Vector3();
  const PK = [[0, pose('hips', {lShR: 1.35, lEl: 0.15})], [0.35, pose('pointFwd', {rShF: 1.4, rShR: 0.4, headY: -0.5, mouth: 'open'}), 'back'], [d, pose('pointFwd', {rShF: 1.4, rShR: 0.4, headY: -0.55, mouth: 'O', eyeS: 1.2})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); pip.root.rotation.y = -0.5 * ss(0, 0.4, lt); pip.apply(lt, poseAt(PK, lt));
    const k = Math.pow(clamp(lt / d), 1.3);
    Y.crowd.userData.ms.forEach(m => { for (let i = 0; i < N; i++) { const ap = clamp(k * N * 1.12 - i); const s = EASE.back(clamp(ap)) * (ap > 0 ? 1 : 0) + 1e-4; const dd = 1.4 + i * 1.15; const x = px + dir.x * dd + Math.sin(i * 0.3) * 0.15, z = pz + dir.z * dd;
      const hop = Math.abs(Math.sin(lt * 8 + i * 0.5)) * 0.1 * (s > 0.5 ? 1 : 0); P0.set(x, H(x, z) + hop, z); Sc.setScalar(s); M4.compose(P0, Q, Sc); m.setMatrixAt(i, M4); } m.instanceMatrix.needsUpdate = true; });
    const ck = sss(0, d, lt); aim(cam, V(px + lerp(-2.5, -6, ck), h + lerp(1.8, 13, ck), pz + lerp(4.5, 10, ck)), V(px + lerp(0.8, 22, ck), h + lerp(1.2, 0, ck), pz + lerp(-0.6, -22, ck)), lerp(40, 50, ck));
    const n = Math.round(12e6 * Math.pow(clamp(lt / d), 5)) + Math.round(Math.min(N, k * N * 1.12));
    return {look: {ao: true, focus: 8, aperture: 0.0006, maxblur: 0.006, bloom: 0.5, bloomThreshold: 1.5, bloomRadius: 0.5, exposure: 1.0, vig: 0.35}, overlay: (ctx) => bigNumber(ctx, fmt(n), 540, 1540, {size: 110, a: ss(0.2, 0.5, lt), sub: 'PIPS IN A LINE'})}; }};
}
// ============================================================ LINEUP: every body at true relative size, bottom-aligned
export const RSUN = 696340;
export const BODIES = [{key: 'earth', name: 'EARTH', R: 6371}, {key: 'jupiter', name: 'JUPITER', R: 69911}, {key: 'sun', name: 'THE SUN', R: RSUN},
  {key: 'arcturus', name: 'ARCTURUS', R: 25.4 * RSUN}, {key: 'rigel', name: 'RIGEL', R: 78.9 * RSUN}, {key: 'betel', name: 'BETELGEUSE', R: 764 * RSUN}, {key: 'st218', name: 'STEPHENSON 2-18', R: 2150 * RSUN}];
function lineupScene(upto) {
  const scene = newScene({bg: 0, env: 0.05}); const st = spaceBase(scene, {seed: 81, sky: 2800});
  [[-900, 400, -2000, 1400, 81, [255, 80, 160], [120, 80, 255]], [1200, -300, -2200, 1600, 82, [80, 160, 255], [160, 90, 255]]].forEach(([x, y, z, s, sd, a, b]) => { const n = Wd.nebula(sd, a, b, s, 0.35); n.position.set(x, y, z); scene.add(n); });
  const objs = {}; const holder = new THREE.Group(); scene.add(holder);
  if (upto >= 0) { objs.earth = earthP(1, {seg: 96}); const moon = Wd.planet(0.27, {seed: 9, ocean: [150, 150, 150], deep: [120, 120, 120], land: [180, 180, 175], land2: [140, 140, 140], snow: false, clouds: false, atmoS: 0.15, w: 512, seg: 48}); moon.position.set(-2.2, 1.3, -3.5); objs.earth.add(moon); objs.earth.userData.moon = moon; }
  if (upto >= 1) objs.jupiter = jupiter(1);
  for (const k of ['sun', 'arcturus', 'rigel', 'betel', 'st218']) if (BODIES.findIndex(b => b.key === k) <= upto) objs[k] = makeStar3(k, {seed: k.length});
  for (const k in objs) holder.add(objs[k]);
  const L = new THREE.DirectionalLight(0xfff4e8, 2.4); L.position.set(-3, 2, 4); scene.add(L); scene.add(new THREE.AmbientLight(0x404870, 0.35));
  const place = (F) => { for (const b of BODIES) { const o = objs[b.key]; if (!o) continue; const s = b.R / F; o.visible = s > 2e-4 && s < 4e3; o.scale.setScalar(Math.max(s, 1e-9)); o.position.set(0, s, -s); } };
  return {scene, objs, place, L, st};
}
function lineupShot(upto, fromI, toI, {extra = null, counter = null, markersFor = [], camSwing = 0.25} = {}) {
  return () => { const X = lineupScene(upto); const {scene, objs} = X; const cam = newCam(40, 0.01, 8000); const e = extra ? extra(X) : null;
    return {scene, cam, d: 0, update(lt, gt, d) {
      Wd.tickAll(scene, lt); const k = ss(0, d * 0.55, lt); const F = logF(BODIES[fromI].R, BODIES[toI].R, k); X.place(F);
      if (objs.earth) { objs.earth.userData.spin(lt, 0.12); } if (objs.jupiter) objs.jupiter.userData.body.rotation.y = lt * 0.2;
      const sw = Math.sin(lt * 0.4) * camSwing; aim(cam, V(0.35 + sw, 1.32, 4.9), V(0, 1.06, -0.6), 40, -0.03);
      if (e) e(lt, d, F, cam);
      const overlay = (ctx) => { markersFor.forEach((key, j) => { const b = BODIES.find(b => b.key === key); const o = objs[key]; if (!o) return; const s = b.R / F; if (s > 0.12) return; const p = toScreen(o.position.clone().add(V(0, s, 0)), cam);
          callout(ctx, b.name, {...p, vis: true}, p.x - 240 + j * 150, p.y - 170 - j * 170, ss(d * 0.35, d * 0.55, lt), {size: 38}); });
        if (counter) counter(ctx, lt, d); };
      return {look: SPACE({flash: 0}), overlay}; }}; };
}
export const shotEarth = lineupShot(0, 0, 0, {camSwing: 0.1, extra: (X) => { return (lt, d, F, cam) => { X.objs.earth.userData.moon.visible = true; }; },
  counter: (ctx, lt, d) => { bigNumber(ctx, '12,000,000', 540, 1540, {size: 110, sub: 'PIPS ACROSS EARTH'}); }});
// line of Pips across Earth (overlay dotted line)
export function shotEarthLine() { const base = shotEarth(); return {scene: base.scene, cam: base.cam, update(lt, gt, d) { const r = base.update(lt, gt, d); const cam = base.cam; const o0 = r.overlay;
  r.overlay = (ctx) => { const c = toScreen(V(0, 1, -1), cam), e = toScreen(V(1, 1, -1), cam); const rad = e.x - c.x; const k = ss(0.1, d * 0.85, lt); ctx.save();
    for (let x = -rad; x <= -rad + 2 * rad * k; x += 14) { ctx.fillStyle = Math.floor(x / 14) % 2 ? '#ffe15a' : '#ffffff'; ctx.beginPath(); ctx.arc(c.x + x, c.y, 4.5, 0, TAU); ctx.fill(); } ctx.restore(); o0(ctx); };
  r.look.flash = 0.6 * (1 - ss(0, 0.2, lt)); return r; }}; }
// Jupiter: a stream of Earths pours in
export const shotJupiter = lineupShot(1, 0, 1, {markersFor: ['earth'], extra: (X) => {
  const NE = 140; const mini = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 24, 16), X.objs.earth.userData.mat, NE); mini.frustumCulled = false; X.scene.add(mini);
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Sv = new THREE.Vector3(), Pv = new THREE.Vector3();
  return (lt, d, F) => { const kk = ss(d * 0.45, d * 0.97, lt); const jp = X.objs.jupiter.position, js = X.objs.jupiter.scale.x, es = 6371 / F;
    for (let i = 0; i < NE; i++) { const u = clamp(kk * 1.6 - i / NE * 0.9); const a = i * 2.39996; const st = V(jp.x + Math.cos(a) * js * 1.6, jp.y + js * 1.3 + Math.sin(a) * js * 0.5, jp.z + js * 1.4);
      Pv.copy(st).lerp(jp, EASE.in(u)); const s = es * (u > 0 && u < 0.97 ? 1 : 0); Sv.setScalar(Math.max(s, 1e-6)); M4.compose(Pv, Q, Sv); mini.setMatrixAt(i, M4); } mini.instanceMatrix.needsUpdate = true; mini.visible = kk > 0; }; },
  counter: (ctx, lt, d) => bigNumber(ctx, fmt(1300 * ss(d * 0.45, d * 0.97, lt)), 540, 1560, {size: 110, a: ss(d * 0.42, d * 0.5, lt), sub: 'EARTHS INSIDE'})});
export const shotSun = lineupShot(2, 1, 2, {markersFor: ['jupiter', 'earth'], counter: (ctx, lt, d) => bigNumber(ctx, fmt(1.3e6 * Math.pow(ss(d * 0.4, d * 0.95, lt), 2)), 540, 1560, {size: 110, a: ss(d * 0.4, d * 0.5, lt), sub: 'EARTHS INSIDE'})});
const multShot = (i, label, re, li) => lineupShot(i, i - 1, i, {markersFor: ['sun'], counter: (ctx, lt, d) => { const tw = lineWord(li, re) - S[li]; bigNumber(ctx, label, 540, 1560, {size: 120, a: ss(tw - 0.05, tw + 0.25, lt), scale: 0.85 + 0.15 * EASE.back(clamp((lt - tw) / 0.3)), sub: BODIES[i].name}); }});
export const shotArcturus = multShot(3, '25× WIDER', /^twenty/, 5);
export const shotRigel = multShot(4, '79× WIDER', /^eighty/, 6);
export const shotSt218 = lineupShot(6, 5, 6, {markersFor: ['betel', 'sun'], counter: (ctx, lt, d) => { const tw = lineWord(8, /^thousand/) - S[8]; bigNumber(ctx, '2,150×', 540, 1560, {size: 140, a: ss(tw - 0.2, tw + 0.15, lt), scale: 0.85 + 0.15 * EASE.back(clamp((lt - tw + 0.2) / 0.3)), sub: 'WIDER THAN THE SUN'}); }});

// ============================================================ BETELGEUSE replaces the Sun (AU)
export function rocket() { const g = new THREE.Group(); const w = new THREE.MeshStandardMaterial({color: 0xf4f4f8, roughness: 0.35, envMap: ENV, envMapIntensity: 0.6}), r = new THREE.MeshStandardMaterial({color: 0xe84a5f, roughness: 0.4});
  g.add(outlined(new THREE.CylinderGeometry(0.3, 0.3, 1.2, 20), w, 0.03)); const n = outlined(new THREE.ConeGeometry(0.3, 0.55, 20), r, 0.03); n.position.y = 0.87; g.add(n);
  for (let i = 0; i < 3; i++) { const f = outlined(new THREE.BoxGeometry(0.05, 0.4, 0.35), r, 0.02); const a = i / 3 * TAU; f.position.set(Math.cos(a) * 0.3, -0.45, Math.sin(a) * 0.3); f.rotation.y = -a; g.add(f); }
  const win = new THREE.Mesh(new THREE.CircleGeometry(0.13, 20), new THREE.MeshBasicMaterial({color: 0x8ad8ff})); win.position.set(0, 0.2, 0.301); g.add(win);
  const fl = Wd.glow(0xffb040, 1.4, 1); fl.position.y = -0.95; g.add(fl); g.userData.fl = fl; return g; }
export function shotBetel() {
  const scene = newScene({bg: 0, env: 0.1}); spaceBase(scene, {seed: 91, sky: 2500}); const cam = newCam(46, 0.01, 6000); const li = 7;
  const sun = makeStar3('sun'); sun.scale.setScalar(0.08); scene.add(sun); const betel = makeStar3('betel', {seed: 4}); betel.scale.setScalar(0.001); scene.add(betel);
  const PL = [['MERCURY', 0.39, 0.03, 0xb8a890], ['VENUS', 0.72, 0.045, 0xf0d090], ['EARTH', 1.0, 0.05, null], ['MARS', 1.52, 0.04, 0xe0603a], ['JUPITER', 5.2, 0.14, 'j']];
  const planets = PL.map(([n, a, r, c], i) => { const ring = new THREE.Mesh(new THREE.TorusGeometry(a, 0.006 + a * 0.0025, 6, 200), new THREE.MeshBasicMaterial({color: 0x8a96c8, transparent: true, opacity: 0.7})); ring.rotation.x = Math.PI / 2; scene.add(ring);
    const m = c === null ? earthP(r, {seg: 48, w: 512}) : c === 'j' ? jupiter(r) : outlined(new THREE.SphereGeometry(r, 32, 16), new THREE.MeshStandardMaterial({color: c, roughness: 0.8}), 0.004); scene.add(m); return {name: n, a, r, m, ring, ph: i * 1.3 + 0.4}; });
  const r = rng(5), ap = []; for (let i = 0; i < 1600; i++) { const a = r() * TAU, d = 2.2 + r() * 1.1; ap.push(Math.cos(a) * d, (r() - 0.5) * 0.06, Math.sin(a) * d); }
  const ag = new THREE.BufferGeometry(); ag.setAttribute('position', new THREE.Float32BufferAttribute(ap, 3)); scene.add(new THREE.Points(ag, new THREE.PointsMaterial({color: 0xa098a8, size: 0.03})));
  const L = new THREE.PointLight(0xfff0d0, 6, 0, 1.2); scene.add(L); scene.add(new THREE.AmbientLight(0x404060, 0.5));
  const rk = rocket(); rk.scale.setScalar(0.06); rk.visible = false; scene.add(rk); const pipMini = makeChar({seed: 63}); pipMini.root.scale.setScalar(0.035); scene.add(pipMini.root); pipMini.root.visible = false;
  const tName = {}; for (const [n, re] of [['MERCURY', /^Mercury/], ['VENUS', /^Venus/], ['EARTH', /^Earth/], ['MARS', /^Mars/]]) tName[n] = lineWord(li, re) - S[li];
  const tGrow0 = lineWord(li, /^replaced/) - S[li];
  return {scene, cam, update(lt, gt, d) { Wd.tickAll(scene, lt);
    const keys = [[tGrow0 - 0.1, 0.08], [tName.MERCURY, 0.40], [tName.VENUS, 0.73], [tName.EARTH, 1.01], [tName.MARS, 1.53], [d, 3.55]];
    let R = 0.001; if (lt > keys[0][0]) { R = 3.55; for (let j = 1; j < keys.length; j++) if (lt < keys[j][0]) { const u = (lt - keys[j - 1][0]) / (keys[j][0] - keys[j - 1][0]); R = lerp(keys[j - 1][1], keys[j][1], j === keys.length - 1 ? EASE.out(u) : u); break; } }
    betel.scale.setScalar(Math.max(R, 0.001)); betel.visible = lt > keys[0][0] - 0.05; sun.visible = R < 0.085; L.color.setHex(R > 0.1 ? 0xff7a50 : 0xfff0d0);
    planets.forEach(p => { const an = p.ph + lt * 0.3 / Math.pow(p.a, 1.5); p.m.position.set(Math.cos(an) * p.a, 0, Math.sin(an) * p.a); p.m.visible = R < p.a - p.r * 0.5; p.ring.visible = R < p.a; if (p.m.userData.spin) p.m.userData.spin(lt, 0.3); });
    const e = planets[2].m.position; const tl = tName.EARTH - 1.1; const ru = clamp((lt - tl) / 2.4); rk.visible = lt > tl; pipMini.root.visible = lt > tl - 0.8 && lt < tl;
    pipMini.root.position.copy(e).add(V(0, 0.05, 0)); pipMini.apply(lt, poseAt([[0, pose('shock', {mouth: 'O'})]], 0));
    if (rk.visible) { const dir = e.clone().normalize(); rk.position.copy(e).addScaledVector(dir, EASE.out(ru) * 3.2).add(V(0, 0.06 + ru * 0.5, 0)); rk.lookAt(rk.position.clone().add(dir)); rk.rotateX(Math.PI / 2); rk.userData.fl.scale.setScalar(1.2 + 0.4 * Math.sin(lt * 40)); }
    const k = sss(0, d, lt); aim(cam, V(lerp(-0.4, 1.2, k), lerp(2.0, 9.2, k), lerp(2.8, 11.5, k)), V(0, 0, lerp(-0.2, 0, k)), 46, 0.05);
    const overlay = (ctx) => {
      for (const p of planets.slice(0, 4)) { const tn = tName[p.name]; const a = ss(tn - 0.05, tn + 0.12, lt) * (1 - ss(tn + 0.8, tn + 1.0, lt)); const pm = toScreen(p.m.position, cam); pill(ctx, p.name, pm.x, pm.y - 90, {size: 42, bg: '#ff8a6a', a, scale: 0.7 + 0.3 * EASE.back(clamp((lt - tn) / 0.2))}); }
      const sp = toScreen(V(0, 0, 0), cam); if (lt < tGrow0 + 0.2) callout(ctx, 'THE SUN', sp, sp.x + 230, sp.y - 260, ss(0.2, 0.5, lt), {size: 40});
      if (rk.visible && ru < 1) { const rp = toScreen(rk.position, cam); callout(ctx, 'PIP ESCAPES!', rp, Math.min(820, rp.x + 160), rp.y + 200, ss(tl + 0.2, tl + 0.5, lt) * (1 - ss(tl + 2.0, tl + 2.3, lt)), {size: 40}); }
      const ba = ss(tGrow0, tGrow0 + 0.3, lt) * (1 - ss(tName.MERCURY - 0.2, tName.MERCURY, lt)); pill(ctx, 'BETELGEUSE', 540, 1560, {size: 56, bg: '#ff7a50', a: ba, scale: 0.8 + 0.2 * EASE.back(clamp((lt - tGrow0) / 0.3))}); };
    return {look: SPACE({bloomThreshold: 0.8}), overlay}; }};
}
// ============================================================ light laps the giant
export function shotLap(tot) {
  return () => { const scene = newScene({bg: 0, env: 0.05}); spaceBase(scene, {seed: 95, sky: 2500}); const cam = newCam(44, 0.01, 6000);
    const st = makeStar3('st218', {seed: 5}); scene.add(st);
    const ph = Wd.glow(0xffffff, 0.3, 1); scene.add(ph); const core = new THREE.Mesh(new THREE.SphereGeometry(0.02, 12, 8), new THREE.MeshBasicMaterial({color: 0xffffff})); scene.add(core);
    const trail = []; for (let i = 0; i < 120; i++) { const d = Wd.glow(0xfff0b0, 0.12, 0.9 - i / 140); scene.add(d); trail.push(d); }
    const tilt = 0.32, Rp = 1.14; const at = (a) => V(Math.cos(a) * Rp, 0, Math.sin(a) * Rp).applyAxisAngle(V(1, 0, 0), tilt);
    return {scene, cam, update(lt, gt, d) { Wd.tickAll(scene, lt); const prog = lt / tot; const a0 = -Math.PI / 2 + prog * TAU; ph.position.copy(at(a0)); core.position.copy(ph.position); trail.forEach((s, i) => s.position.copy(at(a0 - i * 0.01)));
      aim(cam, V(0.2, 0.9, 5.6 - lt * 0.15), V(0, -0.1, 0), 44);
      const ps = toScreen(ph.position, cam);
      return {look: SPACE({flash: 0.5 * (1 - ss(0, 0.2, lt))}), overlay: (ctx) => { clock(ctx, prog); if (ps.vis) callout(ctx, 'LIGHT', ps, ps.x < 540 ? ps.x + 180 : ps.x - 180, ps.y - 200, ss(0.2, 0.5, lt), {size: 40}); }}; }}; };
}
// ============================================================ OUTRO: still one meter tall
export function shotOutro() {
  const Y = yard(); const {scene, pip, ruler, h, px, pz} = Y; const cam = newCam(38, 0.05, 2000); const tw = lineWord(10, /^Still/) - S[10];
  const PK = [[0, pose('curious', {headX: -0.4, headY: 0.2, mouth: 'flat'})], [tw, pose('curious', {headX: -0.4, mouth: 'flat'})], [tw + 0.3, pose('shrug', {mouth: 'smirk'}), 'back'], [tw + 1.6, pose('shrug', {mouth: 'smirk'})], [tw + 1.9, pose('wave', {mouth: 'open'}), 'back'], [9, pose('wave', {mouth: 'smile'})]];
  return {scene, cam, update(lt, gt, d) { Wd.tickAll(scene, lt + 5); const p = poseAt(PK, lt); if (lt > tw + 1.9) p.rShR += Math.sin(lt * 9) * 0.25; pip.apply(lt, p);
    const k = sss(0, d, lt); aim(cam, V(px + lerp(0.6, 1.2, k), h + lerp(0.5, 1.5, k), pz + lerp(3.0, 5.0, k)), V(px + 0.3, h + lerp(1.8, 1.15, k), pz), lerp(44, 38, k));
    const fa = ss(tw + 2.1, tw + 2.4, lt); const fade = ss(d - 0.7, d, lt);
    return {look: {ao: true, focus: cam.position.distanceTo(pip.root.position), aperture: 0.0016, maxblur: 0.01, bloom: 0.5, bloomThreshold: 1.5, bloomRadius: 0.5, exposure: 1.0, vig: 0.35, fade, flash: 0.4 * (1 - ss(0, 0.2, lt))},
      overlay: (ctx) => { pill(ctx, 'FOLLOW PIP FOR MORE', 540, 1500, {size: 64, bg: '#ffe15a', a: fa * (1 - fade), scale: 0.85 + 0.15 * EASE.back(clamp((lt - tw - 2.1) / 0.35))}); }}; }};
}
