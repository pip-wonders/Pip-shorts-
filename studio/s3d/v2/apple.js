import * as THREE from 'three';
import {ENV, lerp, clamp, ss, sss, V, rng, canvasTex, EASE} from './engine.js';
import {makeChar, poseAt, pose, outlined, BLACK, OUTLINE} from './char.js';
import * as Wd from './world.js';
import {spaceBase} from './shots_alien.js';
import {house} from './shots4.js';
import {newScene, newCam, aim, toScreen, callout, pill, bigNumber, fmt, ring} from './kit.js';

const TAU = Math.PI * 2;
// ============================================================ the apple (rot-able)
export function makeApple(R = 0.2, seed = 3) {
  const g = new THREE.Group(); const pts = [];
  for (let i = 0; i <= 40; i++) { const t = i / 40 * Math.PI; let r = Math.sin(t) * (1 - 0.13 * Math.cos(t)); let y = -Math.cos(t) * 0.86;
    y -= 0.24 * Math.exp(-Math.pow((Math.PI - t) / 0.32, 2)); y += 0.12 * Math.exp(-Math.pow(t / 0.3, 2)); pts.push(new THREE.Vector2(Math.max(r, 0.001), y)); }
  const geo = new THREE.LatheGeometry(pts, 64); geo.scale(R, R, R);
  const base = geo.attributes.position.array.slice(); const n = geo.attributes.position.count;
  const r = rng(seed); const spots = []; for (let i = 0; i < 7; i++) { const a = r() * TAU, b = (r() - 0.5) * 2.4; spots.push(V(Math.cos(a) * Math.cos(b * 0.6), Math.sin(b * 0.6), Math.sin(a) * Math.cos(b * 0.6)).normalize()); }
  const cols = new Float32Array(n * 3); geo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  const mat = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.32, metalness: 0, envMap: ENV, envMapIntensity: 0.9});
  const body = new THREE.Mesh(geo, mat); body.castShadow = true; body.receiveShadow = true; g.add(body);
  const ol = new THREE.Mesh(geo, OUTLINE); ol.scale.setScalar(1.045); g.add(ol);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.012 * R / 0.2, 0.018 * R / 0.2, R * 0.55, 8), new THREE.MeshStandardMaterial({color: 0x5a3a20, roughness: 0.8}));
  stem.position.y = R * 0.78; stem.rotation.z = 0.25; g.add(stem);
  const leafS = new THREE.Shape(); leafS.moveTo(0, 0); leafS.quadraticCurveTo(0.5, 0.35, 1, 0); leafS.quadraticCurveTo(0.5, -0.35, 0, 0);
  const leaf = new THREE.Mesh(new THREE.ShapeGeometry(leafS, 8), new THREE.MeshStandardMaterial({color: 0x4caf50, roughness: 0.6, side: THREE.DoubleSide}));
  leaf.scale.setScalar(R * 0.75); leaf.position.set(R * 0.05, R * 0.95, 0); leaf.rotation.set(0.4, 0.3, 0.5); g.add(leaf);
  // mould fuzz
  const fuzz = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(R * 0.06, 1), new THREE.MeshStandardMaterial({color: 0xdfe8d0, roughness: 1}), 70);
  const fz = []; for (let i = 0; i < 70; i++) { const s = spots[i % 7]; const d = V(s.x + (r() - .5) * 0.5, s.y + (r() - .5) * 0.5, s.z + (r() - .5) * 0.5).normalize(); fz.push([d, 0.5 + r() * 0.9, r()]); }
  g.add(fuzz);
  const red = new THREE.Color(0.78, 0.05, 0.04), yel = new THREE.Color(0.95, 0.55, 0.1), brown = new THREE.Color(0.32, 0.17, 0.06), dark = new THREE.Color(0.12, 0.08, 0.04);
  const tmp = new THREE.Color(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
  g.userData.setRot = (k) => {
    const p = geo.attributes.position;
    for (let i = 0; i < n; i++) {
      const x = base[i * 3], y = base[i * 3 + 1], z = base[i * 3 + 2]; const L = Math.hypot(x, y, z) || 1; const dx = x / L, dy = y / L, dz = z / L;
      const wr = Wd.vnoise(dx * 6 + dz * 4, dy * 7 + 3, 9) - 0.5; const wr2 = Wd.vnoise(dx * 13 - dz * 9, dy * 15, 4) - 0.5;
      const sh = (1 - 0.38 * k) + k * (wr * 0.22 + wr2 * 0.08);
      const sag = 1 - 0.22 * k * (y > 0 ? 1 : 0.4);
      p.setXYZ(i, x * sh * (1 + 0.06 * k), y * sh * sag - R * 0.12 * k, z * sh * (1 + 0.06 * k));
      // colour
      let spot = 0; for (const s of spots) spot = Math.max(spot, ss(1 - k * 1.3, 1 - k * 1.3 + 0.25, dx * s.x + dy * s.y + dz * s.z));
      const streak = 0.5 + 0.5 * Math.sin(Math.atan2(dz, dx) * 9 + dy * 3);
      tmp.copy(red).lerp(yel, 0.18 * streak * (dy + 1) * 0.5 * (1 - k));
      tmp.lerp(brown, clamp(spot + ss(0.45, 0.85, k)));
      tmp.lerp(dark, ss(0.7, 1.0, k) * (0.6 + wr * 0.8));
      cols[i * 3] = tmp.r; cols[i * 3 + 1] = tmp.g; cols[i * 3 + 2] = tmp.b;
    }
    p.needsUpdate = true; geo.attributes.color.needsUpdate = true; geo.computeVertexNormals();
    mat.roughness = lerp(0.32, 0.9, ss(0.1, 0.6, k)); mat.envMapIntensity = lerp(0.9, 0.15, k);
    stem.position.y = R * (0.78 - 0.4 * k); leaf.position.y = R * (0.95 - 0.45 * k); leaf.material.color.setRGB(lerp(0.3, 0.25, k), lerp(0.69, 0.18, k), lerp(0.31, 0.06, k));
    leaf.rotation.z = 0.5 + k * 1.1;
    fz.forEach(([d, s, ph], i) => { const sc = s * ss(0.35 + ph * 0.3, 0.75 + ph * 0.2, k); m4.compose(d.clone().multiplyScalar(R * (1 - 0.38 * k) * 0.98).add(V(0, -R * 0.12 * k, 0)), q, V(sc, sc * 0.7, sc)); fuzz.setMatrixAt(i, m4); });
    fuzz.instanceMatrix.needsUpdate = true;
  };
  g.userData.setRot(0); g.userData.R = R; return g;
}
function fly(seed) {
  const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), BLACK); b.scale.set(1, 0.8, 1.4); g.add(b);
  const wm = new THREE.MeshBasicMaterial({color: 0xddeeff, transparent: true, opacity: 0.6, side: THREE.DoubleSide});
  const w1 = new THREE.Mesh(new THREE.CircleGeometry(0.02, 10), wm); w1.position.set(0.016, 0.012, 0); g.add(w1); const w2 = w1.clone(); w2.position.x = -0.016; g.add(w2);
  g.userData.tick = t => { w1.rotation.x = Math.sin(t * 90 + seed) * 0.8 + 1.2; w2.rotation.x = w1.rotation.x; }; return g;
}

// ============================================================ kitchen
export function kitchen({pipOn = true} = {}) {
  const scene = newScene({bg: 0xf3e6d0, env: 0.35});
  const floorT = canvasTex(512, 512, (g, w, h) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? '#e9dcc4' : '#d6c3a3'; g.fillRect(x * 64, y * 64, 64, 64); } }, {repeat: [3, 3]});
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), new THREE.MeshStandardMaterial({map: floorT, roughness: 0.55, envMap: ENV, envMapIntensity: 0.3})); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const wallM = new THREE.MeshStandardMaterial({color: 0xf6c98a, roughness: 0.9});
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(20, 8), wallM); wall.position.set(0, 4, -2.6); wall.receiveShadow = true; scene.add(wall);
  const wallL = new THREE.Mesh(new THREE.PlaneGeometry(10, 8), wallM); wallL.position.set(-4.2, 4, 2); wallL.rotation.y = Math.PI / 2; wallL.receiveShadow = true; scene.add(wallL);
  const tiles = new THREE.Mesh(new THREE.PlaneGeometry(4, 0.9), new THREE.MeshStandardMaterial({map: canvasTex(256, 64, (g, w, h) => { g.fillStyle = '#fff8ee'; g.fillRect(0, 0, w, h); g.strokeStyle = '#d9cbb5'; g.lineWidth = 2; for (let x = 0; x < w; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y < h; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } }), roughness: 0.3}));
  tiles.position.set(-2.1, 1.55, -2.59); scene.add(tiles);
  // window
  const skyM = new THREE.MeshBasicMaterial({map: canvasTex(64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#5fb0ff'); gr.addColorStop(1, '#cfeaff'); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = '#6cbf5a'; g.fillRect(0, h * 0.78, w, h); }), toneMapped: false});
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.5), skyM); win.position.set(1.7, 2.75, -2.58); scene.add(win);
  const frM = Wd.std(0xffffff, 0.5); for (const [w, h, x, y] of [[1.9, 0.1, 0, 0.78], [1.9, 0.1, 0, -0.78], [0.1, 1.66, -0.9, 0], [0.1, 1.66, 0.9, 0], [0.06, 1.5, 0, 0], [1.7, 0.06, 0, 0]]) { const b = Wd.box(w, h, 0.08, frM, 0.012); b.position.set(1.7 + x, 2.75 + y, -2.55); scene.add(b); }
  const cloudT = canvasTex(256, 128, (g, w, h) => { g.fillStyle = 'rgba(255,255,255,0.95)'; for (const [x, y, r] of [[40, 50, 18], [60, 42, 24], [85, 52, 16], [170, 80, 14], [190, 70, 20], [212, 82, 13]]) { g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); } });
  cloudT.wrapS = THREE.RepeatWrapping; const clouds = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.5), new THREE.MeshBasicMaterial({map: cloudT, transparent: true, toneMapped: false})); clouds.position.set(1.7, 2.75, -2.575); scene.add(clouds);
  const outTree = new THREE.Mesh(new THREE.CircleGeometry(0.32, 20), new THREE.MeshBasicMaterial({color: 0x3f8a3a, toneMapped: false})); outTree.position.set(2.2, 2.35, -2.572); scene.add(outTree);
  const outTrunk = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.4), new THREE.MeshBasicMaterial({color: 0x6a4a2a, toneMapped: false})); outTrunk.position.set(2.2, 2.1, -2.574); scene.add(outTrunk);
  // fridge with magnets + doodle
  const fr = Wd.box(1.1, 2.6, 0.9, Wd.std(0xf4f6f8, 0.3, 0.1)); fr.position.set(3.4, 1.3, -2.05); scene.add(fr);
  const fl = new THREE.Mesh(new THREE.BoxGeometry(1.08, 0.02, 0.02), BLACK); fl.position.set(3.4, 1.75, -1.6); scene.add(fl);
  for (const y of [2.1, 1.2]) { const hd = Wd.box(0.05, 0.35, 0.05, Wd.std(0xbfc6cc, 0.2, 0.9)); hd.position.set(2.95, y, -1.57); scene.add(hd); }
  [[0xe84a5f, 3.2, 2.3], [0xf2c14e, 3.55, 2.05], [0x5b7cf0, 3.7, 2.4], [0x4caf50, 3.3, 1.5]].forEach(([c, x, y]) => { const m = outlined(new THREE.CylinderGeometry(0.05, 0.05, 0.03, 12), Wd.std(c, 0.4), 0.008); m.rotation.x = Math.PI / 2; m.position.set(x, y, -1.585); scene.add(m); });
  const doodle = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.52), new THREE.MeshStandardMaterial({map: canvasTex(128, 160, (g, w, h) => { g.fillStyle = '#fffdf6'; g.fillRect(0, 0, w, h); g.strokeStyle = '#5b7cf0'; g.lineWidth = 5; g.beginPath(); g.arc(64, 60, 30, 0, TAU); g.stroke(); g.strokeStyle = '#e84a5f'; g.beginPath(); g.ellipse(64, 60, 50, 12, -0.3, 0, TAU); g.stroke(); g.fillStyle = '#333'; g.font = 'bold 20px sans-serif'; g.textAlign = 'center'; g.fillText('PIP', 64, 135); }), roughness: 0.9}));
  doodle.position.set(3.45, 2.05, -1.58); doodle.rotation.z = 0.06; scene.add(doodle);
  // framed planet picture + calendar
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.55), new THREE.MeshStandardMaterial({map: canvasTex(140, 110, (g, w, h) => { g.fillStyle = '#141a3a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.fillStyle = '#fff'; g.fillRect(Math.random() * w, Math.random() * h, 1.5, 1.5); } g.fillStyle = '#f2a65a'; g.beginPath(); g.arc(70, 58, 26, 0, TAU); g.fill(); g.strokeStyle = '#ffe0b0'; g.lineWidth = 4; g.beginPath(); g.ellipse(70, 58, 44, 9, -0.25, 0, TAU); g.stroke(); }), roughness: 0.6}));
  pic.position.set(0.25, 3.05, -2.58); scene.add(pic); const pf = Wd.box(0.8, 0.65, 0.04, Wd.std(0x7a5232, 0.6), 0.01); pf.position.set(0.25, 3.05, -2.6); scene.add(pf);
  const calT = canvasTex(100, 130, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#e84a5f'; g.fillRect(0, 0, w, 28); g.fillStyle = '#fff'; g.font = 'bold 18px sans-serif'; g.textAlign = 'center'; g.fillText('DEC', 50, 21); g.strokeStyle = '#ccc'; for (let y = 0; y < 5; y++) for (let x = 0; x < 7; x++) g.strokeRect(4 + x * 13, 34 + y * 18, 13, 18); });
  const cal = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.52), new THREE.MeshStandardMaterial({map: calT, roughness: 0.9})); cal.position.set(-3.6, 2.6, -2.58); scene.add(cal);
  // wall clock
  const clock = new THREE.Group(); clock.position.set(-0.9, 3.05, -2.55); scene.add(clock);
  const face = outlined(new THREE.CylinderGeometry(0.42, 0.42, 0.06, 40), Wd.std(0xffffff, 0.4), 0.02); face.rotation.x = Math.PI / 2; clock.add(face);
  for (let i = 0; i < 12; i++) { const tk = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.07, 0.01), BLACK); const a = i / 12 * TAU; tk.position.set(Math.sin(a) * 0.34, Math.cos(a) * 0.34, 0.035); tk.rotation.z = -a; clock.add(tk); }
  const hM = new THREE.Group(), mM = new THREE.Group(); clock.add(hM, mM); hM.position.z = 0.045; mM.position.z = 0.05;
  const hb = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.2, 0.01), BLACK); hb.position.y = 0.09; hM.add(hb);
  const mb = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.3, 0.01), BLACK); mb.position.y = 0.14; mM.add(mb);
  const setClock = (hours) => { hM.rotation.z = -hours / 12 * TAU; mM.rotation.z = -hours * TAU; };
  // counter + cabinets on the left, shelf, plant
  const cab = Wd.box(2.6, 1.0, 0.7, Wd.std(0x6fa8a0, 0.6)); cab.position.set(-2.4, 0.5, -2.2); scene.add(cab);
  const top = Wd.box(2.7, 0.08, 0.78, Wd.std(0xf4f0ea, 0.25)); top.position.set(-2.4, 1.04, -2.18); scene.add(top);
  for (const x of [-3.2, -2.4, -1.6]) { const h = Wd.box(0.12, 0.03, 0.03, Wd.std(0x333333, 0.3, 0.8)); h.position.set(x, 0.85, -1.83); scene.add(h); }
  const pot = outlined(new THREE.CylinderGeometry(0.16, 0.12, 0.26, 16), Wd.std(0xd9774a, 0.7), 0.015); pot.position.set(-1.5, 1.21, -2.2); scene.add(pot);
  for (let i = 0; i < 5; i++) { const lf = outlined(new THREE.SphereGeometry(0.11, 10, 8), Wd.std(0x3f9a4a, 0.7), 0.012); lf.scale.set(0.6, 1.6, 0.4); lf.position.set(-1.5 + Math.sin(i * 1.3) * 0.1, 1.48, -2.2 + Math.cos(i * 1.3) * 0.08); lf.rotation.z = Math.sin(i * 1.3) * 0.5; scene.add(lf); }
  const kettle = outlined(new THREE.SphereGeometry(0.17, 20, 14), Wd.std(0xe84a5f, 0.3, 0.1), 0.015); kettle.scale.y = 0.85; kettle.position.set(-3.0, 1.22, -2.1); scene.add(kettle);
  const shelf = Wd.box(1.6, 0.06, 0.3, Wd.std(0xa8744a, 0.7)); shelf.position.set(-2.4, 2.3, -2.45); scene.add(shelf);
  [[0xf2c14e, -2.9], [0x5b7cf0, -2.6], [0xe84a5f, -2.35]].forEach(([c, x], i) => { const j = outlined(new THREE.CylinderGeometry(0.09, 0.09, 0.26 - i * 0.03, 14), Wd.std(c, 0.4), 0.012); j.position.set(x, 2.46 - i * 0.015, -2.45); scene.add(j); });
  // table
  const tblM = Wd.std(0xb07a4a, 0.55); const tbl = Wd.box(2.6, 0.1, 1.5, tblM, 0.02); tbl.position.set(0, 0.95, 0); scene.add(tbl);
  for (const [x, z] of [[-1.15, -0.6], [1.15, -0.6], [-1.15, 0.6], [1.15, 0.6]]) { const l = Wd.box(0.1, 0.9, 0.1, tblM, 0.015); l.position.set(x, 0.45, z); scene.add(l); }
  const cloth = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.0), new THREE.MeshStandardMaterial({map: canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#e84a5f'; for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) if ((x + y) % 2) g.fillRect(x * 16, y * 16, 16, 16); }), roughness: 0.9}));
  cloth.rotation.x = -Math.PI / 2; cloth.rotation.z = 0.2; cloth.position.set(0.05, 1.003, 0.05); cloth.receiveShadow = true; scene.add(cloth);
  const sun = Wd.sunLight(scene, {color: 0xfff0d8, intensity: 2.4, pos: [4, 7, 5], target: [0, 1, 0], size: 5});
  const hemi = new THREE.HemisphereLight(0xfff4e6, 0x8a6a4a, 1.0); scene.add(hemi);
  const lamp = new THREE.PointLight(0xffb060, 0, 8, 1.6); lamp.position.set(0, 3.2, 0.5); scene.add(lamp);
  const bulb = new THREE.Group(); bulb.position.set(0, 3.6, 0); scene.add(bulb);
  const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 1.4), BLACK); cord.position.y = 0.75; bulb.add(cord);
  const shade = outlined(new THREE.ConeGeometry(0.32, 0.3, 24, 1, true), Wd.std(0x2f3a4a, 0.5, 0, {side: THREE.DoubleSide}), 0.015); bulb.add(shade);
  const bulbG = new THREE.Mesh(new THREE.SphereGeometry(0.08, 12, 8), new THREE.MeshBasicMaterial({color: 0xfff0c0})); bulbG.position.y = -0.12; bulb.add(bulbG);
  // foreground props on the table: fruit bowl, mug with steam, salt + pepper
  const bowl = outlined(new THREE.SphereGeometry(0.28, 24, 12, 0, TAU, Math.PI / 2, Math.PI / 2), Wd.std(0x8fd0e0, 0.25, 0, {side: THREE.DoubleSide}), 0.012); bowl.position.set(0.95, 1.27, 0.35); scene.add(bowl);
  const ban = outlined(new THREE.TorusGeometry(0.16, 0.045, 10, 20, 2.2), Wd.std(0xf5d64a, 0.5), 0.01); ban.position.set(0.95, 1.12, 0.3); ban.rotation.set(-1.2, 0, 0.6); scene.add(ban);
  const org = outlined(new THREE.SphereGeometry(0.09, 16, 12), Wd.std(0xf29a2e, 0.55), 0.01); org.position.set(1.06, 1.12, 0.42); scene.add(org);
  const grp = outlined(new THREE.SphereGeometry(0.075, 16, 12), Wd.std(0x9ad05a, 0.35), 0.01); grp.position.set(0.84, 1.11, 0.43); scene.add(grp);
  const mug = outlined(new THREE.CylinderGeometry(0.09, 0.08, 0.2, 20), Wd.std(0xf2c14e, 0.35), 0.01); mug.position.set(-0.85, 1.1, 0.35); scene.add(mug);
  const hdl = outlined(new THREE.TorusGeometry(0.055, 0.016, 8, 16), Wd.std(0xf2c14e, 0.35), 0.006); hdl.position.set(-0.95, 1.1, 0.35); scene.add(hdl);
  const steam = []; for (let i = 0; i < 6; i++) { const sm = Wd.glow(0xffffff, 0.12, 0.25); sm.userData.ph = i / 6; scene.add(sm); steam.push(sm); }
  for (const [x, c] of [[-0.55, 0xffffff], [-0.45, 0x333333]]) { const sh = outlined(new THREE.CylinderGeometry(0.035, 0.04, 0.13, 12), Wd.std(c, 0.4), 0.006); sh.position.set(x, 1.065, 0.55); scene.add(sh); }
  const props = new THREE.Group(); scene.add(props);
  props.userData.tick = t => { cloudT.offset.x = -t * 0.04; steam.forEach(sm => { const u = (t * 0.5 + sm.userData.ph) % 1; sm.position.set(-0.85 + Math.sin(u * 7 + sm.userData.ph * 9) * 0.03, 1.22 + u * 0.4, 0.35); sm.material.opacity = 0.22 * Math.sin(u * Math.PI); sm.scale.setScalar(0.08 + u * 0.15); }); };
  const apple = makeApple(0.2, 3); scene.add(apple); const APOS = V(0.05, 1.0 + 0.2 * 0.88, 0.05); apple.position.copy(APOS);
  const flies = [fly(1), fly(2), fly(3)]; flies.forEach(f => { f.visible = false; scene.add(f); });
  let pip = null; if (pipOn) { pip = makeChar({seed: 31}); pip.root.position.set(0.1, 0, -1.35); scene.add(pip.root); }
  // day/night: 0 = noon, 1 = night
  const dayC = new THREE.Color(0xffffff), nightC = new THREE.Color(0x1a2450);
  const setNight = (k) => { skyM.color.copy(dayC).lerp(nightC, k); sun.intensity = 2.4 * (1 - k); hemi.intensity = lerp(1.0, 0.25, k); lamp.intensity = 6 * k; bulbG.material.color.setRGB(1, lerp(0.94, 0.8, k), lerp(0.75, 0.4, k)); };
  return {scene, pip, apple, APOS, setClock, setNight, flies, sun, bulb};
}
const kLook = (cam, tgt, extra = {}) => ({ao: true, focus: cam.position.distanceTo(tgt), aperture: 0.0016, maxblur: 0.01, bloom: 0.5, bloomThreshold: 1.5, bloomRadius: 0.5, exposure: 1.0, vig: 0.38, ...extra});

// 1. HOOK: apple slams onto the table, pull back to Pip
export function shotHook() {
  const K = kitchen(); const {scene, pip, apple, APOS} = K; const cam = newCam(34, 0.03, 200); K.setClock(9.6);
  const PK = [[0, pose('pointFwd', {rShF: 1.35, rEl: 0.5, mouth: 'smile', headX: 0.35, spineX: 0.2})], [0.45, pose('pointFwd', {rShF: 1.2, rEl: 0.6, mouth: 'smile', headX: 0.4, spineX: 0.2})],
    [0.9, pose('curious', {headX: 0.35, spineX: 0.22, rShF: 0.2, mouth: 'o'}), 'io'], [1.6, pose('curious', {headX: 0.4, spineX: 0.25, headZ: 0.2, eyeX: 0.02})], [2.4, pose('chin', {headX: 0.3, spineX: 0.15, headZ: -0.15})]];
  pip.root.rotation.y = 0;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    const drop = clamp(lt / 0.32); const bounce = lt > 0.32 ? Math.abs(Math.sin((lt - 0.32) * 14)) * Math.exp(-(lt - 0.32) * 9) * 0.12 : 0;
    apple.position.set(APOS.x, APOS.y + (1 - drop * drop) * 0.45 + bounce, APOS.z);
    const sq = lt > 0.3 ? 1 - 0.25 * Math.exp(-(lt - 0.3) * 12) * Math.cos((lt - 0.3) * 30) : 1.1; apple.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq)); apple.rotation.y = lt * 0.4;
    pip.apply(lt, poseAt(PK, lt));
    const k = sss(0.35, 2.3, lt); const shake = lt > 0.3 && lt < 0.6 ? Math.sin(lt * 90) * 0.02 * (1 - (lt - 0.3) / 0.3) : 0;
    aim(cam, V(lerp(0.15, 1.1, k) + shake, lerp(1.22, 1.85, k), lerp(0.75, 4.0, k)), V(APOS.x, lerp(1.17, 1.45, k), lerp(0.05, -0.5, k)), lerp(30, 38, k), lerp(-0.05, 0.02, k));
    return {look: kLook(cam, apple.position, {flash: 0.25 * Math.exp(-Math.max(0, lt - 0.32) * 10) * (lt > 0.3 ? 1 : 0)})}; }};
}
// 2. Pip says bye and leaves; clock starts to spin
export function shotLeave() {
  const K = kitchen(); const {scene, pip, apple, APOS} = K; const cam = newCam(36, 0.03, 200);
  const PK = [[0, pose('chin', {headX: 0.3, spineX: 0.15, headZ: -0.15})], [0.25, pose('wave', {mouth: 'open', headX: 0.2}), 'back'], [0.8, pose('wave', {mouth: 'smile', rShR: 2.2})], [0.95, pose('happy'), 'io'], [2, pose('happy')]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 3); apple.rotation.y = 1 + lt * 0.4;
    const go = ss(0.9, 1.1, lt); const x = 0.1 - Math.max(0, lt - 1.0) * 2.6; pip.root.position.set(x, 0, -1.35); pip.root.rotation.y = lerp(0, -Math.PI / 2, go);
    const p = poseAt(PK, lt); p.walk = lt * 9; p.walkAmt = go; pip.apply(lt, p);
    const spin = Math.pow(ss(0.9, 1.55, lt), 2); K.setClock(9.6 + spin * 40 * (lt - 0.9)); K.setNight(0.5 - 0.5 * Math.cos(Math.max(0, lt - 1.1) * 9) * ss(1.1, 1.3, lt));
    const k = sss(0, 1.55, lt); aim(cam, V(lerp(1.6, 0.6, k), lerp(1.8, 1.45, k), lerp(3.2, 1.6, k)), V(lerp(0.4, 0.05, k), lerp(1.7, 1.2, k), -0.2), lerp(38, 34, k));
    return {look: kLook(cam, lt < 0.9 ? pip.root.position.clone().add(V(0, 1.6, 0)) : apple.position)}; }};
}
// 3. ROT time-lapse with day/night strobing
export function shotRot() {
  const K = kitchen({pipOn: false}); const {scene, apple, APOS} = K; const cam = newCam(30, 0.03, 200); K.flies.forEach(f => f.visible = true);
  const pip = makeChar({seed: 41}); scene.add(pip.root);
  const PK = [[0, pose('curious', {headX: 0.3, spineX: 0.25, headZ: -0.2})], [1.05, pose('curious', {headX: 0.3, spineX: 0.3, headZ: -0.2})], [1.3, pose('worried', {rShF: 1.75, rShR: 0.25, rEl: 2.45, lShR: 0.9, lEl: 0.5, headX: 0.15, spineX: -0.08, lidHalf: 0.7, mouth: 'frown', browAng: -0.4, eyeS: 0.9, squash: 0.94}), 'back'], [2.2, pose('worried', {rShF: 1.75, rShR: 0.25, rEl: 2.45, lShR: 1.0, lEl: 0.4, headX: 0.1, spineX: -0.12, lidHalf: 0.75, mouth: 'frown', browAng: -0.45})]];
  const rt = new THREE.Vector3(), fw = new THREE.Vector3();
  return {scene, cam, update(lt, gt) { Wd.tickAll(scene, lt);
    const k = ss(0.1, 1.9, lt); apple.userData.setRot(k); apple.position.copy(APOS); apple.rotation.y = 0.6 + lt * 0.15;
    const sp = 6 + lt * 3; K.setNight(0.5 - 0.5 * Math.cos(lt * sp)); K.setClock(lt * 60);
    K.flies.forEach((f, i) => { const fa = ss(0.6 + i * 0.25, 1 + i * 0.25, lt); const a = lt * (3 + i) + i * 2; f.position.set(APOS.x + Math.cos(a) * 0.3, APOS.y + 0.1 + Math.sin(lt * 5 + i) * 0.08 + (1 - fa) * 2, APOS.z + Math.sin(a) * 0.3); f.rotation.y = -a; f.visible = fa > 0; });
    const o = lt * 0.18; aim(cam, V(APOS.x + Math.sin(o) * 1.25, APOS.y + 0.32, APOS.z + Math.cos(o) * 1.25), V(APOS.x, APOS.y - 0.02, APOS.z), 30);
    rt.set(Math.cos(o), 0, -Math.sin(o)); fw.set(Math.sin(o), 0, Math.cos(o));
    const lean = EASE.back(clamp((lt - 0.9) / 0.35)); pip.root.visible = lt > 0.85;
    pip.root.position.copy(APOS).addScaledVector(rt, lerp(-1.4, -0.45, lean)).addScaledVector(fw, -2.2); pip.root.position.y = -0.72; pip.root.rotation.y = o + 0.35;
    const pp = poseAt(PK, lt); pp.headY = 0.1; pip.apply(lt, pp); const hs = toScreen(pip.head.getWorldPosition(new THREE.Vector3()), cam);
    const as = toScreen(APOS.clone().add(V(0, 0.1, 0)), cam);
    const stink = (ctx) => { const a = ss(0.55, 0.9, lt); if (a <= 0) return; ctx.save(); ctx.globalAlpha = a * 0.9; ctx.lineCap = 'round';
      for (let i = 0; i < 3; i++) { const bx = as.x - 120 + i * 120, u = (lt * 0.8 + i * 0.33) % 1; ctx.strokeStyle = '#17141c'; ctx.lineWidth = 16; const path = () => { ctx.beginPath(); for (let k = 0; k <= 20; k++) { const y = as.y - 160 - u * 140 - k * 9; const x = bx + Math.sin(k * 0.6 + lt * 6 + i) * 18; k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } }; path(); ctx.stroke(); ctx.strokeStyle = '#9ad84a'; ctx.lineWidth = 9; path(); ctx.stroke(); }
      ctx.restore(); if (lt > 1.35) pill(ctx, 'EWW', Math.max(160, hs.x - 200), hs.y - 60, {size: 54, bg: '#9ad84a', a: ss(1.35, 1.5, lt), scale: 0.7 + 0.3 * EASE.back(clamp((lt - 1.35) / 0.2))}); };
    const days = Math.round(1 + 26 * Math.pow(ss(0.1, 1.9, lt), 1.3));
    const overlay = (ctx) => { stink(ctx); bigNumber(ctx, days < 7 ? `DAY ${days}` : `WEEK ${Math.floor(days / 7)}`, 540, 1530, {size: 110, a: ss(0, 0.15, lt), color: '#ffffff', sub: 'TIME-LAPSE'}); };
    return {look: kLook(cam, apple.position, {aperture: 0.0022, maxblur: 0.012}), overlay}; }};
}
// 4. MACRO: bacteria chew it up, atoms float free
export function atomMesh(color, size) {
  const g = new THREE.Group(); const c = outlined(new THREE.SphereGeometry(size, 20, 14), new THREE.MeshStandardMaterial({color, roughness: 0.3, emissive: color, emissiveIntensity: 0.35, envMap: ENV, envMapIntensity: 0.8}), 0.012 * size / 0.1);
  g.add(c); const gl = Wd.glow(color, size * 5, 0.5); g.add(gl);
  const rm = new THREE.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0.5});
  const rings = []; for (let i = 0; i < 2; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(size * 2, size * 0.04, 6, 48), rm); r.rotation.set(i * 1.1 + 0.4, i * 0.8, 0); g.add(r); rings.push(r);
    const e = new THREE.Mesh(new THREE.SphereGeometry(size * 0.18, 8, 6), new THREE.MeshBasicMaterial({color: 0xbfe8ff})); r.add(e); r.userData.e = e; }
  g.userData.tick = t => rings.forEach((r, i) => { const a = t * (3 + i) + i; r.userData.e.position.set(Math.cos(a) * size * 2, Math.sin(a) * size * 2, 0); });
  return g;
}
const ATOMS = [['CARBON', 0x555a66], ['OXYGEN', 0xff4a4a], ['HYDROGEN', 0xf0f4ff], ['NITROGEN', 0x4a7cff]];
export function shotMacro() {
  const scene = newScene({bg: 0x1a0e06, env: 0.3, fog: new THREE.Fog(0x2a1608, 6, 22)}); const cam = newCam(44, 0.03, 200);
  const Hs = (x, z) => 0.6 * (Wd.fbm(x * 0.25, z * 0.25, 5, 4) - 0.5) + 0.15 * Math.sin(x * 1.3) * Math.cos(z * 1.1);
  const ter = Wd.terrain(40, 140, Hs, (x, y, z) => { const n = Wd.fbm(x * 0.6, z * 0.6, 8, 3); return new THREE.Color(0.3 + n * 0.2, 0.15 + n * 0.08, 0.05); }, {flat: false, rough: 0.6}); scene.add(ter);
  scene.add(Wd.dust(200, V(14, 6, 14), 5, 0xffd8a0, 0.05));
  Wd.sunLight(scene, {color: 0xffd8b0, intensity: 2.2, pos: [3, 8, 4], target: [0, 0, 0], size: 8}); scene.add(new THREE.HemisphereLight(0xffc890, 0x301808, 0.9));
  const bm = new THREE.MeshStandardMaterial({color: 0x7ad65a, roughness: 0.35, envMap: ENV, envMapIntensity: 0.6, emissive: 0x2a6a1a, emissiveIntensity: 0.3});
  const bac = []; const r = rng(17);
  for (let i = 0; i < 16; i++) { const g = new THREE.Group(); const b = outlined(new THREE.CapsuleGeometry(0.12, 0.38, 6, 16), i % 3 ? bm : bm.clone(), 0.012); b.rotation.z = Math.PI / 2; g.add(b);
    if (i % 3 === 0) b.userData.mesh.material.color.setHex(0xb6e05a);
    for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), BLACK); e.position.set(0.26, 0.05, sx * 0.06); g.add(e); }
    const mo = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), new THREE.MeshBasicMaterial({color: 0x3a0a0a})); mo.position.set(0.3, -0.05, 0); g.add(mo); g.userData.mo = mo;
    const x = (r() - 0.5) * 7, z = (r() - 0.5) * 6 - 1; g.position.set(x, Hs(x, z) + 0.12, z); g.rotation.y = r() * TAU; g.userData.ph = r() * 6; scene.add(g); bac.push(g); }
  const atoms = []; for (let i = 0; i < 26; i++) { const [nm, c] = ATOMS[i % 4]; const a = atomMesh(c, nm === 'HYDROGEN' ? 0.07 : 0.1); const x = (r() - 0.5) * 5, z = (r() - 0.5) * 4 - 0.5; a.userData.b = V(x, Hs(x, z), z); a.userData.d = 0.3 + r() * 1.0; a.userData.nm = nm; scene.add(a); atoms.push(a); }
  const lab = [atoms[0], atoms[1], atoms[2], atoms[3]]; lab[0].userData.b.set(-0.9, Hs(-0.9, 0.6), 0.6); lab[1].userData.b.set(0.8, Hs(0.8, 0.9), 0.9); lab[2].userData.b.set(-0.2, Hs(-0.2, 1.4), 1.4); lab[3].userData.b.set(0.5, Hs(0.5, -0.4), -0.4);
  lab.forEach((a, i) => a.userData.d = 0.15 + i * 0.12);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    bac.forEach((g, i) => { const ph = g.userData.ph; g.children[0].scale.set(1 + 0.12 * Math.sin(lt * 8 + ph), 1, 1 - 0.1 * Math.sin(lt * 8 + ph)); g.rotation.y += 0.01 * Math.sin(ph); g.userData.mo.scale.set(0.6, 0.2 + 0.8 * Math.abs(Math.sin(lt * 11 + ph)), 1); g.translateX(0.008); g.position.y = Hs(g.position.x, g.position.z) + 0.12; const s = 1 - ss(1.7, 2.4, lt) * 0.7; g.scale.setScalar(s); });
    atoms.forEach(a => { const u = ss(0.8 + a.userData.d, 1.7 + a.userData.d, lt); const b = a.userData.b; a.position.set(b.x + Math.sin(lt + b.z) * 0.1 * u, b.y + u * (0.9 + (b.z + 3) * 0.12) + Math.sin(lt * 2 + b.x) * 0.06 * u, b.z); a.scale.setScalar(EASE.back(clamp(u * 1.5)) + 0.0001); a.visible = u > 0.01; });
    const k = sss(0, 3.35, lt); aim(cam, V(lerp(1.5, 0.2, k), lerp(2.8, 1.5, k), lerp(5.5, 3.6, k)), V(0, lerp(0.4, 1.35, k), 0.2), lerp(56, 44, k), 0.04);
    const overlay = (ctx) => { [[0, 0.15], [5, 0.55], [9, 0.95], [2, 1.3]].forEach(([bi, t0]) => { const bs = toScreen(bac[bi].position, cam); const a = ss(t0, t0 + 0.08, lt) * (1 - ss(t0 + 0.45, t0 + 0.6, lt)); if (bs.vis && a > 0) pill(ctx, 'NOM', bs.x, bs.y - 80, {size: 40, a, bg: '#b6e05a', scale: 0.6 + 0.4 * EASE.back(clamp((lt - t0) / 0.15))}); });
      lab.forEach((a, i) => { const s = toScreen(a.position, cam); const al = ss(1.7 + i * 0.12, 1.9 + i * 0.12, lt); if (s.vis) pill(ctx, a.userData.nm, s.x, s.y - 90, {size: 38, a: al, bg: ['#c8ccd8', '#ff8a8a', '#ffffff', '#9ab8ff'][i], scale: 0.7 + 0.3 * EASE.back(al)}); }); };
    return {look: {ao: false, focus: cam.position.distanceTo(V(0, 0.75 * k, 0.6)), aperture: 0.004, maxblur: 0.014, bloom: 0.7, bloomThreshold: 1.0, bloomRadius: 0.6, exposure: 1.05, vig: 0.45, flash: 0.6 * (1 - ss(0, 0.15, lt))}, overlay}; }};
}
// ============================================================ garden: atoms -> soil -> tree -> apples
export function garden(hot = false) {
  const scene = newScene({bg: 0x9fd4ff, env: 0.35, fog: new THREE.Fog(hot ? 0xff8a4a : 0xcfe9ff, 30, 120)});
  scene.add(hot ? Wd.gradientSky('#7a1a10', '#e0502a', '#ffb070', 300) : Wd.gradientSky('#4f9dff', '#9fd4ff', '#e8f6ff', 300));
  const H = (x, z) => 0.5 * (Wd.fbm(x * 0.05 + 3, z * 0.05 + 3, 2, 4) - 0.5) * Math.min(1, Math.hypot(x, z) / 6);
  scene.add(Wd.terrain(200, 140, H, (x, y, z) => { const n = Wd.fbm(x * 0.2, z * 0.2, 4, 3); return new THREE.Color(0.32 + n * 0.12, 0.58 + n * 0.15, 0.22); }));
  scene.add(Wd.grassField(16000, 18, H, {seed: 6, exclude: (x, z) => Math.hypot(x, z) < 0.9}));
  const soil = outlined(new THREE.CylinderGeometry(0.9, 0.95, 0.06, 32), Wd.std(0x5a3a22, 0.95), 0.01); soil.position.y = H(0, 0) + 0.01; scene.add(soil);
  const r = rng(4); for (let i = 0; i < 10; i++) { const a = r() * TAU, d = 9 + r() * 25; const t = Wd.tree({seed: 40 + i, scale: 1.4 + r()}); t.position.set(Math.cos(a) * d, H(Math.cos(a) * d, Math.sin(a) * d), Math.sin(a) * d - 8); scene.add(t); }
  for (let i = 0; i < 5; i++) { const c = Wd.puffyCloud(i + 3, 3 + r() * 2); c.position.set(-40 + i * 22, 28 + r() * 8, -70 - r() * 30); scene.add(c); }
  Wd.sunLight(scene, {intensity: 2.3, pos: [6, 10, 5], target: [0, 1, 0], size: 7}); scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x5a7a3a, 1.0));
  const hs = house({wall: 0xf2d6a0, roof: 0xc8553d, seed: 3}); hs.position.set(-9, H(-9, -14), -14); hs.rotation.y = 0.5; scene.add(hs);
  const fenceM = Wd.std(0xffffff, 0.6); for (let i = -9; i <= 9; i++) { const x = i * 0.55; const p = Wd.box(0.12, 0.8, 0.06, fenceM, 0.01); p.position.set(x, H(x, -5) + 0.4, -5); scene.add(p); }
  for (const y of [0.3, 0.6]) { const rl = Wd.box(10.4, 0.08, 0.05, fenceM, 0.01); rl.position.set(0, H(0, -5) + y, -5.04); scene.add(rl); }
  const fc = [0xff6a8a, 0xffd84a, 0xffffff, 0xb08aff, 0xff9a4a]; const fr2 = rng(31);
  for (let i = 0; i < 90; i++) { const a = fr2() * TAU, d = 1.6 + fr2() * 6; const x = Math.cos(a) * d, z = Math.sin(a) * d; if (z < -4.6) continue; const f = new THREE.Group(); const st = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.25), Wd.std(0x3f8a3a)); st.position.y = 0.12; f.add(st);
    const hd = outlined(new THREE.SphereGeometry(0.05, 10, 8), Wd.std(fc[i % 5], 0.5), 0.008); hd.scale.y = 0.6; hd.position.y = 0.26; f.add(hd); const ct = new THREE.Mesh(new THREE.SphereGeometry(0.022, 8, 6), Wd.std(0xffc020)); ct.position.y = 0.285; f.add(ct); f.position.set(x, H(x, z), z); scene.add(f); }
  const bflies = []; for (let i = 0; i < 3; i++) { const b = new THREE.Group(); const wm = new THREE.MeshStandardMaterial({color: [0xff8ad8, 0xffd84a, 0x8ad8ff][i], side: THREE.DoubleSide, roughness: 0.6});
    const w1 = new THREE.Mesh(new THREE.CircleGeometry(0.07, 12), wm); w1.position.x = 0.06; const p1 = new THREE.Group(); p1.add(w1); const p2 = p1.clone(); p2.scale.x = -1; b.add(p1, p2); b.add(new THREE.Mesh(new THREE.CapsuleGeometry(0.012, 0.06, 4, 6), BLACK)); b.children[2].rotation.x = Math.PI / 2;
    b.userData.tick = t => { p1.rotation.z = Math.sin(t * 22 + i) * 0.9; p2.rotation.z = -p1.rotation.z; const a = t * 0.5 + i * 2.1; b.position.set(Math.cos(a) * (2 + i), 0.9 + Math.sin(t * 1.7 + i) * 0.35, Math.sin(a) * (1.5 + i * 0.6)); b.rotation.y = -a; }; scene.add(b); }
  scene.traverse(o => { if (o.userData && o.userData.drift === undefined && o.parent === scene && o.type === 'Group' && o.position.y > 20) o.userData.drift = o.position.x; });
  const drifter = new THREE.Group(); drifter.userData.tick = t => scene.children.forEach(o => { if (o.userData.drift !== undefined) o.position.x = o.userData.drift + t * 1.2; }); scene.add(drifter);
  // the growing tree
  const tr = new THREE.Group(); tr.position.y = H(0, 0); scene.add(tr);
  const trunk = outlined(new THREE.CylinderGeometry(0.16, 0.26, 2.2, 10), Wd.std(0x7a5232, 0.9), 0.02); trunk.position.y = 1.1; tr.add(trunk);
  const crown = new THREE.Group(); crown.position.y = 2.4; tr.add(crown); const cr = rng(9); const blobs = [];
  for (let i = 0; i < 9; i++) { const b = outlined(new THREE.IcosahedronGeometry(0.55 + cr() * 0.35, 2), Wd.std(i % 2 ? 0x4caf50 : 0x3d9142, 0.8), 0.025); b.position.set((cr() - 0.5) * 1.5, (cr() - 0.2) * 0.9, (cr() - 0.5) * 1.3); b.castShadow = true; crown.add(b); blobs.push(b); }
  const fruit = []; for (let i = 0; i < 9; i++) { const a = makeApple(0.13, 20 + i); const ang = i / 9 * TAU + cr(); a.position.set(Math.cos(ang) * 1.05, -0.35 + cr() * 0.6, Math.sin(ang) * 0.95); a.userData.d = cr() * 0.4; crown.add(a); fruit.push(a); }
  const grow = (lt, t0) => { const g = EASE.out(clamp((lt - t0) / 1.6)); trunk.scale.set(lerp(0.15, 1, g), g + 0.001, lerp(0.15, 1, g)); trunk.position.y = 1.1 * g; crown.position.y = 2.4 * g;
    blobs.forEach((b, i) => b.scale.setScalar(EASE.back(clamp((lt - t0 - 0.5 - i * 0.07) / 0.5)) + 0.0001));
    fruit.forEach((a, i) => { const k = EASE.back(clamp((lt - t0 - 1.5 - a.userData.d) / 0.3)); a.scale.setScalar(k + 0.0001); });
    crown.rotation.z = Math.sin(lt * 1.3) * 0.03; };
  return {scene, H, tr, crown, fruit, grow, soil};
}
export function shotSoilTree() {
  const G = garden(); const {scene, H} = G; const cam = newCam(40, 0.05, 400);
  const r = rng(12); const atoms = []; for (let i = 0; i < 18; i++) { const [nm, c] = ATOMS[i % 4]; const a = atomMesh(c, 0.06); a.userData.p = V((r() - 0.5) * 1.4, 3 + r() * 2, (r() - 0.5) * 1.4); a.userData.d = r() * 0.5; scene.add(a); atoms.push(a); }
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    atoms.forEach(a => { const u = clamp((lt - a.userData.d) / 0.8); const p = a.userData.p; a.position.set(p.x * (1 - u * 0.5), lerp(p.y, H(0, 0) - 0.1, EASE.in(u)), p.z * (1 - u * 0.5)); a.visible = u < 1; });
    G.grow(lt, 1.0);
    const k = sss(0, 3.6, lt); aim(cam, V(Math.sin(k * 1.2 - 0.3) * lerp(3.5, 7.5, k), lerp(1.0, 3.2, k), Math.cos(k * 1.2 - 0.3) * lerp(3.5, 7.5, k)), V(0, lerp(0.6, 2.2, k), 0), 40);
    const sp = toScreen(V(0, H(0, 0), 0), cam);
    const overlay = (ctx) => { callout(ctx, 'SOIL', sp, 300, sp.y + 220, ss(0.6, 0.8, lt) * (1 - ss(1.3, 1.5, lt)), {bg: '#c8a070'}); };
    return {look: {ao: false, focus: cam.position.distanceTo(V(0, 1.5, 0)), aperture: 0.0012, maxblur: 0.008, bloom: 0.5, bloomThreshold: 1.5, bloomRadius: 0.5, exposure: 1.0, vig: 0.35, flash: 0.3 * (1 - ss(0, 0.15, lt))}, overlay}; }};
}
// 6. Pip picks an apple, bites it - the atoms become part of him
export function shotEat() {
  const G = garden(); const {scene, H, fruit, crown} = G; const cam = newCam(36, 0.05, 400); G.grow(10, 0);
  const pip = makeChar({seed: 33}); const h = H(1.4, 0.9); pip.root.position.set(1.4, h, 0.9); pip.root.rotation.y = -0.5; scene.add(pip.root);
  const held = makeApple(0.13, 77); scene.add(held);
  const sw = []; const r = rng(5); for (let i = 0; i < 40; i++) { const [, c] = ATOMS[i % 4]; const g = Wd.glow(c === 0x555a66 ? 0xffd070 : c, 0.18, 0.9); g.userData.ph = r() * TAU; g.userData.rr = 0.5 + r() * 0.5; g.userData.v = 0.8 + r(); scene.add(g); sw.push(g); }
  const chest = Wd.glow(0xffe8a0, 1.4, 0); scene.add(chest);
  const PK = [[0, pose('point', {rShF: 2.6, rShR: 0.3, rEl: 0.2, headX: -0.4, mouth: 'open'})], [0.45, pose('point', {rShF: 2.6, rShR: 0.3, rEl: 0.3, headX: -0.4})],
    [0.75, pose('happy', {rShF: 1.4, rShR: 0.1, rEl: 1.9, headX: 0.05, mouth: 'O'}), 'io'], [0.95, pose('happy', {rShF: 1.5, rShR: 0.05, rEl: 2.2, headX: 0.1, mouth: 'smile', lidHalf: 0.6}), 'io'],
    [1.25, pose('happy', {rShF: 0.6, rEl: 1.2, mouth: 'flat', lidHalf: 0.6})], [1.5, pose('shock', {lShF: 1.1, rShF: 1.1, lShR: 0.5, rShR: 0.5, lEl: 1.4, rEl: 1.4, headX: 0.45, mouth: 'O'}), 'back'], [3, pose('shock', {lShF: 1.1, rShF: 1.1, lShR: 0.5, rShR: 0.5, lEl: 1.4, rEl: 1.4, headX: 0.5, mouth: 'O'})]];
  const fr = fruit[0]; const hp = new THREE.Vector3();
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    const p = poseAt(PK, lt); if (lt > 0.95 && lt < 1.3) p.mouth = Math.floor(lt * 12) % 2 ? 'open' : 'flat'; pip.apply(lt, p);
    pip.arms[1].hand.getWorldPosition(hp);
    const grabbed = lt > 0.42; fr.visible = !grabbed; held.visible = grabbed && lt < 1.25; held.position.copy(hp).add(V(0, 0.08, 0)); held.scale.setScalar(lt > 1.0 ? 0.75 : 1);
    const c = pip.root.position.clone().add(V(0, 1.05, 0)); const into = ss(1.2, 2.3, lt);
    sw.forEach((g, i) => { const a = g.userData.ph + lt * 3 * g.userData.v; const rr = g.userData.rr * (1 - into) + 0.05; g.position.set(c.x + Math.cos(a) * rr, c.y + Math.sin(a * 0.7 + i) * 0.5 * (1 - into), c.z + Math.sin(a) * rr); g.material.opacity = 0.95 * ss(1.0, 1.3, lt) * (1 - ss(2.2, 2.45, lt)); });
    chest.position.copy(c).add(V(0, 0, 0.3)); chest.material.opacity = 0.8 * ss(2.0, 2.3, lt) * (0.75 + 0.25 * Math.sin(lt * 10));
    const k = sss(0, 2.4, lt); aim(cam, V(lerp(3.6, 3.3, k), h + lerp(1.5, 1.6, k), lerp(5.8, 4.6, k)), V(1.3, h + lerp(1.5, 1.25, k), 0.8), 36);
    const ps = toScreen(c, cam);
    const overlay = (ctx) => { callout(ctx, 'SAME ATOMS!', ps, 540, ps.y + 380, ss(1.75, 1.95, lt), {bg: '#ffe15a', size: 52}); };
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position) , aperture: 0.0016, maxblur: 0.01, bloom: 0.6, bloomThreshold: 1.3, bloomRadius: 0.6, exposure: 1.0, vig: 0.38}, overlay}; }};
}
// ============================================================ space: red giant
export function sunTex() { return canvasTex(512, 256, (g, w, h) => { const id = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const n = Wd.fbm(x / 22, y / 22, 31, 5), n2 = Wd.fbm(x / 6, y / 6, 7, 3); const v = 0.65 + 0.45 * n + 0.15 * n2; const i = (y * w + x) * 4; id.data[i] = 255 * Math.min(1, v * 1.1); id.data[i + 1] = 255 * Math.min(1, v * 0.95); id.data[i + 2] = 255 * Math.min(1, v * 0.8); id.data[i + 3] = 255; } g.putImageData(id, 0, 0); }); }
export function makeSun(R) { const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({map: sunTex(), color: 0xfff0c0, toneMapped: true}); const s = new THREE.Mesh(new THREE.SphereGeometry(R, 64, 32), m); g.add(s);
  const g1 = Wd.glow(0xffd070, R * 3.2, 0.9), g2 = Wd.glow(0xff9040, R * 6, 0.45); g.add(g1, g2); g.userData = {m, s, g1, g2}; return g; }
export function shotRedGiant() {
  const scene = newScene({bg: 0, env: 0.05}); const cam = newCam(40, 0.1, 6000); spaceBase(scene, {seed: 71, sky: 3000});
  const sun = makeSun(10); sun.position.set(-30, 10, -400); scene.add(sun);
  const earth = Wd.planet(5, {seed: 3, w: 2048}); earth.position.set(4, -4, 0); scene.add(earth); const moon = Wd.planet(1.2, {seed: 9, ocean: [150, 150, 150], deep: [120, 120, 120], land: [180, 180, 175], land2: [140, 140, 140], snow: false, clouds: false, atmoS: 0.2, w: 512}); moon.position.set(-9, 2, -12); scene.add(moon);
  const L = new THREE.DirectionalLight(0xfff0d0, 2.6); L.position.set(-30, 10, -400).normalize(); scene.add(L); scene.add(new THREE.AmbientLight(0x303050, 0.5));
  const yel = new THREE.Color(0xfff0c0), rd = new THREE.Color(0xff5030);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); earth.userData.spin(lt, 0.08); moon.userData.spin(lt, 0.05);
    const k = Math.pow(ss(1.6, 4.0, lt), 1.5); const s = lerp(1, 17, k); sun.scale.setScalar(s); sun.userData.m.color.copy(yel).lerp(rd, ss(1.4, 3.2, lt)); sun.userData.g1.material.color.copy(sun.userData.m.color); sun.userData.s.rotation.y = lt * 0.1;
    L.color.copy(sun.userData.m.color); L.intensity = 2.6 + k * 1.5;
    const ck = sss(0, 4.0, lt); aim(cam, V(lerp(18, 13, ck), lerp(2, 0, ck), lerp(26, 20, ck)), V(lerp(-2, -8, ck), lerp(2, 4, ck), -60), 40, -0.06);
    const yrs = 5e9 * Math.pow(ss(0.1, 1.6, lt), 1.2); const es = toScreen(earth.position, cam);
    const overlay = (ctx) => { bigNumber(ctx, fmt(Math.round(yrs / 1e7) * 1e7), 540, 1560, {size: 92, a: ss(0, 0.2, lt), color: lt > 1.6 ? '#ffe15a' : '#ffffff', sub: 'YEARS LATER'});
      callout(ctx, 'RED GIANT', toScreen(sun.position, cam), 300, 820, ss(3.0, 3.2, lt), {bg: '#ff8a5a', size: 48}); if (lt < 2.6) callout(ctx, 'EARTH', es, 820, es.y - 260, ss(0.4, 0.6, lt) * (1 - ss(2.3, 2.5, lt)), {size: 40}); };
    return {look: {ao: false, aperture: 0, bloom: 0.9, bloomThreshold: 0.85, bloomRadius: 0.7, exposure: 1.0, vig: 0.42}, overlay}; }};
}
export function shotEngulf() {
  const scene = newScene({bg: 0, env: 0.05}); const cam = newCam(42, 0.1, 6000); spaceBase(scene, {seed: 72, sky: 3000});
  const giant = makeSun(160); giant.userData.m.color.setHex(0xff6a3a); giant.userData.g1.material.color.setHex(0xff6a3a); giant.position.set(-200, 0, -60); giant.userData.g1.material.opacity = 0.3; giant.userData.g2.material.opacity = 0.12; scene.add(giant);
  const earth = Wd.planet(5, {seed: 3, w: 2048}); scene.add(earth); const em = earth.userData.mat;
  const L = new THREE.DirectionalLight(0xff8a50, 4); L.position.set(-1, 0.1, -0.2); scene.add(L); scene.add(new THREE.AmbientLight(0x402020, 0.4));
  const ash = []; const r = rng(3); for (let i = 0; i < 60; i++) { const g = Wd.glow(0xffa060, 0.5 + r() * 0.6, 0.8); g.userData.d = V(r() * 0.4 + 0.6, (r() - 0.5) * 0.8, (r() - 0.5) * 0.8).normalize(); g.userData.s = 3 + r() * 6; g.visible = false; scene.add(g); ash.push(g); }
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); earth.userData.spin(lt, 0.1); giant.userData.s.rotation.y = lt * 0.05;
    const k = sss(0, 2.4, lt); giant.position.x = lerp(-200, -158, k);
    const heat = ss(0.4, 2.1, lt); em.emissive.setRGB(1, 0.25, 0.05); em.emissiveIntensity = heat * 0.6; em.color.setRGB(1 - heat * 0.6, 1 - heat * 0.8, 1 - heat * 0.85); if (earth.userData.clouds) earth.userData.clouds.material.opacity = 1 - heat;
    earth.userData.atm.material.uniforms.c.value.setRGB(lerp(0.44, 1, heat), lerp(0.7, 0.4, heat), lerp(1, 0.2, heat));
    ash.forEach(g => { const u = lt - 1.3; g.visible = u > 0; if (u > 0) g.position.copy(g.userData.d).multiplyScalar(5 + u * g.userData.s); });
    aim(cam, V(lerp(14, 10, k), lerp(4, 2, k), lerp(24, 18, k)), V(lerp(-7, -3, k), 0, 0), 42, 0.05 + Math.sin(lt * 40) * 0.004 * heat);
    return {look: {ao: false, aperture: 0, bloom: 1.0, bloomThreshold: 0.8, bloomRadius: 0.7, exposure: 1.0, vig: 0.45, flash: ss(2.15, 2.5, lt)}}; }};
}
// 9. atoms blasted through a nebula
export function shotBlast() {
  const scene = newScene({bg: 0, env: 0.05}); const cam = newCam(50, 0.1, 6000); spaceBase(scene, {seed: 73, sky: 3000});
  [[-60, 20, -200, 300, 81, [255, 80, 160], [120, 80, 255]], [120, -40, -350, 400, 82, [255, 140, 60], [255, 60, 120]], [300, 30, -250, 350, 83, [60, 200, 255], [140, 255, 200]], [500, 0, -300, 420, 84, [200, 90, 255], [255, 120, 180]]]
    .forEach(([x, y, z, s, sd, a, b]) => { const n = Wd.nebula(sd, a, b, s, 0.6); n.position.set(x, y, z); scene.add(n); });
  const N = 900, r = rng(14), P0 = []; for (let i = 0; i < N; i++) P0.push(r() * 500 - 80, (r() - 0.5) * 60, (r() - 0.5) * 60 - 20, 0.5 + r());
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N * 3), 3));
  const pts = new THREE.Points(g, new THREE.PointsMaterial({color: 0xffc890, size: 1.0, map: Wd.glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); pts.frustumCulled = false; scene.add(pts);
  const lead = new THREE.Group(); scene.add(lead); const mine = []; for (let i = 0; i < 6; i++) { const [, c] = ATOMS[i % 4]; const a = atomMesh(c === 0x555a66 ? 0xffb040 : c, 0.5); a.position.set((i % 3 - 1) * 2.2, Math.floor(i / 3) * 2 - 1, (i % 2) * 1.5); lead.add(a); mine.push(a); }
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    const x = lt * 60; lead.position.set(x, Math.sin(lt * 1.3) * 2, 0); lead.rotation.x = lt * 0.6;
    const a = g.attributes.position; for (let i = 0; i < N; i++) { const sp = P0[i * 4 + 3]; a.setXYZ(i, P0[i * 4] + lt * 60 * sp * 1.2, P0[i * 4 + 1], P0[i * 4 + 2]); } a.needsUpdate = true;
    aim(cam, V(x - 14 + Math.sin(lt) * 2, 4 + Math.sin(lt * 0.7) * 1.5, 13), V(x + 4, 0, 0), 50, -0.1 + lt * 0.03);
    const ls = toScreen(lead.position, cam);
    const overlay = (ctx) => { pill(ctx, "YOUR APPLE'S ATOMS", 540, Math.max(900, ls.y + 330), {size: 44, a: ss(0.3, 0.5, lt) * (1 - ss(2.4, 2.7, lt)), bg: '#ffb35a'}); };
    return {look: {ao: false, aperture: 0, bloom: 1.0, bloomThreshold: 0.75, bloomRadius: 0.7, exposure: 1.0, vig: 0.42, flash: 0.8 * (1 - ss(0, 0.25, lt))}, overlay}; }};
}
// 10. a cloud collapses into a NEW STAR + planets
export function shotNewStar() {
  const scene = newScene({bg: 0, env: 0.05}); const cam = newCam(44, 0.1, 6000); spaceBase(scene, {seed: 74, sky: 3000});
  const n1 = Wd.nebula(91, [255, 120, 80], [255, 70, 160], 260, 0.5); n1.position.set(0, 0, -120); scene.add(n1);
  const N = 4000, r = rng(23), P0 = []; for (let i = 0; i < N; i++) { const d = 6 + Math.pow(r(), 0.7) * 40; P0.push(r() * TAU, d, (r() - 0.5) * 8, r()); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N * 3), 3)); const col = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) { const c = new THREE.Color().setHSL(lerp(0.02, 0.12, P0[i * 4 + 3]), 0.9, 0.6); col.set([c.r, c.g, c.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const disk = new THREE.Points(g, new THREE.PointsMaterial({size: 0.7, vertexColors: true, map: Wd.glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); disk.frustumCulled = false; disk.rotation.x = 0.35; scene.add(disk);
  const star = makeSun(2.2); star.scale.setScalar(0.0001); scene.add(star); const sl = new THREE.PointLight(0xffe0a0, 0, 200, 1.2); scene.add(sl);
  const pls = [[9, 0.9, 0x5ab0ff], [14, 1.3, 0xe0a060], [20, 0.7, 0xb0ffd0]].map(([d, s, c], i) => { const p = Wd.planet(s, {seed: 50 + i, ocean: new THREE.Color(c).toArray().map(v => v * 255), deep: new THREE.Color(c).toArray().map(v => v * 180), land: [200, 180, 140], land2: [160, 140, 110], clouds: false, w: 256, seg: 32, atmoS: 0.6}); p.userData.d = d; p.userData.ph = i * 2.1; scene.add(p); return p; });
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    const c = ss(0, 1.5, lt); const a = g.attributes.position;
    for (let i = 0; i < N; i++) { const ang = P0[i * 4] + lt * (8 / P0[i * 4 + 1]) * 3; const d = P0[i * 4 + 1] * lerp(1, 0.45, c) * (P0[i * 4 + 3] < 0.35 ? lerp(1, 0.05, c) : 1); a.setXYZ(i, Math.cos(ang) * d, P0[i * 4 + 2] * lerp(1, 0.12, c), Math.sin(ang) * d); } a.needsUpdate = true;
    const ign = EASE.back(clamp((lt - 1.35) / 0.4)); star.scale.setScalar(ign + 0.0001); sl.intensity = ign * 300;
    pls.forEach(p => { const k = EASE.back(clamp((lt - 1.7 - p.userData.ph * 0.1) / 0.4)); p.scale.setScalar(k + 0.0001); const an = p.userData.ph + lt * 6 / p.userData.d; p.position.set(Math.cos(an) * p.userData.d, 0, Math.sin(an) * p.userData.d).applyAxisAngle(V(1, 0, 0), 0.35); p.userData.spin(lt, 0.3); });
    const k = sss(0, 2.4, lt); aim(cam, V(lerp(10, 4, k), lerp(30, 12, k), lerp(55, 34, k)), V(0, 0, 0), 44, 0.05);
    const overlay = (ctx) => { callout(ctx, 'NEW STAR', toScreen(V(0, 0, 0), cam), 540, 620 + 820, ss(1.55, 1.75, lt), {bg: '#ffe15a', size: 50}); };
    return {look: {ao: false, aperture: 0, bloom: 1.1, bloomThreshold: 0.7, bloomRadius: 0.8, exposure: 1.0, vig: 0.42, flash: ss(1.3, 1.4, lt) * (1 - ss(1.4, 1.8, lt))}, overlay}; }};
}
// 11. Pip waits on an asteroid. And waits.
export function helmet(pip) { const h = new THREE.Mesh(new THREE.SphereGeometry(0.66, 40, 28), new THREE.MeshStandardMaterial({color: 0xcfe8ff, transparent: true, opacity: 0.05, roughness: 0.1, metalness: 0, envMap: ENV, envMapIntensity: 0.35, depthWrite: false})); h.position.y = 0.02; pip.head.add(h);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.05, 10, 32), Wd.std(0xdddddd, 0.3, 0.6)); rim.rotation.x = Math.PI / 2; rim.position.y = -0.48; pip.head.add(rim); return h; }
export function shotWait() {
  const scene = newScene({bg: 0, env: 0.25}); const cam = newCam(38, 0.05, 6000); const st = spaceBase(scene, {seed: 75, sky: 3000});
  const gx = Wd.galaxyPoints(120, 30000, 5, 3); gx.position.set(150, 90, -300); gx.rotation.set(1.0, 0, 0.3); scene.add(gx);
  const ast = Wd.rock(1.3, 0x6a6478, 31, 2, 0.6); scene.add(ast);
  const pip = makeChar({seed: 35}); helmet(pip); pip.beard.userData.mesh.material.color.setHex(0xb8b2a8); pip.root.position.set(0, 0.42, 0); pip.root.rotation.y = 0.2; scene.add(pip.root);
  const L = new THREE.DirectionalLight(0xfff0e0, 2.2); L.position.set(3, 4, 5); scene.add(L); scene.add(new THREE.AmbientLight(0x5060a0, 0.6));
  const sit = {lHip: 1.5, rHip: 1.5, lKnee: 1.5, rKnee: 1.5};
  const PK = [[0, pose('bored', sit)], [0.5, pose('bored', sit, {headZ: 0.2})], [0.8, pose('yawn', sit), 'io'], [1.5, pose('yawn', sit, {headX: -0.25})], [1.8, pose('bored', sit, {spineX: 0.15, headZ: -0.2, lidHalf: 1}), 'io'], [2.6, pose('bored', sit, {spineX: 0.2, headZ: -0.3, lidHalf: 1})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); const p = poseAt(PK, lt); p.beard = 0.7 * ss(0.5, 2.3, lt); p.gray = ss(1.0, 2.4, lt); pip.apply(lt, p); ast.rotation.y = lt * 0.05;
    gx.material.opacity = 0.85 * (1 - ss(1.2, 2.5, lt) * 0.7);
    const k = sss(0, 2.5, lt); aim(cam, V(lerp(1.6, 2.6, k), lerp(2.2, 2.6, k), lerp(4.4, 6.4, k)), V(0, lerp(1.7, 1.4, k), 0), 38, -0.05);
    const yrs = Math.pow(10, lerp(10, 14, Math.pow(ss(0.3, 2.2, lt), 0.9)));
    const overlay = (ctx) => { bigNumber(ctx, fmt(Math.round(yrs / 1e9) * 1e9), 540, 1530, {size: 70, a: ss(0.2, 0.4, lt), color: lt > 2.2 ? '#ffe15a' : '#ffffff', sub: 'YEARS', scale: lt > 2.2 ? 1 + 0.08 * Math.sin(clamp((lt - 2.2) / 0.25) * Math.PI) : 1}); };
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position), aperture: 0.0012, maxblur: 0.008, bloom: 0.7, bloomThreshold: 1.5, bloomRadius: 0.6, exposure: 1.0, vig: 0.42}, overlay}; }};
}
// 12. the last stars burn out
export function shotStarsOut() {
  const scene = newScene({bg: 0, env: 0.02}); const cam = newCam(50, 0.1, 6000);
  const gx = Wd.galaxyPoints(200, 60000, 8, 4); scene.add(gx); const cA = gx.geometry.attributes.color; const c0 = cA.array.slice(); const n = cA.count; const thr = new Float32Array(n); const r = rng(2); for (let i = 0; i < n; i++) thr[i] = r();
  const glowC = gx.children[0]; const bg = Wd.starPoints(3000, 2500, 77, 2.0); scene.add(bg);
  const others = []; for (let i = 0; i < 5; i++) { const o = Wd.galaxy(60 + r() * 40, i + 3); o.position.set((r() - 0.5) * 1600, (r() - 0.5) * 600 + 200, -900 - r() * 400); o.lookAt(0, 0, 0); scene.add(o); others.push(o); }
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); gx.rotation.y = lt * 0.06;
    const k = ss(0.4, 2.6, lt); for (let i = 0; i < n; i++) { const on = thr[i] > k ? 1 : (thr[i] > k - 0.08 ? 0.35 : 0); const red = thr[i] > k - 0.15 && thr[i] < k + 0.1 ? 1 : 0; cA.array[i * 3] = c0[i * 3] * on * (1 + red * 0.6); cA.array[i * 3 + 1] = c0[i * 3 + 1] * on * (1 - red * 0.4); cA.array[i * 3 + 2] = c0[i * 3 + 2] * on * (1 - red * 0.6); } cA.needsUpdate = true;
    glowC.material.opacity = 0.9 * (1 - k); bg.material.uniforms.fade.value = 1 - ss(0.3, 2.2, lt); others.forEach((o, i) => o.material.opacity = 0.8 * (1 - ss(0.3 + i * 0.25, 1.0 + i * 0.25, lt)));
    const ck = sss(0, 2.75, lt); aim(cam, V(lerp(60, 140, ck), lerp(170, 260, ck), lerp(260, 420, ck)), V(0, 0, 0), 50, 0.12);
    return {look: {ao: false, aperture: 0, bloom: 1.0, bloomThreshold: 0.6, bloomRadius: 0.8, exposure: 1.0, vig: 0.45}}; }};
}
// ============================================================ the dark era: cold dead stars -> iron
function deadStar(R, seed) {
  const t = canvasTex(512, 256, (g, w, h) => { const id = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const v = Wd.fbm(x / 30, y / 30, seed, 5); const i = (y * w + x) * 4; id.data[i] = 60 + v * 50; id.data[i + 1] = 50 + v * 40; id.data[i + 2] = 55 + v * 45; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); });
  const m = new THREE.MeshStandardMaterial({map: t, roughness: 0.95, metalness: 0, envMap: ENV, envMapIntensity: 0.1, bumpMap: t, bumpScale: 2});
  const s = new THREE.Mesh(new THREE.SphereGeometry(R, 96, 48), m); const g = new THREE.Group(); g.add(s); const o = new THREE.Mesh(new THREE.SphereGeometry(R, 48, 24), OUTLINE); o.scale.setScalar(1.015); g.add(o);
  const iron = new THREE.Color(0xb8bcc4), rockC = new THREE.Color(0xffffff);
  g.userData.setIron = (k) => { m.metalness = lerp(0, 0.75, k); m.roughness = lerp(0.95, 0.3, k); m.envMapIntensity = lerp(0.1, 1.4, k); m.color.copy(rockC).lerp(iron, k); m.bumpScale = lerp(2, 0.3, k); };
  g.userData.m = m; return g;
}
function bigExp(ctx, a, lt) { if (a <= 0.01) return; ctx.save(); ctx.globalAlpha = a; const sc = 0.8 + 0.2 * EASE.back(clamp(a)); ctx.translate(540, 1420); ctx.scale(sc, sc);
  ctx.font = '170px Pop'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.textAlign = 'right'; ctx.lineWidth = 20; ctx.strokeStyle = '#17141c'; ctx.strokeText('10', 0, 0); ctx.fillStyle = '#ffe15a'; ctx.fillText('10', 0, 0);
  ctx.font = '100px Pop'; ctx.textAlign = 'left'; ctx.lineWidth = 14; ctx.strokeText('1500', 6, -80); ctx.fillText('1500', 6, -80);
  ctx.font = '52px Pop'; ctx.textAlign = 'center'; ctx.lineWidth = 10; ctx.strokeText('YEARS', 0, 130); ctx.fillStyle = '#fff'; ctx.fillText('YEARS', 0, 130);
  ctx.font = '34px Pop'; ctx.lineWidth = 8; const s2 = 'a 1 with 1,500 zeros'; ctx.strokeText(s2, 0, 200); ctx.fillStyle = '#cfd8ff'; ctx.fillText(s2, 0, 200); ctx.restore(); }
export function shotDark() {
  const scene = newScene({bg: 0, env: 0.15}); const cam = newCam(40, 0.1, 6000);
  const st = Wd.starPoints(600, 2500, 78, 1.6); st.material.uniforms.fade.value = 0.25; scene.add(st);
  const balls = [[0, 0, 0, 6, 1], [-18, 8, -30, 4, 2], [22, -6, -45, 5, 3], [-6, -14, -70, 3, 4]].map(([x, y, z, R, s]) => { const b = deadStar(R, s); b.position.set(x, y, z); scene.add(b); return b; });
  const L = new THREE.DirectionalLight(0x9aa8ff, 3.2); L.position.set(4, 3, 5); scene.add(L); const L2 = new THREE.DirectionalLight(0xff6040, 2.2); L2.position.set(-5, -1, -3); scene.add(L2);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); balls.forEach((b, i) => b.rotation.y = lt * 0.05 * (i + 1));
    const k = sss(0, 3.05, lt); aim(cam, V(lerp(-6, 4, k), lerp(4, 2, k), lerp(34, 24, k)), V(0, 0, -10), 40, 0.06);
    const overlay = (ctx) => { bigExp(ctx, ss(0.8, 1.05, lt), lt); ctx.save(); ctx.globalAlpha = ss(1.3, 1.6, lt) * 0.85; ctx.font = '30px Pop'; ctx.textAlign = 'center'; ctx.fillStyle = '#9aa4c8'; ctx.fillText('*if protons never decay', 540, 1800); ctx.restore(); };
    return {look: {ao: false, aperture: 0, bloom: 0.6, bloomThreshold: 1.0, bloomRadius: 0.6, exposure: 1.15, vig: 0.5, flash: 0.15 * (1 - ss(0, 0.3, lt))}, overlay}; }};
}
export function shotIron() {
  const scene = newScene({bg: 0, env: 0.6}); const cam = newCam(40, 0.1, 6000);
  const st = Wd.starPoints(600, 2500, 79, 1.6); st.material.uniforms.fade.value = 0.25; scene.add(st);
  const b = deadStar(6, 1); scene.add(b);
  const L = new THREE.DirectionalLight(0xdde4ff, 3.0); L.position.set(4, 3, 5); scene.add(L); const L2 = new THREE.DirectionalLight(0xff8060, 2.0); L2.position.set(-5, -1, -3); scene.add(L2);
  const N = 300, r = rng(6), sp = []; for (let i = 0; i < N; i++) { const d = V(r() - .5, r() - .5, r() - .5).normalize(); sp.push(d.x * 6.05, d.y * 6.05, d.z * 6.05, r() * 6); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(sp.filter((_, i) => i % 4 < 3), 3)); const cl = new Float32Array(N * 3); g.setAttribute('color', new THREE.BufferAttribute(cl, 3));
  const spark = new THREE.Points(g, new THREE.PointsMaterial({size: 0.35, vertexColors: true, map: Wd.glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); b.add(spark);
  const fe = atomMesh(0xc8ccd8, 0.35); fe.position.set(9, 4, 0); scene.add(fe);
  const pip = makeChar({seed: 44}); helmet(pip); scene.add(pip.root); const PP = V(-0.6, 0.2, 7.3);
  const PK = [[0, pose('float')], [2.0, pose('float', {headX: -0.1})], [2.3, pose('pointFwd', {rShF: 1.3, rEl: 0.9, mouth: 'flat', headX: 0.05}), 'io'], [2.5, pose('pointFwd', {rShF: 1.6, rEl: 0.1, mouth: 'O'}), 'out'], [2.62, pose('pointFwd', {rShF: 1.3, rEl: 0.9, mouth: 'flat'}), 'in'], [2.75, pose('pointFwd', {rShF: 1.6, rEl: 0.1, mouth: 'O'}), 'out'], [3.1, pose('shock', {eyeS: 1.4, squash: 1.06}), 'back'], [3.7, pose('shock', {eyeS: 1.35})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); b.rotation.y = lt * 0.15;
    const pin = sss(1.2, 2.1, lt); pip.root.position.copy(PP).add(V(lerp(-3, 0, pin), lerp(-2.5, 0, pin) + Math.sin(lt * 1.5) * 0.08, lerp(3, 0, pin))); pip.root.rotation.set(0, Math.atan2(-pip.root.position.x, -pip.root.position.z), Math.sin(lt * 1.2) * 0.06);
    const pp = poseAt(PK, lt); pp.headZ = (pp.headZ || 0) + 0.15; pip.apply(lt, pp); pip.root.visible = lt > 1.15;
    const k = ss(0.3, 3.0, lt); b.userData.setIron(k);
    for (let i = 0; i < N; i++) { const ph = sp[i * 4 + 3]; const f = Math.max(0, Math.sin(lt * 9 + ph * 7)) ** 8 * (k > 0.02 && k < 0.98 ? 1 : 0); cl[i * 3] = f * 0.6; cl[i * 3 + 1] = f * 0.8; cl[i * 3 + 2] = f; } g.attributes.color.needsUpdate = true;
    fe.scale.setScalar(EASE.back(clamp((lt - 1.6) / 0.4)) + 0.0001); fe.position.y = 4 + Math.sin(lt * 2) * 0.3;
    const ck = sss(0, 3.7, lt); const a = lerp(0.9, -0.2, ck); aim(cam, V(Math.sin(a) * lerp(22, 17, ck), lerp(4, 2, ck), Math.cos(a) * lerp(22, 17, ck)), V(1.5 * ck, 1, 0), 40);
    const ks = toScreen(PP.clone().add(V(0.6, 1.4, -0.6)), cam);
    const overlay = (ctx) => { const fs = toScreen(fe.position, cam); callout(ctx, 'Fe = IRON', fs, Math.min(800, fs.x), fs.y - 230, ss(1.7, 1.9, lt), {bg: '#d8dce8', size: 50});
      for (const t0 of [2.5, 2.75]) { const a = ss(t0, t0 + 0.05, lt) * (1 - ss(t0 + 0.4, t0 + 0.55, lt)); if (a > 0) bigNumber(ctx, 'CLANG!', ks.x + (t0 > 2.6 ? 60 : -20), ks.y - (t0 > 2.6 ? 200 : 120), {size: 80, a, color: '#e8ecf4', scale: 0.7 + 0.3 * EASE.back(clamp((lt - t0) / 0.12))}); } };
    return {look: {ao: false, aperture: 0, bloom: 0.7, bloomThreshold: 1.0, bloomRadius: 0.6, exposure: 1.1, vig: 0.48}, overlay}; }};
}
// 13. iron collapses into a black hole, which evaporates
export function shotBlackHole() {
  const scene = newScene({bg: 0, env: 0.6}); const cam = newCam(40, 0.1, 6000);
  const st = Wd.starPoints(800, 2500, 80, 1.6); st.material.uniforms.fade.value = 0.3; scene.add(st);
  const b = deadStar(6, 1); b.userData.setIron(1); scene.add(b);
  const L = new THREE.DirectionalLight(0xdde4ff, 3.0); L.position.set(4, 3, 5); scene.add(L); const L2 = new THREE.DirectionalLight(0xff8060, 2.0); L2.position.set(-5, -1, -3); scene.add(L2);
  const bh = new THREE.Mesh(new THREE.SphereGeometry(3, 48, 32), new THREE.MeshBasicMaterial({color: 0x000000})); bh.scale.setScalar(0.0001); scene.add(bh);
  const diskT = canvasTex(512, 512, (g, w, h) => { for (let r = 256; r > 0; r -= 1) { const u = r / 256; const a = u < 0.42 ? 0 : Math.pow(1 - (u - 0.42) / 0.58, 1.5); const c = new THREE.Color().setHSL(lerp(0.12, 0.02, (u - 0.42) / 0.58), 1, lerp(0.75, 0.45, u)); g.fillStyle = `rgba(${c.r * 255 | 0},${c.g * 255 | 0},${c.b * 255 | 0},${a})`; g.beginPath(); g.arc(256, 256, r, 0, TAU); g.fill(); }
    g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 40; i++) { g.strokeStyle = `rgba(0,0,0,${0.15 + Math.random() * 0.2})`; g.lineWidth = 2 + Math.random() * 4; const r = 120 + Math.random() * 130; g.beginPath(); g.arc(256, 256, r, Math.random() * 6, Math.random() * 6 + 1.5); g.stroke(); } });
  const disk = new THREE.Mesh(new THREE.PlaneGeometry(22, 22), new THREE.MeshBasicMaterial({map: diskT, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false})); disk.rotation.x = -Math.PI / 2 + 0.25; scene.add(disk);
  const halo = new THREE.Mesh(new THREE.RingGeometry(3.05, 3.6, 64), new THREE.MeshBasicMaterial({color: 0xffd090, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false})); scene.add(halo);
  const N = 500, r = rng(9), dirs = []; for (let i = 0; i < N; i++) dirs.push(V(r() - .5, r() - .5, r() - .5).normalize(), r());
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N * 3), 3));
  const hawk = new THREE.Points(g, new THREE.PointsMaterial({color: 0xbfe0ff, size: 0.45, map: Wd.glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); hawk.frustumCulled = false; scene.add(hawk);
  const pip = makeChar({seed: 45}); helmet(pip); scene.add(pip.root); scene.traverse(o => { if (o.isDirectionalLight) o.intensity *= 0.4; });
  const PK = [[0, pose('float', {mouth: 'smile'})], [1.55, pose('float', {mouth: 'smile'})], [1.75, pose('shock', {spineX: -0.3}), 'back'], [2.35, pose('shock', {spineX: -0.35, sweat: 1})], [2.5, pose('float', {lShF: 2.4, rShF: -0.6, lHip: 0.8, rHip: -0.5, mouth: 'O', sweat: 1, browAng: -0.4}), 'io'], [3.8, pose('float', {lShF: 2.4, rShF: -0.6, lHip: 0.8, rHip: -0.5, mouth: 'O', sweat: 1})]];
  const toBH = new THREE.Vector3();
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    const pull = ss(1.4, 2.1, lt) * (1 - ss(2.4, 2.8, lt)); const away = Math.max(0, lt - 2.45);
    const P = V(-2.6 + away * 1.2 + pull * 0.8, 2.2 + away * 1.2, 7 + away * 0.8); pip.root.position.copy(P); toBH.copy(P).negate().normalize();
    pip.root.rotation.set(0, Math.atan2(-P.x, -P.z) + (lt > 2.45 ? Math.PI : 0), 0); pip.root.rotation.z = -pull * 0.9 + Math.sin(away * 9) * 0.15 * (away > 0 ? 1 : 0);
    pip.scaler.scale.set(1 - pull * 0.35, 1 + pull * 0.9, 1 - pull * 0.35);
    const pp = poseAt(PK, lt); if (lt > 2.45) { pp.lShF += Math.sin(lt * 16) * 0.9; pp.rShF -= Math.sin(lt * 16) * 0.9; pp.lHip = Math.sin(lt * 14) * 0.7; pp.rHip = -pp.lHip; } pip.apply(lt, pp); pip.root.visible = lt > 1.25 && lt < 4.0;
    const col = EASE.inback(clamp((lt - 0.6) / 0.6)); b.scale.setScalar(Math.max(0.0001, 1 - col)); b.rotation.y = lt * (0.15 + col * 6);
    const ev = ss(2.7, 4.15, lt); const bs = EASE.back(clamp((lt - 1.15) / 0.35)) * (1 - ev) + 0.0001; bh.scale.setScalar(bs);
    disk.scale.setScalar(bs); disk.material.opacity = 1 - ss(2.4, 3.2, lt); disk.rotation.z = -lt * 0.8;
    halo.scale.setScalar(bs); halo.lookAt(cam.position); halo.material.opacity = 0.9;
    const a = g.attributes.position; for (let i = 0; i < N; i++) { const d = dirs[i * 2], ph = dirs[i * 2 + 1]; const u = ((lt * 0.8 + ph) % 1); const on = lt > 2.6 && lt < 4.15 ? 1 : 0; const R0 = 3 * bs; a.setXYZ(i, d.x * (R0 + u * 8) * on, d.y * (R0 + u * 8) * on, d.z * (R0 + u * 8) * on); } a.needsUpdate = true; hawk.material.opacity = ss(2.6, 2.9, lt) * (1 - ss(4.0, 4.2, lt));
    const k = sss(0, 4.3, lt); aim(cam, V(lerp(4, -3, k), lerp(3, 4.5, k), lerp(20, 16, k)), V(0, 0, 0), 40, -0.05);
    const ns = toScreen(pip.root.position.clone().add(V(0, 2.4, 0)), cam);
    const overlay = (ctx) => { if (ns.vis) pill(ctx, 'NOPE!', Math.min(900, Math.max(180, ns.x)), Math.max(760, ns.y), {size: 56, bg: '#ff8a8a', a: ss(2.5, 2.6, lt) * (1 - ss(3.6, 3.8, lt)), scale: 0.6 + 0.4 * EASE.back(clamp((lt - 2.5) / 0.2))});
      const s = toScreen(V(0, 0, 0), cam); pill(ctx, 'BLACK HOLE', 540, s.y + 400, {size: 50, a: ss(1.3, 1.5, lt) * (1 - ss(2.5, 2.7, lt)), bg: '#ffb35a'}); pill(ctx, 'EVAPORATING…', 540, s.y + 400, {size: 50, a: ss(2.8, 3.0, lt) * (1 - ss(3.9, 4.1, lt)), bg: '#bfe0ff'}); };
    return {look: {ao: false, aperture: 0, bloom: 1.0, bloomThreshold: 0.7, bloomRadius: 0.8, exposure: 1.1, vig: 0.5, flash: 0.9 * ss(1.05, 1.15, lt) * (1 - ss(1.15, 1.45, lt)) + ss(4.0, 4.12, lt) * (1 - ss(4.12, 4.37, lt)) * 0.9}, overlay}; }};
}
// recap cut: reuse a shot at an offset, with a word stamp
export function cut(builder, off, word, color = '#ffe15a') {
  return () => { const s = builder(); return {scene: s.scene, cam: s.cam, update(lt, gt) { const r = s.update(lt + off, gt); r.overlay = (ctx) => { if (word) bigNumber(ctx, word, 540, 1450, {size: 120, color, scale: 0.85 + 0.15 * EASE.back(clamp(lt / 0.15))}); }; r.look = {...r.look, flash: Math.max(r.look.flash || 0, 0.5 * (1 - ss(0, 0.12, lt)))}; return r; }}; };
}
export function shotNothing() {
  const scene = newScene({bg: 0, env: 0}); const cam = newCam(40, 0.1, 100); const g = Wd.glow(0xbfe0ff, 2, 0.9); scene.add(g);
  return {scene, cam, update(lt) { g.scale.setScalar(lerp(2, 0.01, ss(0.1, 0.9, lt))); g.material.opacity = 1 - ss(0.5, 0.95, lt); aim(cam, V(0, 0, 10), V(0, 0, 0), 40);
    return {look: {ao: false, aperture: 0, bloom: 1, bloomThreshold: 0.5, bloomRadius: 0.8, exposure: 1, vig: 0.5}}; }};
}
// 15. back in the kitchen: an apple = everything
export function shotEverything() {
  const K = kitchen(); const {scene, pip, apple, APOS} = K; const cam = newCam(34, 0.03, 200); K.setClock(9.6); pip.root.position.set(-1.0, 0, -1.2); pip.root.rotation.y = 0.45;
  const icons = new THREE.Group(); icons.position.copy(APOS); scene.add(icons);
  const it = []; const add = (o, i) => { const p = new THREE.Group(); p.add(o); icons.add(p); it.push(p); };
  const t = Wd.tree({scale: 0.12, seed: 3}); t.position.y = -0.1; add(t);
  const s = makeSun(0.05); add(s); const pl = Wd.planet(0.06, {seed: 3, w: 256, seg: 24, clouds: false}); add(pl);
  const bh = new THREE.Group(); bh.add(new THREE.Mesh(new THREE.SphereGeometry(0.04, 20, 12), new THREE.MeshBasicMaterial({color: 0}))); const hr = new THREE.Mesh(new THREE.RingGeometry(0.05, 0.09, 32), new THREE.MeshBasicMaterial({color: 0xffb35a, side: THREE.DoubleSide, toneMapped: false})); hr.rotation.x = -1.2; bh.add(hr); add(bh);
  const fe = atomMesh(0xc8ccd8, 0.035); add(fe); const mini = makeChar({seed: 2}); mini.root.scale.setScalar(0.06); mini.root.position.y = -0.06; add(mini.root);
  const rim = Wd.glow(0xffe0a0, 0.9, 0); rim.position.copy(APOS); scene.add(rim);
  const PK = [[0, pose('hips', {mouth: 'smile', headX: 0.25, headY: -0.3})], [0.9, pose('hips', {mouth: 'smile', headX: 0.25, headY: -0.3})], [1.2, pose('imagine', {headX: 0.2, headY: -0.3}), 'back'], [4.3, pose('imagine', {headX: 0.2, headY: -0.3, mouth: 'smile'})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); apple.rotation.y = lt * 0.5; pip.apply(lt, poseAt(PK, lt)); mini.apply(lt, poseAt([[0, pose('wave')]], 0));
    it.forEach((p, i) => { const a = i / it.length * TAU + lt * 1.1; const k = EASE.back(clamp((lt - 1.4 - i * 0.12) / 0.35)); p.position.set(Math.cos(a) * 0.42, 0.12 + Math.sin(a * 2) * 0.06, Math.sin(a) * 0.42); p.scale.setScalar(k + 0.0001); p.rotation.y = lt; });
    rim.material.opacity = 0.6 * ss(1.2, 1.8, lt);
    const k = sss(0, 4.3, lt); aim(cam, V(lerp(1.7, 0.3, k), lerp(1.9, 1.42, k), lerp(4.4, 1.6, k)), V(lerp(-0.3, 0.05, k), lerp(1.55, 1.25, k), 0), lerp(38, 34, k), 0.02);
    return {look: kLook(cam, lt < 1 ? pip.root.position.clone().add(V(0, 1.6, 0)) : apple.position, {ao: false, flash: 0.4 * (1 - ss(0, 0.2, lt))})}; }};
}
export function shotWave() {
  const K = kitchen(); const {scene, pip, apple, APOS} = K; const cam = newCam(36, 0.03, 200); K.setClock(9.7); pip.root.position.set(-0.3, 0, -0.85); pip.root.rotation.y = 0.1;
  const PK = [[0, pose('happy', {rShF: 1.2, rEl: 0.6})], [0.3, pose('wave', {mouth: 'open', lShF: 1.3, lEl: 1.4, lShR: 0.2}), 'back'], [5, pose('wave', {mouth: 'smile', lShF: 1.3, lEl: 1.4, lShR: 0.2})]];
  const hp = new THREE.Vector3();
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); const p = poseAt(PK, lt); p.rShR += Math.sin(lt * 9) * 0.25 * ss(0.3, 0.6, lt); pip.apply(lt, p);
    pip.arms[0].hand.getWorldPosition(hp); apple.position.copy(APOS).lerp(hp.add(V(0, 0.15, 0.05)), ss(0, 0.3, lt)); apple.rotation.y = lt;
    const k = sss(0, 4.4, lt); aim(cam, V(lerp(0.9, 0.5, k), lerp(1.7, 1.75, k), lerp(4.4, 3.4, k)), V(-0.2, 1.55, -0.5), 36);
    const fade = ss(3.7, 4.45, lt);
    const overlay = (ctx) => { const a = ss(0.5, 0.8, lt) * (1 - fade); pill(ctx, 'FOLLOW PIP FOR MORE', 540, 1480, {size: 64, a, bg: '#ffe15a', scale: 0.85 + 0.15 * EASE.back(clamp((lt - 0.5) / 0.35))}); };
    return {look: kLook(cam, pip.root.position.clone().add(V(0, 1.6, 0)), {fade}), overlay}; }};
}

// HOT: the red giant fills the sky; Pip in sunglasses, sweating, fanning himself
export function shotHot() {
  const G = garden(true); const {scene, H} = G; G.grow(10, 0); const cam = newCam(34, 0.05, 2000);
  scene.traverse(o => { if (o.isDirectionalLight) { o.color.setHex(0xff7040); o.intensity = 3.2; o.position.set(-6, 5, -10); } if (o.isHemisphereLight) { o.color.setHex(0xff9a6a); o.groundColor.setHex(0x5a2a10); } });
  const sun = makeSun(70); sun.userData.m.color.setHex(0xff5a30); sun.userData.g1.material.color.setHex(0xff6a3a); sun.userData.g1.material.opacity = 0.5; sun.userData.g2.material.opacity = 0.25; sun.position.set(-40, 25, -260); scene.add(sun);
  const pip = makeChar({seed: 46}); const h = H(1.6, 1.2); pip.root.position.set(1.6, h, 1.2); pip.root.rotation.y = 0.9; scene.add(pip.root);
  const sg = new THREE.MeshStandardMaterial({color: 0x101018, roughness: 0.1, metalness: 0.6, envMap: ENV, envMapIntensity: 1.2});
  for (const sx of [-1, 1]) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.13, 20, 12), sg); l.scale.set(1.15, 0.8, 0.35); l.position.set(sx * 0.17, 0.05, 0.47); pip.head.add(l); }
  const br = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.025, 0.03), sg); br.position.set(0, 0.08, 0.5); pip.head.add(br);
  const PK = [[0, pose('shade', {lidHalf: 0, mouth: 'flat'})], [0.5, pose('shade', {mouth: 'flat', headX: -0.2})], [0.75, pose('worried', {lShR: 1.1, lEl: 1.6, lShF: 0.6, rShR: 0.2, mouth: 'O', sweat: 1, headX: -0.15, browAng: -0.4}), 'back'], [2, pose('worried', {lShR: 1.1, lEl: 1.6, lShF: 0.6, mouth: 'O', sweat: 1, browAng: -0.4})]];
  const drops = []; for (let i = 0; i < 5; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshStandardMaterial({color: 0x9ad8ff, roughness: 0.1})); d.scale.y = 1.5; d.userData.ph = i * 0.21; scene.add(d); drops.push(d); }
  const hp = new THREE.Vector3();
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); const p = poseAt(PK, lt); if (lt > 0.75) p.lEl += Math.sin(lt * 24) * 0.45; pip.apply(lt, p);
    pip.head.getWorldPosition(hp); drops.forEach(d => { const u = ((lt + d.userData.ph) * 1.4) % 1; d.visible = lt > 0.7; d.position.set(hp.x + (d.userData.ph - 0.4) * 1.1, hp.y + 0.2 - u * 0.9, hp.z + 0.2); });
    sun.scale.setScalar(1 + lt * 0.08); sun.userData.s.rotation.y = lt * 0.05;
    const k = sss(0, 1.6, lt); aim(cam, V(lerp(3.2, 2.9, k), h + lerp(0.6, 0.45, k), lerp(4.4, 3.9, k)), V(lerp(0.6, 1.0, k), h + lerp(2.1, 1.75, k), 0), 34, 0.05 + Math.sin(lt * 37) * 0.002);
    const overlay = (ctx) => { ctx.save(); const g = ctx.createLinearGradient(0, 0, 0, 1920); g.addColorStop(0, 'rgba(255,90,30,0.18)'); g.addColorStop(1, 'rgba(255,160,60,0.05)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920); ctx.restore();
      const a = ss(0.8, 0.95, lt); pill(ctx, 'KINDA WARM…', 540, 1500, {size: 50, a, bg: '#ffe15a', scale: 0.7 + 0.3 * EASE.back(clamp((lt - 0.8) / 0.2))}); };
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position) + 0.3, aperture: 0.0018, maxblur: 0.01, bloom: 0.8, bloomThreshold: 1.1, bloomRadius: 0.7, exposure: 1.0, vig: 0.45, flash: 0.4 * (1 - ss(0, 0.15, lt))}, overlay}; }};
}
