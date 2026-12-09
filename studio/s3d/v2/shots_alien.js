import * as THREE from 'three';
import {ENV, lerp, clamp, ss, sss, track, V, rng, canvasTex, noise1, EASE, noiseCanvas} from './engine.js';
import {makeChar, poseAt, P, pose, outlined, BLACK, OUTLINE, enableSlice} from './char.js';
import * as Wd from './world.js';
import {milkyWaySky} from './shots3.js';
import {hillWorld} from './shots1.js';
import {newScene, newCam, aim, camPath, toScreen, callout, pill, bigNumber, fmt, ring} from './kit.js';

// ---------------------------------------------------------------- helpers
export function spaceBase(scene, {sky = 1200, stars = 3500, seed = 5} = {}) { scene.add(milkyWaySky(sky)); const st = Wd.starPoints(stars, sky * 0.95, seed, 2.2); scene.add(st); return st; }
export function redX(ctx, x, y, s, a) {
  if (a <= 0) return; const k = EASE.back(clamp(a)); ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.rotate(-0.05);
  ctx.lineCap = 'round'; ctx.strokeStyle = '#17141c'; ctx.lineWidth = 64; ctx.beginPath(); ctx.moveTo(-s, -s); ctx.lineTo(s, s); ctx.moveTo(s, -s); ctx.lineTo(-s, s); ctx.stroke();
  ctx.strokeStyle = '#ff3045'; ctx.lineWidth = 42; ctx.stroke(); ctx.restore();
}
export function brackets(ctx, x, y, r, a, col = '#7affb0') {
  if (a <= 0) return; ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = col; ctx.lineWidth = 9; ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 10; const L = r * 0.4;
  for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { ctx.beginPath(); ctx.moveTo(x + sx * r, y + sy * (r - L)); ctx.lineTo(x + sx * r, y + sy * r); ctx.lineTo(x + sx * (r - L), y + sy * r); ctx.stroke(); }
  ctx.restore();
}
export function crosshair(ctx, a) {
  ctx.save(); ctx.globalAlpha = 0.55 * a; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(540, 960 - 260); ctx.lineTo(540, 960 - 60); ctx.moveTo(540, 960 + 60); ctx.lineTo(540, 960 + 260); ctx.moveTo(540 - 260, 960); ctx.lineTo(540 - 60, 960); ctx.moveTo(540 + 60, 960); ctx.lineTo(540 + 260, 960); ctx.stroke();
  ctx.font = '30px Pop'; ctx.fillStyle = '#9affc0'; ctx.globalAlpha = 0.8 * a; ctx.textAlign = 'left'; ctx.fillText('TARGET: EARTH', 300, 1430); ctx.fillText('DIST: 70M LY', 300, 1470);
  ctx.restore();
}
// T-rex
export function dino({body = 0x5fbf5a, belly = 0xe8e0a0, scale = 1} = {}) {
  const g = new THREE.Group(); const sk = Wd.std(body, 0.75), bl = Wd.std(belly, 0.8);
  const hipP = new THREE.Group(); hipP.position.y = 1.35; g.add(hipP);
  const torso = outlined(new THREE.CapsuleGeometry(0.55, 1.1, 8, 20), sk, 0.03); torso.rotation.z = Math.PI / 2 - 0.35; torso.position.set(0.25, 0.25, 0); hipP.add(torso);
  const tail = outlined(new THREE.ConeGeometry(0.45, 2.2, 16), sk, 0.03); tail.rotation.z = Math.PI / 2 + 0.25; tail.position.set(-1.35, -0.05, 0); hipP.add(tail);
  const neck = new THREE.Group(); neck.position.set(1.0, 0.75, 0); hipP.add(neck);
  const head = new THREE.Group(); head.position.set(0.25, 0.35, 0); neck.add(head);
  const skull = outlined(new THREE.CapsuleGeometry(0.33, 0.55, 8, 16), sk, 0.025); skull.rotation.z = Math.PI / 2; head.add(skull);
  const jawP = new THREE.Group(); jawP.position.set(-0.2, -0.15, 0); head.add(jawP);
  const jaw = outlined(new THREE.CapsuleGeometry(0.2, 0.5, 6, 12), bl, 0.02); jaw.rotation.z = Math.PI / 2; jaw.position.set(0.35, -0.05, 0); jawP.add(jaw);
  for (let i = 0; i < 5; i++) { const t = new THREE.Mesh(new THREE.ConeGeometry(0.035, 0.1, 6), Wd.std(0xffffff, 0.4)); t.rotation.x = Math.PI; t.position.set(0.15 + i * 0.12, -0.22, 0.2); head.add(t); const t2 = t.clone(); t2.position.z = -0.2; head.add(t2); }
  for (const sz of [-1, 1]) { const ew = new THREE.Mesh(new THREE.SphereGeometry(0.1, 16, 10), Wd.std(0xffffff, 0.3)); ew.position.set(0.05, 0.16, sz * 0.25); head.add(ew); const ep = new THREE.Mesh(new THREE.SphereGeometry(0.055, 12, 8), BLACK); ep.position.set(0.1, 0.17, sz * 0.31); head.add(ep);
    const arm = outlined(new THREE.CapsuleGeometry(0.06, 0.25, 4, 8), sk, 0.01); arm.position.set(0.95, 0.05, sz * 0.35); arm.rotation.z = -0.9; hipP.add(arm); }
  for (let i = 0; i < 6; i++) { const sp = new THREE.Mesh(new THREE.ConeGeometry(0.08, 0.2, 6), Wd.std(0xe8803a, 0.6)); sp.position.set(0.9 - i * 0.4, 0.75 - i * 0.08, 0); hipP.add(sp); }
  const legs = [];
  for (const sz of [-1, 1]) { const hp = new THREE.Group(); hp.position.set(0, -0.1, sz * 0.38); hipP.add(hp);
    const th = outlined(new THREE.CapsuleGeometry(0.22, 0.45, 6, 12), sk, 0.02); th.position.y = -0.35; hp.add(th);
    const kn = new THREE.Group(); kn.position.y = -0.7; hp.add(kn);
    const sh = outlined(new THREE.CapsuleGeometry(0.12, 0.4, 6, 10), sk, 0.015); sh.position.y = -0.25; kn.add(sh);
    const ft = outlined(new THREE.BoxGeometry(0.45, 0.12, 0.25), sk, 0.015); ft.position.set(0.15, -0.5, 0); kn.add(ft); legs.push({hp, kn}); }
  g.traverse(o => { if (o.isMesh && o.material !== OUTLINE) o.castShadow = true; });
  g.scale.setScalar(scale);
  g.userData.roarK = 0;
  g.userData.walk = (t, amt = 1) => { const ph = t * 5; amt *= (1 - g.userData.roarK);
    legs.forEach((l, i) => { const s = Math.sin(ph + i * Math.PI); l.hp.rotation.z = s * 0.5 * amt; l.kn.rotation.z = -Math.max(0, -Math.cos(ph + i * Math.PI)) * 0.7 * amt; });
    hipP.position.y = 1.35 + Math.abs(Math.cos(ph)) * 0.08 * amt; hipP.rotation.z = Math.sin(ph * 2) * 0.03;
    neck.rotation.z = Math.sin(ph) * 0.08 + g.userData.roarK * 0.35; jawP.rotation.z = -Math.max(0, Math.sin(t * 3)) * 0.35 * (1 - g.userData.roarK) - g.userData.roarK * 0.75; head.rotation.x = Math.sin(t * 40) * 0.04 * g.userData.roarK; };
  return g;
}
export function brainModel() {
  const g = new THREE.Group(); const m = Wd.std(0xff9ab8, 0.5, 0, {emissive: 0xff4a8a, emissiveIntensity: 0.35});
  for (const [x, y, z, r] of [[0, 0.05, 0, 0.17], [0.12, 0.02, 0.05, 0.13], [-0.12, 0.02, 0.05, 0.13], [0.05, 0.12, -0.08, 0.13], [-0.06, 0.12, -0.06, 0.12], [0, -0.06, 0.08, 0.11]]) {
    const s = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), m); s.position.set(x, y, z); g.add(s); }
  for (let i = 0; i < 7; i++) { const t = new THREE.Mesh(new THREE.TorusGeometry(0.12 + (i % 3) * 0.03, 0.012, 6, 20, 2), Wd.std(0xd0507a, 0.6)); t.position.set((i - 3) * 0.04, 0.08, 0.02); t.rotation.set(i, i * 0.7, 0); g.add(t); }
  const gl = Wd.glow(0xfff0b0, 0.55, 0.9); gl.position.set(0, 0.05, 0.05); g.add(gl); g.userData.glow = gl;
  return g;
}
export function lightBeam(len, r = 0.5, color = 0xbfe8ff) {
  const g = new THREE.Group();
  const core = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.35, r * 0.35, len, 32, 1, true), new THREE.MeshBasicMaterial({color: 0xd8f2ff, transparent: true, opacity: 0.55}));
  core.rotation.z = Math.PI / 2; g.add(core);
  const halo = Wd.beam(len, r * 1.4, r * 1.4, color, 0.3); halo.rotation.z = Math.PI / 2; halo.position.x = -len / 2; g.add(halo);
  const r1 = rng(3), pos = []; const N = 900; for (let i = 0; i < N; i++) { const a = r1() * 6.28, rr = r * (0.6 + r1() * 1.3); pos.push((r1() - .5) * len, Math.cos(a) * rr, Math.sin(a) * rr); }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); const base = pos.slice();
  const pts = new THREE.Points(pg, new THREE.PointsMaterial({color, size: 0.12, map: Wd.glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); g.add(pts);
  g.userData.tick = (t) => { const a = pg.attributes.position; for (let i = 0; i < N; i++) { let x = base[i * 3] + t * 14; x = ((x + len / 2) % len + len) % len - len / 2; a.setX(i, x); } a.needsUpdate = true; };
  return g;
}

// ================================================================ S1 Moon
export function shotMoon() {
  const scene = newScene({bg: 0, env: 0.15}); const cam = newCam(40, 0.05, 1500);
  spaceBase(scene, {seed: 11});
  const crater = (x, z) => { let h = 0; for (const [cx, cz, r] of [[6, -8, 4], [-9, -14, 6], [3, 9, 3], [-5, 4, 2.5], [14, 3, 5], [-16, -3, 4]]) { const d = Math.hypot(x - cx, z - cz) / r; h += d < 1 ? (d * d - 1) * r * 0.25 : (d < 1.35 ? Math.sin((d - 1) / 0.35 * Math.PI) * r * 0.08 : 0); } return h + 0.6 * (Wd.fbm(x * 0.08, z * 0.08, 7, 4) - 0.5); };
  const ter = Wd.terrain(260, 200, crater, (x, y, z) => { const n = Wd.fbm(x * 0.3, z * 0.3, 2, 3); const c = 0.48 + n * 0.25 + y * 0.03; return new THREE.Color(c, c, c * 1.03); }, {flat: false}); scene.add(ter);
  const rr = rng(4); for (let i = 0; i < 26; i++) { const x = (rr() - .5) * 40, z = (rr() - .5) * 40; if (Math.hypot(x, z) < 2) continue; const r = Wd.rock(0.15 + rr() * 0.6, 0x8a8a90, i + 10, 1, 0.6); r.position.set(x, crater(x, z), z); scene.add(r); }
  const earth = Wd.planet(9, {seed: 3, w: 2048, atmoS: 1.6}); earth.position.set(-14, 34, -70); scene.add(earth);
  const flag = new THREE.Group(); { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.6), Wd.std(0xdddddd, 0.3, 0.6)); p.position.y = 0.8; flag.add(p); const f = Wd.box(0.7, 0.42, 0.02, Wd.std(0x5b7cf0, 0.7), 0.01); f.position.set(0.36, 1.35, 0); flag.add(f); }
  flag.position.set(-1.5, crater(-1.5, -0.8), -0.8); scene.add(flag);
  const sun = Wd.sunLight(scene, {color: 0xffffff, intensity: 2.5, pos: [8, 6, 5], target: [0, 0, 0], size: 8}); scene.add(new THREE.AmbientLight(0x303050, 0.6));
  const earthShine = new THREE.DirectionalLight(0x7aa8ff, 0.8); earthShine.position.set(-14, 34, -70); scene.add(earthShine);
  const pip = makeChar({seed: 21}); pip.root.position.set(0, crater(0, 0), 0); scene.add(pip.root);
  const PK = [[0, pose('curious', {headX: -0.55, headY: -0.35, eyeY: 0.04})], [1.2, pose('happy', {headX: -0.6, headY: -0.4, eyeY: 0.04, eyeX: -0.02})], [2.6, pose('worried', {headX: -0.1}), 'io'],
    [3.0, pose('worried', {squash: 0.95, rShF: 0.5}), 'io'], [3.4, pose('pointFwd', {mouth: 'smirk'}), 'back'], [4.2, pose('pointFwd', {mouth: 'smile', rShF: 1.55})], [6, pose('pointFwd')]];
  const rotK = [[0, -0.5], [2.6, -0.5], [3.3, 0.1, 'back'], [6, 0.1]];
  const h0 = crater(0, 0);
  const CK = [[0, V(2.8, h0 + 0.6, 6.5), V(-3, h0 + 6, -10), 50], [2.7, V(2.2, h0 + 1.0, 5.2), V(-1.2, h0 + 3.5, -6), 46, 'io'], [3.3, V(0.6, h0 + 1.7, 3.6), V(0, h0 + 1.6, 0), 40, 'io'], [5.0, V(0.45, h0 + 1.75, 3.0), V(0, h0 + 1.65, 0), 38, 'io']];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); earth.userData.spin(lt, 0.03);
    pip.root.rotation.y = track(rotK, lt); pip.apply(lt, poseAt(PK, lt)); camPath(cam, CK, lt);
    return {look: {ao: false, focus: cam.position.distanceTo(V(0, h0 + 1.6, 0)), aperture: lt > 3 ? 0.001 : 0, bloom: 0.6, bloomThreshold: 1.6, exposure: 1.0, vig: 0.38}}; }};
}

// ================================================================ alien world (S2, S3, S4 reactions)
export function alienWorld() {
  const scene = newScene({bg: 0x2a0a40, env: 0.3, fog: new THREE.Fog(0x7a3a9a, 40, 220)});
  scene.add(Wd.gradientSky('#1a0838', '#7a2a8a', '#ff9ac0', 800));
  const st = Wd.starPoints(1500, 780, 31, 2.0); st.material.uniforms.fade.value = 0.6; scene.add(st);
  for (const [x, y, z, s, sd, oc] of [[-120, 160, -400, 60, 41, [80, 220, 200]], [200, 90, -500, 30, 42, [255, 170, 90]]]) { const p = Wd.planet(s, {seed: sd, ocean: oc, deep: oc.map(v => v * 0.7), land: [240, 220, 250], land2: [200, 160, 230], outline: false, clouds: false, atmo: 0xffffff, atmoS: 0.5, w: 512}); p.position.set(x, y, z); scene.add(p); }
  const H = (x, z) => 0.8 * Wd.fbm(x * 0.05, z * 0.05, 13, 4) + Math.max(0, Math.hypot(x, z) - 40) * 0.06;
  const ter = Wd.terrain(400, 160, H, (x, y, z) => { const n = Wd.fbm(x * 0.2, z * 0.2, 3, 3); return new THREE.Color(0.15 + n * 0.2, 0.55 + n * 0.25, 0.55 + n * 0.2); }, {flat: true}); scene.add(ter);
  const grass = Wd.grassField(9000, 30, H, {color: 0x2aa0a0, tip: 0xa8fff0, h: 0.25, seed: 41, exclude: (x, z) => Math.abs(x) < 3 && Math.abs(z) < 2.5}); scene.add(grass);
  // glowing towers
  const towers = []; const tr = rng(77);
  const glowM = (c) => new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: 2.2, roughness: 0.3});
  for (let i = 0; i < 16; i++) { const a = -2.2 + tr() * 1.4, d = 22 + tr() * 70; const x = Math.cos(a) * d * 1.2, z = Math.sin(a) * d - 8; const h = 8 + tr() * 28;
    const g = new THREE.Group(); const body = outlined(new THREE.CylinderGeometry(0.8 + tr(), 1.6 + tr() * 1.4, h, 8), Wd.std([0x3a2a6a, 0x2a3a6a, 0x4a2a5a][i % 3], 0.35, 0.5), 0.08); body.position.y = h / 2; g.add(body);
    const col = [0x6affff, 0xff6af0, 0xb8ff6a][i % 3];
    for (let k = 1; k < 5; k++) { const rg = new THREE.Mesh(new THREE.TorusGeometry(1.3 + tr() * 0.8, 0.12, 8, 24), glowM(col)); rg.rotation.x = Math.PI / 2; rg.position.y = h * k / 5; g.add(rg); }
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.7, 16, 10), glowM(col)); tip.position.y = h + 0.6; g.add(tip); const tg = Wd.glow(col, 7, 0.7); tg.position.y = h + 0.6; g.add(tg);
    g.position.set(x, H(x, z) - 0.5, z); scene.add(g); towers.push(g); }
  // saucer
  const ship = new THREE.Group(); { const disc = outlined(new THREE.SphereGeometry(2, 32, 16), Wd.std(0xc8c8e0, 0.25, 0.8), 0.05); disc.scale.y = 0.28; ship.add(disc);
    const dome = new THREE.Mesh(new THREE.SphereGeometry(0.9, 24, 12, 0, 6.28, 0, 1.6), new THREE.MeshStandardMaterial({color: 0x9affff, emissive: 0x2a9aa0, emissiveIntensity: 1, roughness: 0.1, transparent: true, opacity: 0.85})); dome.position.y = 0.35; ship.add(dome);
    for (let i = 0; i < 10; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.13, 10, 6), glowM(i % 2 ? 0xffe06a : 0x6affff)); const a = i / 10 * 6.28; l.position.set(Math.cos(a) * 1.85, -0.05, Math.sin(a) * 1.85); ship.add(l); }
    const bm = Wd.beam(8, 0.6, 2.5, 0x9affff, 0.25); bm.position.y = -0.3; ship.add(bm); }
  scene.add(ship);
  const orbs = []; for (let i = 0; i < 12; i++) { const o = Wd.glow([0x9affff, 0xff9af0, 0xd8ff8a][i % 3], 1.2, 0.8); o.position.set((tr() - .5) * 30, 2 + tr() * 6, -5 - tr() * 25); scene.add(o); orbs.push([o, o.position.clone(), tr() * 6]); }
  const sun = Wd.sunLight(scene, {color: 0xffd0f0, intensity: 2.4, pos: [-6, 9, 5], target: [0, 1, 0], size: 9}); scene.add(new THREE.HemisphereLight(0xd8a0ff, 0x2a6a6a, 0.8));
  // giant telescope + alien
  const scope = new THREE.Group(); scope.position.set(2.6, H(2.6, -1.2), -1.2); scene.add(scope);
  const base = outlined(new THREE.CylinderGeometry(0.9, 1.1, 0.8, 16), Wd.std(0x5a4a8a, 0.4, 0.6), 0.03); base.position.y = 0.4; scope.add(base);
  const yoke = outlined(new THREE.BoxGeometry(0.3, 1.6, 1.8), Wd.std(0x6a5a9a, 0.35, 0.6), 0.02); yoke.position.y = 1.5; scope.add(yoke);
  const tiltP = new THREE.Group(); tiltP.position.y = 2.2; scope.add(tiltP);
  const tube = outlined(new THREE.CylinderGeometry(0.75, 0.6, 5.2, 32), Wd.std(0xeae6f8, 0.3, 0.3), 0.04); tube.rotation.z = Math.PI / 2; tube.position.x = 1.0; tiltP.add(tube);
  for (const x of [-1.2, 1.0, 3.2]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.8, 0.25, 32), Wd.std(0xe0b040, 0.25, 0.9)); b.rotation.z = Math.PI / 2; b.position.x = x; tiltP.add(b); }
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.72, 32), new THREE.MeshStandardMaterial({color: 0x2a6aff, emissive: 0x2a8aff, emissiveIntensity: 1.5, roughness: 0.05, metalness: 0.4})); lens.position.x = 3.62; lens.rotation.y = Math.PI / 2; tiltP.add(lens);
  const lg = Wd.glow(0x6ab0ff, 3, 0.6); lg.position.x = 3.7; tiltP.add(lg);
  tiltP.rotation.z = 0.05;
  const alien = makeChar({skinC: 0x8ae07a, shirt: 0x8a4ae0, alien: true, seed: 33}); alien.root.position.set(0.9, H(0.9, -0.6), -0.6); scene.add(alien.root);
  const pip = makeChar({seed: 22}); scene.add(pip.root);
  const tick = (lt) => { Wd.tickAll(scene, lt); ship.position.set(-30 + lt * 9, 11 + Math.sin(lt * 1.5) * 0.5, -22); ship.rotation.y = lt * 1.2;
    orbs.forEach(([o, p, ph]) => o.position.set(p.x + Math.sin(lt * 0.5 + ph), p.y + Math.sin(lt * 0.8 + ph) * 0.6, p.z)); };
  return {scene, H, tick, pip, alien, tiltP, scope};
}
export function shotAlienCity() {
  const A = alienWorld(); const {scene, H, pip} = A; const cam = newCam(42, 0.05, 1500);
  A.alien.root.visible = false; A.scope.visible = false;
  const h0 = H(0, 2); pip.root.position.set(0, h0, 2); pip.root.rotation.y = 0.35;
  const PK = [[0, pose('happy')], [0.15, pose('happy', {squash: 0.94, lShR: 0.4, rShR: 0.4}), 'io'], [0.5, pose('imagine', {squash: 1.04}), 'back'], [4.2, pose('imagine', {headX: -0.25, headY: -0.3})]];
  const CK = [[0, V(1.2, h0 + 1.7, 5.6), V(0, h0 + 1.6, 2), 40], [1.0, V(1.4, h0 + 1.8, 6.2), V(0, h0 + 1.9, 1.5), 42, 'io'], [4.0, V(4.5, h0 + 2.4, 12.5), V(-4, h0 + 7, -20), 48, 'io']];
  return {scene, cam, update(lt) { A.tick(lt + 5); pip.apply(lt, poseAt(PK, lt)); camPath(cam, CK, lt);
    const overlay = (ctx) => { const a = ss(2.0, 2.25, lt); pill(ctx, '70,000,000 LIGHT-YEARS AWAY', 540, 1480, {size: 48, a, bg: '#ffe15a', scale: 0.85 + 0.15 * EASE.back(clamp((lt - 2.0) / 0.3))}); };
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position) , aperture: lt < 1.2 ? 0.001 : 0, bloom: 0.8, bloomThreshold: 1.5, bloomRadius: 0.6, exposure: 1.0, vig: 0.35, flash: 1 - ss(0, 0.25, lt)}, overlay}; }};
}
// S3 + S4 reactions share this shot: mode 'scope' (main) or 'react' (short cutaways)
let AW_CACHE = null;
function alienShared() { if (!AW_CACHE) AW_CACHE = alienWorld(); return AW_CACHE; }
export function shotTelescope() {
  const A = alienWorld(); const {scene, H, pip, alien, tiltP} = A; const cam = newCam(40, 0.05, 1500);
  const hp = H(-1.2, 1.2); pip.root.position.set(-1.2, hp, 1.2); pip.root.rotation.y = 0.5;
  alien.root.rotation.y = -0.4;
  const PK = [[0, pose('happy')], [0.1, pose('point', {headX: -0.05, rShF: 1.6, rShR: 0.6, headY: 0.6, mouth: 'open'}), 'back'], [1.9, pose('point', {rShF: 1.6, rShR: 0.6, headY: 0.6})], [2.3, pose('curious', {headY: 0.7, headX: -0.3}), 'io'], [5.5, pose('curious', {headY: 0.7, headX: -0.5})]];
  const AK = [[0, pose('hips', {mouth: 'smirk', headZ: 0.1})], [1.4, pose('hips', {mouth: 'smirk', browAng: 0.2})], [2.3, pose({lShF: 1.4, rShF: 1.6, lEl: 0.9, rEl: 0.7, lShR: 0.2, rShR: 0.2, mouth: 'open', spineX: -0.1}), 'io'], [4.0, pose({lShF: 2.3, rShF: 2.4, lEl: 0.5, rEl: 0.4, mouth: 'open', spineX: -0.2, headX: -0.3})], [5.5, pose({lShF: 2.3, rShF: 2.4, lEl: 0.5, rEl: 0.4, mouth: 'smile', spineX: -0.2, headX: -0.4})]];
  return {scene, cam, update(lt) { A.tick(lt + 9);
    pip.apply(lt, poseAt(PK, lt)); alien.apply(lt, poseAt(AK, lt));
    tiltP.rotation.z = lerp(0.05, 1.15, sss(2.55, 4.4, lt));
    let pos, look, fov = 40;
    if (lt < 2.3) { const k = sss(0, 2.3, lt); pos = V(lerp(-0.9, -0.5, k), hp + 1.7, lerp(8.6, 7.8, k)); look = V(0.1, hp + 1.45, 0.2); fov = 44; }
    else { const k = sss(2.3, 5.1, lt); pos = V(lerp(-2.0, -3.0, k), hp + lerp(0.5, 0.3, k), lerp(4.8, 3.2, k)); look = V(lerp(2.2, 4.2, k), hp + lerp(2.4, 7.5, k), lerp(-1, -1.5, k)); fov = lerp(44, 50, k); }
    aim(cam, pos, look, fov);
    const iris = lt > 4.7 ? lerp(2, 0.42, sss(4.7, 5.1, lt)) : 2;
    return {look: {ao: lt < 2.3, focus: cam.position.distanceTo(V(0.5, hp + 1.6, 0)), aperture: 0, bloom: 0.8, bloomThreshold: 1.5, exposure: 1.0, vig: 0.35, iris}}; }};
}
export function shotReact(kind) {
  return () => {
    const A = alienWorld(); const {scene, H, pip, alien, tiltP} = A; const cam = newCam(38, 0.05, 1500);
    tiltP.rotation.z = 1.15; const hp = H(-1.2, 1.2); pip.root.position.set(-1.2, hp, 1.2); pip.root.rotation.y = 0.25; alien.root.rotation.y = -0.6;
    const PKs = {
      no: [[0, pose('worried', {headY: -0.35, mouth: 'frown'})], [0.5, pose('worried', {headY: -0.35, mouth: 'frown'})]],
      grab: [[0, pose('worried')], [0.12, pose('worried', {squash: 0.94}), 'io'], [0.38, pose('grab', {squash: 1.03}), 'back'], [1.2, pose('grab')]],
      jump: [[0, pose('grab')], [0.08, pose('grab', {squash: 0.88}), 'io'], [0.25, pose('shock', {squash: 1.1, lift: 0.0}), 'back'], [0.6, pose('shock')]],
    };
    const AKs = {no: pose({lShF: 2.3, rShF: 2.4, lEl: 0.5, rEl: 0.4, mouth: 'smile', spineX: -0.2, headX: -0.4}), grab: pose({lShF: 2.3, rShF: 2.4, lEl: 0.5, rEl: 0.4, mouth: 'open', spineX: -0.2, headX: -0.4}), jump: pose({lShF: 2.3, rShF: 2.4, lEl: 0.5, rEl: 0.4, mouth: 'O', spineX: -0.2, headX: -0.4})};
    return {scene, cam, update(lt) { A.tick(lt + 15);
      const p = poseAt(PKs[kind], lt);
      if (kind === 'no') p.headY += Math.sin(lt * 16) * 0.45 * (1 - ss(0.35, 0.5, lt) * 0.6);
      if (kind === 'jump') { pip.root.position.y = hp + Math.max(0, Math.sin(clamp((lt - 0.1) / 0.4) * Math.PI)) * 0.55; } else pip.root.position.y = hp;
      pip.apply(lt + 3, p); alien.apply(lt + 3, poseAt([[0, AKs[kind]]], lt));
      const pos = kind === 'grab' ? V(-0.5, hp + 1.8, 4.9) : kind === 'jump' ? V(0.4, hp + 1.2, 5.8) : V(-0.3, hp + 1.75, 5.2);
      aim(cam, pos.clone().add(V(0, 0, -lt * 0.25)), V(-0.9, hp + 1.6 + (kind === 'jump' ? 0.2 : 0), 1.0), kind === 'jump' ? 42 : 36);
      return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position.clone().add(V(0, 1.8, 0))), aperture: 0.0014, maxblur: 0.008, bloom: 0.8, bloomThreshold: 1.5, exposure: 1.0, vig: 0.35}}; }};
  };
}
// ================================================================ telescope views of Earth (city / humans / jungle)
export function shotView(kind) {
  return () => {
    const scene = newScene({bg: 0x8fcaf6, env: 0.35, fog: new THREE.Fog(kind === 'jungle' ? 0xa8d8a0 : 0xcfe0f0, 30, 140)}); const cam = newCam(38, 0.05, 900);
    scene.add(Wd.gradientSky(kind === 'jungle' ? '#5aa8e0' : '#3a8be8', kind === 'jungle' ? '#bfe8d0' : '#9fd0f6', '#f0f8ff', 600));
    const sun = Wd.sunLight(scene, {intensity: 2.6, pos: [6, 10, 6], target: [0, 0, 0], size: 14}); scene.add(new THREE.HemisphereLight(0xd0e4ff, 0x6a7a50, 0.8));
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), Wd.std(kind === 'jungle' ? 0x4a8a3a : 0x8a9a7a, 0.95)); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
    const r = rng(kind.length * 7); let dinoM = null; const walkers = [];
    if (kind === 'city' || kind === 'humans') {
      const road = new THREE.Mesh(new THREE.PlaneGeometry(400, 6), Wd.std(0x3a3c44, 0.7)); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.01, 2); scene.add(road);
      for (let x = -60; x < 60; x += 4) { const d = new THREE.Mesh(new THREE.PlaneGeometry(2, 0.15), Wd.std(0xf0f0f0, 0.6)); d.rotation.x = -Math.PI / 2; d.position.set(x, 0.02, 2); scene.add(d); }
      const winT = canvasTex(64, 128, (g, w, h) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); for (let y = 6; y < h; y += 16) for (let x = 6; x < w; x += 16) { g.fillStyle = r() < 0.3 ? '#ffe9a8' : '#7aa6d0'; g.fillRect(x, y, 10, 11); } }, {repeat: [2, 4]});
      for (let row = 0; row < 3; row++) for (let i = 0; i < 12; i++) { const h = 6 + r() * (row === 2 ? 40 : 18); const w = 3 + r() * 3; const x = -30 + i * 5.5 + (r() - .5) * 2; const z = -6 - row * 9 - r() * 3;
        const b = outlined(new THREE.BoxGeometry(w, h, w), new THREE.MeshStandardMaterial({color: [0xb8c8e0, 0xe0c8a8, 0xa8b8c8, 0xd8a8a0, 0xc8d8b8][Math.floor(r() * 5)], map: winT, roughness: 0.5, metalness: 0.2, envMap: ENV, envMapIntensity: 0.6}), 0.04);
        b.position.set(x, h / 2, z); scene.add(b); }
      for (let i = 0; i < 6; i++) { const t = Wd.tree({seed: i + 3, scale: 0.9}); t.position.set(-16 + i * 6.5, 0, 6.2); scene.add(t); }
      const cars = []; for (let i = 0; i < 5; i++) { const c = new THREE.Group(); const b = Wd.box(2.4, 0.7, 1.2, Wd.std([0xe24a5a, 0xf2c94a, 0x4a8ae2, 0xffffff, 0x3ac08a][i], 0.35, 0.3), 0.02); b.position.y = 0.55; c.add(b);
        const cb = Wd.box(1.3, 0.55, 1.1, Wd.std(0x2a3a50, 0.1, 0.5), 0.015); cb.position.set(-0.1, 1.15, 0); c.add(cb); c.position.set(-40 + i * 17, 0, i % 2 ? 1.0 : 3.0); c.userData.dir = i % 2 ? 1 : -1; scene.add(c); cars.push(c); }
      scene.userData.cars = cars;
      if (kind === 'humans') { const cols = [0xe24a5a, 0x3ac08a, 0xf2c94a, 0xff8a45, 0x8a6ae0, 0x4a8ae2];
        for (let i = 0; i < 6; i++) { const h = makeChar({shirt: cols[i], seed: 50 + i, hair: [0x2a1a10, 0x7a4e2d, 0xd8b060, 0x3a2a20, 0xa04a2a, 0x1a1a1a][i]}); h.root.position.set(-1.5 + i * 0.6, 0, 7.4 + (i % 2) * 1.0); h.root.rotation.y = i % 2 ? Math.PI / 2 : -Math.PI / 2; scene.add(h.root); walkers.push(h); } }
    } else {
      const H = (x, z) => 1.5 * Wd.fbm(x * 0.05, z * 0.05, 5, 3);
      const ter = Wd.terrain(300, 140, H, (x, y, z) => { const n = Wd.fbm(x * 0.2, z * 0.2, 9, 3); return new THREE.Color(0.22 + n * 0.15, 0.45 + n * 0.2, 0.16); }, {flat: true}); scene.add(ter);
      const volc = outlined(new THREE.ConeGeometry(30, 34, 12, 1, true), Wd.std(0x6a4a3a, 0.9, 0, {flatShading: true}), 0.5); volc.position.set(-25, 14, -110); scene.add(volc);
      const smoke = Wd.softCloud(30, 0.8, 0x9a9090); smoke.position.set(-25, 40, -110); scene.add(smoke);
      for (let i = 0; i < 30; i++) { const a = r() * 6.28, d = 5 + r() * 40; const x = Math.cos(a) * d, z = Math.sin(a) * d - 8; if (z > 2 && Math.abs(x) < 9) continue;
        const t = Wd.tree({trunk: 0x6a4a2a, leaves: 0x2f8a3a, leaves2: 0x4aa84a, seed: i + 70, scale: 1.4 + r() * 1.8}); t.position.set(x, H(x, z), z); scene.add(t); }
      // ferns
      const fernM = Wd.std(0x3aa04a, 0.8, 0, {side: THREE.DoubleSide});
      for (let i = 0; i < 40; i++) { const f = new THREE.Group(); for (let k = 0; k < 6; k++) { const l = new THREE.Mesh(new THREE.ConeGeometry(0.18, 1.3, 4), fernM); l.rotation.set(1.0, k * 1.05, 0); l.position.y = 0.3; f.add(l); }
        const x = (r() - .5) * 30, z = (r() - .5) * 14 + 2; if (Math.abs(x) < 2 && Math.abs(z - 1) < 2) continue; f.position.set(x, H(x, z), z); f.scale.setScalar(0.8 + r()); scene.add(f); }
      dinoM = dino({scale: 1.1}); scene.add(dinoM); scene.userData.H = H;
      const birds = []; for (let i = 0; i < 3; i++) { const b = new THREE.Group(); for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.ConeGeometry(0.25, 1.2, 3), Wd.std(0x8a5a3a, 0.7)); w.rotation.z = s * Math.PI / 2; w.position.x = s * 0.6; b.add(w); } b.position.set(-14 + i * 3, 14 + i, -20); scene.add(b); birds.push(b); }
      scene.userData.birds = birds;
    }
    return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
      if (scene.userData.cars) scene.userData.cars.forEach(c => { c.position.x += 0; c.position.x = ((c.userData.x0 ?? (c.userData.x0 = c.position.x)) + c.userData.dir * lt * 9); c.rotation.y = c.userData.dir > 0 ? 0 : Math.PI; });
      walkers.forEach((h, i) => { const dir = i % 2 ? 1 : -1; h.root.position.x = -1.5 + i * 0.6 + dir * lt * 0.35; h.apply(lt + i, Object.assign(poseAt([[0, pose(i === 2 ? 'wave' : 'happy')]], 0), {walk: lt * 7 + i, walkAmt: i === 2 ? 0 : 1})); });
      if (dinoM) { const H = scene.userData.H; const x = lerp(-10, 0.2, ss(0.0, 0.7, lt)); const rk = ss(0.62, 0.8, lt); dinoM.userData.roarK = rk; dinoM.position.set(x, H(x, 0), lerp(0, 4.5, rk)); dinoM.rotation.y = -rk * 1.25; dinoM.userData.walk(lt, 1); scene.userData.birds.forEach((b, i) => { b.position.x = -14 + i * 3 + lt * 6; b.children.forEach((w, k) => w.rotation.x = Math.sin(lt * 12 + i) * 0.6); }); }
      if (kind === 'jungle') { const rk = ss(0.62, 0.85, lt); aim(cam, V(lerp(1.5, 0.8, lt) + Math.sin(lt * 50) * 0.04 * rk, 3.0 + Math.cos(lt * 43) * 0.04 * rk, lerp(12.5 - lt * 0.6, 10.2, rk)), V(lerp(-1.5, 0.9, rk), lerp(2.2, 3.4, rk), lerp(0, 4.5, rk)), lerp(40, 30, rk)); }
      else if (kind === 'humans') aim(cam, V(0.3, 1.9, 14.5 - lt * 0.5), V(0, 1.0, 7.8), 38);
      else aim(cam, V(2, 3.5 + lt * 0.4, 20 - lt * 1.0), V(0, 8, -8), 46);
      const tX = kind === 'city' ? 1.25 : kind === 'humans' ? 0.42 : 99;
      const overlay = (ctx) => { crosshair(ctx, 1); if (lt > tX) redX(ctx, 540, 960, 140, (lt - tX) / 0.18); };
      const ir = 0.42 + 0.004 * Math.sin(lt * 20);
      return {look: {ao: false, aperture: 0, bloom: 0.4, bloomThreshold: 1.1, exposure: 1.0, vig: 0.55, iris: ir, flash: kind === 'city' ? 0.6 * (1 - ss(0, 0.2, lt)) : 0}, overlay}; }};
  };
}

// ================================================================ S5 light beam
export function beamWorld() {
  const scene = newScene({bg: 0, env: 0.15}); spaceBase(scene, {seed: 51, sky: 2000});
  const n1 = Wd.nebula(51, [90, 80, 255], [255, 80, 200], 900, 0.4); n1.position.set(-300, 200, -900); scene.add(n1);
  const earth = Wd.planet(6, {seed: 3, w: 2048}); earth.position.set(-60, 0, -10); scene.add(earth);
  const alienP = Wd.planet(5, {seed: 41, ocean: [80, 220, 200], deep: [40, 140, 150], land: [200, 120, 230], land2: [240, 200, 255], atmo: 0xff9af0, w: 1024}); alienP.position.set(60, 4, -10); scene.add(alienP);
  const beam = lightBeam(120, 0.55); beam.position.set(0, 2, -10); scene.add(beam);
  const sunL = new THREE.DirectionalLight(0xfff4e0, 2.6); sunL.position.set(3, 6, 8); scene.add(sunL); scene.add(new THREE.AmbientLight(0x404070, 0.8));
  const bl = new THREE.PointLight(0xbfe8ff, 1.0, 6, 1.5); scene.add(bl);
  const pip = makeChar({seed: 23}); scene.add(pip.root);
  return {scene, earth, alienP, beam, pip, bl};
}
export function shotBeamRide() {
  const B = beamWorld(); const {scene, pip, bl} = B; const cam = newCam(42, 0.05, 3000);
  const PK = [[0, pose('chin', {headZ: 0.15, eyeY: 0.03})], [1.35, pose('chin', {headZ: 0.2, eyeX: 0.02})], [1.6, pose('happy', {squash: 0.94}), 'io'], [1.9, pose('happy', {mouth: 'open', spineX: 0.2}), 'back'], [3, pose('happy', {mouth: 'open', spineX: 0.2})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); B.earth.userData.spin(lt, 0.05); B.alienP.userData.spin(lt, 0.05);
    const run = ss(1.6, 2.0, lt); const x = -6 + lt * 0.4 + Math.max(0, lt - 1.7) * 3.0;
    pip.root.position.set(x, 2 + 0.53, -10); pip.root.rotation.y = lerp(0.6, Math.PI / 2, run);
    const p = poseAt(PK, lt); p.walk = lt * 11; p.walkAmt = run * 1.3; pip.apply(lt, p); bl.position.set(x, 3.5, -9);
    aim(cam, V(x + lerp(1.6, 3.2, sss(0, 2.25, lt)), 3.6, -10 + lerp(4.2, 5.2, sss(0, 2.25, lt))), V(x + 0.3, 3.4, -10), 40);
    return {look: {ao: false, aperture: 0.0012, focus: cam.position.distanceTo(pip.root.position), maxblur: 0.008, bloom: 0.6, bloomThreshold: 1.4, bloomRadius: 0.6, exposure: 0.95, vig: 0.4}}; }};
}
export function shotBeamWide() {
  const B = beamWorld(); const {scene, pip} = B; const cam = newCam(46, 0.05, 3000);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); B.earth.userData.spin(lt, 0.05); B.alienP.userData.spin(lt, 0.05);
    const x = lerp(-40, 30, lt / 4.15);
    pip.root.position.set(x, 2.53, -10); pip.root.rotation.y = Math.PI / 2; pip.apply(lt, Object.assign(poseAt([[0, pose('happy', {mouth: 'open', spineX: 0.2})]], 0), {walk: lt * 11, walkAmt: 1.3}));
    const k = sss(0, 4.15, lt);
    aim(cam, V(lerp(-48, 46, k), lerp(16, 12, k), lerp(52, 50, k)), V(lerp(-42, 48, k), 1, -10), 46);
    const yrs = Math.round(70e6 * Math.pow(ss(0.25, 3.85, lt), 1.3) / 10000) * 10000;
    const overlay = (ctx) => { const a = ss(0.1, 0.3, lt); bigNumber(ctx, fmt(yrs), 540, 1470, {size: 130, a, color: yrs >= 70e6 ? '#ffe15a' : '#ffffff', sub: 'YEARS of travel', scale: yrs >= 70e6 ? 1 + 0.08 * Math.sin(clamp((lt - 3.85) / 0.25) * Math.PI) : 1});
      const es = toScreen(B.earth.position, cam), as = toScreen(B.alienP.position, cam);
      callout(ctx, 'Earth', es, Math.max(160, Math.min(920, es.x)), es.y - 210, ss(0.2, 0.4, lt) * (1 - ss(2.5, 2.7, lt)), {size: 38});
      callout(ctx, 'aliens', as, Math.max(160, Math.min(920, as.x)), as.y - 210, ss(2.6, 2.8, lt), {size: 38}); };
    return {look: {ao: false, aperture: 0, bloom: 0.7, bloomThreshold: 1.2, bloomRadius: 0.6, exposure: 1.0, vig: 0.4}, overlay}; }};
}
export function shotDinoEarth() {
  const scene = newScene({bg: 0, env: 0.15}); const cam = newCam(38, 0.02, 3000); spaceBase(scene, {seed: 57});
  const earth = Wd.planet(1, {seed: 3, w: 2048}); scene.add(earth);
  const d = dino({scale: 0.12}); d.position.set(0, 0.985, 0); d.rotation.y = 0.5; scene.add(d);
  const sunL = new THREE.DirectionalLight(0xfff4e0, 2.6); sunL.position.set(4, 5, 6); scene.add(sunL); scene.add(new THREE.AmbientLight(0x404070, 0.6));
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); earth.userData.spin(lt, 0.02); earth.userData.atm.visible = false; d.userData.walk(lt, 0.0); d.children[0].rotation.z = Math.sin(lt * 2) * 0.05;
    const k = sss(0, 2.0, lt); aim(cam, V(lerp(1.2, 0.55, k), lerp(1.5, 1.25, k), lerp(2.6, 0.95, k)), V(0, 1.13, 0), 38);
    const dp = toScreen(d.position.clone().add(V(0, 0.2, 0)), cam);
    const overlay = (ctx) => callout(ctx, 'STILL ALIVE (TO THEM)', dp, 540, 1450, ss(1.1, 1.3, lt), {bg: '#7affb0', size: 46});
    return {look: {ao: false, aperture: 0.0016, focus: cam.position.distanceTo(d.position), maxblur: 0.008, bloom: 0.5, bloomThreshold: 1.1, exposure: 1.0, vig: 0.4, flash: 0.5 * (1 - ss(0, 0.2, lt))}, overlay}; }};
}
export function shotCheer() {
  const B = beamWorld(); const {scene, pip, bl} = B; const cam = newCam(40, 0.05, 3000);
  const PK = [[0, pose('happy', {squash: 0.92})], [0.2, pose('cheer', {squash: 1.06}), 'back'], [1.2, pose('cheer')]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 5); B.alienP.userData.spin(lt, 0.05);
    const x = 50; const hop = Math.max(0, Math.sin(clamp((lt - 0.12) / 0.55) * Math.PI)) * 0.6 + Math.max(0, Math.sin(clamp((lt - 0.7) / 0.5) * Math.PI)) * 0.4;
    pip.root.position.set(x, 2.53 + hop, -10); pip.root.rotation.y = 0.2; const p = poseAt(PK, lt); p.lShR += Math.sin(lt * 14) * 0.15; p.rShR += Math.sin(lt * 14 + 1) * 0.15; pip.apply(lt, p);
    bl.position.set(x, 3.5, -9);
    aim(cam, V(x - 0.8, 3.4, -10 + 5.4 - lt * 0.3), V(x, 3.7, -10), 42);
    return {look: {ao: false, aperture: 0.0012, focus: 5.4, maxblur: 0.008, bloom: 0.6, bloomThreshold: 1.4, bloomRadius: 0.6, exposure: 0.95, vig: 0.4}}; }};
}

// ================================================================ S6 night hill + Andromeda + slice
export function nightHill() {
  const scene = newScene({bg: 0x05081a, env: 0.08, fog: new THREE.Fog(0x0c1430, 40, 200)});
  scene.add(milkyWaySky(900)); const st = Wd.starPoints(3500, 850, 61, 2.4); scene.add(st);
  const andro = Wd.galaxy(60, 7, {core: [255, 235, 210], arm: [190, 200, 255], arms: 2}); andro.material.opacity = 0.75; const AP = V(-120, 210, -520); andro.position.copy(AP); andro.lookAt(0, 0, 0); andro.rotateZ(0.9); andro.scale.set(1, 0.38, 1); scene.add(andro);
  const ag = Wd.glow(0xd8d8ff, 30, 0.35); ag.position.copy(AP); scene.add(ag);
  const H = (x, z) => { const d = Math.hypot(x, z); return 1.6 * Math.exp(-d * d / 60) + 2 * (Wd.fbm(x * 0.03 + 10, z * 0.03 + 10, 3, 4) - 0.5) * Math.min(1, d / 12); };
  const ter = Wd.terrain(300, 160, H, (x, y, z) => { const n = Wd.fbm(x * 0.15, z * 0.15, 5, 3); return new THREE.Color(0.12 + n * 0.06, 0.24 + n * 0.1, 0.14); }, {flat: true}); scene.add(ter);
  const grass = Wd.grassField(14000, 22, H, {color: 0x24502e, tip: 0x5a8a6a, h: 0.22, seed: 4, exclude: (x, z) => x * x + z * z < 1.6}); scene.add(grass);
  const tr = rng(19); for (let i = 0; i < 12; i++) { const a = tr() * 6.28, d = 8 + tr() * 30; const x = Math.cos(a) * d, z = Math.sin(a) * d; const t = Wd.tree({trunk: 0x3a2a24, leaves: 0x1f4a32, leaves2: 0x1a3e2a, seed: i + 5, scale: 1.4 + tr() * 1.3}); t.position.set(x, H(x, z) - 0.1, z); scene.add(t); }
  const rk = Wd.rock(0.9, 0x5a5a6a, 7, 1, 0.55); rk.position.set(0, H(0, 0) - 0.15, 0); scene.add(rk);
  const moonL = Wd.sunLight(scene, {color: 0x9fb4ff, intensity: 1.7, pos: [6, 9, 7], target: [0, 1, 0], size: 8}); scene.add(new THREE.HemisphereLight(0x4a5aa0, 0x101820, 0.7));
  const flies = Wd.dust(140, V(24, 2.5, 18), 12, 0xd8ff70, 0.08); flies.position.set(0, H(0, 0) + 1, 0); scene.add(flies);
  const pip = makeChar({seed: 24}); const h0 = H(0, 0) + 0.3; pip.root.position.set(0, h0, 0); scene.add(pip.root);
  return {scene, H, h0, pip, AP, andro};
}
export function shotAndromeda() {
  const N = nightHill(); const {scene, pip, h0, AP} = N; const cam = newCam(40, 0.05, 1500);
  const PK = [[0, pose('happy')], [0.15, pose('hips', {mouth: 'smile', squash: 0.95}), 'io'], [0.45, pose('hips', {mouth: 'smile', squash: 1.02}), 'back'], [1.5, pose('hips', {mouth: 'smile', headX: -0.3})],
    [1.8, pose({spineX: 0.06, squash: 0.95, rShF: 0.6, rEl: 1.2}), 'io'], [2.15, pose('point', {rShF: 2.5, rShR: 0.55, headX: -0.55, headY: 0.2}), 'back'], [5.4, pose('point', {rShF: 2.5, rShR: 0.55, headX: -0.55, headY: 0.2})]];
  const dirA = AP.clone().normalize();
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    pip.root.rotation.y = lt < 1.6 ? 0.2 : lerp(0.2, Math.PI + 0.35, sss(1.6, 2.1, lt)); pip.apply(lt, poseAt(PK, lt));
    let pos, look, fov = 40;
    if (lt < 1.6) { const k = sss(0, 1.6, lt); pos = V(lerp(4, 2.2, k), h0 + lerp(5, 1.8, k), lerp(9, 5.5, k)); look = V(0, h0 + 1.3, 0); fov = 42; }
    else { const k = sss(1.6, 5.1, lt); pos = V(lerp(1.6, 1.1, k), h0 + lerp(1.95, 2.05, k), lerp(4.4, 3.7, k)); look = V(0, h0 + 1.6, 0).add(dirA.clone().multiplyScalar(lerp(4, 30, k))); fov = lerp(44, 34, k); }
    aim(cam, pos, look, fov);
    const as = toScreen(AP, cam);
    const overlay = (ctx) => { if (lt > 3.9) callout(ctx, 'ANDROMEDA GALAXY', as, 540, Math.min(1500, as.y + 330), ss(3.9, 4.1, lt), {bg: '#cfd8ff', size: 44}); };
    return {look: {ao: lt < 1.85, focus: cam.position.distanceTo(pip.root.position) + 0.5, aperture: lt > 1.85 ? 0.0009 : 0, maxblur: 0.006, bloom: 0.8, bloomThreshold: 0.8, bloomRadius: 0.6, exposure: 1.15, vig: 0.4}, overlay}; }};
}
export function shotSlice() {
  const N = nightHill(); const {scene, pip, h0, AP} = N; const cam = newCam(40, 0.05, 1500);
  enableSlice(pip); const brain = brainModel(); pip.head.add(brain); brain.position.set(0.05, 0.05, 0.0);
  const ray = Wd.beam(12, 0.01, 0.06, 0xfff0b0, 0.9); scene.add(ray);
  pip.root.rotation.y = Math.PI + 0.35;
  const PK = [[0, pose('point', {rShF: 2.5, rShR: 0.55, headX: -0.55, headY: 0.2})], [0.4, pose('shock', {headX: -0.35, lShR: 0.6, rShR: 0.6, lEl: 0.4, rEl: 0.4}), 'io'], [3.4, pose('shock', {headX: -0.35, lShR: 0.6, rShR: 0.6, lEl: 0.4, rEl: 0.4})]];
  const sliceN = V(1, 0.15, -0.35);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    pip.apply(lt, poseAt(PK, lt)); pip.head.updateMatrixWorld(true);
    const k = sss(0.15, 0.7, lt) * (1 - sss(3.0, 3.35, lt)); pip.setSlice(k, sliceN.clone().applyQuaternion(pip.root.quaternion));
    brain.visible = k > 0.15; brain.rotation.y = lt * 0.6; brain.userData.glow.material.opacity = 0.6 + 0.3 * Math.sin(lt * 6);
    const bw = new THREE.Vector3(); brain.getWorldPosition(bw);
    const dir = AP.clone().sub(bw).normalize(); ray.position.copy(bw.clone().add(dir.clone().multiplyScalar(12))); ray.quaternion.setFromUnitVectors(V(0, -1, 0), dir.clone().negate()); ray.visible = k > 0.5;
    const hc = new THREE.Vector3(); pip.head.getWorldPosition(hc);
    const side = sliceN.clone().applyQuaternion(pip.root.quaternion).normalize();
    const pos = hc.clone().add(side.clone().multiplyScalar(2.3)).add(V(0, 0.15 - lt * 0.05, 0)).add(V(0, 0, 0.9));
    aim(cam, pos.clone().add(side.clone().multiplyScalar(lt * 0.12)), hc.clone().add(V(-0.3, 0.55, -0.4)), 44);
    const bs = toScreen(bw, cam), as = toScreen(AP, cam);
    const overlay = (ctx) => { callout(ctx, 'BRAIN – SEES OLD LIGHT', bs, 540, 1480, ss(0.85, 1.05, lt) * (1 - ss(3.0, 3.2, lt)), {bg: '#ff9ab8', size: 44});
      pill(ctx, 'AS IT WAS 2,500,000 YEARS AGO', 540, 400, {size: 40, a: ss(1.45, 1.65, lt), bg: '#cfd8ff', scale: 0.85 + 0.15 * EASE.back(clamp((lt - 1.45) / 0.3))});
      if (as.vis) ring(ctx, as.x, as.y, 70, ss(1.45, 1.65, lt), '#cfd8ff', 5); };
    return {look: {ao: false, focus: cam.position.distanceTo(hc), aperture: 0.0008, maxblur: 0.006, bloom: 0.8, bloomThreshold: 0.8, bloomRadius: 0.6, exposure: 1.2, vig: 0.4}, overlay}; }};
}
export function shotBeforeHumans() {
  const N = nightHill(); const {scene, pip, h0, AP} = N; const cam = newCam(44, 0.05, 1500);
  pip.root.rotation.y = Math.PI + 0.35;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 9);
    pip.apply(lt + 9, poseAt([[0, pose('happy', {headX: -0.5, lShR: 0.3, rShR: 0.3})]], 0));
    const k = sss(0, 2.3, lt); aim(cam, V(lerp(-1.5, -4, k), h0 + lerp(0.6, 1.5, k), lerp(3.2, 7, k)), V(-1.2, h0 + 5, -8).lerp(AP.clone().multiplyScalar(0.05), 0.5), 44);
    const as = toScreen(AP, cam);
    const overlay = (ctx) => { pill(ctx, 'AS IT WAS 2,500,000 YEARS AGO', 540, 400, {size: 40, a: 1, bg: '#cfd8ff'}); if (as.vis) ring(ctx, as.x, as.y, 70, 1, '#cfd8ff', 5); };
    return {look: {ao: false, aperture: 0, bloom: 0.8, bloomThreshold: 0.8, exposure: 1.15, vig: 0.4}, overlay}; }};
}

// ================================================================ S7 planets / LIFE?
export function shotLife() {
  const scene = newScene({bg: 0, env: 0.12}); const cam = newCam(40, 0.03, 3000); spaceBase(scene, {seed: 71});
  const n1 = Wd.nebula(61, [60, 160, 255], [120, 255, 200], 900, 0.35); n1.position.set(200, 100, -800); scene.add(n1);
  const target = Wd.planet(1.4, {seed: 91, ocean: [40, 130, 200], deep: [20, 80, 160], land: [70, 190, 110], land2: [150, 200, 120], landAmt: 0.5, w: 2048, atmo: 0x7affd0, atmoS: 1.6}); target.position.set(1.5, 2.5, -16); scene.add(target);
  const others = [[-6, 5, -30, 1.1, 51, [255, 120, 60]], [7, -2, -40, 2.2, 52, [220, 190, 140]], [-3, -3, -22, 0.6, 53, [180, 180, 200]]];
  const ops = others.map(([x, y, z, s, sd, c]) => { const p = Wd.planet(s, {seed: sd, ocean: c, deep: c.map(v => v * 0.7), land: c.map(v => Math.min(255, v * 1.2)), land2: c, snow: false, clouds: false, atmo: 0xffffff, atmoS: 0.6, w: 512}); p.position.set(x, y, z); scene.add(p); return p; });
  const sunL = new THREE.DirectionalLight(0xfff4e0, 2.8); sunL.position.set(-5, 4, 6); scene.add(sunL); scene.add(new THREE.AmbientLight(0x404070, 0.7));
  const ast = Wd.rock(1.0, 0x7a6f8a, 77, 1, 0.55); ast.position.set(-0.55, -2.45, -3.4); scene.add(ast);
  const pip = makeChar({seed: 25}); pip.root.position.set(-0.55, -2.05, -3.4); pip.root.rotation.y = Math.PI + 0.45; scene.add(pip.root);
  const PK = [[0, pose('happy', {headX: -0.2})], [0.4, pose('shade', {squash: 0.97}), 'back'], [5.6, pose('shade')]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); target.userData.spin(lt, 0.15); ops.forEach((p, i) => p.userData.spin(lt, 0.05 + i * 0.02));
    const p = poseAt(PK, lt); p.headY = Math.sin(lt * 1.3) * 0.1; pip.apply(lt, p);
    const grow = sss(0.3, 3.0, lt); target.scale.setScalar(lerp(0.55, 1.35, grow));
    aim(cam, V(lerp(0.6, 0.2, sss(0, 5.6, lt)), lerp(-0.6, -0.1, sss(0, 5.6, lt)), lerp(4, 2.2, sss(0, 5.6, lt))), V(1.0, 1.2, -16), 40);
    const ts = toScreen(target.position, cam), te = toScreen(target.position.clone().add(V(1.4 * target.scale.x * 1.25, 0, 0)), cam); const r = Math.abs(te.x - ts.x) + 30;
    const overlay = (ctx) => { const a = ss(2.85, 3.05, lt); brackets(ctx, ts.x, ts.y, r, a);
      pill(ctx, lt > 4.45 ? '(ITS PAST)' : 'LIFE?', ts.x, ts.y + r + 70, {size: 52, a, bg: lt > 4.45 ? '#ffe15a' : '#7affb0', scale: 0.85 + 0.15 * EASE.back(clamp((lt - (lt > 4.45 ? 4.45 : 2.85)) / 0.3))}); };
    return {look: {ao: false, focus: cam.position.distanceTo(target.position), aperture: 0.0012, maxblur: 0.008, bloom: 0.6, bloomThreshold: 1.0, exposure: 1.05, vig: 0.4, flash: 0.4 * (1 - ss(0, 0.2, lt))}, overlay}; }};
}

// ================================================================ S8 finale
export function shotFinale(T0) {
  return () => {
    const N = nightHill(); const {scene, pip, h0} = N; const cam = newCam(40, 0.05, 2000);
    const mw = Wd.galaxyPoints(260, 50000, 13, 4); mw.material.sizeAttenuation = false; mw.material.size = 2.2; mw.material.opacity = 0.0; mw.position.set(0, 330, -650); mw.rotation.set(1.2, 0, 0.4); scene.add(mw);
    pip.root.position.y = h0 + 0.18;
    const PK = [[0, pose('imagine', {headX: -0.6, mouth: 'smile'})], [0.4, pose('imagine', {headX: -0.6, lShR: 1.45, rShR: 1.45, mouth: 'open'}), 'back'], [7.4, pose('imagine', {headX: -0.6, lShR: 1.45, rShR: 1.45, mouth: 'smile'})],
      [7.7, pose('happy', {squash: 0.95}), 'io'], [8.0, pose('wave', {mouth: 'open'}), 'back'], [14, pose('wave', {mouth: 'smile'})]];
    return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
      pip.root.rotation.y = lt < 7.4 ? 0.1 : lerp(0.1, 0.05, sss(7.4, 7.9, lt));
      const p = poseAt(PK, lt); if (lt > 7.4) { p.headX = lerp(-0.6, 0, sss(7.4, 7.9, lt)); } pip.apply(lt, p);
      let pos, look, fade = ss(12.9, 13.78, lt);
      if (lt < 7.4) { const k = Math.pow(sss(0, 7.4, lt), 1.2); const d = lerp(3.2, 60, k); pos = V(0.4 + d * 0.15, h0 + 1.5 + d * 0.55, d); look = V(0, h0 + 1.4 + k * 30, -k * 60); mw.material.opacity = 0.8 * ss(3, 6, lt); }
      else { const k = sss(7.4, 13.9, lt); pos = V(0.4, h0 + 1.55, lerp(4.2, 3.4, k)); look = V(0, h0 + 1.7, 0); mw.material.opacity = 0.8; }
      aim(cam, pos, look, lt < 7.4 ? 42 : 38);
      const overlay = (ctx) => { const a = ss(8.0, 8.3, lt) * (1 - fade);
        if (a > 0) { pill(ctx, 'FOLLOW PIP FOR MORE', 540, 1420, {size: 64, a, bg: '#ffe15a', scale: 0.85 + 0.15 * EASE.back(clamp((lt - 8.0) / 0.35))}); } };
      return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position), aperture: lt > 7.4 ? 0.0012 : 0, maxblur: 0.008, bloom: 0.9, bloomThreshold: 0.8, bloomRadius: 0.7, exposure: 1.15, vig: 0.42, fade, flash: lt < 0.2 ? 0.4 * (1 - lt / 0.2) : 0}, overlay}; }};
  };
}
