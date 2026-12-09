import * as THREE from 'three';
import {ENV, lerp, clamp, ss, sss, track, V, rng, canvasTex, noise1, EASE, noiseCanvas} from './engine.js';
import {makeChar, poseAt, P, pose, outlined, BLACK, OUTLINE} from './char.js';
import * as Wd from './world.js';
import {hillWorld} from './shots1.js';
import {B, newScene, newCam, aim, camPath, toScreen, callout, pill, bigNumber, fmtBig, ring} from './kit.js';

// =====================================================================
// C2 — Cosmic pull back: Earth -> galaxy field (forever) -> dive to a second Earth
// =====================================================================
export function shotC2() {
  const cam = newCam(50, 0.01, 20000);
  // phase 1 scene: Earth
  const sE = newScene({bg: 0x000000, env: 0.15});
  sE.add(Wd.gradientSky('#02020a', '#05051a', '#0a0620', 900)); const st1 = Wd.starPoints(5000, 850, 41, 2.2); sE.add(st1);
  const earth = Wd.planet(1, {seed: 3, w: 2048}); sE.add(earth);
  const moon = Wd.planet(0.27, {seed: 17, ocean: [150, 150, 150], deep: [120, 120, 125], land: [190, 188, 180], land2: [160, 158, 150], snow: false, clouds: false, atmo: 0x000000, atmoS: 0, w: 512}); moon.position.set(3.2, 0.9, -2.2); sE.add(moon);
  const sunL = new THREE.DirectionalLight(0xfff4e0, 2.4); sunL.position.set(6, 2.5, 4); sE.add(sunL); sE.add(new THREE.AmbientLight(0x202040, 0.6));
  const sunG = Wd.glow(0xffe0a0, 60, 0.9); sunG.position.set(300, 120, 200); sE.add(sunG);
  // phase 2-3 scene: deep field
  const sD = newScene({bg: 0x000000, env: 0});
  sD.add(Wd.gradientSky('#010108', '#03031a', '#060318', 18000)); const st2 = Wd.starPoints(4000, 17000, 43, 1.8); sD.add(st2);
  const mw = Wd.galaxyPoints(60, 40000, 7, 4); mw.quaternion.setFromUnitVectors(V(0, 1, 0), V(0.2, 0.75, 0.62).normalize()); mw.rotateX(0.35); sD.add(mw);
  const here = Wd.glow(0x9fd0ff, 2.5, 1.0); here.position.set(31, 0, 0); mw.add(here);
  const r = rng(77); const gals = [];
  const cols = [[[255, 230, 190], [150, 180, 255]], [[255, 220, 160], [255, 150, 200]], [[255, 240, 200], [170, 255, 220]], [[255, 210, 170], [255, 190, 130]]];
  const mats = []; for (let i = 0; i < 8; i++) { const c = cols[i % 4]; mats.push(new THREE.MeshBasicMaterial({map: Wd.galaxyTexture(i + 3, c[0], c[1], 2 + (i % 3)), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false})); }
  const pg = new THREE.PlaneGeometry(1, 1);
  for (let i = 0; i < 1400; i++) {
    const p = V((r() - .5) * 9000, (r() - .5) * 9000, (r() - .5) * 9000); if (p.length() < 400) continue;
    const m = new THREE.Mesh(pg, mats[i % 8]); m.position.copy(p); m.scale.setScalar(60 + r() * 140); m.rotation.set(r() * 3, r() * 3, r() * 3); sD.add(m); gals.push(m);
  }
  const target = new THREE.Mesh(pg, mats[1]); const TP = V(1500, 700, -1300); target.position.copy(TP); target.scale.setScalar(220); target.rotation.set(-1.1, 0.4, 0.2); sD.add(target);
  const tg = Wd.glow(0xffd0e0, 160, 0.6); tg.position.copy(TP); sD.add(tg);
  // phase 4 scene: Earth 2
  const s2 = newScene({bg: 0x000000, env: 0.15});
  s2.add(Wd.gradientSky('#03020e', '#0a0626', '#140a2e', 900)); const st3 = Wd.starPoints(5000, 850, 47, 2.2); s2.add(st3);
  s2.add(Wd.nebula(5, [255, 90, 170], [120, 80, 255], 600, 0.5).translateX(-200).translateY(100).translateZ(-500));
  const e2 = Wd.planet(1, {seed: 29, ocean: [50, 95, 215], deep: [30, 50, 160], land: [120, 200, 150], land2: [230, 170, 200], atmo: 0xb48cff, w: 2048}); s2.add(e2);
  const m2a = Wd.planet(0.2, {seed: 23, ocean: [230, 200, 240], deep: [200, 170, 220], land: [250, 230, 250], land2: [255, 240, 255], snow: false, clouds: false, atmo: 0xffffff, atmoS: 0.4, w: 256}); m2a.position.set(-2.2, 1.2, -1.5); s2.add(m2a);
  const m2b = Wd.planet(0.13, {seed: 24, ocean: [255, 200, 150], deep: [230, 170, 120], land: [255, 220, 180], land2: [255, 230, 200], snow: false, clouds: false, atmo: 0xffffff, atmoS: 0.4, w: 256}); m2b.position.set(1.8, -0.9, -2.5); s2.add(m2b);
  const sun2 = new THREE.DirectionalLight(0xfff0f0, 3.2); sun2.position.set(-4, 2, 5); s2.add(sun2); s2.add(new THREE.AmbientLight(0x302050, 0.6));
  const dirE = V(0.35, 0.75, 0.56).normalize();
  let lastPos = V(); let lastScene = sE;
  return {scene: sE, cam, update(lt) {
    Wd.tickAll(sE, lt); Wd.tickAll(sD, lt); Wd.tickAll(s2, lt);
    earth.userData.spin(lt, 0.15); e2.userData.spin(lt, 0.12);
    let scene, flash = 0, look = {ao: false, aperture: 0, bloom: 0.7, bloomThreshold: 0.7, bloomRadius: 0.6, vig: 0.35, exposure: 1.05}, overlay = null;
    if (lt < 0.95) {
      scene = sE; const k = sss(0, 0.95, lt); const d = 1.07 * Math.pow(18 / 1.07, Math.pow(k, 1.15));
      const pos = dirE.clone().multiplyScalar(d).applyAxisAngle(V(0, 1, 0), k * 0.6); aim(cam, pos, V(0, 0, 0), 50, k * 0.4);
      flash = 1 - ss(0, 0.3, lt);
    } else if (lt < 1.75) {
      scene = sD; const k = (lt - 0.95) / 0.8; const d = 25 * Math.pow(3200 / 25, sss(0, 1, k));
      const pos = V(0.2, 0.75, 0.62).normalize().multiplyScalar(d).applyAxisAngle(V(0, 1, 0), k * 0.5);
      aim(cam, pos, V(0, 0, 0), 50, 0.4 + k * 0.3); lastPos.copy(pos);
      flash = 0.6 * (1 - ss(0.95, 1.12, lt));
      here.scale.setScalar(2.5 + k * 40);
    } else if (lt < 2.45) {
      scene = sD; const k = EASE.in(clamp((lt - 1.75) / 0.7));
      const turn = sss(1.75, 2.0, lt);
      const startPos = V(0.2, 0.75, 0.62).normalize().multiplyScalar(3200).applyAxisAngle(V(0, 1, 0), 0.5);
      const pos = startPos.clone().lerp(TP.clone().add(startPos.clone().sub(TP).normalize().multiplyScalar(30)), k);
      const lk = V(0, 0, 0).lerp(TP, turn);
      aim(cam, pos, lk, 50, 0.7 * (1 - turn));
      flash = ss(2.2, 2.45, lt);
    } else {
      scene = s2; const k = sss(2.45, 3.1, lt); const d = lerp(7, 1.3, Math.pow(k, 0.8));
      const pos = V(0.3, 0.45, 1).normalize().multiplyScalar(d); aim(cam, pos, V(0, 0, 0), 46, -0.1 + k * 0.1);
      flash = Math.max(1 - ss(2.45, 2.62, lt), ss(2.88, 3.1, lt));
      const sc = toScreen(V(0.35, 0.5, 0.75), cam);
      const a = ss(2.55, 2.68, lt) * (1 - ss(2.88, 2.98, lt));
      overlay = (ctx) => callout(ctx, 'Another Earth?', sc, 540 + 120, 1380, a);
    }
    look.flash = flash;
    return {scene, look, overlay};
  }};
}

// =====================================================================
// C3 — The cooler twin: crane down through pink clouds, turn with overshoot, finger guns + glint
// =====================================================================
export function shotC3() {
  const W = hillWorld({alien: true}); const {scene, H} = W; const cam = newCam(42, 0.05, 900);
  const h0 = H(0, 0);
  const twin = makeChar({shirt: 0xff8a45, glasses: true, seed: 9, hair: 0x6a3f22}); twin.root.position.set(0, h0, 0); scene.add(twin.root);
  const puffs = []; const r = rng(13);
  for (let i = 0; i < 24; i++) { const s = Wd.softCloud(5 + r() * 7, 0.9, 0xffeefa); s.position.set((r() - .5) * 10 + 1, h0 + 7 + r() * 9, (r() - .5) * 8 + 5); scene.add(s); puffs.push(s); }
  const PK = [
    [0, pose('hips', {mouth: 'smirk', headY: 0.2})], [0.55, pose('hips', {mouth: 'smirk', squash: 0.94, headY: -0.6, spineY: -0.15}), 'io'],
    [1.25, pose('hips', {mouth: 'smirk', squash: 1.03, headY: 0.1, headZ: -0.08}), 'back'], [1.65, pose('hips', {mouth: 'smirk', headZ: -0.1})],
    [1.85, pose({mouth: 'smirk', spineX: 0.12, squash: 0.95, lShF: 0.4, rShF: 0.4, lEl: 1.6, rEl: 1.6}), 'io'],
    [2.15, pose('fingerguns', {squash: 1.03}), 'back'],
    [2.7, pose('fingerguns', {rShF: 1.6, rEl: 0.6}), 'io'], [2.85, pose('fingerguns'), 'back'],
    [3.0, pose('fingerguns', {lShF: 1.6, lEl: 0.6}), 'io'], [3.15, pose('fingerguns'), 'back'], [3.5, pose('fingerguns')],
  ];
  const rotK = [[0, Math.PI + 0.25], [0.65, Math.PI + 0.25], [1.3, 0.3, 'back'], [3.5, 0.3]];
  const CK = [
    [0, V(1.2, h0 + 17, 9), V(0, h0 + 1, 0), 50],
    [1.0, V(2.4, h0 + 2.2, 4.4), V(0, h0 + 1.3, 0), 42, 'out'],
    [2.0, V(1.6, h0 + 1.75, 2.9), V(0, h0 + 1.55, 0), 38, 'io'],
    [3.38, V(0.95, h0 + 1.5, 2.55), V(0, h0 + 1.75, 0), 36, 'io'],
  ];
  return {scene, cam, update(lt) {
    W.tick(lt + 20);
    twin.root.rotation.y = track(rotK, lt);
    const glint = Math.sin(clamp((lt - 2.12) / 0.4) * Math.PI) * 0.32;
    twin.apply(lt + 20, poseAt(PK, lt), {glint: Math.max(0.001, glint)});
    camPath(cam, CK, lt);
    return {look: {ao: lt > 1.0, focus: cam.position.distanceTo(V(0, h0 + 1.8, 0)), aperture: lt > 1 ? 0.0012 : 0, maxblur: 0.008, bloom: 0.45, bloomThreshold: 1.6, flash: 1 - ss(0, 0.4, lt), exposure: 0.95, vig: 0.28}};
  }};
}

// =====================================================================
// D — The catch: pencil ECU, tracking along an endless scroll, time-lapse aerial, beard grows
// =====================================================================
function skyShaderMesh() {
  const m = new THREE.ShaderMaterial({
    uniforms: {top: {value: new THREE.Color()}, bot: {value: new THREE.Color()}, sunDir: {value: V(0, 0.2, 1)}, sunCol: {value: new THREE.Color(1, 0.8, 0.5)}, sunA: {value: 1}},
    vertexShader: `varying vec3 vD; void main(){ vD=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform vec3 top, bot, sunDir, sunCol; uniform float sunA; varying vec3 vD;
      void main(){ float h=clamp(vD.y,0.,1.); vec3 c=mix(bot,top,pow(h,0.55)); float s=max(dot(normalize(vD),normalize(sunDir)),0.);
      c+=sunCol*(pow(s,8.)*0.45+pow(s,64.)*0.8)*sunA; c+=sunCol*smoothstep(0.9993,0.9996,s)*3.*sunA; gl_FragColor=vec4(c,1.); }`,
    side: THREE.BackSide, depthWrite: false, fog: false,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(800, 48, 24), m); mesh.renderOrder = -10; return mesh;
}
export function shotD() {
  const scene = newScene({bg: 0x000000, env: 0.35, fog: new THREE.Fog(0xffb080, 60, 420)});
  const cam = newCam(40, 0.03, 1500);
  const sky = skyShaderMesh(); scene.add(sky); const SU = sky.material.uniforms;
  const stars = Wd.starPoints(4000, 780, 61, 2.4); scene.add(stars);
  const HD = (x, z) => { const d = Math.sqrt(x * x + z * z); const flat = clamp((d - 4) / 10);
    return flat * (1.4 * Math.sin(x * 0.07 + z * 0.03 + Wd.fbm(x * 0.02, z * 0.02, 2, 3) * 4) + 2.5 * (Wd.fbm(x * 0.012, z * 0.012, 5, 4) - 0.45)) + Math.max(0, d - 150) * 0.05; };
  const ter = Wd.terrain(700, 230, HD, (x, y, z) => { const n = Wd.fbm(x * 0.08, z * 0.08, 3, 3); const k = clamp(y * 0.25 + 0.5 + (n - 0.5) * 0.6); return new THREE.Color(lerp(0.86, 0.97, k), lerp(0.5, 0.7, k), lerp(0.3, 0.42, k)); }, {flat: false, rough: 0.95});
  scene.add(ter);
  // sand ripples detail via small dark streak instanced? -> pebbles
  const peb = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.06, 0), Wd.std(0xb07a52, 0.9, 0, {flatShading: true}), 900); const rp = rng(5); const mm = new THREE.Matrix4();
  for (let i = 0; i < 900; i++) { const x = (rp() - .5) * 60, z = (rp() - .5) * 60; mm.compose(V(x, HD(x, z) + 0.02, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rp() * 3, rp() * 3, 0)), V(1, 1, 1).multiplyScalar(0.5 + rp() * 2)); peb.setMatrixAt(i, mm); }
  peb.castShadow = true; peb.receiveShadow = true; scene.add(peb);
  const stripeTex = canvasTex(64, 512, (g, w, h) => { const cs = ['#c8553d', '#e07a4f', '#b4463a', '#eb9a62', '#a63d33', '#d9684a']; let y = 0; const r = rng(3); while (y < h) { const t = 10 + r() * 40; g.fillStyle = cs[Math.floor(r() * cs.length)]; g.fillRect(0, y, w, t); y += t; } });
  const mr = rng(19);
  for (let i = 0; i < 14; i++) { const a = mr() * 6.28, d = 110 + mr() * 160; const h = 20 + mr() * 35, rad = 10 + mr() * 22;
    const m = outlined(new THREE.CylinderGeometry(rad * 0.82, rad, h, 7, 1), new THREE.MeshStandardMaterial({map: stripeTex, roughness: 0.95, flatShading: true}), 0.4); m.position.set(Math.cos(a) * d, h / 2 - 3, Math.sin(a) * d + 30); m.rotation.y = mr() * 3; scene.add(m); }
  const cactusM = Wd.std(0x4f9a4a, 0.8);
  const cactus = (s) => { const g = new THREE.Group(); const t = outlined(new THREE.CapsuleGeometry(0.22, 1.6, 6, 12), cactusM, 0.02); t.position.y = 1.0; g.add(t);
    for (const sx of [-1, 1]) { const a1 = outlined(new THREE.CapsuleGeometry(0.14, 0.4, 6, 10), cactusM, 0.015); a1.rotation.z = sx * Math.PI / 2; a1.position.set(sx * 0.4, 0.9 + (sx > 0 ? 0.2 : 0), 0); g.add(a1);
      const a2 = outlined(new THREE.CapsuleGeometry(0.14, 0.45, 6, 10), cactusM, 0.015); a2.position.set(sx * 0.62, 1.2 + (sx > 0 ? 0.2 : 0), 0); g.add(a2); }
    g.scale.setScalar(s); g.traverse(o => { if (o.isMesh && o.material !== OUTLINE) o.castShadow = true; }); return g; };
  const cr = rng(23);
  for (let i = 0; i < 26; i++) { const a = cr() * 6.28, d = 5 + cr() * 70; const x = Math.cos(a) * d, z = Math.sin(a) * d; if (Math.abs(x) < 4 && z > -2) continue; const c = cactus(0.8 + cr() * 1.2); c.position.set(x, HD(x, z) - 0.1, z); c.rotation.y = cr() * 3; scene.add(c); }
  for (let i = 0; i < 20; i++) { const a = cr() * 6.28, d = 3 + cr() * 50; const x = Math.cos(a) * d, z = Math.sin(a) * d; if (Math.abs(x) < 2.5 && z > -1) continue; const rk = Wd.rock(0.3 + cr() * 0.9, 0xb0634a, 40 + i, 1, 0.6); rk.position.set(x, HD(x, z), z); scene.add(rk); }
  // tumbleweed
  const tumble = outlined(new THREE.IcosahedronGeometry(0.35, 1), new THREE.MeshStandardMaterial({color: 0xa8804a, roughness: 1, wireframe: false, flatShading: true}), 0.02); scene.add(tumble);
  // --- scroll ---
  const ctrl = [[0.18, 0.825, 0.62], [0.16, 0.825, 0.86], [0.12, 0.45, 1.02], [0.15, 0.03, 1.35], [0.3, 0, 2.4], [-0.6, 0, 5], [1.2, 0, 10], [-1.5, 0, 18], [2.5, 0, 30], [-3, 0, 48], [4, 0, 75], [-2, 0, 110], [5, 0, 160], [0, 0, 240], [-6, 0, 330]];
  const curve = new THREE.CatmullRomCurve3(ctrl.map(([x, y, z], i) => V(x, i < 3 ? y : HD(x, z) + 0.035, z)), false, 'centripetal');
  const N = 2400, pts = curve.getSpacedPoints(N);
  for (let i = 3; i < pts.length; i++) if (pts[i].z > 1.3) pts[i].y = HD(pts[i].x, pts[i].z) + 0.035;
  const lens = [0]; for (let i = 1; i <= N; i++) lens.push(lens[i - 1] + pts[i].distanceTo(pts[i - 1]));
  const pos = [], uv = [], idx = [], wd = 0.34;
  for (let i = 0; i <= N; i++) { const t = pts[Math.min(N, i + 1)].clone().sub(pts[Math.max(0, i - 1)]).normalize(); const side = new THREE.Vector3().crossVectors(t, V(0, 1, 0)).normalize().multiplyScalar(wd / 2);
    const a = pts[i].clone().add(side), b = pts[i].clone().sub(side); pos.push(a.x, a.y, a.z, b.x, b.y, b.z); uv.push(lens[i] / wd, 0, lens[i] / wd, 1);
    if (i < N) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); sg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); sg.setIndex(idx); sg.computeVertexNormals();
  const paper = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#f6eedb'; g.fillRect(0, 0, w, h); noiseCanvas(g, w, h, 4, '#f6eedb', ['#e8dcc0', '#fffaf0'], 300, 1, 4);
    g.strokeStyle = 'rgba(120,150,210,0.45)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, h * 0.84); g.lineTo(w, h * 0.84); g.stroke();
    g.strokeStyle = '#2a2632'; g.lineWidth = 16; g.beginPath(); g.ellipse(w / 2, h * 0.45, 52, 72, 0, 0, 7); g.stroke(); }, {repeat: [1, 1]});
  paper.wrapS = THREE.RepeatWrapping;
  const strip = new THREE.Mesh(sg, new THREE.MeshStandardMaterial({map: paper, roughness: 0.85, side: THREE.DoubleSide, envMap: ENV, envMapIntensity: 0.3})); strip.receiveShadow = true; strip.castShadow = false; scene.add(strip);
  const curveAt = (s) => { let i = 1; while (i < N && lens[i] < s) i++; const k = (s - lens[i - 1]) / Math.max(1e-6, lens[i] - lens[i - 1]); return pts[i - 1].clone().lerp(pts[i], clamp(k)); };
  // --- desk & Pip ---
  const wood = Wd.std(0xa8703f, 0.6);
  const desk = Wd.box(0.95, 0.06, 0.55, wood, 0.012); desk.position.set(0, 0.79, 0.6); scene.add(desk);
  for (const [x, z] of [[-0.42, 0.37], [0.42, 0.37], [-0.42, 0.84], [0.42, 0.84]]) { const l = Wd.box(0.05, 0.78, 0.05, wood, 0.008); l.position.set(x, 0.39, z); scene.add(l); }
  const stool = outlined(new THREE.CylinderGeometry(0.2, 0.2, 0.06, 20), wood, 0.012); stool.position.set(0, 0.41, 0); scene.add(stool);
  const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.4), wood); sl.position.set(0, 0.2, 0); scene.add(sl);
  const ink = outlined(new THREE.CylinderGeometry(0.05, 0.06, 0.1, 16), Wd.std(0x223355, 0.2, 0.1), 0.006); ink.position.set(-0.32, 0.87, 0.5); scene.add(ink);
  const lantern = new THREE.Group(); { const b = outlined(new THREE.CylinderGeometry(0.07, 0.08, 0.18, 12), Wd.std(0xffd48a, 0.3, 0, {emissive: 0xffa040, emissiveIntensity: 0}), 0.008); lantern.add(b); lantern.userData.b = b; }
  lantern.position.set(-0.36, 0.91, 0.72); scene.add(lantern);
  const lanternL = new THREE.PointLight(0xffa050, 0, 5, 1.5); lanternL.position.set(-0.36, 1.03, 0.72); scene.add(lanternL);
  const lg = Wd.glow(0xffa040, 0.9, 0); lg.position.copy(lanternL.position); scene.add(lg);
  const pip = makeChar({seed: 4}); scene.add(pip.root);
  const pencil = new THREE.Group(); { const body = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.2, 6), Wd.std(0xffc93a, 0.5)); pencil.add(body);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(0.014, 0.04, 6), Wd.std(0xf0d0a0, 0.7)); tip.position.y = -0.12; tip.rotation.x = Math.PI; pencil.add(tip);
    const lead = new THREE.Mesh(new THREE.ConeGeometry(0.005, 0.015, 6), BLACK); lead.position.y = -0.137; lead.rotation.x = Math.PI; pencil.add(lead);
    const er = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.03, 8), Wd.std(0xff8aa0, 0.8)); er.position.y = 0.115; pencil.add(er); }
  pencil.rotation.set(0.5, 0, 0.3); pip.arms[1].hand.add(pencil); pencil.position.set(0, -0.02, 0.04);
  pip.root.position.set(0, 0, 0);
  const SIT = {lHip: 1.5, rHip: 1.5, lKnee: 1.45, rKnee: 1.45, lift: -0.3};
  const W1 = pose('write', SIT), LOOK = pose('write', SIT, {spineX: 0.05, headX: -0.15, mouth: 'flat', browAng: -0.3, browUp: 0.03, rShF: 0.9, rEl: 1.6});
  const TIRED = pose('write', SIT, {spineX: 0.06, headX: -0.12, rShF: 0.9, rEl: 1.6, lidHalf: 1, mouth: 'flat', browAng: 0.12, headZ: 0.12});
  const PK = [[0, W1], [0.75, W1], [1.05, LOOK, 'back'], [1.6, LOOK], [1.75, W1, 'io'], [5.15, W1], [5.5, TIRED, 'io'], [6.45, TIRED], [6.8, W1, 'io'], [9, W1]];
  // lights
  const sun = Wd.sunLight(scene, {intensity: 3, pos: [6, 6, 30], target: [0, 0, 0], size: 9, map: 2048});
  const moonL = new THREE.DirectionalLight(0x6a80d0, 0); moonL.position.set(-10, 15, -8); scene.add(moonL);
  const hemi = new THREE.HemisphereLight(0xffd0a0, 0x8a5030, 0.8); scene.add(hemi);
  const C = (a, b, k) => new THREE.Color(a).lerp(new THREE.Color(b), k);
  const skyAt = (e) => {
    const day = ss(0.1, 0.45, e), dusk = 1 - ss(-0.18, 0.08, e) , night = 1 - ss(-0.3, -0.05, e);
    let top = C(0x2a3f8a, 0x3b7fe0, day), bot = C(0xff9a5a, 0xbfe0ff, day);
    top = C(top, 0x030620, night); bot = C(bot, 0x10123a, night);
    return {top, bot, day, night};
  };
  const sunTheta = (lt) => lt < 3.4 ? 0.2 : 0.2 + (Math.PI * 2 * 2 + Math.PI * 1.25) * sss(3.4, 7.5, lt);
  return {scene, cam, update(lt) {
    Wd.tickAll(scene, lt);
    const th = sunTheta(lt); const sd = V(Math.cos(th) * 0.45, Math.sin(th), 0.75).normalize(); const e = sd.y;
    const sk = skyAt(e); SU.top.value.copy(sk.top); SU.bot.value.copy(sk.bot); SU.sunDir.value.copy(sd); SU.sunA.value = clamp(e * 6 + 1);
    SU.sunCol.value.copy(C(0xffa050, 0xfff4e0, sk.day));
    scene.fog.color.copy(sk.bot); stars.material.uniforms.size.value = 2.4; stars.visible = sk.night > 0.02; stars.material.uniforms.fade.value = sk.night;
    stars.material.uniforms && (stars.material.uniforms.time.value = lt);
    sun.position.copy(sd.clone().multiplyScalar(40)); sun.intensity = 3.2 * ss(-0.05, 0.12, e); sun.color.copy(C(0xff9a50, 0xfff2e0, sk.day));
    moonL.intensity = 1.0 * sk.night; hemi.color.copy(C(C(0xff9a70, 0xbfdcff, sk.day), 0x2a3060, sk.night)); hemi.groundColor.copy(C(0x8a5030, 0x1a1020, sk.night)); hemi.intensity = lerp(0.9, 0.45, sk.night);
    lanternL.intensity = 4 * sk.night; lg.material.opacity = 0.7 * sk.night; lantern.userData.b.userData.mesh.material.emissiveIntensity = 2 * sk.night;
    // tumbleweed rolling past
    const tz = -6 + lt * 3.2; tumble.position.set(4 - lt * 1.8, HD(4 - lt * 1.8, 6) + 0.35 + Math.abs(Math.sin(lt * 5)) * 0.25, 6); tumble.rotation.z = -lt * 4;
    const p = poseAt(PK, lt);
    if ((lt < 0.75 || lt > 1.7) && !(lt > 5.3 && lt < 6.5)) { p.rEl += Math.sin(lt * 26) * 0.12; p.rShF += Math.cos(lt * 26) * 0.06; p.spineY += Math.sin(lt * 13) * 0.02; }
    const age = ss(3.6, 7.3, lt); p.beard = age; p.gray = age; if (age > 0.5) { p.lidHalf = 0.5; p.mouth = 'flat'; }
    pip.apply(lt, p);
    let look = {ao: lt < 3.4 || (lt > 5.3 && lt < 6.6), aperture: 0, bloom: 0.4, bloomThreshold: 1.2, vig: 0.3, exposure: 1.0}, focusP = V(0, 1.5, 0);
    if (lt < 1.6) {
      const tip = new THREE.Vector3(); pencil.localToWorld(tip.set(0, -0.14, 0));
      const k = sss(0.72, 1.5, lt);
      aim(cam, V(lerp(0.95, 0.8, k), lerp(1.02, 1.5, k), lerp(1.75, 2.9, k)), tip.clone().lerp(V(0, 1.4, 0.55), k), lerp(30, 34, k));
      look.aperture = 0.0025; look.maxblur = 0.01; focusP = tip.clone().lerp(V(0, 1.4, 0.55), k);
    } else if (lt < 3.4) {
      const k = EASE.in(clamp((lt - 1.6) / 1.8)) * 0.85 + clamp((lt - 1.6) / 1.8) * 0.15;
      const s = lerp(1.6, 85, k); const p0 = curveAt(s), p1 = curveAt(s + 4);
      const t = p1.clone().sub(p0).normalize(); const side = new THREE.Vector3().crossVectors(t, V(0, 1, 0)).normalize();
      aim(cam, p0.clone().add(V(0, 0.42 + k * 0.6, 0)).addScaledVector(side, 0.28), p1.clone().add(V(0, 0.25, 0)), 52, -0.05);
      focusP = p1;
    } else if (lt < 5.3) {
      const k = sss(3.4, 5.3, lt);
      aim(cam, V(lerp(1.3, 3.2, k), lerp(2.2, 11.5, k), lerp(-2.6, -11, k)), V(0, lerp(1, 0, k), lerp(4, 30, k)), 44);
    } else if (lt < 6.6) {
      const k = sss(5.3, 6.6, lt);
      aim(cam, V(lerp(1.9, 1.5, k), lerp(1.65, 1.55, k), lerp(3.4, 3.0, k)), V(0, 1.3, 0.5), 34);
      look.aperture = 0.0015; focusP = V(0, 1.4, 0.55);
    } else {
      const k = sss(6.6, 7.7, lt), up = sss(7.5, 8.3, lt);
      aim(cam, V(lerp(13, 9, k), lerp(16, 21, k), lerp(-7, 2, k)), V(lerp(0, 0, k), lerp(0, 120, up), lerp(28, 90, up)), 46);
    }
    look.focus = cam.position.distanceTo(focusP);
    const yrs = Math.pow(10, lerp(0.3, 10.65, ss(3.6, 7.3, lt)));
    const overlay = (ctx) => {
      const a = ss(3.55, 3.85, lt);
      if (a <= 0) return;
      const passed = yrs >= 13.8e9;
      const y0 = 1500;
      pill(ctx, 'TIME SPENT WRITING', 540, y0 - 105, {size: 34, a, bg: '#17141c', fg: '#ffe15a'});
      bigNumber(ctx, passed && lt > 7.1 ? 'still not done...' : fmtBig(yrs), 540, y0, {size: passed && lt > 7.1 ? 78 : 86, a, color: passed ? '#ff8a6a' : '#ffffff'});
      const pa = ss(6.2, 6.45, lt) ;
      if (pa > 0) pill(ctx, 'Age of the universe: 13.8 billion years', 540, y0 + 118, {size: 36, a: pa * a, bg: '#ffe15a', scale: 0.85 + 0.15 * EASE.back(pa)});
    };
    return {look, overlay};
  }};
}
