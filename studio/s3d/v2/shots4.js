import * as THREE from 'three';
import {ENV, lerp, clamp, ss, sss, track, V, rng, canvasTex, noise1, EASE, noiseCanvas} from './engine.js';
import {makeChar, poseAt, P, pose, outlined, BLACK, OUTLINE} from './char.js';
import * as Wd from './world.js';
import {milkyWaySky} from './shots3.js';
import {B, newScene, newCam, aim, camPath, toScreen, callout, pill, bigNumber, fmt, ring} from './kit.js';

// =====================================================================
// F2 — Habitable zone: over-the-shoulder rack focus, crane to aerial zones, swoop to the ocean world
// =====================================================================
export function shotF2() {
  const scene = newScene({bg: 0x000000, env: 0.12});
  const cam = newCam(42, 0.03, 3000);
  scene.add(milkyWaySky(1500)); const st = Wd.starPoints(3500, 1400, 97, 2.0); scene.add(st);
  const nb = Wd.nebula(41, [255, 120, 60], [200, 60, 160], 900, 0.3); nb.position.set(300, 200, -900); scene.add(nb);
  // star
  const starTex = canvasTex(512, 256, (g, w, h) => { const id = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const n = Wd.fbm(x / 30, y / 30, 4, 5); const i = (y * w + x) * 4; id.data[i] = 255; id.data[i + 1] = 150 + n * 90; id.data[i + 2] = 50 + n * 60; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); });
  const star = new THREE.Mesh(new THREE.SphereGeometry(1.6, 48, 24), new THREE.MeshBasicMaterial({map: starTex})); scene.add(star);
  const g1 = Wd.glow(0xffb050, 9, 1); scene.add(g1); const g2 = Wd.glow(0xff7a30, 24, 0.4); scene.add(g2);
  const pl = new THREE.PointLight(0xfff0d8, 5, 0, 0); scene.add(pl);
  scene.add(new THREE.AmbientLight(0x303050, 0.7));
  const fillL = new THREE.DirectionalLight(0x8aa0ff, 0.6); fillL.position.set(5, 3, 20); scene.add(fillL);
  const zone = (r0, r1, col, op) => { const m = new THREE.Mesh(new THREE.RingGeometry(r0, r1, 160, 1), new THREE.MeshBasicMaterial({color: col, transparent: true, opacity: op, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending})); m.rotation.x = -Math.PI / 2; scene.add(m); m.userData.op = op; return m; };
  const zones = [zone(2.4, 5.2, 0xff5a2a, 0.12), zone(5.2, 8.3, 0x4ce08a, 0.15), zone(8.3, 13.5, 0x4a9aff, 0.1)];
  const orbitLine = (R) => { const o = new THREE.Mesh(new THREE.RingGeometry(R - 0.025, R + 0.025, 256), new THREE.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0.4, side: THREE.DoubleSide})); o.rotation.x = -Math.PI / 2; scene.add(o); };
  const lava = Wd.planet(0.4, {seed: 51, ocean: [255, 110, 30], deep: [220, 50, 10], land: [60, 35, 35], land2: [35, 20, 25], snow: false, clouds: false, atmo: 0xff6a2a, atmoS: 0.9, w: 512});
  lava.userData.mat.emissive = new THREE.Color(1, 0.5, 0.2); lava.userData.mat.emissiveMap = lava.userData.mat.map; lava.userData.mat.emissiveIntensity = 0.6;
  const ocean = Wd.planet(0.62, {seed: 61, ocean: [30, 110, 210], deep: [15, 60, 150], land: [110, 190, 100], land2: [190, 170, 110], landAmt: 0.42, w: 2048, atmo: 0x7ac0ff, atmoS: 1.5});
  const ice = Wd.planet(0.5, {seed: 71, ocean: [190, 220, 250], deep: [150, 190, 235], land: [240, 248, 255], land2: [215, 232, 250], snow: false, w: 512, atmo: 0xcfe8ff, cloudCover: 0.6});
  const bandT = canvasTex(512, 256, (g, w, h) => { let y = 0; const r = rng(8); const cs = ['#e8c79a', '#c99a6a', '#f2dcb8', '#b07a52', '#e0b88a']; while (y < h) { const t = 6 + r() * 26; g.fillStyle = cs[Math.floor(r() * cs.length)]; g.fillRect(0, y, w, t); y += t; } });
  const giant = new THREE.Group(); { const b = outlined(new THREE.SphereGeometry(1.3, 48, 24), new THREE.MeshStandardMaterial({map: bandT, roughness: 0.8}), 0.03); giant.add(b);
    const rg = new THREE.Mesh(new THREE.RingGeometry(1.7, 2.6, 96), new THREE.MeshStandardMaterial({color: 0xe8d4a8, transparent: true, opacity: 0.75, side: THREE.DoubleSide, roughness: 0.8})); rg.rotation.x = -1.25; giant.add(rg); }
  const P4 = [[lava, 3.8, 0.55, 0.5], [ocean, 6.7, 0.3, 2.35], [ice, 10.6, 0.2, 4.1], [giant, 16.5, 0.12, 5.4]];
  P4.forEach(([p, R]) => { scene.add(p); orbitLine(R); });
  const astr = Wd.rock(1.15, 0x7a6f8a, 77, 1, 0.55); const AP = V(3.4, -1.4, 21.5); astr.position.copy(AP); scene.add(astr);
  const pip = makeChar({seed: 7}); pip.root.position.copy(AP).add(V(0, 0.55, 0)); pip.root.rotation.y = Math.PI + 0.12; scene.add(pip.root);
  const pebbles = []; for (let i = 0; i < 18; i++) { const r = Wd.rock(0.06 + Math.random() * 0.2, 0x6a5f7a, 300 + i, 0, 0.8); const a = i * 0.7; r.position.copy(AP).add(V(Math.cos(a) * (2 + i * 0.25), Math.sin(i) * 1.2, Math.sin(a) * 2 - 3)); scene.add(r); pebbles.push(r); }
  const PK = [[0, pose('binoculars')], [1.2, pose('binoculars', {headY: 0.1})], [1.5, pose('happy', {lShR: 2.3, rShR: 2.3, lEl: 0.4, rEl: 0.4, squash: 1.04}), 'back'], [6, pose('happy', {lShR: 2.3, rShR: 2.3})]];
  const posOf = (R, sp, ph, t) => { const a = t * sp + ph; return V(Math.cos(a) * R, 0, Math.sin(a) * R); };
  return {scene, cam, update(lt) {
    Wd.tickAll(scene, lt);
    star.rotation.y = lt * 0.1;
    P4.forEach(([p, R, sp, ph]) => { p.position.copy(posOf(R, sp, ph, lt)); if (p.userData.spin) p.userData.spin(lt, 0.25); });
    pebbles.forEach((r, i) => r.rotation.set(lt * 0.3 + i, lt * 0.2, 0));
    pip.apply(lt, poseAt(PK, lt));
    const op = ocean.position.clone();
    const zk = ss(1.9, 2.5, lt); zones.forEach((z, i) => z.material.opacity = z.userData.op * clamp(zk * 1.2 - i * 0.1) * 1.0);
    let focus, aperture = 0;
    if (lt < 1.3) {
      const k = sss(0, 1.3, lt);
      aim(cam, V(lerp(5.6, 5.2, k), lerp(1.7, 1.8, k), lerp(26.6, 26.0, k)), op.clone().lerp(V(0, 0, 0), 0.3), 38);
      focus = lerp(cam.position.distanceTo(pip.root.position) + 0.4, cam.position.distanceTo(op), sss(0.35, 0.95, lt)); aperture = 0.0016;
    } else if (lt < 3.45) {
      const k = sss(1.3, 3.45, lt);
      aim(cam, V(lerp(5.2, 13, k), lerp(1.8, 17, k), lerp(26, 17, k)), V(0, 0, 0).lerp(op, 0.15), lerp(38, 46, k));
    } else {
      const k = sss(3.45, 5.13, lt);
      const dir = V(0.55, 0.38, 1).normalize().applyAxisAngle(V(0, 1, 0), lerp(0.6, -0.3, k));
      const d = lerp(9, 1.55, Math.pow(k, 0.7)) - ss(4.85, 5.13, lt) * 0.5;
      const from = V(13, 17, 17), to = op.clone().add(dir.multiplyScalar(d));
      const blend = sss(3.45, 3.95, lt);
      aim(cam, from.clone().lerp(to, blend), V(0, 0, 0).lerp(op, 0.15).lerp(op, blend), lerp(46, 38, blend));
    }
    const overlay = (ctx) => {
      const os = toScreen(op, cam);
      callout(ctx, 'Earth-sized', os, Math.max(220, Math.min(860, os.x + (os.x > 540 ? -260 : 260))), Math.min(1600, os.y + 300), ss(0.8, 1.0, lt) * (1 - ss(1.85, 2.0, lt)));
      const za = ss(2.2, 2.45, lt) * (1 - ss(3.4, 3.6, lt));
      const cd = V(cam.position.x, 0, cam.position.z).normalize(); const lab = (R, txt, bg) => { const p = toScreen(cd.clone().multiplyScalar(R), cam); pill(ctx, txt, Math.min(900, Math.max(180, p.x)), p.y, {size: 36, a: za, bg, scale: 0.85 + 0.15 * EASE.back(clamp((lt - 2.2) / 0.3))}); };
      lab(3.8, 'TOO HOT', '#ff8a5a'); lab(6.75, 'JUST RIGHT', '#7af0a0'); lab(11, 'TOO COLD', '#8ac4ff');
      const wa = ss(3.85, 4.05, lt) * (1 - ss(4.85, 5.0, lt));
      pill(ctx, 'liquid water!', 540, 1480, {size: 50, a: wa, bg: '#7ac8ff', scale: 0.85 + 0.15 * EASE.back(clamp((lt - 3.85) / 0.3))});
    };
    return {look: {ao: false, focus: focus ?? cam.position.distanceTo(op), aperture, maxblur: 0.008, bloom: 0.65, bloomThreshold: 1.0, bloomRadius: 0.6, exposure: 1.0, vig: 0.38, flash: ss(4.88, 5.13, lt)}, overlay};
  }};
}

// =====================================================================
// G1 — Home: rooftop at night, car passes, crane up, Pip points, shrugs, stands and waves
// =====================================================================
export function house({wall = 0x8fb4e0, roof = 0x8a3a3a, seed = 1, lit = 0.8} = {}) {
  const g = new THREE.Group(); const r = rng(seed);
  const sid = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) { c.fillStyle = 'rgba(0,0,0,0.12)'; c.fillRect(0, y + 13, w, 3); c.fillStyle = 'rgba(255,255,255,0.4)'; c.fillRect(0, y, w, 2); } }, {repeat: [3, 2]});
  const body = outlined(new THREE.BoxGeometry(7, 4, 5.5), new THREE.MeshStandardMaterial({color: wall, map: sid, roughness: 0.85, envMap: ENV, envMapIntensity: 0.2}), 0.04); body.position.y = 2; g.add(body);
  const sh = new THREE.Shape(); sh.moveTo(-3.3, 0); sh.lineTo(3.3, 0); sh.lineTo(0, 2.5); sh.closePath();
  const rg = new THREE.ExtrudeGeometry(sh, {depth: 7.8, bevelEnabled: false}); rg.translate(0, 0, -3.9); rg.rotateY(Math.PI / 2);
  const shT = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 20) for (let x = (y / 20 % 2) * 14; x < w; x += 28) { c.fillStyle = `rgba(0,0,0,${0.1 + Math.random() * 0.15})`; c.fillRect(x, y, 26, 18); } }, {repeat: [0.6, 0.6]});
  const rf = outlined(rg, new THREE.MeshStandardMaterial({color: roof, map: shT, roughness: 0.8}), 0.05); rf.position.y = 4; g.add(rf);
  const ch = outlined(new THREE.BoxGeometry(0.7, 1.6, 0.7), Wd.std(0x9a4a3a, 0.9), 0.02); ch.position.set(-2.2, 5.6, -0.9); g.add(ch);
  const winM = (on) => new THREE.MeshStandardMaterial({color: on ? 0xffd890 : 0x1a2040, emissive: on ? 0xffb050 : 0x000000, emissiveIntensity: on ? 1.6 : 0, roughness: 0.3});
  const win = (x, y, on) => { const f = Wd.box(1.0, 1.15, 0.1, Wd.std(0xf4f0e8, 0.6), 0.01); f.position.set(x, y, 2.78); g.add(f);
    const p = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 1.0), winM(on)); p.position.set(x, y, 2.84); g.add(p);
    const m1 = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1.0, 0.03), Wd.std(0xf4f0e8, 0.6)); m1.position.set(x, y, 2.86); g.add(m1); const m2 = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.05, 0.03), Wd.std(0xf4f0e8, 0.6)); m2.position.set(x, y, 2.86); g.add(m2);
    if (on) { const gl = Wd.glow(0xffb050, 2.6, 0.35); gl.position.set(x, y, 3.0); g.add(gl); } };
  win(-2.1, 2.9, r() < lit); win(2.1, 2.9, r() < lit); win(-2.1, 1.25, r() < lit); win(2.1, 1.25, true);
  const door = Wd.box(1.1, 2.0, 0.12, Wd.std(0xa03a3a, 0.6), 0.015); door.position.set(0, 1.0, 2.8); g.add(door);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), Wd.std(0xe0b050, 0.3, 0.9)); knob.position.set(0.35, 1.0, 2.88); g.add(knob);
  const pl = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 8), new THREE.MeshBasicMaterial({color: 0xffe0a0})); pl.position.set(0.85, 2.3, 2.9); g.add(pl);
  const plg = Wd.glow(0xffc070, 1.6, 0.6); plg.position.copy(pl.position); g.add(plg);
  const step = Wd.box(1.8, 0.2, 0.8, Wd.std(0xb0aaa0, 0.9), 0.01); step.position.set(0, 0.1, 3.15); g.add(step);
  g.traverse(o => { if (o.isMesh && o.material !== OUTLINE && !o.material.isMeshBasicMaterial) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}
export function shotG1() {
  const scene = newScene({bg: 0x05081a, env: 0.12, fog: new THREE.Fog(0x0c1430, 35, 160)});
  const cam = newCam(40, 0.05, 1500);
  scene.add(milkyWaySky(1000)); const stars = Wd.starPoints(3000, 950, 103, 2.3); scene.add(stars);
  const moon = new THREE.Mesh(new THREE.SphereGeometry(7, 32, 16), new THREE.MeshBasicMaterial({color: 0xf4eedc, fog: false})); moon.position.set(-70, 95, -200); scene.add(moon);
  const mg = Wd.glow(0xbfd0ff, 70, 0.45); mg.position.copy(moon.position); scene.add(mg);
  const moonL = Wd.sunLight(scene, {color: 0x9fb4ff, intensity: 1.5, pos: [-12, 18, -10], target: [0, 3, 0], size: 14, map: 2048});
  scene.add(new THREE.HemisphereLight(0x4a5aa0, 0x101820, 0.7));
  const grassT = canvasTex(256, 256, (g, w, h) => noiseCanvas(g, w, h, 6, '#2f5a3a', ['#24482e', '#3d6e48', '#1f3d27'], 1500, 1, 5), {repeat: [30, 30]});
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), new THREE.MeshStandardMaterial({map: grassT, roughness: 0.95})); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const asphalt = canvasTex(256, 256, (g, w, h) => noiseCanvas(g, w, h, 8, '#2a2c34', ['#1e2028', '#3a3c46'], 2000, 1, 3), {repeat: [40, 2]});
  const road = new THREE.Mesh(new THREE.PlaneGeometry(300, 5), new THREE.MeshStandardMaterial({map: asphalt, roughness: 0.65, envMap: ENV, envMapIntensity: 0.4})); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.01, 9); road.receiveShadow = true; scene.add(road);
  for (let x = -150; x < 150; x += 4) { const d = new THREE.Mesh(new THREE.PlaneGeometry(2, 0.15), new THREE.MeshStandardMaterial({color: 0xe8d060, roughness: 0.6})); d.rotation.x = -Math.PI / 2; d.position.set(x, 0.02, 9); scene.add(d); }
  for (const z of [6.1, 11.9]) { const sw = Wd.box(300, 0.15, 1.2, Wd.std(0x8a8a90, 0.9), 0.0); sw.position.set(0, 0.075, z); scene.add(sw); }
  const home = house({wall: 0x8fb4e0, roof: 0x8a3a3a, seed: 3, lit: 1}); scene.add(home);
  const n1 = house({wall: 0xe8c88a, roof: 0x4a5a7a, seed: 5}); n1.position.set(-13, 0, -1); scene.add(n1);
  const n2 = house({wall: 0xb8e0a8, roof: 0x6a3a5a, seed: 7}); n2.position.set(13.5, 0, -0.5); scene.add(n2);
  const n3 = house({wall: 0xf0a8a0, roof: 0x3a4a5a, seed: 9}); n3.position.set(-6, 0, 22); n3.rotation.y = Math.PI; scene.add(n3);
  const n4 = house({wall: 0xc8b8f0, roof: 0x5a3a3a, seed: 11}); n4.position.set(9, 0, 22.5); n4.rotation.y = Math.PI; scene.add(n4);
  const trees = []; for (const [x, z, s, sd] of [[-6.5, -3, 1.8, 1], [6.8, -3.5, 2.1, 2], [-19, 3, 2, 3], [20, 3, 1.9, 4], [-4.5, 4.4, 1.1, 5], [4.8, 4.3, 1.0, 6], [-25, -8, 2.4, 7], [26, -9, 2.6, 8]]) {
    const t = Wd.tree({trunk: 0x4a3428, leaves: 0x2f6a44, leaves2: 0x245a38, seed: sd, scale: s}); t.position.set(x, 0, z); scene.add(t); trees.push(t); }
  const fenceM = Wd.std(0xf0ece4, 0.7);
  for (let x = -6; x <= 6; x += 0.5) { if (Math.abs(x) < 1) continue; const pk = Wd.box(0.12, 0.9, 0.06, fenceM, 0.006); pk.position.set(x, 0.45, 5.4); scene.add(pk); }
  for (const y of [0.3, 0.7]) for (const sx of [-1, 1]) { const rl = Wd.box(5, 0.08, 0.05, fenceM, 0.004); rl.position.set(sx * 3.5, y, 5.36); scene.add(rl); }
  const lamps = []; for (const x of [-16, -5, 7, 18]) {
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 5), Wd.std(0x2a2c34, 0.5, 0.6)); pole.position.set(x, 2.5, 6.4); pole.castShadow = true; scene.add(pole);
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.2), Wd.std(0x2a2c34, 0.5, 0.6)); arm.rotation.x = Math.PI / 2; arm.position.set(x, 4.95, 7.0); scene.add(arm);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 8), new THREE.MeshBasicMaterial({color: 0xffe4b0})); head.position.set(x, 4.8, 7.5); scene.add(head);
    const gl = Wd.glow(0xffc070, 3.2, 0.7); gl.position.copy(head.position); scene.add(gl);
    const sp = new THREE.SpotLight(0xffc070, 30, 14, 0.75, 0.6, 1.4); sp.position.copy(head.position); sp.target.position.set(x, 0, 8); scene.add(sp, sp.target); lamps.push(sp);
    const cone = Wd.beam(4.8, 0.25, 2.2, 0xffc070, 0.12); cone.position.copy(head.position); scene.add(cone);
  }
  const porch = new THREE.PointLight(0xffb060, 6, 7, 1.6); porch.position.set(0.85, 2.3, 3.3); scene.add(porch);
  const winL = new THREE.PointLight(0xffa050, 4, 8, 1.6); winL.position.set(0, 2, 4.2); scene.add(winL);
  // car
  const car = new THREE.Group(); { const body = Wd.box(3.6, 0.8, 1.7, Wd.std(0xe24a5a, 0.35, 0.3), 0.025); body.position.y = 0.65; car.add(body);
    const cab = Wd.box(2.0, 0.7, 1.5, Wd.std(0xe24a5a, 0.35, 0.3), 0.02); cab.position.set(-0.2, 1.35, 0); car.add(cab);
    const glass = new THREE.Mesh(new THREE.BoxGeometry(2.02, 0.5, 1.52), new THREE.MeshStandardMaterial({color: 0x1a2a40, roughness: 0.1, metalness: 0.5, envMap: ENV, envMapIntensity: 1.2})); glass.position.set(-0.2, 1.4, 0); car.add(glass);
    for (const [x, z] of [[-1.15, 0.85], [1.15, 0.85], [-1.15, -0.85], [1.15, -0.85]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.25, 16), BLACK); w.rotation.x = Math.PI / 2; w.position.set(x, 0.36, z); car.add(w); }
    for (const z of [0.55, -0.55]) { const hl = new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 8), new THREE.MeshBasicMaterial({color: 0xfff6d8})); hl.position.set(1.82, 0.72, z); car.add(hl); const hg = Wd.glow(0xfff0c0, 1.6, 0.8); hg.position.copy(hl.position); car.add(hg);
      const tl = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 6), new THREE.MeshBasicMaterial({color: 0xff2030})); tl.position.set(-1.82, 0.75, z); car.add(tl); const tg = Wd.glow(0xff2030, 0.9, 0.7); tg.position.copy(tl.position); car.add(tg);
      const bm = Wd.beam(9, 0.12, 2.2, 0xfff0c0, 0.22); bm.position.set(1.85, 0.72, z); bm.quaternion.setFromUnitVectors(V(0, -1, 0), V(1, -0.08, 0).normalize()); car.add(bm); }
    const cl = new THREE.SpotLight(0xfff0d0, 40, 25, 0.5, 0.5, 1.2); cl.position.set(1.9, 0.8, 0); cl.target.position.set(10, 0, 0); car.add(cl, cl.target); }
  car.traverse(o => { if (o.isMesh && !o.material.isMeshBasicMaterial && o.material !== OUTLINE && !o.material.isShaderMaterial) o.castShadow = true; });
  scene.add(car);
  const flies = Wd.dust(140, V(24, 2.5, 8), 12, 0xd8ff70, 0.09); flies.position.set(0, 1.3, 2); scene.add(flies);
  const smoke = []; for (let i = 0; i < 10; i++) { const s = Wd.softCloud(1.2, 0.35, 0x9aa4c0); scene.add(s); smoke.push(s); }
  const pip = makeChar({seed: 8}); scene.add(pip.root);
  const RIDGE = 6.5;
  pip.root.position.set(0.9, RIDGE - 0.44, 0.15);
  const SIT = {lHip: 1.25, rHip: 1.25, lKnee: 1.0, rKnee: 1.0, lift: -0.3};
  const PK = [
    [0, pose('curious', SIT, {headX: -0.45, lShR: 0.5, rShR: 0.5, lEl: 0.2, rEl: 0.2, lShF: -0.35, rShF: -0.35})],
    [1.25, pose('curious', SIT, {headX: -0.5, lShR: 0.5, rShR: 0.5, lEl: 0.2, rEl: 0.2, lShF: -0.35, rShF: -0.35})],
    [1.45, pose(SIT, {headX: -0.3, spineX: 0.06, squash: 0.96, rShF: 0.5, rEl: 1.2, lShR: 0.5, lShF: -0.35}), 'io'],
    [1.85, pose('point', SIT, {headX: -0.55, squash: 1.02, lShR: 0.5, lShF: -0.35}), 'back'], [2.35, pose('point', SIT, {headX: -0.55, lShR: 0.5, lShF: -0.35})],
    [2.75, pose('happy', SIT, {lShR: 0.5, rShR: 0.5, lShF: -0.35, rShF: -0.35, lEl: 0.2, rEl: 0.2, headX: -0.2}), 'io'],
    [3.05, pose('worried', SIT, {squash: 0.95, lShR: 0.3, rShR: 0.3}), 'io'], [3.35, pose('shrug', SIT, {squash: 1.03}), 'back'], [3.85, pose('shrug', SIT)],
    [4.05, pose(SIT, {spineX: 0.35, squash: 0.92, lShF: 0.6, rShF: 0.6, mouth: 'smile'}), 'io'],
    [4.4, pose('happy', {squash: 1.05, lift: 0.05}), 'back'], [4.6, pose('wave'), 'back'], [9, pose('wave')],
  ];
  const CK = [
    [0, V(7.5, 1.25, 16.5), V(0.6, 6.4, 0), 42],
    [1.6, V(6.3, 1.7, 14.6), V(0.7, 6.6, 0), 40, 'io'],
    [3.3, V(3.9, 7.7, 5.6), V(0.8, 7.1, 0.1), 38, 'io'],
    [3.9, V(3.6, 7.8, 5.2), V(0.85, 7.3, 0.1), 38, 'io'],
    [4.57, V(7.5, 11.5, 13.5), V(0.8, 6.8, 0), 44, 'in'],
  ];
  return {scene, cam, update(lt) {
    Wd.tickAll(scene, lt);
    car.position.set(-30 + lt * 15, 0, 8.2);
    smoke.forEach((s, i) => { const k = ((lt * 0.25 + i / 10) % 1); s.position.set(-2.2 + Math.sin(k * 4 + i) * 0.3 + k * 0.8, 6.6 + k * 3.5, -0.9); s.scale.setScalar(0.6 + k * 2.2); s.material.opacity = 0.4 * Math.sin(k * Math.PI); });
    const p = poseAt(PK, lt);
    const standK = sss(4.05, 4.4, lt); pip.root.position.y = RIDGE - 0.44 + standK * 0.44 - 0.02; pip.root.position.z = 0.15 - standK * 0.1;
    pip.apply(lt, p); pip.root.rotation.y = 0.12;
    camPath(cam, CK, lt);
    const hp = new THREE.Vector3(); pip.head.getWorldPosition(hp);
    return {look: {ao: false, focus: cam.position.distanceTo(hp), aperture: lt > 2.0 && lt < 4.1 ? 0.0012 : 0, maxblur: 0.006, bloom: 0.75, bloomThreshold: 0.95, bloomRadius: 0.6, exposure: 1.15, vig: 0.4, fade: ss(4.25, 4.57, lt) * 0.55, flash: 1 - ss(0, 0.35, lt)}};
  }};
}

// =====================================================================
// G2 — Pull back to the whole Earth at night (city lights), fade out
// =====================================================================
export function shotG2() {
  const scene = newScene({bg: 0x000000, env: 0.05});
  const cam = newCam(42, 0.01, 2000);
  scene.add(milkyWaySky(1000)); const st = Wd.starPoints(3000, 950, 107, 2.2); scene.add(st);
  const earth = Wd.planet(1, {seed: 3, w: 2048, lights: true, atmoS: 1.6}); scene.add(earth);
  earth.userData.mat.emissiveIntensity = 2.2;
  const sunL = new THREE.DirectionalLight(0xfff0d8, 3.0); sunL.position.set(-6, 1.2, -4); scene.add(sunL);
  scene.add(new THREE.AmbientLight(0x1a2040, 0.5));
  const rim = Wd.glow(0xffc890, 3.0, 0.5); rim.position.set(-1.0, 0.25, -0.6); scene.add(rim);
  const moon = Wd.planet(0.27, {seed: 17, ocean: [150, 150, 150], deep: [120, 120, 125], land: [190, 188, 180], land2: [160, 158, 150], snow: false, clouds: false, atmo: 0x000000, atmoS: 0, w: 512}); moon.position.set(2.6, 0.8, -2.5); scene.add(moon);
  const dirE = V(0.25, 0.55, 1).normalize();
  return {scene, cam, update(lt) {
    Wd.tickAll(scene, lt); earth.userData.spin(lt + 2, 0.06);
    const k = sss(0, 1.93, lt);
    const d = 1.12 * Math.pow(4.2 / 1.12, Math.pow(k, 0.8));
    aim(cam, dirE.clone().multiplyScalar(d).applyAxisAngle(V(0, 1, 0), -k * 0.35), V(0, 0, 0).lerp(V(0.25, 0.15, 0), k), 42, 0.15 * (1 - k));
    const fade = Math.max(0.55 * (1 - ss(0, 0.3, lt)), ss(1.35, 1.93, lt));
    return {look: {ao: false, aperture: 0, bloom: 0.9, bloomThreshold: 0.7, bloomRadius: 0.7, exposure: 1.1, vig: 0.42, fade}};
  }};
}
