import * as THREE from 'three';
import {ENV, lerp, clamp, ss, sss, track, V, rng, canvasTex, noise1, EASE, noiseCanvas} from './engine.js';
import {makeChar, poseAt, P, pose, outlined, BLACK, OUTLINE} from './char.js';
import * as Wd from './world.js';
import {B, newScene, newCam, aim, camPath, toScreen, callout, pill, bigNumber, fmt, ring} from './kit.js';

export function milkyWaySky(R = 900) {
  const t = canvasTex(2048, 1024, (g, w, h) => {
    g.fillStyle = '#02020a'; g.fillRect(0, 0, w, h);
    const id = g.getImageData(0, 0, w, h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x += 1) {
      const v = (y / h - 0.5) * 2; const band = Math.exp(-Math.pow((v + 0.15 * Math.sin(x / w * 6.28)) * 5.5, 2));
      if (band < 0.02) continue;
      const n = Wd.fbm(x / 70, y / 70, 3, 5), d = Wd.fbm(x / 25, y / 25, 9, 3);
      const k = band * clamp(n * 1.6 - 0.35) * (0.75 + 0.25 * d);
      const dust = clamp((Wd.fbm(x / 40 + 7, y / 40, 4, 4) - 0.55) * 4) * band;
      const i = (y * w + x) * 4;
      id.data[i] += 150 * k * (1 - dust * 0.8); id.data[i + 1] += 140 * k * (1 - dust * 0.8); id.data[i + 2] += 175 * k * (1 - dust * 0.7);
    }
    g.putImageData(id, 0, 0);
    const r = rng(5); for (let i = 0; i < 2600; i++) { const b = r(); g.fillStyle = `rgba(255,255,255,${0.2 + b * 0.6})`; const s = b > 0.97 ? 2 : 1; g.fillRect(r() * w, r() * h, s, s); }
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(R, 64, 32), new THREE.MeshBasicMaterial({map: t, side: THREE.BackSide, depthWrite: false, fog: false}));
  m.renderOrder = -10; m.rotation.set(0.5, 0.3, 0.9); return m;
}

function voyager() {
  const g = new THREE.Group();
  const white = Wd.std(0xf2f0ea, 0.45, 0.05, {side: THREE.DoubleSide});
  const goldT = canvasTex(256, 256, (c, w, h) => { const gr = c.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#f4c64a'); gr.addColorStop(1, '#c8902a'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    const r = rng(3); for (let i = 0; i < 260; i++) { c.strokeStyle = `rgba(${r() < 0.5 ? '255,240,180' : '120,70,10'},${0.2 + r() * 0.35})`; c.lineWidth = 1 + r() * 3; c.beginPath(); const x = r() * w, y = r() * h; c.moveTo(x, y); c.lineTo(x + (r() - .5) * 60, y + (r() - .5) * 60); c.stroke(); } });
  const gold = new THREE.MeshStandardMaterial({map: goldT, roughness: 0.32, metalness: 0.9, envMap: ENV, envMapIntensity: 1.2});
  const metal = Wd.std(0x9aa0ac, 0.35, 0.8);
  // parabolic dish facing -X
  const pts = []; for (let i = 0; i <= 24; i++) { const r = 1.9 * i / 24; pts.push(new THREE.Vector2(r, r * r / 4.4)); }
  const dishG = new THREE.LatheGeometry(pts, 64); dishG.rotateZ(Math.PI / 2); dishG.translate(-1.25, 0, 0);
  const dish = outlined(dishG, white, 0.02); g.add(dish);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.9, 0.03, 8, 64), BLACK); rim.rotation.y = Math.PI / 2; rim.position.x = -1.25 - 1.9 * 1.9 / 4.4; g.add(rim);
  const feedPos = V(-1.25 - 1.1 - 0.0, 0, 0);
  const sub = outlined(new THREE.CylinderGeometry(0.16, 0.2, 0.12, 20), white, 0.01); sub.rotation.z = Math.PI / 2; sub.position.copy(feedPos); g.add(sub);
  for (let i = 0; i < 3; i++) { const a = i / 3 * 6.28; const p0 = V(-1.25 - (1.3 ** 2) / 4.4, Math.cos(a) * 1.3, Math.sin(a) * 1.3); const len = p0.distanceTo(feedPos);
    const st = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, len, 6), metal); st.position.copy(p0).lerp(feedPos, 0.5); st.quaternion.setFromUnitVectors(V(0, 1, 0), feedPos.clone().sub(p0).normalize()); g.add(st); }
  // bus (decagon) with flat top
  const bus = outlined(new THREE.CylinderGeometry(0.95, 0.95, 0.55, 10), gold, 0.02); bus.rotation.z = Math.PI / 2; bus.rotation.x = Math.PI / 10; bus.position.x = -0.9; g.add(bus);
  const busTop = 0.95 * Math.cos(Math.PI / 10);
  const rec = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.02, 40), new THREE.MeshStandardMaterial({color: 0xe8b84a, roughness: 0.15, metalness: 1, envMap: ENV, envMapIntensity: 1.6}));
  rec.rotation.x = Math.PI / 2; rec.position.set(-0.85, -0.1, 0.92); g.add(rec);
  // booms
  const boom = (from, to, r = 0.03) => { const len = from.distanceTo(to); const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 8), metal); m.position.copy(from).lerp(to, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), to.clone().sub(from).normalize()); m.castShadow = true; g.add(m); return m; };
  const magEnd = V(-0.6, -1.0, -8.5); boom(V(-0.7, -0.4, -0.7), magEnd, 0.035);
  for (let i = 0; i < 30; i++) { const k = i / 30, p = V(-0.7, -0.4, -0.7).lerp(magEnd, k); const tri = new THREE.Mesh(new THREE.TorusGeometry(0.08, 0.008, 4, 3), metal); tri.position.copy(p); tri.lookAt(magEnd); g.add(tri); }
  const can = outlined(new THREE.CylinderGeometry(0.1, 0.1, 0.3, 12), white, 0.01); can.position.copy(magEnd); g.add(can);
  const rtgEnd = V(-0.4, -0.8, 3.0); boom(V(-0.8, -0.4, 0.7), rtgEnd, 0.04);
  for (let i = 0; i < 3; i++) { const c = outlined(new THREE.CylinderGeometry(0.16, 0.16, 0.38, 12), Wd.std(0x4a4a52, 0.6, 0.6), 0.01); const p = V(-0.8, -0.4, 0.7).lerp(rtgEnd, 0.55 + i * 0.18); c.position.copy(p); c.quaternion.setFromUnitVectors(V(0, 1, 0), rtgEnd.clone().sub(V(-0.8, -0.4, 0.7)).normalize()); g.add(c);
    for (let f = 0; f < 6; f++) { const fin = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.36, 0.14), Wd.std(0x5a5a62, 0.5, 0.6)); fin.position.set(Math.cos(f) * 0.2, 0, Math.sin(f) * 0.2); fin.rotation.y = -f; c.add(fin); } }
  const sciEnd = V(-0.5, 1.8, -2.6); boom(V(-0.8, 0.5, -0.7), sciEnd, 0.04);
  const plat = Wd.box(0.5, 0.35, 0.5, Wd.std(0x30303a, 0.5, 0.5), 0.01); plat.position.copy(sciEnd); g.add(plat);
  const camT = outlined(new THREE.CylinderGeometry(0.07, 0.09, 0.5, 14), white, 0.01); camT.position.copy(sciEnd).add(V(-0.25, 0.1, 0.25)); camT.rotation.z = Math.PI / 2; g.add(camT);
  boom(V(-0.9, 0.6, 0.5), V(-0.9, 5.5, 6.5), 0.012); boom(V(-0.9, 0.6, 0.6), V(-0.9, 1.5, 8.0), 0.012);
  g.traverse(o => { if (o.isMesh && o.material !== OUTLINE) { o.castShadow = true; o.receiveShadow = true; } });
  g.userData.busTop = busTop; return g;
}

// =====================================================================
// E1 — Voyager 1: tracking shot, Pip riding along and yawning, years tick by
// =====================================================================
export function shotE1() {
  const scene = newScene({bg: 0x000000, env: 0.1});
  const cam = newCam(40, 0.05, 2000);
  scene.add(milkyWaySky(950)); const stars = Wd.starPoints(3000, 900, 71, 2.0); scene.add(stars);
  const neb = Wd.nebula(8, [90, 60, 200], [200, 70, 150], 500, 0.35); neb.position.set(200, 150, -700); scene.add(neb);
  const sunDir = V(-0.85, 0.22, -0.45).normalize();
  const sunBall = new THREE.Mesh(new THREE.SphereGeometry(5, 32, 16), new THREE.MeshBasicMaterial({color: 0xfff2d0})); sunBall.position.copy(sunDir.clone().multiplyScalar(700)); scene.add(sunBall);
  const sg = Wd.glow(0xffd890, 160, 1.0); sg.position.copy(sunBall.position); scene.add(sg);
  const sg2 = Wd.glow(0xff9a40, 420, 0.25); sg2.position.copy(sunBall.position); scene.add(sg2);
  const sunL = Wd.sunLight(scene, {color: 0xfff0d8, intensity: 3.2, pos: sunDir.clone().multiplyScalar(20).toArray(), target: [0, 0, 0], size: 6, map: 2048});
  const fill = new THREE.DirectionalLight(0x6f8cff, 0.7); fill.position.set(3, -1, 6); scene.add(fill);
  scene.add(new THREE.AmbientLight(0x202040, 0.5));
  const vg = voyager(); scene.add(vg);
  const pip = makeChar({seed: 5}); vg.add(pip.root); pip.root.position.set(-0.9, vg.userData.busTop - 0.44, 0.18);
  const SIT = {lHip: 1.5, rHip: 1.5, lKnee: 1.3, rKnee: 1.3, lift: -0.3};
  const swing = (t) => ({lKnee: 1.3 + Math.sin(t * 3) * 0.25, rKnee: 1.3 + Math.sin(t * 3 + 2) * 0.25});
  const PK = [
    [0, pose('bored', SIT, {lShR: 0.5, rShR: 0.5, lEl: 0.3, rEl: 0.3, lShF: -0.2, rShF: -0.2})], [1.45, pose('bored', SIT, {lShR: 0.5, rShR: 0.5, lEl: 0.3, rEl: 0.3, lShF: -0.2, rShF: -0.2})],
    [1.7, pose('bored', SIT, {spineX: 0.1, squash: 0.96, lShR: 0.4, rShR: 0.4}), 'io'],
    [2.1, pose('yawn', SIT, {spineX: -0.15, squash: 1.04}), 'back'], [2.55, pose('yawn', SIT, {spineX: -0.2, headX: -0.25})],
    [2.9, pose(SIT, {lShR: 2.7, rShR: 2.7, lEl: 0.4, rEl: 0.4, lidHalf: 1, mouth: 'flat', spineX: -0.12}), 'back'],
    [3.4, pose('chin', SIT, {lidHalf: 1, spineX: 0.2, rShF: 1.4, rEl: 2.5, headZ: 0.25}), 'io'], [5, pose('chin', SIT, {lidHalf: 1, spineX: 0.2, rShF: 1.4, rEl: 2.5, headZ: 0.25})],
  ];
  const CK = [
    [0, V(3.6, 1.0, 8.8), V(-1.6, 0.6, 0), 42],
    [1.5, V(2.4, 1.6, 6.6), V(-1.2, 1.0, 0.1), 40, 'io'],
    [1.9, V(1.7, 2.0, 5.6), V(-0.8, 1.55, 0.2), 36, 'io'],
    [2.9, V(1.5, 2.05, 5.1), V(-0.85, 1.7, 0.2), 34, 'io'],
    [4.3, V(5.5, 3.4, 13), V(-1.0, 0.4, -0.5), 42, 'in'],
  ];
  return {scene, cam, update(lt) {
    Wd.tickAll(scene, lt);
    vg.rotation.set(0.05 + Math.sin(lt * 0.3) * 0.01, -0.1 + lt * 0.004, 0.03); vg.position.x = lt * 0.02;
    const p = poseAt(PK, lt); Object.assign(p, swing(lt)); pip.apply(lt, p);
    camPath(cam, CK, lt);
    const hp = new THREE.Vector3(); pip.head.getWorldPosition(hp);
    const yr = Math.round(lerp(1977, 2026, sss(0.4, 3.9, lt)));
    const overlay = (ctx) => {
      const a = ss(0.25, 0.5, lt);
      bigNumber(ctx, String(yr), 540, 1470, {size: 150, a, color: yr >= 2026 ? '#ffe15a' : '#ffffff', sub: yr >= 2026 ? '49 years and counting' : 'launched 1977'});
      const ca = ss(0.3, 0.5, lt) * (1 - ss(1.4, 1.6, lt));
      const vp = toScreen(vg.localToWorld(V(-1.9, 0.0, 0.0)), cam);
      callout(ctx, 'Voyager 1', vp, 300, 1150, ca);
      const sa = ss(0.6, 0.8, lt) * (1 - ss(2.6, 2.8, lt));
      pill(ctx, '≈ 61,000 km/h', 540, 1700, {size: 38, a: sa, bg: '#17141c', fg: '#9fe0ff'});
    };
    return {look: {ao: false, focus: cam.position.distanceTo(hp), aperture: lt > 1.6 && lt < 3.2 ? 0.0012 : 0, maxblur: 0.006, bloom: 0.7, bloomThreshold: 1.0, bloomRadius: 0.7, exposure: 1.0, vig: 0.4}, overlay};
  }};
}

// =====================================================================
// E2 — Pull back: solar system (Voyager barely past the planets) -> Milky Way "cosmic backyard"
// =====================================================================
export function shotE2() {
  const cam = newCam(45, 0.05, 30000);
  const sA = newScene({bg: 0x000000, env: 0});
  sA.add(milkyWaySky(20000)); const stA = Wd.starPoints(3000, 19000, 73, 2); sA.add(stA);
  const sun = new THREE.Mesh(new THREE.SphereGeometry(2.4, 32, 16), new THREE.MeshBasicMaterial({color: 0xffe6a0})); sA.add(sun);
  const sg = Wd.glow(0xffc060, 40, 1); sA.add(sg); const sg2 = Wd.glow(0xff9030, 120, 0.35); sA.add(sg2);
  const pl = new THREE.PointLight(0xfff0d0, 3, 0, 0); sA.add(pl); sA.add(new THREE.AmbientLight(0x404060, 1.0));
  const orbitR = [0.39, 0.72, 1, 1.52, 5.2, 9.5, 19.2, 30.1].map(a => a * 8);
  const pcols = [0xb0a090, 0xe8c070, 0x3d8fe6, 0xd0603a, 0xd8b080, 0xe8d090, 0x9ad8e8, 0x4a70e8];
  const psize = [0.5, 0.8, 0.85, 0.6, 2.6, 2.2, 1.5, 1.45];
  const planets = [];
  orbitR.forEach((R, i) => {
    const o = new THREE.Mesh(new THREE.RingGeometry(R - 0.08 - R * 0.002, R + 0.08 + R * 0.002, 256), new THREE.MeshBasicMaterial({color: 0x9ab8ff, transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false})); o.rotation.x = -Math.PI / 2; sA.add(o);
    const p = outlined(new THREE.SphereGeometry(psize[i], 24, 16), Wd.std(pcols[i], 0.6), psize[i] * 0.04); sA.add(p); planets.push([p, R, i]);
    if (i === 5) { const rg = new THREE.Mesh(new THREE.RingGeometry(3, 4.6, 64), new THREE.MeshBasicMaterial({color: 0xe8d8a8, transparent: true, opacity: 0.7, side: THREE.DoubleSide})); rg.rotation.x = -1.2; p.add(rg); }
  });
  // Kuiper belt
  { const r = rng(4), pos = []; for (let i = 0; i < 4000; i++) { const a = r() * 6.28, d = (30 + r() * 20) * 8; pos.push(Math.cos(a) * d, (r() - .5) * 12, Math.sin(a) * d); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); sA.add(new THREE.Points(g, new THREE.PointsMaterial({color: 0xb8b0a0, size: 1.6, sizeAttenuation: false, transparent: true, opacity: 0.6}))); }
  // heliosphere
  const helio = Wd.atmosphere(120 * 8 / 1.06, 0x5a8cff, 2.2, 0.55); helio.position.set(-60, 0, 40); sA.add(helio);
  const vDir = V(0.55, 0.6, 0.58).normalize(); const vPos = vDir.clone().multiplyScalar(170 * 8);
  const traj = new THREE.CatmullRomCurve3([V(8, 0, 0), V(40, 10, 30), vPos.clone().multiplyScalar(0.4), vPos]);
  const tg = new THREE.BufferGeometry().setFromPoints(traj.getPoints(400));
  const tl = new THREE.Line(tg, new THREE.LineDashedMaterial({color: 0xffe15a, dashSize: 14, gapSize: 10})); tl.computeLineDistances(); sA.add(tl);
  const vMark = Wd.glow(0xffe15a, 40, 1); vMark.position.copy(vPos); sA.add(vMark);
  const vDot = new THREE.Mesh(new THREE.SphereGeometry(3, 16, 8), new THREE.MeshBasicMaterial({color: 0xffffff})); vDot.position.copy(vPos); sA.add(vDot);
  // Milky Way scene
  const sB = newScene({bg: 0x000000, env: 0});
  sB.add(Wd.gradientSky('#010106', '#02020c', '#04020c', 25000)); const stB = Wd.starPoints(3000, 24000, 79, 1.6); sB.add(stB);
  const mw = Wd.galaxyPoints(600, 60000, 11, 4); mw.material.sizeAttenuation = false; mw.material.size = 3; mw.material.opacity = 0.7; mw.children[0].scale.setScalar(380); sB.add(mw);
  const dustLane = Wd.nebula(13, [60, 30, 80], [30, 20, 60], 900, 0.0); sB.add(dustLane);
  const SUNP = V(Math.cos(2.2) * 312, 0, Math.sin(2.2) * 312);
  const here = Wd.glow(0xfff2c0, 4, 1); here.position.copy(SUNP); sB.add(here);
  for (let i = 0; i < 6; i++) { const n = Wd.nebula(20 + i, [255, 90, 160], [120, 90, 255], 60 + i * 15, 0.18); const a = i * 1.1; n.position.set(Math.cos(a) * 250, 0, Math.sin(a) * 250); sB.add(n); }
  return {scene: sA, cam, update(lt) {
    Wd.tickAll(sA, lt); Wd.tickAll(sB, lt);
    planets.forEach(([p, R, i]) => { const a = lt * (0.6 / Math.sqrt(R)) + i * 1.3; p.position.set(Math.cos(a) * R, 0, Math.sin(a) * R); });
    let scene, overlay = null, flash = 0;
    if (lt < 1.7) {
      scene = sA; const k = sss(0, 1.7, lt);
      const d = 14 * Math.pow(3600 / 14, Math.pow(k, 0.9));
      const cdir = V(0.75, 0.9, 1.0).normalize();
      const focus = vPos.clone().lerp(V(0, 0, 0), sss(0.1, 1.4, lt));
      aim(cam, focus.clone().add(cdir.multiplyScalar(d)), focus, 45);
      const vs = toScreen(vPos, cam), ss0 = toScreen(V(0, 0, 0), cam), ns = toScreen(V(-orbitR[7], 0, 0).applyAxisAngle(V(0, 1, 0), -0.5), cam);
      overlay = (ctx) => {
        callout(ctx, 'Voyager 1', vs, Math.min(900, Math.max(180, vs.x + 160)), Math.max(1000, vs.y - 260), ss(0.05, 0.25, lt) * (1 - ss(1.4, 1.6, lt)));
        callout(ctx, 'The Sun', ss0, Math.max(180, ss0.x - 150), Math.min(1650, ss0.y + 230), ss(0.75, 0.95, lt) * (1 - ss(1.4, 1.6, lt)));
      };
      flash = ss(1.55, 1.7, lt) * 0.8;
    } else {
      scene = sB; const k = sss(1.7, 3.62, lt);
      const d = 30 * Math.pow(1700 / 30, Math.pow(k, 0.85));
      const cdir = V(0.3, 1.0, 0.75).normalize();
      const focus = SUNP.clone().lerp(V(0, 0, 0), 0.55 * sss(2.0, 3.5, lt));
      aim(cam, focus.clone().add(cdir.multiplyScalar(d)), focus, 45, 0.2 * k);
      const hs = toScreen(SUNP, cam);
      flash = 0.8 * (1 - ss(1.7, 1.9, lt)) + ss(3.45, 3.62, lt);
      overlay = (ctx) => {
        const a = ss(1.85, 2.05, lt);
        ring(ctx, hs.x, hs.y, Math.max(18, 220 * (1 - k) + 18), a, '#ffe15a', 6);
        callout(ctx, 'our cosmic backyard', hs, 540, 1500, ss(2.1, 2.3, lt), {bg: '#ffe15a'});
      };
    }
    return {scene, look: {ao: false, aperture: 0, bloom: 0.6, bloomThreshold: 1.0, bloomRadius: 0.6, exposure: 1.0, vig: 0.4, flash}, overlay};
  }};
}

// =====================================================================
// F1 — 6,000 planets: close on Pip atop Earth, pull back as thousands pop in
// =====================================================================
export function shotF1() {
  const scene = newScene({bg: 0x000000, env: 0.2});
  const cam = newCam(40, 0.02, 3000);
  scene.add(Wd.gradientSky('#03030f', '#0b0826', '#140a2c', 2000)); const st = Wd.starPoints(5000, 1900, 83, 2.2); scene.add(st);
  const n1 = Wd.nebula(31, [80, 120, 255], [200, 80, 220], 1400, 0.45); n1.position.set(-400, 200, -1200); scene.add(n1);
  const n2 = Wd.nebula(33, [255, 120, 80], [255, 70, 150], 1100, 0.3); n2.position.set(600, -300, -1100); scene.add(n2);
  const sunL = new THREE.DirectionalLight(0xfff0e0, 2.6); sunL.position.set(5, 4, 6); scene.add(sunL);
  scene.add(new THREE.HemisphereLight(0x9ab0ff, 0x302040, 0.8));
  const earth = Wd.planet(1, {seed: 3, w: 2048}); scene.add(earth);
  const pip = makeChar({seed: 6}); pip.root.scale.setScalar(0.14); pip.root.position.set(0, 0.995, 0); scene.add(pip.root);
  const N = 6000, r = rng(91);
  const geo = new THREE.IcosahedronGeometry(1, 2);
  const im = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({roughness: 0.6, envMap: ENV, envMapIntensity: 0.3}), N);
  const ol = new THREE.InstancedMesh(geo, OUTLINE, N);
  const palette = [0x3d8fe6, 0xe8a65a, 0xd0603a, 0x8ad6e8, 0x9a7ae0, 0x6ad08a, 0xe8d090, 0xff7a9a, 0xb0a090, 0x4a70e8];
  const data = [];
  const ga = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < N; i++) {
    const f = i / N, R = 5 + 95 * Math.pow(f, 0.62);
    const y = 1 - 2 * ((i * 0.61803) % 1), rad = Math.sqrt(1 - y * y), th = ga * i;
    const p = V(Math.cos(th) * rad, y * 0.55, Math.sin(th) * rad).normalize().multiplyScalar(R).add(V((r() - .5) * 3, (r() - .5) * 3, (r() - .5) * 3));
    const s = (0.25 + r() * 0.6) * (0.6 + R / 40);
    data.push({p, s, a: 0.55 + 2.3 * Math.pow(f, 0.85)});
    im.setColorAt(i, new THREE.Color(palette[Math.floor(r() * palette.length)]));
  }
  scene.add(im, ol);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
  const PK = [[0, pose('binoculars', {headY: -0.5})], [0.6, pose('binoculars', {headY: 0.5}), 'io'], [0.85, pose('shock', {squash: 1.05}), 'back'], [1.4, pose('shock', {eyeY: 0.03, headX: -0.3})], [4, pose('happy', {lShR: 2.4, rShR: 2.4, lEl: 0.5, rEl: 0.5})]];
  return {scene, cam, update(lt) {
    Wd.tickAll(scene, lt); earth.userData.spin(lt, 0.03); earth.userData.atm.visible = lt > 1.1;
    let count = 0;
    for (let i = 0; i < N; i++) { const d = data[i]; const k = clamp((lt - d.a) / 0.3); if (k > 0) count++;
      const s = Math.max(1e-4, d.s * EASE.back(k));
      m4.compose(d.p, q, sc.set(s, s, s)); im.setMatrixAt(i, m4); m4.compose(d.p, q, sc.multiplyScalar(1.12)); ol.setMatrixAt(i, m4); }
    im.instanceMatrix.needsUpdate = true; ol.instanceMatrix.needsUpdate = true;
    pip.apply(lt, poseAt(PK, lt));
    pip.root.rotation.y = 0.4 + lt * 0.2;
    const k = sss(0.75, 3.9, lt);
    const d = 0.62 * Math.pow(160 / 0.62, Math.pow(k, 1.05));
    const ang = 0.3 + k * 1.1;
    const pos = V(Math.sin(ang) * d, 1.1 + d * 0.35 * k, Math.cos(ang) * d);
    const look = V(0, lerp(1.17, 0, sss(0.75, 2.4, lt)), 0);
    aim(cam, pos, look, 42, 0.1 * k);
    const shown = Math.min(N, Math.round(count / N * 6000));
    const overlay = (ctx) => {
      const a = ss(0.6, 0.8, lt);
      const done = lt > 2.85;
      bigNumber(ctx, done ? '6,000+' : fmt(shown), 540, 1460, {size: done ? 170 : 140, a, scale: done ? 0.9 + 0.1 * EASE.back(clamp((lt - 2.85) / 0.25)) : 1, color: done ? '#ffe15a' : '#ffffff', sub: 'planets found around other stars'});
    };
    return {look: {ao: false, aperture: lt < 0.9 ? 0.0012 : 0, focus: cam.position.distanceTo(pip.root.position), maxblur: 0.006, bloom: 0.5, bloomThreshold: 1.1, exposure: 1.0, vig: 0.38, flash: 1 - ss(0, 0.3, lt)}, overlay};
  }};
}
