import * as THREE from 'three';
import {ENV, lerp, clamp, ss, sss, track, V, rng, canvasTex, noise1, EASE, noiseCanvas} from './engine.js';
import {makeChar, poseAt, P, pose, outlined, BLACK, OUTLINE} from './char.js';
import * as Wd from './world.js';
import {B, newScene, newCam, aim, camPath, toScreen, callout, pill} from './kit.js';

// =====================================================================
// A — Bedroom hook: pull back from the moon, Pip at telescope, push into eyepiece
// =====================================================================
export function shotA() {
  const scene = newScene({bg: 0x0a0b22, env: 0.18});
  const cam = newCam(40, 0.05, 900);
  // --- outside world ---
  const sky = Wd.gradientSky('#04061c', '#141a4a', '#3a2c6e', 700); scene.add(sky);
  const stars = Wd.starPoints(3500, 650, 11, 2.6); scene.add(stars);
  const moonTex = canvasTex(512, 256, (g, w, h) => { Wd.fbm; g.fillStyle = '#f3ecd6'; g.fillRect(0, 0, w, h); const r = rng(4);
    for (let i = 0; i < 70; i++) { g.fillStyle = `rgba(160,150,135,${0.25 + r() * 0.35})`; g.beginPath(); g.arc(r() * w, r() * h, 3 + r() * 22, 0, 7); g.fill(); } });
  const moon = new THREE.Mesh(new THREE.SphereGeometry(5, 48, 32), new THREE.MeshStandardMaterial({map: moonTex, emissive: 0xfff4d8, emissiveMap: moonTex, emissiveIntensity: 0.9, roughness: 1}));
  moon.position.set(-9, 30, -95); scene.add(moon);
  const mg = Wd.glow(0xbfd4ff, 30, 0.35); mg.position.copy(moon.position); scene.add(mg);
  const hillsMat = new THREE.MeshStandardMaterial({color: 0x1a1f45, roughness: 1, flatShading: true});
  const r0 = rng(8);
  for (let i = 0; i < 9; i++) { const h = Wd.rock(10 + r0() * 14, 0x1d2350, 30 + i, 1, 0.45); h.position.set(-60 + i * 15 + r0() * 6, -2, -60 - r0() * 30); scene.add(h); }
  const tr = Wd.tree({trunk: 0x2a2030, leaves: 0x1c3a3a, leaves2: 0x183232, seed: 5, scale: 2.4}); tr.position.set(2.8, -1.5, -9); scene.add(tr);
  const nbr = Wd.box(5, 3.5, 4, Wd.std(0x3a3560, 0.9), 0.03); nbr.position.set(-9, 0.25, -22); scene.add(nbr);
  const nWin = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.9), new THREE.MeshBasicMaterial({color: 0xffc070})); nWin.position.set(-8.2, 0.9, -19.98); scene.add(nWin);
  const nWin2 = nWin.clone(); nWin2.position.x = -10; scene.add(nWin2);
  const ng = Wd.glow(0xffa040, 4, 0.5); ng.position.set(-9, 0.9, -19.8); scene.add(ng);
  // --- room ---
  const wallTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#5b4a9a'; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 64) { g.fillStyle = 'rgba(255,255,255,0.05)'; g.fillRect(x, 0, 28, h); }
    const r = rng(2); for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(255,230,140,0.18)'; const x = r() * w, y = r() * h; g.beginPath(); for (let k = 0; k < 5; k++) { const a = k * 2.513 - 1.57; g.lineTo(x + Math.cos(a) * 9, y + Math.sin(a) * 9); const b = a + 1.256; g.lineTo(x + Math.cos(b) * 4, y + Math.sin(b) * 4); } g.fill(); } }, {repeat: [3, 2]});
  const wallM = new THREE.MeshStandardMaterial({map: wallTex, roughness: 0.92, envMap: ENV, envMapIntensity: 0.2});
  const floorTex = canvasTex(1024, 1024, (g, w, h) => { const r = rng(5);
    for (let y = 0; y < h; y += 64) { let x = -r() * 300; while (x < w) { const L = 200 + r() * 260; const c = 140 + r() * 30; g.fillStyle = `rgb(${c},${c * 0.62},${c * 0.4})`; g.fillRect(x, y, L, 62);
      for (let k = 0; k < 14; k++) { g.strokeStyle = `rgba(80,45,25,${0.15 + r() * 0.15})`; g.lineWidth = 1 + r() * 2; g.beginPath(); const yy = y + 4 + r() * 54; g.moveTo(x, yy); g.bezierCurveTo(x + L * .3, yy + (r() - .5) * 8, x + L * .6, yy + (r() - .5) * 8, x + L, yy); g.stroke(); }
      g.fillStyle = 'rgba(40,20,10,0.6)'; g.fillRect(x + L - 2, y, 3, 62); x += L; } g.fillStyle = 'rgba(40,20,10,0.7)'; g.fillRect(0, y + 62, w, 2); } }, {repeat: [2, 2]});
  const floorRough = canvasTex(256, 256, (g, w, h) => noiseCanvas(g, w, h, 3, '#8a8a8a', ['#5a5a5a', '#b0b0b0'], 500), {repeat: [4, 4], srgb: false});
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(8.4, 7.4), new THREE.MeshStandardMaterial({map: floorTex, roughnessMap: floorRough, roughness: 0.55, envMap: ENV, envMapIntensity: 0.35}));
  floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, 0.6); floor.receiveShadow = true; scene.add(floor);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(8.4, 7.4), new THREE.MeshStandardMaterial({color: 0x463a78, roughness: 1})); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, 3.6, 0.6); scene.add(ceil);
  const wall = (w, h, x, y, z, ry = 0) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.2), wallM); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = true; m.receiveShadow = true; scene.add(m); return m; };
  // back wall with window hole x[-1.6,0.4] y[1.1,3.1]
  wall(2.4, 3.6, -2.8, 1.8, -3); wall(3.6, 3.6, 2.2, 1.8, -3); wall(2.0, 1.1, -0.6, 0.55, -3); wall(2.0, 0.5, -0.6, 3.35, -3);
  wall(7.4, 3.6, -4.1, 1.8, 0.6, Math.PI / 2); wall(7.4, 3.6, 4.1, 1.8, 0.6, Math.PI / 2);
  const trimM = Wd.std(0xf2e8d5, 0.6);
  const fr = (w, h, x, y, z, d = 0.18) => { const b = Wd.box(w, h, d, trimM, 0.012); b.position.set(x, y, z); scene.add(b); return b; };
  fr(2.3, 0.14, -0.6, 3.17, -2.88); fr(2.5, 0.12, -0.6, 1.04, -2.78, 0.42); fr(0.14, 2.2, -1.67, 2.1, -2.88); fr(0.14, 2.2, 0.47, 2.1, -2.88);
  fr(0.07, 2.0, -0.6, 2.1, -2.97, 0.06); fr(2.0, 0.07, -0.6, 2.1, -2.97, 0.06);
  fr(8.2, 0.12, 0, 0.06, -2.88, 0.05);
  // curtains (animated cloth)
  const curtains = [];
  for (const [x, flip] of [[-1.95, 1], [0.78, -1]]) {
    const geo = new THREE.PlaneGeometry(0.7, 2.7, 16, 12); const base = geo.attributes.position.array.slice();
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({color: 0xb03a4e, roughness: 0.85, side: THREE.DoubleSide, envMap: ENV, envMapIntensity: 0.2}));
    m.position.set(x, 2.05, -2.72); m.castShadow = true; m.receiveShadow = true; scene.add(m); curtains.push({m, base, flip});
    const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 3.2), Wd.std(0x8a6a3a, 0.4, 0.6)); rod.rotation.z = Math.PI / 2; rod.position.set(-0.6, 3.42, -2.72); scene.add(rod);
  }
  // bed
  const bedFrame = Wd.box(2.3, 0.35, 1.6, Wd.std(0x8a5a35, 0.7), 0.02); bedFrame.position.set(-2.9, 0.3, -0.6); scene.add(bedFrame);
  const head = Wd.box(0.12, 1.1, 1.6, Wd.std(0x7a4a2a, 0.7), 0.02); head.position.set(-4.0, 0.7, -0.6); scene.add(head);
  const blTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#3f6fd6'; g.fillRect(0, 0, w, h); g.fillStyle = '#5a88ea'; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) if ((i + j) % 2) g.fillRect(i * 32, j * 32, 32, 32); g.fillStyle = 'rgba(255,255,255,0.25)'; for (let i = 0; i < 8; i++) g.fillRect(0, i * 32 + 14, w, 3); }, {repeat: [2, 2]});
  const blanket = outlined(new THREE.CapsuleGeometry(0.22, 1.3, 6, 16), new THREE.MeshStandardMaterial({map: blTex, roughness: 0.95}), 0.02);
  blanket.rotation.z = Math.PI / 2; blanket.scale.set(1, 1, 3.4); blanket.position.set(-2.55, 0.58, -0.6); scene.add(blanket);
  const pillow = outlined(new THREE.CapsuleGeometry(0.16, 0.7, 6, 12), Wd.std(0xf5f2ea, 0.9), 0.015); pillow.rotation.x = Math.PI / 2; pillow.scale.set(1.6, 1, 0.8); pillow.position.set(-3.6, 0.62, -0.6); scene.add(pillow);
  // nightstand + clock
  const ns = Wd.box(0.6, 0.6, 0.5, Wd.std(0x9a6a40, 0.6), 0.015); ns.position.set(-3.65, 0.3, -2.3); scene.add(ns);
  const clk = Wd.box(0.3, 0.16, 0.1, Wd.std(0x222233, 0.4), 0.01); clk.position.set(-3.6, 0.69, -2.25); scene.add(clk);
  const clkTex = canvasTex(128, 64, (g) => { g.fillStyle = '#111'; g.fillRect(0, 0, 128, 64); g.fillStyle = '#ff4a5a'; g.font = '44px Pop'; g.textAlign = 'center'; g.fillText('2:00', 64, 48); });
  const clkF = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.12), new THREE.MeshBasicMaterial({map: clkTex})); clkF.position.set(-3.6, 0.69, -2.195); scene.add(clkF);
  // desk with lamp, globe, books
  const deskM = Wd.std(0xb07a4a, 0.55);
  const desk = Wd.box(1.9, 0.08, 0.85, deskM, 0.015); desk.position.set(2.7, 0.92, -2.45); scene.add(desk);
  for (const [x, z] of [[1.85, -2.8], [3.55, -2.8], [1.85, -2.1], [3.55, -2.1]]) { const l = Wd.box(0.07, 0.9, 0.07, deskM, 0.01); l.position.set(x, 0.45, z); scene.add(l); }
  const chair = Wd.box(0.55, 0.06, 0.55, Wd.std(0xe2504a, 0.6), 0.015); chair.position.set(2.5, 0.55, -1.6); scene.add(chair);
  const chairB = Wd.box(0.55, 0.6, 0.06, Wd.std(0xe2504a, 0.6), 0.015); chairB.position.set(2.5, 0.88, -1.33); scene.add(chairB);
  for (const [x, z] of [[2.27, -1.83], [2.73, -1.83], [2.27, -1.37], [2.73, -1.37]]) { const l = Wd.box(0.05, 0.55, 0.05, Wd.std(0x3a2a2a, 0.5), 0.005); l.position.set(x, 0.27, z); scene.add(l); }
  const lampBase = Wd.box(0.26, 0.05, 0.26, Wd.std(0x2b2b3b, 0.35, 0.5), 0.01); lampBase.position.set(3.35, 0.985, -2.65); scene.add(lampBase);
  const lampArm = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.6), Wd.std(0x2b2b3b, 0.35, 0.5)); lampArm.position.set(3.35, 1.28, -2.65); lampArm.rotation.z = 0.25; scene.add(lampArm);
  const shade = outlined(new THREE.ConeGeometry(0.2, 0.25, 24, 1, true), Wd.std(0xffb84d, 0.5, 0, {side: THREE.DoubleSide, emissive: 0x663300, emissiveIntensity: 0.5}), 0.01); shade.position.set(3.25, 1.6, -2.6); shade.rotation.z = 0.5; scene.add(shade);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.06, 16, 12), new THREE.MeshBasicMaterial({color: 0xffe0a0})); bulb.position.set(3.2, 1.52, -2.58); scene.add(bulb);
  const lampG = Wd.glow(0xffb060, 1.4, 0.55); lampG.position.copy(bulb.position); scene.add(lampG);
  const lampS = new THREE.SpotLight(0xffb066, 14, 6, 0.9, 0.6, 1.5); lampS.position.set(3.2, 1.55, -2.55); lampS.target.position.set(2.5, 0.9, -2.2);
  lampS.castShadow = true; lampS.shadow.mapSize.set(1024, 1024); lampS.shadow.bias = -0.001; scene.add(lampS, lampS.target);
  const fill = new THREE.PointLight(0xff9a50, 2.5, 7, 1.6); fill.position.set(2.6, 2.0, -1.6); scene.add(fill);
  const books = [0xe24a5a, 0x3fb6a8, 0xf2b33d, 0x6a5ae0];
  books.forEach((c, k) => { const b = Wd.box(0.1, 0.32 + (k % 2) * 0.06, 0.26, Wd.std(c, 0.7), 0.01); b.position.set(2.0 + k * 0.11, 1.12, -2.7); b.rotation.z = k === 3 ? -0.25 : 0; scene.add(b); });
  const globeT = Wd.planetTextures({seed: 9, w: 512});
  const globe = new THREE.Mesh(new THREE.SphereGeometry(0.17, 32, 20), new THREE.MeshStandardMaterial({map: globeT.map, roughness: 0.4, envMap: ENV, envMapIntensity: 0.6})); globe.position.set(2.85, 1.28, -2.35); globe.castShadow = true; scene.add(globe);
  const gst = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.09, 0.2, 16), Wd.std(0x8a6a3a, 0.3, 0.7)); gst.position.set(2.85, 1.04, -2.35); scene.add(gst);
  const gring = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.008, 6, 40, Math.PI), Wd.std(0x8a6a3a, 0.3, 0.7)); gring.position.copy(globe.position); gring.rotation.z = 0.4; scene.add(gring);
  // bookshelf on right wall
  const shelfM = Wd.std(0xa06a3c, 0.6);
  for (let s = 0; s < 4; s++) { const sh = Wd.box(0.35, 0.05, 1.6, shelfM, 0.01); sh.position.set(3.82, 0.4 + s * 0.6, 0.9); scene.add(sh);
    const rb = rng(20 + s); let z = 0.15; while (z < 1.55) { const bw = 0.07 + rb() * 0.06, bh = 0.32 + rb() * 0.18; const b = Wd.box(0.26, bh, bw, Wd.std([0xe24a5a, 0x3fb6a8, 0xf2b33d, 0x6a5ae0, 0xff8a45, 0x8bd450][Math.floor(rb() * 6)], 0.7), 0.006); b.position.set(3.82, 0.425 + s * 0.6 + bh / 2, z + 0.1); b.rotation.x = rb() < 0.1 ? 0.25 : 0; scene.add(b); z += bw + 0.01; } }
  const rocketToy = new THREE.Group(); { const body = outlined(new THREE.CapsuleGeometry(0.06, 0.18, 6, 12), Wd.std(0xf2f2f2, 0.4), 0.01); rocketToy.add(body);
    const nose = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.1, 12), Wd.std(0xe24a5a, 0.4)); nose.position.y = 0.17; rocketToy.add(nose); }
  rocketToy.position.set(3.75, 2.36, 1.6); scene.add(rocketToy);
  // posters
  const poster = (draw, w, h, pos, ry = 0) => { const t = canvasTex(512, 700, draw); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({map: t, roughness: 0.6})); m.position.copy(pos); m.rotation.y = ry; scene.add(m);
    const f = Wd.box(w + 0.06, h + 0.06, 0.02, Wd.std(0x1e1a28, 0.5), 0.004); f.position.copy(pos); f.position.addScaledVector(new THREE.Vector3(Math.sin(ry), 0, Math.cos(ry)), -0.015); f.rotation.y = ry; scene.add(f); };
  poster((g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#1b1450'); gr.addColorStop(1, '#e05a7a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#ffd25a'; g.beginPath(); g.arc(w / 2, h * 0.42, 120, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 10; g.beginPath(); g.ellipse(w / 2, h * 0.42, 200, 50, -0.3, 0, 7); g.stroke();
    g.fillStyle = '#fff'; g.font = '86px Pop'; g.textAlign = 'center'; g.fillText('SPACE', w / 2, h * 0.85); }, 0.75, 1.0, V(2.3, 2.45, -2.89));
  poster((g, w, h) => { g.fillStyle = '#2bb6a5'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(w / 2, 90); g.quadraticCurveTo(w / 2 + 110, 280, w / 2 + 70, 470); g.lineTo(w / 2 - 70, 470); g.quadraticCurveTo(w / 2 - 110, 280, w / 2, 90); g.fill();
    g.fillStyle = '#e24a5a'; g.beginPath(); g.arc(w / 2, 280, 40, 0, 7); g.fill(); g.fillStyle = '#ffb84d'; g.beginPath(); g.moveTo(w / 2 - 50, 470); g.lineTo(w / 2, 620); g.lineTo(w / 2 + 50, 470); g.fill(); }, 0.7, 0.95, V(-4.0, 2.3, -1.0), Math.PI / 2);
  // rug
  const rugT = canvasTex(512, 512, (g, w, h) => { for (let r = 256; r > 0; r -= 28) { g.fillStyle = ['#e8a33d', '#d05a5a', '#f2e2c2', '#6a5ae0'][(r / 28 | 0) % 4]; g.beginPath(); g.arc(256, 256, r, 0, 7); g.fill(); } });
  const rug = new THREE.Mesh(new THREE.CircleGeometry(1.5, 64), new THREE.MeshStandardMaterial({map: rugT, roughness: 1})); rug.rotation.x = -Math.PI / 2; rug.position.set(0.2, 0.006, 0.4); rug.receiveShadow = true; scene.add(rug);
  // plant
  const pot = outlined(new THREE.CylinderGeometry(0.22, 0.16, 0.36, 20), Wd.std(0xd2693c, 0.7), 0.01); pot.position.set(-3.5, 0.18, 1.6); scene.add(pot);
  const plant = new THREE.Group(); plant.position.set(-3.5, 0.36, 1.6); scene.add(plant);
  for (let i = 0; i < 9; i++) { const leaf = outlined(new THREE.SphereGeometry(0.16, 12, 8), Wd.std(i % 2 ? 0x3f9a4a : 0x58b85a, 0.8), 0.008); leaf.scale.set(0.5, 1.4, 0.25); const a = i / 9 * 6.28; leaf.position.set(Math.cos(a) * 0.12, 0.3 + (i % 3) * 0.08, Math.sin(a) * 0.12); leaf.rotation.set(Math.sin(a) * 0.6, 0, -Math.cos(a) * 0.6); plant.add(leaf); }
  // telescope on tripod
  const scope = new THREE.Group(); scope.position.set(0.12, 0, -2.12); scene.add(scope);
  const brass = Wd.std(0xd9a640, 0.28, 0.85), whiteM = Wd.std(0xf4f1ea, 0.35, 0.1);
  for (let i = 0; i < 3; i++) { const a = i / 3 * 6.28 + 0.4; const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 1.4), Wd.std(0x2b2b3b, 0.4, 0.5)); leg.position.set(Math.cos(a) * 0.22, 0.66, Math.sin(a) * 0.22); leg.rotation.set(Math.sin(a) * 0.32, 0, -Math.cos(a) * 0.32); leg.castShadow = true; scope.add(leg); }
  const mount = new THREE.Group(); mount.position.y = 1.38; scope.add(mount);
  const tubeDir = new THREE.Vector3(-0.32, 0.55, -1).normalize();
  const tube = outlined(new THREE.CylinderGeometry(0.075, 0.065, 1.15, 28), whiteM, 0.01); tube.quaternion.setFromUnitVectors(V(0, 1, 0), tubeDir); tube.position.copy(tubeDir.clone().multiplyScalar(0.25)); mount.add(tube);
  const band1 = new THREE.Mesh(new THREE.CylinderGeometry(0.082, 0.082, 0.08, 28), brass); band1.quaternion.copy(tube.quaternion); band1.position.copy(tubeDir.clone().multiplyScalar(0.8)); mount.add(band1);
  const eye = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.03, 0.14, 16), brass); eye.quaternion.copy(tube.quaternion); eye.position.copy(tubeDir.clone().multiplyScalar(-0.38)); mount.add(eye);
  const lensM = new THREE.MeshStandardMaterial({color: 0x101530, roughness: 0.05, metalness: 0.2, envMap: ENV, envMapIntensity: 2}); const lens = new THREE.Mesh(new THREE.CircleGeometry(0.066, 28), lensM); lens.position.copy(tubeDir.clone().multiplyScalar(0.83)); lens.lookAt(lens.position.clone().add(tubeDir)); mount.add(lens);
  mount.traverse(o => { if (o.isMesh) o.castShadow = true; });
  // --- moonlight through window ---
  const moonL = Wd.sunLight(scene, {color: 0x9fb8ff, intensity: 3.2, pos: [-2.2, 7.5, -9.5], target: [0.1, 0, 0.6], size: 6, map: 2048, bias: -0.0006});
  const bm = Wd.beam(7.2, 1.0, 1.7, 0x9ab4ff, 0.22); const bdir = V(0.1, 0, 0.6).sub(V(-0.6, 2.2, -3)).normalize();
  bm.position.set(-0.6, 2.3, -3.05); bm.quaternion.setFromUnitVectors(V(0, -1, 0), bdir); scene.add(bm);
  const motes = Wd.dust(500, V(2.2, 2.4, 3.2), 5, 0xd8e4ff, 0.02); motes.position.set(-0.35, 1.3, -1.3); scene.add(motes);
  const motes2 = Wd.dust(200, V(7, 3.2, 6), 9, 0xffe2b0, 0.014); motes2.position.set(0, 1.6, 0.4); scene.add(motes2);
  scene.add(new THREE.HemisphereLight(0x6a6ac0, 0x3a2a40, 0.9));
  // --- Pip ---
  const pip = makeChar({seed: 1}); scene.add(pip.root);
  const pipPos = V(0.62, 0, -1.5);
  pip.root.position.copy(pipPos);
  const PK = [
    [0, pose('telescope')], [0.9, pose('telescope', {rEl: 1.6, rShF: 1.15})], [1.5, pose('telescope', {rEl: 1.2})],
    [1.95, pose('telescope', {spineX: 0.38, squash: 0.95}), 'io'],
    [2.55, pose('curious', {spineX: -0.06, squash: 1.02}), 'back'],
    [2.95, pose('curious', {browUp: 0.06, headZ: 0.18, rShR: 0.4, rEl: 1.4, rShF: 0.5}), 'back'],
    [3.35, pose('curious', {headZ: 0.08}), 'io'],
    [3.85, pose('telescope'), 'back'], [4.5, pose('telescope')],
  ];
  const rotK = [[0, Math.PI + 0.45], [2.0, Math.PI + 0.45], [2.6, 0.25, 'back'], [3.35, 0.25], [3.85, Math.PI + 0.45, 'io']];
  const CK = [
    [0.0, V(-1.08, 2.45, -2.45), V(-4.0, 12, -40), 34],
    [0.35, V(-1.08, 2.4, -2.1), V(-3.6, 10.5, -40), 35, 'io'],
    [1.4, V(-1.0, 2.1, 0.2), V(-0.4, 2.2, -3.0), 40, 'io'],
    [2.3, V(1.0, 2.05, 3.2), V(-0.2, 1.75, -2.2), 42, 'io'],
    [3.1, V(1.15, 1.95, 1.4), V(0.55, 1.85, -1.5), 40, 'io'],
    [3.75, V(1.15, 2.4, -0.55), V(-0.9, 3.4, -6.0), 40, 'io'],
    [4.43, V(-0.85, 2.6, -2.55), V(-4.0, 12, -40), 28, 'in'],
  ];
  return {scene, cam, update(lt) {
    Wd.tickAll(scene, lt);
    const p = poseAt(PK, lt); pip.root.rotation.y = track(rotK, lt);
    // fidget focus knob while observing
    if (lt < 1.9) { p.rEl += Math.sin(lt * 7) * 0.12; }
    pip.apply(lt, p);
    curtains.forEach(({m, base, flip}) => { const a = m.geometry.attributes.position; for (let i = 0; i < a.count; i++) { const x = base[i * 3], y = base[i * 3 + 1];
      const fold = Math.sin(x * 22 + 1) * 0.06; const sway = Math.sin(lt * 1.6 + y * 2 + x * 3) * 0.035 * (1.35 - y / 1.35 * 0.5); a.setXYZ(i, x, y, fold + sway * (y < 0 ? 1.4 : 0.5)); } a.needsUpdate = true; m.geometry.computeVertexNormals(); });
    globe.rotation.y = lt * 0.8; plant.rotation.z = Math.sin(lt * 1.2) * 0.03;
    camPath(cam, CK, lt);
    const iris = lt < 3.95 ? 2 : lerp(2, 0.34, sss(3.95, 4.43, lt));
    const focusD = cam.position.distanceTo(lt < 2.4 ? V(-2, 8, -40) : pip.root.position.clone().add(V(0, 1.7, 0)));
    return {look: {ao: lt > 1.0 && lt < 3.9, focus: Math.min(focusD, 30), aperture: lt < 1.0 ? 0 : 0.0007, maxblur: 0.006, bloom: 0.55, bloomThreshold: 0.9, iris, exposure: 1.15, vig: 0.38}};
  }};
}

// =====================================================================
// B — Bubble multiverse: iris opens, tracking through bubbles, rack focus, orbit, whip pan
// =====================================================================
function bubbleMat(hue) {
  return new THREE.ShaderMaterial({
    uniforms: {time: {value: 0}, hue: {value: hue}, fade: {value: 1}},
    vertexShader: `varying vec3 vN; varying vec3 vV; varying vec3 vW; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.); vN=normalize(normalMatrix*normal); vV=normalize(-mv.xyz); vW=position; gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `uniform float time, hue, fade; varying vec3 vN; varying vec3 vV; varying vec3 vW;
      vec3 hsv(float h,float s,float v){ vec3 k=vec3(1.,2./3.,1./3.); vec3 p=abs(fract(vec3(h)+k)*6.-3.); return v*mix(vec3(1.),clamp(p-1.,0.,1.),s); }
      float spow(float x,float y){ return exp2(y*log2(clamp(x,1e-4,1.))); }
      void main(){ vec3 n=normalize(vN), v=normalize(vV); float f=clamp(1.-abs(dot(n,v)),0.,1.); float rim=spow(f,2.2);
        vec3 c=hsv(fract(hue+f*0.35+sin(vW.y*3.+time)*0.05), 0.55, 1.0);
        float hl=spow(clamp(dot(reflect(-v,n),normalize(vec3(-0.4,0.7,0.6))),0.,1.),40.);
        float a=clamp((rim*0.85+0.04)*fade + hl*0.9, 0., 1.);
        gl_FragColor=vec4(clamp(c*(rim*1.3+0.1)*fade + vec3(hl), 0., 4.), a); }`,
    transparent: true, depthWrite: false, side: THREE.FrontSide, blending: THREE.NormalBlending,
  });
}
function qTex() {
  return canvasTex(256, 256, (g) => { g.font = '200px Pop'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 18; g.strokeStyle = '#17141c'; g.lineJoin = 'round'; g.strokeText('?', 128, 138); g.fillStyle = '#ffffff'; g.fillText('?', 128, 138); });
}
export function shotB() {
  const scene = newScene({bg: 0x05041a, env: 0.3});
  const cam = newCam(42, 0.05, 1200);
  scene.add(Wd.gradientSky('#04031a', '#120a38', '#2a0f4a', 900));
  const stars = Wd.starPoints(5000, 800, 21, 2.4); scene.add(stars);
  const neb = [Wd.nebula(3, [120, 60, 255], [255, 80, 180], 520, 0.55), Wd.nebula(7, [40, 160, 255], [140, 80, 255], 460, 0.45), Wd.nebula(12, [255, 120, 90], [255, 60, 160], 380, 0.35)];
  neb[0].position.set(-160, 120, -420); neb[1].position.set(220, -60, -380); neb[2].position.set(40, 260, -300); neb.forEach(n => scene.add(n));
  scene.add(new THREE.HemisphereLight(0xb0a0ff, 0x302050, 1.1));
  const key = new THREE.DirectionalLight(0xffe6d0, 2.4); key.position.set(4, 6, 5); scene.add(key);
  const rim = new THREE.DirectionalLight(0x8ab0ff, 2.0); rim.position.set(-5, 3, -6); scene.add(rim);
  const dustP = Wd.dust(600, V(30, 20, 40), 4, 0xcfc0ff, 0.05); dustP.position.set(0, 2, -6); scene.add(dustP);
  const bubbles = []; const r = rng(31); const Q = qTex();
  const place = (pos, R) => {
    const g = new THREE.Group(); g.position.copy(pos);
    const hue = r();
    const mat = bubbleMat(hue); const shell = new THREE.Mesh(new THREE.SphereGeometry(R, 48, 32), mat); g.add(shell);
    const gal = Wd.galaxy(R * 1.5, 1 + Math.floor(r() * 5), {arm: [[150, 180, 255], [255, 150, 210], [170, 255, 200], [255, 200, 140]][Math.floor(r() * 4)], arms: 2 + Math.floor(r() * 2)});
    gal.rotation.set(r() * 3, r() * 3, r() * 3); g.add(gal);
    const gl = Wd.glow(new THREE.Color().setHSL(hue, 0.7, 0.6), R * 2.4, 0.25); g.add(gl);
    const q = new THREE.Sprite(new THREE.SpriteMaterial({map: Q, transparent: true, depthWrite: false})); q.scale.setScalar(0.001); g.add(q);
    scene.add(g); bubbles.push({g, shell, mat, gal, gl, q, R, ph: r() * 6.28, base: pos.clone(), delay: r() * 1.2});
  };
  place(V(3.0, 3.9, 8.4), 1.25); // hero near camera for rack focus
  for (let i = 0; i < 46; i++) {
    const p = V((r() - 0.5) * 34, -7 + r() * 20, -34 + r() * 46);
    if (Math.abs(p.x) < 3.2 && Math.abs(p.y - 1.8) < 3.2 && p.z > -4) continue;
    if (p.distanceTo(V(0, 1.6, 0)) < 3.5) continue;
    place(p, 0.6 + r() * 1.9);
  }
  const pip = makeChar({seed: 2}); scene.add(pip.root); pip.root.position.set(0, 0.6, 0);
  const PK = [
    [0, pose('float', 'curious', {headY: -0.5})], [0.8, pose('float', 'curious', {headY: 0.45, eyeX: 0.03}), 'io'],
    [1.0, pose('float', 'chin'), 'back'], [1.9, pose('float', 'chin', {headZ: 0.15}), 'io'],
    [2.35, pose('float', 'worried', {squash: 0.93, lShR: 0.3, rShR: 0.3, lEl: 1.2, rEl: 1.2}), 'io'],
    [2.75, pose('float', 'shrug', 'worried', {squash: 1.04}), 'back'],
    [3.6, pose('float', 'worried', {headY: 0.6}), 'io'], [4.3, pose('float', 'worried', {headY: -0.6, eyeX: -0.03}), 'io'],
    [4.55, pose('float', 'worried', {squash: 0.93}), 'io'], [4.95, pose('float', 'shrug', {mouth: 'frown', browAng: -0.35, lShR: 0.95, rShR: 0.95, squash: 1.05}), 'back'],
    [5.7, pose('float', 'shrug', {mouth: 'frown'})],
  ];
  const ORB = (a, d, h) => V(Math.sin(a) * d, h, Math.cos(a) * d);
  return {scene, cam, update(lt) {
    Wd.tickAll(scene, lt);
    pip.root.position.set(Math.sin(lt * 0.7) * 0.15, 0.6 + Math.sin(lt * 1.1) * 0.12, 0);
    pip.root.rotation.set(Math.sin(lt * 0.5) * 0.08, Math.sin(lt * 0.35) * 0.3 + 0.1, Math.sin(lt * 0.8) * 0.07);
    pip.apply(lt, poseAt(PK, lt));
    bubbles.forEach((b, i) => {
      b.g.position.copy(b.base).add(V(Math.sin(lt * 0.4 + b.ph) * 0.4, Math.sin(lt * 0.55 + b.ph * 2) * 0.35, 0));
      const w = 0.035; b.shell.scale.set(1 + Math.sin(lt * 2.2 + b.ph) * w, 1 + Math.sin(lt * 2.2 + b.ph + 2) * w, 1 + Math.sin(lt * 2.2 + b.ph + 4) * w);
      b.mat.uniforms.time.value = lt; b.gal.rotateOnAxis(V(0, 0, 1), 0.003);
      const k = ss(3.1 + b.delay, 3.6 + b.delay, lt);
      b.mat.uniforms.fade.value = 1 - 0.6 * k; b.gal.material.opacity = 1 - k; b.gl.material.opacity = 0.25 * (1 - k);
      b.q.scale.setScalar(Math.max(0.001, b.R * 1.1 * EASE.back(clamp((lt - 3.2 - b.delay) / 0.35))));
      b.q.material.opacity = k;
    });
    // camera
    let pos, look;
    if (lt < 2.3) {
      const k = sss(0, 2.3, lt);
      pos = V(lerp(2.4, 1.1, k), lerp(2.9, 2.2, k), lerp(13.5, 6.2, k)); look = V(lerp(1.8, 0, k), lerp(2.6, 1.6, k), lerp(0, 0, k));
    } else {
      const k = sss(2.3, 5.75, lt);
      pos = ORB(lerp(0.18, 1.45, k), lerp(6.2, 5.3, k), lerp(2.2, 3.0, k)); look = V(0, 1.6, 0);
    }
    aim(cam, pos, look, 42);
    if (lt > 5.7) { const k = EASE.in(clamp((lt - 5.7) / 0.35)); cam.rotateY(-k * 1.3); }
    const iris = lerp(0.34, 2, sss(0, 0.55, lt));
    const fHero = cam.position.distanceTo(bubbles[0].g.position), fPip = cam.position.distanceTo(pip.root.position.clone().add(V(0, 1.4, 0)));
    const focus = lerp(fHero, fPip, sss(0.9, 1.6, lt));
    return {look: {ao: false, focus, aperture: 0.0016, maxblur: 0.009, bloom: 0.6, bloomThreshold: 1.3, bloomRadius: 0.6, iris, exposure: 1.05, vig: 0.35}};
  }};
}

// =====================================================================
// C1 — Sunny hill: whip-in, dolly zoom on Pip pointing up, rocket crane up through clouds
// =====================================================================
export function hillWorld({alien = false} = {}) {
  const pal = alien ? {
    skyT: '#5a3fd0', skyM: '#b28cf0', skyB: '#ffd3ea', fog: 0xd8b8f0, grass: [0x2fb59a, 0x3ad0b0], tip: 0xc4fff0, ground1: [0.16, 0.55, 0.5], ground2: [0.42, 0.75, 0.62], leaves: [0xff7ac0, 0xff9ad8], trunk: 0x5a3a6a, rockC: 0x8a7ad0, sun: 0xffd0f0, hemiT: 0xe0c8ff, hemiB: 0x4a6a8a, mount: 0x8a78c8,
  } : {
    skyT: '#2f8be8', skyM: '#8fcaf6', skyB: '#e6f5ff', fog: 0xcfe8ff, grass: [0x4aa63c, 0x5ebd45], tip: 0xc8ee70, ground1: [0.28, 0.55, 0.22], ground2: [0.55, 0.7, 0.3], leaves: [0x47a84a, 0x5cc259], trunk: 0x7a5232, rockC: 0x9a9286, sun: 0xfff2d6, hemiT: 0xcfe6ff, hemiB: 0x6a7a40, mount: 0x7d9cc8,
  };
  const scene = newScene({bg: 0x8fcaf6, env: 0.3, fog: new THREE.Fog(pal.fog, 30, 160)});
  scene.add(Wd.gradientSky(pal.skyT, pal.skyM, pal.skyB, 600));
  const sunG = Wd.glow(pal.sun, 90, 0.9); sunG.position.set(120, 140, -300); scene.add(sunG);
  if (alien) { for (const [x, y, z, s, sd] of [[-90, 110, -280, 26, 3], [70, 70, -320, 14, 8]]) { const m = Wd.planet(s, {seed: sd, ocean: [200, 170, 240], deep: [150, 120, 210], land: [240, 210, 250], land2: [255, 230, 240], clouds: false, outline: false, atmo: 0xffffff, atmoS: 0.6}); m.position.set(x, y, z); scene.add(m); } }
  const H = (x, z) => { const d = Math.sqrt(x * x + z * z); return 1.6 * Math.exp(-d * d / 60) + 2.2 * (Wd.fbm(x * 0.03 + 10, z * 0.03 + 10, 3, 4) - 0.5) * Math.min(1, d / 12) + Math.max(0, d - 35) * 0.12 * Wd.fbm(x * 0.02, z * 0.02, 9, 3); };
  const ter = Wd.terrain(320, 180, H, (x, y, z) => { const n = Wd.fbm(x * 0.15, z * 0.15, 5, 3); const c1 = pal.ground1, c2 = pal.ground2; const k = clamp(n * 1.2 - 0.1); return new THREE.Color(lerp(c1[0], c2[0], k), lerp(c1[1], c2[1], k), lerp(c1[2], c2[2], k)); }, {flat: true});
  scene.add(ter);
  const grass = Wd.grassField(16000, 22, H, {color: pal.grass[0], tip: pal.tip, h: 0.2, seed: alien ? 8 : 4, exclude: (x, z) => x * x + z * z < 1.6}); scene.add(grass);
  const grass2 = Wd.grassField(9000, 60, H, {color: pal.grass[1], tip: pal.tip, h: 0.42, seed: alien ? 9 : 5, exclude: (x, z) => x * x + z * z < 120}); scene.add(grass2);
  // flowers
  const fl = new THREE.InstancedMesh(new THREE.SphereGeometry(0.05, 8, 6), new THREE.MeshStandardMaterial({roughness: 0.6}), 500); const rf = rng(alien ? 77 : 7); const mm = new THREE.Matrix4();
  const fcols = alien ? [0xfff07a, 0x7af0ff, 0xffffff] : [0xffffff, 0xffd84a, 0xff6a8a, 0xb88aff];
  for (let i = 0; i < 500; i++) { const x = (rf() - .5) * 26, z = (rf() - .5) * 26; mm.makeTranslation(x, H(x, z) + 0.22 + rf() * 0.1, z); fl.setMatrixAt(i, mm); fl.setColorAt(i, new THREE.Color(fcols[i % fcols.length])); }
  scene.add(fl);
  const trees = [];
  const tr = rng(alien ? 51 : 5);
  for (let i = 0; i < 16; i++) { const a = tr() * 6.28, d = 7 + tr() * 30; const x = Math.cos(a) * d, z = Math.sin(a) * d; if (z > 3 && Math.abs(x) < 6) continue;
    const t = Wd.tree({trunk: pal.trunk, leaves: pal.leaves[0], leaves2: pal.leaves[1], seed: i + (alien ? 30 : 1), scale: 1.2 + tr() * 1.4}); t.position.set(x, H(x, z) - 0.1, z); scene.add(t); trees.push(t); }
  for (let i = 0; i < 14; i++) { const a = tr() * 6.28, d = 3 + tr() * 18; const x = Math.cos(a) * d, z = Math.sin(a) * d;
    const rk = alien ? outlined(new THREE.OctahedronGeometry(0.4 + tr() * 0.5, 0), new THREE.MeshStandardMaterial({color: 0x9af0ff, roughness: 0.15, metalness: 0.1, emissive: 0x2a8aa0, emissiveIntensity: 0.6, envMap: ENV, envMapIntensity: 1.2}), 0.02) : Wd.rock(0.3 + tr() * 0.6, pal.rockC, 60 + i, 1, 0.6);
    if (alien) rk.scale.y = 1.8; rk.position.set(x, H(x, z) + (alien ? 0.3 : 0.05), z); rk.rotation.y = tr() * 3; scene.add(rk); }
  for (let i = 0; i < 12; i++) { const a = -2.3 + i * 0.4 + tr() * 0.2, d = 120 + tr() * 50; const m = Wd.rock(18 + tr() * 16, pal.mount, 90 + i, 1, 1.1); m.position.set(Math.cos(a) * d, -6, Math.sin(a) * d); scene.add(m); }
  const clouds = []; for (let i = 0; i < 12; i++) { const c = Wd.puffyCloud(i + (alien ? 20 : 0), 3 + tr() * 3, alien ? 0xfff0fa : 0xffffff); c.position.set(-80 + tr() * 160, 22 + tr() * 16, -40 - tr() * 90); scene.add(c); clouds.push(c); }
  // birds
  const birds = []; for (let i = 0; i < 5; i++) { const b = new THREE.Group(); const wm = BLACK; for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.03, 0.12), wm); w.geometry.translate(s * 0.25, 0, 0); b.add(w); } b.position.set(-20 + i * 2.2, 12 + (i % 2) * 1.2, -18 - i * 1.5); scene.add(b); birds.push(b); }
  const sun = Wd.sunLight(scene, {color: pal.sun, intensity: 2.3, pos: [6, 10, 3], target: [0, 1, 0], size: 7, map: 2048});
  scene.add(new THREE.HemisphereLight(pal.hemiT, pal.hemiB, 0.65));
  const tick = (lt) => {
    Wd.tickAll(scene, lt);
    clouds.forEach((c, i) => c.position.x += 0.0); clouds.forEach((c, i) => { c.position.x = c.userData.x0 ?? (c.userData.x0 = c.position.x); c.position.x = c.userData.x0 + lt * 1.2; });
    birds.forEach((b, i) => { b.position.x = -20 + i * 2.2 + lt * 4; const f = Math.sin(lt * 12 + i) * 0.6; b.children[0].rotation.z = f; b.children[1].rotation.z = -f; });
  };
  return {scene, H, tick, sun};
}
export function shotC1() {
  const W = hillWorld(); const {scene, H} = W; const cam = newCam(60, 0.05, 900);
  const h0 = H(0, 0);
  const pip = makeChar({seed: 3}); pip.root.position.set(0, h0, 0); scene.add(pip.root);
  // cloud sprites along the rocket path
  const puffs = []; const r = rng(3);
  for (let i = 0; i < 30; i++) { const s = Wd.softCloud(6 + r() * 8, 0.95); s.position.set((r() - .5) * 8, h0 + 9 + i * 0.6, (r() - .5) * 8 + 2); scene.add(s); puffs.push(s); }
  const PK = [
    [0, pose('curious', {headY: 0.3})], [0.25, pose('curious', {squash: 0.94, headX: 0.1, rShF: 0.4}), 'io'],
    [0.6, pose('point', {headX: -0.55, squash: 1.04, eyeY: 0.04, browUp: 0.07}), 'back'],
    [1.25, pose('point', {headX: -0.6, eyeY: 0.04, browUp: 0.07, mouth: 'O', mouthS: 0.9}), 'io'], [2, pose('point', {headX: -0.6})],
  ];
  const C = 3.845; // dolly-zoom constant width
  return {scene, cam, update(lt) {
    W.tick(lt + 10);
    pip.apply(lt + 10, poseAt(PK, lt)); pip.root.rotation.y = 0.15;
    const target = V(0, h0 + 1.35, 0);
    let fov, pos, look;
    if (lt < 1.15) {
      const k = sss(0.15, 1.15, lt); const d = lerp(3.1, 9.5, k); fov = 2 * Math.atan(C / (2 * d)) * 180 / Math.PI;
      pos = V(0.4, h0 + 1.55 - k * 0.35, d); look = target.clone();
      aim(cam, pos, look, fov);
      if (lt < 0.32) { const w = 1 - EASE.out(lt / 0.32); cam.rotateY(w * 1.2); }
    } else {
      const k = EASE.in(clamp((lt - 1.15) / 0.67));
      const d = 9.5; fov = lerp(2 * Math.atan(C / (2 * d)) * 180 / Math.PI, 70, sss(1.15, 1.6, lt));
      pos = V(0.4, h0 + 1.2 + k * 22, d - k * 6); look = V(0, h0 + 1.35 + sss(1.15, 1.5, lt) * 40, -sss(1.15, 1.5, lt) * 8);
      aim(cam, pos, look, fov);
    }
    const flash = ss(1.5, 1.82, lt);
    return {look: {ao: lt < 1.15, focus: cam.position.distanceTo(target), aperture: lt < 1.15 ? 0.0012 : 0, maxblur: 0.008, bloom: 0.3, bloomThreshold: 1.6, flash: flash * 0.95, exposure: 0.95, vig: 0.25}};
  }};
}
