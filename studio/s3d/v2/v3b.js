import * as THREE from 'three';
import {ENV, renderer, lerp, clamp, ss, sss, track, V, rng, canvasTex, noise1, EASE} from './engine.js';
import {makeChar, poseAt, P, pose, outlined, BLACK, OUTLINE, enableSlice} from './char.js';
import * as Wd from './world.js';
import {milkyWaySky} from './shots3.js';
import {house} from './shots4.js';
import {spaceBase, redX, brackets, dino, brainModel, lightBeam, beamWorld, nightHill, shotView, shotDinoEarth} from './shots_alien.js';
import {hud, observatory, alienCity} from './v3a.js';
import {newScene, newCam, aim, camPath, toScreen, callout, pill, bigNumber, fmt, ring} from './kit.js';

// =============================================================== POV through the alien scope (city / humans / jungle)
export function shotPOV(kind) {
  return () => {
    const v = shotView(kind)();
    return {scene: v.scene, cam: v.cam, update(lt) { const r = v.update(lt); const tX = kind === 'city' ? 1.25 : kind === 'humans' ? 0.42 : 99;
      const lines = kind === 'city' ? ['TARGET: PLANET 3', 'SCAN: STRUCTURES'] : kind === 'humans' ? ['TARGET: PLANET 3', 'SCAN: LIFEFORMS'] : ['TARGET: PLANET 3', 'SIGNAL AGE: 70M YRS'];
      r.overlay = (ctx) => { hud(ctx, 1, lines, lt, 0); if (lt > tX) redX(ctx, 540, 960, 140, (lt - tX) / 0.18);
        if (kind === 'jungle' && lt > 0.7) { ctx.save(); ctx.globalAlpha = 0.25 * Math.abs(Math.sin(lt * 30)); ctx.fillStyle = '#ff5a3a'; ctx.fillRect(0, 0, 1080, 1920); ctx.restore(); } };
      r.look.iris = kind === 'jungle' && lt > 0.62 ? lerp(0.5, 0.62, ss(0.62, 0.8, lt)) : 0.5; r.look.vig = 0.5;
      return r; }};
  };
}

// =============================================================== 14. Pip runs alongside a beam of light
export function shotRun() {
  const B = beamWorld(); const {scene, pip, bl} = B; const cam = newCam(42, 0.05, 3000);
  const N = 500, r = rng(8), sp = []; for (let i = 0; i < N; i++) sp.push((r() - .5) * 120, (r() - .5) * 30 + 2, -10 + (r() - .5) * 40);
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3));
  const streaks = new THREE.Points(sg, new THREE.PointsMaterial({color: 0xcfe8ff, size: 0.18, map: Wd.glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); scene.add(streaks);
  const rocks = []; for (let i = 0; i < 6; i++) { const k = Wd.rock(0.4 + r() * 0.8, 0x7a6f8a, 200 + i, 1, 0.8); k.position.set(-20 + i * 9, -1 + (r() - .5) * 6, -16 - r() * 6); scene.add(k); rocks.push(k); }
  const PK = [[0, pose('chin', {headZ: 0.15, eyeY: 0.03})], [1.25, pose('chin', {headZ: 0.2, eyeX: 0.02})], [1.45, pose('happy', {squash: 0.93, spineX: 0.1}), 'io'], [1.75, pose('happy', {mouth: 'open', spineX: 0.25, browAng: -0.2}), 'back'], [3, pose('happy', {mouth: 'open', spineX: 0.25})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); B.earth.userData.spin(lt, 0.05); B.alienP.userData.spin(lt, 0.05);
    const run = ss(1.45, 1.8, lt); const x = -6 + lt * 0.5 + Math.max(0, lt - 1.55) * 4.2;
    pip.root.position.set(x, 2.53 + (run > 0.5 ? Math.abs(Math.sin(lt * 7)) * 0.12 : 0), -10); pip.root.rotation.y = lerp(0.5, Math.PI / 2, run);
    const p = poseAt(PK, lt); p.walk = lt * 14; p.walkAmt = run * 1.5; pip.apply(lt, p); bl.position.set(x, 3.5, -9);
    const a = sg.attributes.position; for (let i = 0; i < N; i++) { let px = sp[i * 3] - lt * (2 + run * 16); px = ((px - x + 60) % 120 + 120) % 120 + x - 60; a.setX(i, px); } a.needsUpdate = true;
    rocks.forEach((k, i) => k.rotation.set(lt * 0.4 + i, lt * 0.3, 0));
    const k = sss(0, 2.1, lt);
    aim(cam, V(x + lerp(1.8, 0.4, k), 3.6 + lerp(0.2, -0.3, k), -10 + lerp(4.4, 5.6, k)), V(x + lerp(0.2, 1.2, k), 3.4, -10), lerp(40, 46, k), lerp(0, -0.06, k));
    return {look: {ao: false, aperture: 0.0012, focus: cam.position.distanceTo(pip.root.position), maxblur: 0.008, bloom: 0.6, bloomThreshold: 1.4, bloomRadius: 0.6, exposure: 0.95, vig: 0.4}}; }};
}

// =============================================================== 15. The light carries a picture of a dinosaur across space
function dinoPicture() {
  return canvasTex(512, 384, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#9ad8ff'); gr.addColorStop(1, '#d8f0c0'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#3a8a3a'; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 32) g.lineTo(x, h * 0.75 - Math.sin(x * 0.05) * 20); g.lineTo(w, h); g.fill();
    g.fillStyle = '#2a6a2a'; for (const [x, s] of [[60, 60], [440, 80], [380, 50]]) { g.fillRect(x - 6, h * 0.55, 12, h * 0.25); g.beginPath(); g.arc(x, h * 0.5, s * 0.6, 0, 7); g.fill(); }
    g.fillStyle = '#4aa84a'; g.beginPath(); // T-rex silhouette
    g.ellipse(250, 210, 80, 45, -0.2, 0, 7); g.fill(); g.beginPath(); g.moveTo(180, 215); g.lineTo(60, 250); g.lineTo(185, 240); g.fill();
    g.beginPath(); g.ellipse(335, 150, 45, 28, 0.1, 0, 7); g.fill(); g.fillRect(300, 160, 30, 50); g.fillRect(230, 240, 20, 60); g.fillRect(270, 240, 20, 60);
    g.fillStyle = '#fff'; g.beginPath(); g.arc(345, 142, 7, 0, 7); g.fill(); g.fillStyle = '#000'; g.beginPath(); g.arc(347, 142, 3.5, 0, 7); g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.8)'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); });
}
export function shotJourney() {
  const scene = newScene({bg: 0, env: 0.1}); const cam = newCam(46, 0.05, 5000); spaceBase(scene, {seed: 91, sky: 3000});
  const neb = [[-200, 30, -300, 600, 51, [90, 80, 255], [255, 80, 200]], [500, -60, -250, 500, 52, [60, 200, 255], [120, 255, 200]], [1100, 40, -350, 700, 53, [255, 120, 80], [255, 60, 160]]];
  neb.forEach(([x, y, z, s, sd, a, b]) => { const n = Wd.nebula(sd, a, b, s, 0.45); n.position.set(x, y, z); scene.add(n); });
  const earth = Wd.planet(6, {seed: 3, w: 2048}); earth.position.set(-60, 0, 0); scene.add(earth);
  const alienP = Wd.planet(7, {seed: 41, ocean: [80, 220, 200], deep: [40, 140, 150], land: [200, 120, 230], land2: [240, 200, 255], atmo: 0xff9af0, w: 1024}); alienP.position.set(1460, 10, 0); scene.add(alienP);
  const mids = [[300, -40, -60, 10, 61, [220, 150, 90]], [700, 40, 50, 14, 62, [200, 200, 230]], [1000, -30, -40, 8, 63, [255, 120, 80]]];
  mids.forEach(([x, y, z, s, sd, c]) => { const p = Wd.planet(s, {seed: sd, ocean: c, deep: c.map(v => v * 0.7), land: c.map(v => Math.min(255, v * 1.2)), land2: c, snow: false, clouds: false, atmo: 0xffffff, atmoS: 0.6, w: 512}); p.position.set(x, y, z); scene.add(p); });
  const sunL = new THREE.DirectionalLight(0xfff4e0, 2.6); sunL.position.set(-3, 4, 6); scene.add(sunL); scene.add(new THREE.AmbientLight(0x404070, 0.8));
  // the light pulse + the picture it carries
  const pulse = new THREE.Group(); scene.add(pulse);
  const core = Wd.glow(0xffffff, 10, 1); pulse.add(core); const halo = Wd.glow(0x9ad8ff, 30, 0.7); pulse.add(halo);
  const trail = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.05, 80, 16, 1, true), new THREE.MeshBasicMaterial({color: 0x9ad8ff, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false})); trail.rotation.z = Math.PI / 2; trail.position.x = -40; pulse.add(trail);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(16, 12), new THREE.MeshBasicMaterial({map: dinoPicture(), transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide})); pic.position.set(0, 14, 0); pulse.add(pic);
  const frame = new THREE.Mesh(new THREE.PlaneGeometry(17, 13), new THREE.MeshBasicMaterial({color: 0x9ad8ff, transparent: true, opacity: 0.15, blending: THREE.AdditiveBlending, depthWrite: false})); frame.position.set(0, 14, -0.1); pulse.add(frame);
  const T = 4.25;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); earth.userData.spin(lt, 0.05); alienP.userData.spin(lt, 0.05);
    const k = sss(0, T - 0.15, lt); const px = lerp(-50, 1450, Math.pow(k, 1.1));
    pulse.position.set(px, 0, 0); pic.lookAt(cam.position); frame.quaternion.copy(pic.quaternion); pic.rotation.z += Math.sin(lt * 2) * 0.05;
    const ck = sss(0, T, lt);
    aim(cam, V(px - lerp(10, 60, Math.sin(ck * Math.PI)) - 20, lerp(18, 30, Math.sin(ck * Math.PI)), lerp(55, 80, Math.sin(ck * Math.PI))), V(px + 15, 6, 0), 46, -0.08);
    const yrs = Math.round(70e6 * Math.pow(ss(0.1, 3.85, lt), 1.2) / 10000) * 10000;
    const hit = ss(3.95, 4.15, lt);
    const overlay = (ctx) => { bigNumber(ctx, fmt(yrs), 540, 1500, {size: 130, a: ss(0, 0.2, lt), color: yrs >= 70e6 ? '#ffe15a' : '#ffffff', sub: 'YEARS OF TRAVEL', scale: yrs >= 70e6 ? 1 + 0.08 * Math.sin(clamp((lt - 3.85) / 0.25) * Math.PI) : 1});
      const ps = toScreen(pulse.position.clone().add(V(0, 21, 0)), cam); if (ps.vis) pill(ctx, 'light from Earth', Math.max(220, Math.min(860, ps.x)), ps.y - 30, {size: 36, a: ss(0.2, 0.4, lt) * (1 - ss(2.8, 3.0, lt)), bg: '#9ad8ff'});
      const as = toScreen(alienP.position, cam); if (as.vis && lt > 3.2) callout(ctx, 'aliens', as, Math.max(180, Math.min(900, as.x)), as.y - 240, ss(3.2, 3.4, lt), {size: 38}); };
    return {look: {ao: false, aperture: 0, bloom: 0.8, bloomThreshold: 1.0, bloomRadius: 0.7, exposure: 1.0, vig: 0.4, flash: hit * 0.9}, overlay}; }};
}
export function shotDinoOrbit() {
  const s = shotDinoEarth(); const cam = s.cam;
  return {scene: s.scene, cam, update(lt) { const r = s.update(lt); const a = lt * 0.35; const k = sss(0, 2.0, lt);
    const pos = V(Math.sin(a) * lerp(2.6, 1.1, k) + 0.3, lerp(1.6, 1.3, k), Math.cos(a) * lerp(2.6, 1.1, k)); aim(cam, pos, V(0, 1.12, 0), 38); r.look.flash = 0.9 * (1 - ss(0, 0.25, lt)); return r; }};
}

// =============================================================== 18-21. Night hill on Earth
function nightPlus() {
  const N = nightHill(); const {scene, H} = N;
  const hs = [[-16, -22, 0.6, 1], [-9, -30, 0.7, 2], [14, -26, 0.6, 3], [22, -18, 0.55, 4]];
  hs.forEach(([x, z, s, sd]) => { const h = house({wall: [0x8fb4e0, 0xe8c88a, 0xb8e0a8, 0xf0a8a0][sd - 1], roof: 0x5a3a4a, seed: sd + 20, lit: 0.9}); h.scale.setScalar(s); h.position.set(x, H(x, z) - 0.2, z); h.rotation.y = Math.atan2(-x, -z) + Math.PI; scene.add(h); });
  const shoot = new THREE.Group(); const sh = Wd.glow(0xffffff, 3, 1); shoot.add(sh); const tail = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.0, 26, 8, 1, true), new THREE.MeshBasicMaterial({color: 0xcfe0ff, transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false})); tail.rotation.z = Math.PI / 2; tail.position.x = 13; shoot.add(tail); scene.add(shoot);
  N.shoot = (t, t0, from, to) => { const k = clamp((t - t0) / 0.9); shoot.visible = k > 0 && k < 1; shoot.position.copy(from).lerp(to, k); shoot.lookAt(to); shoot.rotateY(Math.PI / 2); sh.material.opacity = Math.sin(k * Math.PI); tail.material.opacity = 0.6 * Math.sin(k * Math.PI); };
  return N;
}
export function shotHillWalk() {
  const N = nightPlus(); const {scene, pip, H, h0} = N; const cam = newCam(40, 0.05, 1500);
  const PK = [[0, pose('happy', {headX: -0.2})], [1.05, pose('happy', {headX: -0.25})], [1.2, pose('happy', {squash: 0.95}), 'io'], [1.45, pose('hips', {mouth: 'smile', squash: 1.02}), 'back'], [2, pose('hips', {mouth: 'smile', headX: -0.3})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); N.shoot(lt, 0.4, V(-60, 70, -120), V(40, 40, -140));
    const x = lerp(-5.5, 0, EASE.out(clamp(lt / 1.15))); pip.root.position.set(x, H(x, 0) + 0.02 + (x > -0.9 ? 0.28 * clamp((x + 0.9) / 0.9) : 0), 0);
    pip.root.rotation.y = lt < 1.1 ? Math.PI / 2 : lerp(Math.PI / 2, 0.25, sss(1.1, 1.4, lt));
    const p = poseAt(PK, lt); p.walk = lt * 7; p.walkAmt = 1 - ss(0.95, 1.2, lt); pip.apply(lt, p);
    const whip = 1 - EASE.out(clamp(lt / 0.3));
    aim(cam, V(x - 0.5 + lt * 0.6, h0 + 0.9, 7.5), V(x + 0.6, h0 + 1.6, 0), 40); cam.rotateY(-whip * 1.1);
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position), aperture: 0.0009, maxblur: 0.006, bloom: 0.8, bloomThreshold: 0.9, bloomRadius: 0.6, exposure: 1.15, vig: 0.4}}; }};
}
export function shotRackFocus() {
  const N = nightPlus(); const {scene, pip, h0, AP} = N; const cam = newCam(40, 0.05, 1500);
  pip.root.rotation.y = Math.PI + 0.35;
  const PK = [[0, pose('hips', {mouth: 'smile', headX: -0.3})], [0.1, pose({spineX: 0.06, squash: 0.95, rShF: 0.6, rEl: 1.2}), 'io'], [0.45, pose('point', {rShF: 2.5, rShR: 0.55, headX: -0.55, headY: 0.2}), 'back'], [3.4, pose('point', {rShF: 2.5, rShR: 0.55, headX: -0.55, headY: 0.2})]];
  const dirA = AP.clone().normalize();
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 3);
    pip.apply(lt + 3, poseAt(PK, lt)); const hand = new THREE.Vector3(); pip.arms[1].hand.getWorldPosition(hand);
    const k = sss(0.5, 3.4, lt);
    const base = V(1.0, h0 + 1.75, 2.6);
    aim(cam, base.clone().lerp(V(0.6, h0 + 2.2, 1.9), k), hand.clone().lerp(AP, sss(0.6, 1.5, lt)), lerp(40, 14, Math.pow(k, 1.4)));
    const fHand = cam.position.distanceTo(hand), fSky = 400;
    const focus = lerp(fHand, fSky, sss(0.9, 1.5, lt));
    const as = toScreen(AP, cam);
    const overlay = (ctx) => { if (lt > 2.1) callout(ctx, 'ANDROMEDA GALAXY', as, 540, Math.min(1520, as.y + 360), ss(2.1, 2.3, lt), {bg: '#cfd8ff', size: 46}); };
    return {look: {ao: false, focus, aperture: 0.002, maxblur: 0.01, bloom: 0.8, bloomThreshold: 0.8, bloomRadius: 0.6, exposure: 1.2, vig: 0.42}, overlay}; }};
}
export function shotSlice2() {
  const N = nightPlus(); const {scene, pip, h0, AP} = N; const cam = newCam(40, 0.05, 1500);
  enableSlice(pip); const brain = brainModel(); pip.head.add(brain); brain.position.set(0.05, 0.05, 0.0);
  const ray = Wd.beam(30, 0.01, 0.12, 0xfff0b0, 0.9); scene.add(ray);
  const photons = []; for (let i = 0; i < 12; i++) { const g = Wd.glow(0xfff0b0, 0.25, 0.9); scene.add(g); photons.push(g); }
  pip.root.rotation.y = Math.PI + 0.35;
  const PK = [[0, pose('point', {rShF: 2.5, rShR: 0.55, headX: -0.55, headY: 0.2})], [0.35, pose('shock', {headX: -0.35, lShR: 0.6, rShR: 0.6, lEl: 0.4, rEl: 0.4}), 'io'], [3.4, pose('shock', {headX: -0.35, lShR: 0.6, rShR: 0.6, lEl: 0.4, rEl: 0.4})]];
  const sliceN = V(1, 0.15, -0.35);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 6);
    pip.apply(lt + 6, poseAt(PK, lt)); pip.head.updateMatrixWorld(true);
    const k = sss(0.15, 0.6, lt); pip.setSlice(k, sliceN.clone().applyQuaternion(pip.root.quaternion));
    brain.visible = k > 0.15; brain.rotation.y = lt * 0.6; brain.userData.glow.material.opacity = 0.6 + 0.3 * Math.sin(lt * 6);
    const bw = new THREE.Vector3(); brain.getWorldPosition(bw); const dir = AP.clone().sub(bw).normalize();
    ray.position.copy(bw.clone().add(dir.clone().multiplyScalar(30))); ray.quaternion.setFromUnitVectors(V(0, -1, 0), dir.clone().negate()); ray.visible = k > 0.5;
    photons.forEach((g, i) => { const d = ((i / 12 + lt * 0.6) % 1) * 30; g.position.copy(bw).addScaledVector(dir, 30 - d); g.visible = k > 0.5; });
    const hc = new THREE.Vector3(); pip.head.getWorldPosition(hc); const side = sliceN.clone().applyQuaternion(pip.root.quaternion).normalize();
    const up = sss(2.4, 3.4, lt);
    const pos = hc.clone().add(side.clone().multiplyScalar(2.2)).add(V(0, 0.1, 0.9)).add(side.clone().multiplyScalar(lt * 0.1));
    const look = hc.clone().add(V(-0.3, 0.5, -0.4)).lerp(bw.clone().add(dir.clone().multiplyScalar(25)), up);
    aim(cam, pos.clone().lerp(bw.clone().add(V(0.3, 0.4, 0.6)), up * 0.5), look, lerp(44, 50, up));
    const bs = toScreen(bw, cam);
    const overlay = (ctx) => { callout(ctx, 'BRAIN – SEES OLD LIGHT', bs, 540, 1480, ss(0.75, 0.95, lt) * (1 - ss(2.3, 2.5, lt)), {bg: '#ff9ab8', size: 44});
      pill(ctx, 'AS IT WAS 2,500,000 YEARS AGO', 540, 420, {size: 40, a: ss(1.5, 1.7, lt), bg: '#cfd8ff', scale: 0.85 + 0.15 * EASE.back(clamp((lt - 1.5) / 0.3))}); };
    return {look: {ao: false, focus: cam.position.distanceTo(hc), aperture: 0.0008, maxblur: 0.006, bloom: 0.8, bloomThreshold: 0.8, bloomRadius: 0.6, exposure: 1.2, vig: 0.4}, overlay}; }};
}
export function shotTimeline() {
  const scene = newScene({bg: 0, env: 0.1}); const cam = newCam(44, 0.05, 6000); spaceBase(scene, {seed: 101, sky: 4000});
  const andro = Wd.galaxyPoints(300, 50000, 21, 2, {core: [1, 0.92, 0.8], arm: [0.7, 0.78, 1], pink: [1, 0.5, 0.8]}); andro.material.sizeAttenuation = false; andro.material.size = 2.5; andro.rotation.set(1.1, 0.3, 0.2); andro.position.set(0, 0, -900); scene.add(andro);
  const pulse = new THREE.Group(); pulse.add(Wd.glow(0xfff0c0, 18, 1)); pulse.add(Wd.glow(0xffd8a0, 60, 0.5)); scene.add(pulse);
  const trail = new THREE.Mesh(new THREE.CylinderGeometry(4, 0.2, 300, 12, 1, true), new THREE.MeshBasicMaterial({color: 0xffe0b0, transparent: true, opacity: 0.25, blending: THREE.AdditiveBlending, depthWrite: false})); trail.rotation.x = Math.PI / 2; trail.position.z = -150; pulse.add(trail);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    const k = sss(0, 2.3, lt); const pz = lerp(-850, -80, k); pulse.position.set(lerp(20, 8, k), lerp(-10, 2, k), pz);
    aim(cam, V(60 - k * 30, 30 - k * 10, pz + 160), pulse.position.clone().lerp(andro.position, 0.3 * (1 - k)), 44);
    const overlay = (ctx) => { const a = ss(0.0, 0.2, lt); ctx.save(); ctx.globalAlpha = a;
      const x0 = 120, x1 = 960, y = 1560; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();
      const mk = (frac, txt, col, up) => { const x = lerp(x0, x1, frac); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, 14, 0, 7); ctx.fill(); ctx.font = '30px Pop'; ctx.textAlign = 'center'; ctx.lineWidth = 8; ctx.strokeStyle = '#17141c'; ctx.strokeText(txt, x, y + (up ? -40 : 56)); ctx.fillText(txt, x, y + (up ? -40 : 56)); };
      mk(0, 'light leaves', '#ffe15a', true); mk(0, '2.5M yrs ago', '#ffe15a', false);
      if (lt > 0.9) { const h = 1 - 0.3 / 2.5; ctx.globalAlpha = a * ss(0.9, 1.1, lt); { const x = lerp(x0, x1, h); ctx.fillStyle = '#7affc0'; ctx.beginPath(); ctx.arc(x, y, 14, 0, 7); ctx.fill(); ctx.font = '30px Pop'; ctx.textAlign = 'right'; ctx.lineWidth = 8; ctx.strokeStyle = '#17141c'; ctx.strokeText('humans appear (300k yrs ago)', x + 20, y - 90); ctx.fillText('humans appear (300k yrs ago)', x + 20, y - 90); ctx.strokeStyle = '#7affc0'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x, y - 20); ctx.lineTo(x, y - 75); ctx.stroke(); } ctx.globalAlpha = a; }
      mk(1, 'today', '#ffffff', false);
      const px = lerp(x0, x1, sss(0.1, 2.2, lt)); ctx.fillStyle = '#fff6d0'; ctx.shadowColor = '#ffe15a'; ctx.shadowBlur = 30; ctx.beginPath(); ctx.arc(px, y, 18, 0, 7); ctx.fill(); ctx.restore(); };
    return {look: {ao: false, aperture: 0, bloom: 0.9, bloomThreshold: 0.8, bloomRadius: 0.7, exposure: 1.05, vig: 0.4}, overlay}; }};
}

// =============================================================== 22-23. Human observatory + POV on a distant planet
export function shotDomeExterior() {
  const N = nightPlus(); const {scene, H, h0} = N; const cam = newCam(44, 0.05, 1500);
  const ox = 6, oz = -8, oy = H(ox, oz);
  const g = new THREE.Group(); g.position.set(ox, oy - 0.1, oz); scene.add(g);
  const base = outlined(new THREE.CylinderGeometry(3, 3, 3, 32), Wd.std(0xe8e8ec, 0.6), 0.05); base.position.y = 1.5; g.add(base);
  const door = Wd.box(1.0, 2.0, 0.1, Wd.std(0x5a5a6a, 0.5), 0.01); door.position.set(0, 1.0, 3.0); g.add(door);
  const lightD = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.9), new THREE.MeshBasicMaterial({color: 0xffd8a0})); lightD.position.set(0, 1.0, 3.06); g.add(lightD);
  const dome = outlined(new THREE.SphereGeometry(3.05, 40, 16, 1.5 * Math.PI + 0.35, 2 * Math.PI - 0.7, 0, Math.PI / 2), Wd.std(0xf4f4f8, 0.35, 0.4, {side: THREE.DoubleSide}), 0.05); dome.position.y = 3; g.add(dome);
  const shPiv = new THREE.Group(); shPiv.position.y = 3; g.add(shPiv);
  const sh = new THREE.Mesh(new THREE.SphereGeometry(3.0, 8, 16, 1.5 * Math.PI - 0.37, 0.74, 0, Math.PI / 2), Wd.std(0xd8d8e0, 0.35, 0.4, {side: THREE.DoubleSide})); shPiv.add(sh);
  const tube = outlined(new THREE.CylinderGeometry(0.45, 0.4, 3.4, 24), Wd.std(0xf2f2f6, 0.3, 0.3), 0.03); tube.position.set(0, 4.0, -0.7); tube.rotation.x = -0.7; g.add(tube);
  const inner = new THREE.PointLight(0xffc890, 8, 6, 1.5); inner.position.set(0, 3, 0); g.add(inner);
  const pip = N.pip; pip.root.visible = false;
  const walker = makeChar({seed: 26}); scene.add(walker.root);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 12);
    shPiv.rotation.x = lerp(0, 1.1, sss(0.1, 1.2, lt)); g.rotation.y = lerp(0.6, 0.35, sss(0, 1.8, lt));
    const wx = lerp(ox - 4, ox - 1.2, clamp(lt / 1.8)), wz = oz + 4.4; walker.root.position.set(wx, H(wx, wz), wz); walker.root.rotation.y = Math.PI / 2 - 0.3;
    walker.apply(lt, Object.assign(poseAt([[0, pose('happy', {headX: -0.3})]], 0), {walk: lt * 7, walkAmt: 1}));
    const k = sss(0, 1.8, lt);
    aim(cam, V(lerp(ox - 9, ox - 5, k), oy + lerp(9, 3.2, k), lerp(oz + 14, oz + 10, k)), V(ox - 0.5, oy + lerp(2.5, 3.0, k), oz), 44);
    return {look: {ao: false, aperture: 0, bloom: 0.8, bloomThreshold: 0.9, exposure: 1.15, vig: 0.4}}; }};
}
export function shotEyepiece() {
  const O = observatory({human: true}); const {scene, pip, az, tilt, shPiv} = O; const cam = newCam(40, 0.05, 1000);
  shPiv.rotation.x = 1.3; tilt.rotation.x = 0.55; O.slitBeam.material.uniforms.k.value = 0.25;
  const ep = new THREE.Vector3();
  return {scene, cam, update(lt) { O.tick(lt, 0, true);
    tilt.updateMatrixWorld(true); const epW = tilt.localToWorld(V(1.05, 0, 1.6));
    pip.root.position.set(epW.x + 0.55, 0, epW.z + 0.35); pip.root.rotation.y = -Math.PI / 2 - 0.2;
    pip.apply(lt, poseAt([[0, pose('happy', {headX: 0.1})], [0.3, pose('telescope', {headX: 0.2, spineX: 0.2}), 'io'], [2, pose('telescope', {headX: 0.2, spineX: 0.25})]], lt));
    const k = sss(0, 1.8, lt);
    aim(cam, V(epW.x - lerp(2.6, 1.8, k), lerp(2.4, 2.6, k), epW.z + lerp(4.0, 3.0, k)), V(epW.x + 0.5, 2.0, epW.z + 0.3), 40);
    const iris = lt > 1.45 ? lerp(2, 0.5, sss(1.45, 1.8, lt)) : 2;
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position), aperture: 0.0012, maxblur: 0.008, bloom: 0.6, bloomThreshold: 1.5, exposure: 1.0, vig: 0.4, iris}}; }};
}
export function shotLifePOV(phase) {
  return () => {
    const scene = newScene({bg: 0, env: 0.12}); const cam = newCam(30, 0.03, 3000); spaceBase(scene, {seed: 71});
    const n1 = Wd.nebula(61, [60, 160, 255], [120, 255, 200], 900, 0.35); n1.position.set(200, 100, -800); scene.add(n1);
    const target = Wd.planet(1.4, {seed: 91, ocean: [40, 130, 200], deep: [20, 80, 160], land: [70, 190, 110], land2: [150, 200, 120], landAmt: 0.5, w: 2048, atmo: 0x7affd0, atmoS: 1.6}); target.position.set(0, 0, -16); scene.add(target);
    const others = [[-6, 5, -30, 1.1, 51, [255, 120, 60]], [7, -4, -40, 2.2, 52, [220, 190, 140]], [-4, -4, -22, 0.6, 53, [180, 180, 200]]];
    others.forEach(([x, y, z, s, sd, c]) => { const p = Wd.planet(s, {seed: sd, ocean: c, deep: c.map(v => v * 0.7), land: c.map(v => Math.min(255, v * 1.2)), land2: c, snow: false, clouds: false, atmo: 0xffffff, atmoS: 0.6, w: 512}); p.position.set(x, y, z); scene.add(p); });
    const sunL = new THREE.DirectionalLight(0xfff4e0, 2.8); sunL.position.set(-5, 4, 6); scene.add(sunL); scene.add(new THREE.AmbientLight(0x404070, 0.7));
    // dinosaur-like alien critters appear on the planet's limb when it's "its past"
    const crit = dino({body: 0xc07ae0, belly: 0xf0d0ff, scale: 0.09}); crit.position.set(0.2, 1.37, -16); scene.add(crit); crit.visible = phase === 'past';
    return {scene, cam, update(lt) { Wd.tickAll(scene, lt); target.userData.spin(lt + (phase === 'past' ? 2 : 0), 0.12); crit.userData.walk(lt, 0.6);
      const base = phase === 'past' ? 1 : 0; const z = phase === 'past' ? lerp(-12.2, -13.3, sss(0, 1.1, lt)) : lerp(8, -10.5, Math.pow(sss(0, 1.95, lt), 0.8));
      aim(cam, V(0.15 * (1 - base), 0.2 + base * 1.1, z), phase === 'past' ? V(0.2, 1.25, -16) : V(0, 0, -16), phase === 'past' ? 24 : 30);
      const ts = toScreen(target.position, cam), te = toScreen(target.position.clone().add(V(1.4, 0, 0)), cam); const r = Math.min(330, Math.abs(te.x - ts.x) + 30);
      const overlay = (ctx) => { hud(ctx, 1, ['TARGET: EXOPLANET', phase === 'past' ? 'LIGHT AGE: VERY OLD' : 'SCANNING…'], lt, 0);
        if (phase === 'life') { const a = ss(1.05, 1.25, lt); brackets(ctx, ts.x, ts.y, r, a); pill(ctx, 'LIFE?', ts.x, Math.min(1300, ts.y + r + 60), {size: 56, a, bg: '#7affb0', scale: 0.85 + 0.15 * EASE.back(clamp((lt - 1.05) / 0.3))}); }
        else { brackets(ctx, 540, 960, 300, 1, '#ffe15a'); pill(ctx, '(ITS PAST)', 540, 1330, {size: 60, a: 1, bg: '#ffe15a', scale: 0.85 + 0.15 * EASE.back(clamp(lt / 0.3))}); } };
      return {look: {ao: false, focus: cam.position.distanceTo(target.position), aperture: 0, bloom: 0.6, bloomThreshold: 1.0, exposure: 1.05, vig: 0.5, iris: 0.5}, overlay}; }};
  };
}
export function shotSquint() {
  const O = observatory({human: true}); const {scene, pip, tilt, shPiv} = O; const cam = newCam(36, 0.05, 1000);
  shPiv.rotation.x = 1.3; tilt.rotation.x = 0.55;
  return {scene, cam, update(lt) { O.tick(lt + 2, 0, true); tilt.updateMatrixWorld(true); const epW = tilt.localToWorld(V(1.05, 0, 1.6));
    pip.root.position.set(epW.x + 0.75, 0, epW.z + 0.4); pip.root.rotation.y = 0.3;
    pip.apply(lt, poseAt([[0, pose('telescope')], [0.15, pose('shade', {squash: 0.96}), 'back'], [0.8, pose('shade')]], lt));
    aim(cam, V(epW.x + 1.3, 2.05, epW.z + 3.6 - lt * 0.4), V(epW.x + 0.75, 1.95, epW.z + 0.4), 36);
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position) , aperture: 0.0014, maxblur: 0.008, bloom: 0.6, bloomThreshold: 1.5, exposure: 1.0, vig: 0.4}}; }};
}

// =============================================================== 24-25. Finale
export function shotFinale2() {
  const N = nightPlus(); const {scene, pip, H, h0} = N; const cam = newCam(40, 0.05, 3000);
  const mw = Wd.galaxyPoints(260, 50000, 13, 4); mw.material.sizeAttenuation = false; mw.material.size = 2.2; mw.material.opacity = 0.0; mw.position.set(0, 330, -650); mw.rotation.set(1.2, 0, 0.4); scene.add(mw);
  const PK = [[0, pose('happy')], [0.35, pose('happy', {squash: 0.9, spineX: 0.15}), 'io'], [0.6, pose('happy', {squash: 1.08, lShR: 1.2, rShR: 1.2}), 'back'], [0.95, pose('imagine', {headX: -0.6, squash: 0.96}), 'io'], [1.3, pose('imagine', {headX: -0.6, lShR: 1.45, rShR: 1.45, mouth: 'open'}), 'back'], [8, pose('imagine', {headX: -0.65, lShR: 1.45, rShR: 1.45, mouth: 'smile'})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 20); N.shoot(lt, 2.6, V(-90, 120, -200), V(70, 70, -230));
    const jump = Math.max(0, Math.sin(clamp((lt - 0.55) / 0.4) * Math.PI)) * 0.45; const onRock = ss(0.55, 0.95, lt);
    pip.root.position.set(lerp(-0.9, 0, onRock), h0 + 0.18 * onRock + jump - 0.3 * (1 - onRock), 0); pip.root.rotation.y = lerp(1.2, 0.1, sss(0.3, 1.0, lt)); pip.apply(lt, poseAt(PK, lt));
    const k = Math.pow(sss(1.0, 7.4, lt), 1.25); const d = lerp(3.4, 70, k);
    const pos = V(0.6 + d * 0.15, h0 + 1.4 + d * 0.6, d + 0.5); const look = V(0, h0 + 1.4 + k * 32, -k * 60);
    aim(cam, pos, look, 42); mw.material.opacity = 0.85 * ss(3, 6, lt);
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position), aperture: lt < 1.2 ? 0.0012 : 0, maxblur: 0.008, bloom: 0.9, bloomThreshold: 0.8, bloomRadius: 0.7, exposure: 1.15, vig: 0.42, flash: 0.35 * (1 - ss(0, 0.2, lt))}}; }};
}
export function shotWave() {
  const N = nightPlus(); const {scene, pip, h0} = N; const cam = newCam(36, 0.05, 3000);
  const mw = Wd.galaxyPoints(260, 50000, 13, 4); mw.material.sizeAttenuation = false; mw.material.size = 2.2; mw.material.opacity = 0.85; mw.position.set(0, 330, -650); mw.rotation.set(1.2, 0, 0.4); scene.add(mw);
  pip.root.position.y = h0 + 0.18;
  const PK = [[0, pose('imagine', {headX: -0.5, lShR: 1.45, rShR: 1.45})], [0.25, pose('happy', {squash: 0.95}), 'io'], [0.55, pose('wave', {mouth: 'open'}), 'back'], [7, pose('wave', {mouth: 'smile'})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 30); N.shoot(lt, 3.2, V(-80, 110, -220), V(60, 60, -240));
    pip.root.rotation.y = 0.05; pip.apply(lt, poseAt(PK, lt));
    const k = sss(0, 6.4, lt); aim(cam, V(lerp(1.2, 0.4, k), h0 + lerp(0.9, 1.4, k), lerp(5.2, 3.5, k)), V(0, h0 + lerp(2.2, 1.85, k), 0), 36);
    const fade = ss(5.5, 6.35, lt);
    const overlay = (ctx) => { const a = ss(0.6, 0.9, lt) * (1 - fade); pill(ctx, 'FOLLOW PIP FOR MORE', 540, 1420, {size: 64, a, bg: '#ffe15a', scale: 0.85 + 0.15 * EASE.back(clamp((lt - 0.6) / 0.35))}); };
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position), aperture: 0.0012, maxblur: 0.008, bloom: 0.9, bloomThreshold: 0.8, bloomRadius: 0.7, exposure: 1.15, vig: 0.42, fade}, overlay}; }};
}
