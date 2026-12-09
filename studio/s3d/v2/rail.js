// Original railroad world for "Why Train Tracks Have Gaps": desert canyon set, jointed / welded / modern track,
// bendable rails (sun kink), train, props, and the cast (Pip in work gear + Boss Bolt).
import * as THREE from 'three';
import {ENV, lerp, clamp, ss, sss, V, rng, canvasTex, EASE} from './engine.js';
import {makeChar, poseAt, pose, outlined, BLACK, OUTLINE} from './char.js';
import * as Wd from './world.js';
import {newScene} from './kit.js';
import {blobShadow} from './rig.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const TAU = Math.PI * 2;
export const RAIL_TOP = 0.6, GAUGE = 0.75, SEC = 13, GAP = 0.16, TIE = 0.65;
const std = (c, r = 0.7, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, envMap: ENV, envMapIntensity: 0.35, ...o});

// ---------------------------------------------------------------- textures (cached)
const T = {};
const tx = (k, f) => T[k] || (T[k] = f());
const strataTex = () => tx('strata', () => canvasTex(512, 1024, (g, w, h) => { const id = g.createImageData(w, h); const bands = [[176, 64, 40], [204, 92, 52], [222, 128, 70], [236, 170, 110], [196, 78, 46], [168, 58, 38], [230, 150, 90], [214, 110, 60], [245, 196, 140], [186, 70, 44]];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const wob = Wd.fbm(x / 90, y / 300, 3, 3) * 60; const bi = Math.floor(((y + wob) / h) * 22) % bands.length; const b = bands[bi], n = Wd.fbm(x / 14, y / 6, 8, 3);
    const k = 0.82 + n * 0.32; const i = (y * w + x) * 4; id.data[i] = b[0] * k; id.data[i + 1] = b[1] * k; id.data[i + 2] = b[2] * k; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); }));
const gravelTex = () => tx('gravel', () => { const t = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#8a8178'; g.fillRect(0, 0, w, h); const r = rng(3);
  for (let i = 0; i < 1400; i++) { const c = [[120, 112, 104], [150, 140, 128], [96, 90, 86], [170, 158, 140], [110, 96, 84]][i % 5]; const s = 2 + r() * 6; g.fillStyle = `rgb(${c[0] + r() * 20},${c[1] + r() * 20},${c[2] + r() * 20})`; g.beginPath(); g.ellipse(r() * w, r() * h, s, s * (0.6 + r() * 0.4), r() * 3, 0, TAU); g.fill(); } }); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; });
const woodTex = () => tx('wood', () => canvasTex(128, 32, (g, w, h) => { g.fillStyle = '#6a4a32'; g.fillRect(0, 0, w, h); const r = rng(5); for (let i = 0; i < 14; i++) { g.strokeStyle = `rgba(${40 + r() * 30},${28 + r() * 20},${18},0.6)`; g.lineWidth = 1 + r() * 1.5; g.beginPath(); const y = r() * h; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + r() * 6 - 3, w * 0.7, y + r() * 6 - 3, w, y + r() * 4 - 2); g.stroke(); }
  g.fillStyle = 'rgba(30,20,12,0.5)'; g.fillRect(0, 0, 3, h); g.fillRect(w - 3, 0, 3, h); }));
const sandTex = () => tx('sand', () => { const t = canvasTex(256, 256, (g, w, h) => { const id = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const n = Wd.fbm(x / 30, y / 30, 2, 4) * 0.6 + Wd.vnoise(x / 2.5, y / 2.5, 9) * 0.4; const i = (y * w + x) * 4;
  id.data[i] = 214 + n * 30; id.data[i + 1] = 156 + n * 28; id.data[i + 2] = 102 + n * 20; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); }); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; });
const concreteTex = () => tx('conc', () => canvasTex(64, 64, (g, w, h) => { g.fillStyle = '#b8b4ac'; g.fillRect(0, 0, w, h); const r = rng(8); for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(${90 + r() * 80},${90 + r() * 80},${88 + r() * 70},0.5)`; g.fillRect(r() * w, r() * h, 1.5, 1.5); } }));
export function labelTex(lines, {w = 512, h = 256, bg = '#f4efe2', fg = '#2a2018', font = 'bold 54px Pop', border = '#2a2018'} = {}) { return canvasTex(w, h, (g) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = border; g.lineWidth = 10; g.strokeRect(6, 6, w - 12, h - 12); g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = font;
  lines.forEach((l, i) => g.fillText(l, w / 2, h / 2 + (i - (lines.length - 1) / 2) * parseInt(font.match(/\d+/)[0]) * 1.15)); }); }

// ---------------------------------------------------------------- rails (bendable)
const railGeo = (len, seg) => { const parts = [new THREE.BoxGeometry(0.085, 0.065, len, 1, 1, seg), new THREE.BoxGeometry(0.028, 0.1, len, 1, 1, seg), new THREE.BoxGeometry(0.15, 0.03, len, 1, 1, seg)];
  parts[0].translate(0, 0.1475, 0); parts[1].translate(0, 0.08, 0); parts[2].translate(0, 0.015, 0); return mergeGeometries(parts); };
export function railMat(o = {}) { return std(0x8a8c94, 0.32, 0.85, {envMapIntensity: 1.0, ...o}); }
// track: z from z0 down to z1 (z0 > z1). style: 'joint' | 'welded' | 'modern'
export function track({z0 = 40, z1 = -320, style = 'joint', seed = 1, bendSeg = 0} = {}) {
  const g = new THREE.Group(); const r = rng(seed); const len = z0 - z1;
  // ballast bed (trapezoid prism)
  const sh = new THREE.Shape(); sh.moveTo(-2.4, 0); sh.lineTo(2.4, 0); sh.lineTo(1.75, 0.3); sh.lineTo(-1.75, 0.3); sh.closePath();
  const bg = new THREE.ExtrudeGeometry(sh, {depth: len, bevelEnabled: false}); bg.translate(0, 0, -z0); bg.scale(1, 1, -1);
  const uv = bg.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 0.6, uv.getY(i) * 0.6);
  const gt = gravelTex().clone(); gt.needsUpdate = true; gt.repeat.set(1, 1);
  const bed = new THREE.Mesh(bg, std(0xffffff, 0.95, 0, {map: gt})); bed.receiveShadow = true; g.add(bed);
  // ties
  const nT = Math.floor(len / TIE); const modern = style === 'modern';
  const tieG = modern ? new THREE.BoxGeometry(2.7, 0.16, 0.3) : new THREE.BoxGeometry(2.6, 0.13, 0.24);
  const tieM = modern ? std(0xffffff, 0.9, 0, {map: concreteTex()}) : std(0xffffff, 0.85, 0, {map: woodTex()});
  const ties = new THREE.InstancedMesh(tieG, tieM, nT); ties.castShadow = true; ties.receiveShadow = true; const tieData = [];
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), Sv = new THREE.Vector3(), Pv = new THREE.Vector3(), C = new THREE.Color();
  for (let i = 0; i < nT; i++) { const z = z0 - (i + 0.5) * TIE; const d = [z, (r() - 0.5) * 0.12, (r() - 0.5) * 0.05, (r() - 0.5) * 0.02, 0.9 + r() * 0.2]; tieData.push(d); C.setScalar(modern ? 0.95 + r() * 0.1 : d[4]); ties.setColorAt(i, C); }
  g.add(ties);
  // tie plates + spikes / modern clips (instanced)
  const plates = new THREE.InstancedMesh(new THREE.BoxGeometry(0.3, 0.02, 0.2), std(0x4a4440, 0.6, 0.5), nT * 2); const spikes = new THREE.InstancedMesh(modern ? new THREE.TorusGeometry(0.06, 0.018, 6, 12, Math.PI) : new THREE.CylinderGeometry(0.018, 0.018, 0.05, 6), modern ? std(0x30343a, 0.4, 0.7) : std(0x3a3430, 0.5, 0.6), nT * 4);
  g.add(plates, spikes);
  // rails per section
  const rm = railMat(); const rails = []; const nS = Math.ceil(len / SEC);
  for (let s = 0; s < nS; s++) { const za = z0 - s * SEC, zb = Math.max(z1, za - SEC); const L = (za - zb) - (style === 'joint' ? GAP : 0); const zc = (za + zb) / 2;
    for (const sx of [-1, 1]) { const geo = railGeo(L, bendSeg || 1); const m = new THREE.Mesh(geo, rm); m.position.set(sx * GAUGE, RAIL_TOP - 0.18, zc); m.castShadow = true; m.receiveShadow = true; m.userData.base = geo.attributes.position.array.slice(); m.userData.sx = sx; g.add(m); rails.push(m); } }
  // joints: fishplates + bolts (jointed) or weld beads (welded); one entry per joint
  const joints = []; const fpM = std(0x55504a, 0.5, 0.6), boltM = std(0x3a3632, 0.45, 0.7); const weldM = std(0x9a9088, 0.6, 0.5, {emissive: 0xff7a20, emissiveIntensity: 0});
  for (let s = 1; s < nS; s++) { const z = z0 - s * SEC; if (z < z1 + 1) break; const j = {z, parts: []};
    for (const sx of [-1, 1]) { const jg = new THREE.Group(); jg.position.set(sx * GAUGE, RAIL_TOP - 0.18, z); g.add(jg);
      if (!modern) for (const side of [-1, 1]) { const fp = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.075, 0.6), fpM); fp.position.set(side * 0.026, 0.085, 0); fp.castShadow = true; jg.add(fp);
        for (const bz of [-0.21, -0.07, 0.07, 0.21]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.03, 6), boltM); b.rotation.z = Math.PI / 2; b.position.set(side * 0.045, 0.085, bz); jg.add(b); } }
      const weld = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.17, 0.1), weldM.clone()); weld.position.y = 0.095; weld.visible = style !== 'joint'; weld.scale.set(1, 1, style === 'joint' ? 0.001 : 1); jg.add(weld); j.parts.push(jg); (j.welds = j.welds || []).push(weld); }
    joints.push(j); }
  // bend function: x offset for a given z, applied to rails, ties, plates, joints
  let bendF = null, clipHide = null;
  const layout = () => { for (let i = 0; i < nT; i++) { const d = tieData[i]; const bx = bendF ? bendF(d[0]) : 0; const slope = bendF ? (bendF(d[0] + 0.3) - bendF(d[0] - 0.3)) / 0.6 : 0;
      E.set(d[3], d[2] + Math.atan(slope) * 0.85, 0); Q.setFromEuler(E); Pv.set(d[1] + bx, 0.3 + 0.065, d[0]); M4.compose(Pv, Q, Sv.set(1, 1, 1)); ties.setMatrixAt(i, M4);
      for (let k = 0; k < 2; k++) { const sx = k ? 1 : -1; Pv.set(sx * GAUGE + bx, 0.44, d[0]); M4.compose(Pv, Q, Sv.set(1, 1, 1)); plates.setMatrixAt(i * 2 + k, M4);
        for (let m = 0; m < 2; m++) { const off = m ? 0.11 : -0.11; Pv.set(sx * GAUGE + off + bx, modern ? 0.47 : 0.46, d[0] + (modern ? 0 : (m ? 0.05 : -0.05))); const qq = Q.clone(); if (modern) qq.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 2, m ? -Math.PI / 2 : Math.PI / 2))); const hz = clipHide && clipHide(d[0]) ? 0.0001 : 1; M4.compose(Pv, qq, Sv.set(hz, hz, hz)); spikes.setMatrixAt(i * 4 + k * 2 + m, M4); } } }
    ties.instanceMatrix.needsUpdate = plates.instanceMatrix.needsUpdate = spikes.instanceMatrix.needsUpdate = true; if (ties.instanceColor) ties.instanceColor.needsUpdate = true;
    if (bendF) for (const m of rails) { const p = m.geometry.attributes.position, b = m.userData.base; for (let i = 0; i < p.count; i++) { const z = b[i * 3 + 2] + m.position.z; p.setX(i, b[i * 3] + bendF(z)); } p.needsUpdate = true; m.geometry.computeVertexNormals(); }
    joints.forEach(j => j.parts.forEach((jg, k) => jg.position.x = (k ? 1 : -1) * GAUGE + (bendF ? bendF(j.z) : 0))); };
  layout();
  g.userData = {rails, joints, ties, setBend: (f) => { bendF = f; layout(); }, hideClips: (f) => { clipHide = f; layout(); }, tieZ: tieData.map(d => d[0]), railMat: rm, style};
  return g;
}

// ---------------------------------------------------------------- canyon set
const cactus = (seed, s = 1) => { const r = rng(seed); const g = new THREE.Group(); const m = std(0x4f8a3a, 0.75); const h = 2.4 + r() * 1.6;
  const tr = outlined(new THREE.CapsuleGeometry(0.28, h, 6, 14), m, 0.03); tr.position.y = h / 2 + 0.2; g.add(tr);
  for (const sx of [-1, 1]) { if (r() < 0.25) continue; const y = 0.9 + r() * h * 0.45, ah = 0.7 + r() * 0.8; const a1 = outlined(new THREE.CapsuleGeometry(0.18, 0.45, 4, 10), m, 0.025); a1.rotation.z = sx * Math.PI / 2; a1.position.set(sx * 0.45, y, 0); g.add(a1);
    const a2 = outlined(new THREE.CapsuleGeometry(0.18, ah, 4, 10), m, 0.025); a2.position.set(sx * 0.72, y + ah / 2, 0); g.add(a2); }
  for (let i = 0; i < 10; i++) { const rib = new THREE.Mesh(new THREE.BoxGeometry(0.02, h, 0.02), std(0x3a6e2c, 0.8)); const a = i / 10 * TAU; rib.position.set(Math.cos(a) * 0.285, h / 2 + 0.2, Math.sin(a) * 0.285); g.add(rib); }
  g.scale.setScalar(s); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; };
const shrub = (seed, s = 1) => { const r = rng(seed); const g = new THREE.Group(); for (let i = 0; i < 5; i++) { const b = outlined(new THREE.IcosahedronGeometry(0.28 + r() * 0.2, 1), std([0x8a8a4a, 0x7a7a3e, 0x9a945a][i % 3], 0.9), 0.02); b.position.set((r() - 0.5) * 0.6, 0.2 + r() * 0.2, (r() - 0.5) * 0.6); g.add(b); } g.scale.setScalar(s); return g; };
function pole(h = 7) { const g = new THREE.Group(); const wm = std(0x6a4a30, 0.85); const p = outlined(new THREE.CylinderGeometry(0.1, 0.13, h, 8), wm, 0.015); p.position.y = h / 2; g.add(p);
  const cb = outlined(new THREE.BoxGeometry(1.6, 0.12, 0.12), wm, 0.012); cb.position.y = h - 0.5; g.add(cb); for (const x of [-0.65, -0.25, 0.25, 0.65]) { const ins = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.07, 0.16, 8), std(0x6ab0a0, 0.2, 0, {envMapIntensity: 1})); ins.position.set(x, h - 0.36, 0); g.add(ins); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; }
function stationShack() { const g = new THREE.Group(); const wall = std(0xe8c890, 0.85), trim = std(0x8a3a2a, 0.7), roof = std(0x5a3a2a, 0.8);
  const body = outlined(new THREE.BoxGeometry(6, 3.2, 4.5), wall, 0.03); body.position.y = 1.6 + 0.4; g.add(body);
  for (let i = 0; i < 12; i++) { const plank = new THREE.Mesh(new THREE.BoxGeometry(6.02, 0.02, 4.52), std(0xcaa870, 0.9)); plank.position.y = 0.6 + i * 0.27; g.add(plank); }
  const rf = outlined(new THREE.BoxGeometry(7.4, 0.25, 6.4), roof, 0.03); rf.position.set(0, 3.75, 0.8); rf.rotation.x = -0.12; g.add(rf);
  const porch = outlined(new THREE.BoxGeometry(6.8, 0.35, 2.4), std(0x9a6a44, 0.85), 0.02); porch.position.set(0, 0.2, 3.3); g.add(porch);
  for (const x of [-3.1, 3.1]) { const p = outlined(new THREE.CylinderGeometry(0.1, 0.1, 3.2, 8), trim, 0.012); p.position.set(x, 1.9, 4.3); g.add(p); }
  const door = outlined(new THREE.BoxGeometry(1.1, 2.1, 0.06), trim, 0.012); door.position.set(-1.4, 1.45, 2.27); g.add(door);
  const win = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.0, 0.05), std(0x3a5a7a, 0.15, 0.2, {envMapIntensity: 1.2})); win.position.set(1.4, 2.0, 2.27); g.add(win); g.userData.win = win;
  const winF = outlined(new THREE.BoxGeometry(1.55, 1.15, 0.04), trim, 0.01); winF.position.set(1.4, 2.0, 2.25); g.add(winF);
  const sign = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.8, 0.08), new THREE.MeshStandardMaterial({map: labelTex(['DUSTY GULCH'], {w: 768, h: 144, font: 'bold 92px Pop', bg: '#f2d28a'}), roughness: 0.7})); sign.position.set(0, 3.25, 2.3); g.add(sign);
  const bench = new THREE.Group(); const bw = std(0x7a5032, 0.85); const seat = outlined(new THREE.BoxGeometry(2.4, 0.1, 0.6), bw, 0.01); seat.position.y = 0.95; bench.add(seat); const back = outlined(new THREE.BoxGeometry(2.4, 0.6, 0.08), bw, 0.01); back.position.set(0, 1.35, -0.28); bench.add(back);
  for (const x of [-1.05, 1.05]) for (const z of [-0.22, 0.22]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.6, 0.08), bw); l.position.set(x, 0.65, z); bench.add(l); } bench.position.set(1.6, 0, 3.4); g.add(bench); g.userData.bench = bench;
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 8), new THREE.MeshStandardMaterial({color: 0xffe0a0, emissive: 0xffc060, emissiveIntensity: 0})); lamp.position.set(-0.1, 3.0, 2.5); g.add(lamp); g.userData.lamp = lamp;
  const barrel = outlined(new THREE.CylinderGeometry(0.4, 0.4, 0.9, 14), std(0x6a4a2a, 0.8), 0.015); barrel.position.set(-3.6, 0.45, 2.6); g.add(barrel);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; }
function waterTower() { const g = new THREE.Group(); const w = std(0x7a5032, 0.85); const tank = outlined(new THREE.CylinderGeometry(2.1, 2.1, 3.2, 20), std(0x8a5a3a, 0.8), 0.03); tank.position.y = 7.4; g.add(tank);
  for (let i = 0; i < 3; i++) { const band = new THREE.Mesh(new THREE.TorusGeometry(2.13, 0.05, 6, 32), std(0x333333, 0.5, 0.6)); band.rotation.x = Math.PI / 2; band.position.y = 6.2 + i * 1.1; g.add(band); }
  const cap = outlined(new THREE.ConeGeometry(2.4, 1.3, 20), std(0x5a3a2a, 0.8), 0.03); cap.position.y = 9.65; g.add(cap);
  for (const [x, z] of [[1.4, 1.4], [-1.4, 1.4], [1.4, -1.4], [-1.4, -1.4]]) { const l = outlined(new THREE.BoxGeometry(0.22, 5.9, 0.22), w, 0.015); l.position.set(x, 2.9, z); l.rotation.set(z * 0.03, 0, -x * 0.03); g.add(l); }
  const spout = outlined(new THREE.CylinderGeometry(0.15, 0.15, 2.0, 8), std(0x333333, 0.5, 0.6), 0.01); spout.position.set(2.3, 6.4, 0); spout.rotation.z = 1.1; g.add(spout);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; }
export function thermometer() { const g = new THREE.Group(); const board = outlined(new THREE.BoxGeometry(0.55, 2.2, 0.08), std(0xf4f0e6, 0.6), 0.015); board.position.y = 1.1; g.add(board);
  const tick = canvasTex(64, 256, (c, w, h) => { c.fillStyle = '#f4f0e6'; c.fillRect(0, 0, w, h); c.fillStyle = '#222'; c.font = 'bold 14px Pop'; for (let i = 0; i <= 10; i++) { const y = h - 30 - i * 21; c.fillRect(38, y, i % 2 ? 8 : 14, 2); if (i % 2 === 0) c.fillText(String(i * 12), 2, y + 5); } });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 2.1), new THREE.MeshStandardMaterial({map: tick, roughness: 0.6})); face.position.set(0, 1.1, 0.045); g.add(face);
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.8, 10), new THREE.MeshStandardMaterial({color: 0xffffff, transparent: true, opacity: 0.4, roughness: 0.1})); tube.position.set(0.12, 1.15, 0.09); g.add(tube);
  const fill = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1, 10), std(0xe8302a, 0.4, 0, {emissive: 0xc01810, emissiveIntensity: 0.4})); fill.position.set(0.12, 0.25, 0.09); g.add(fill);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.09, 14, 10), fill.material); bulb.position.set(0.12, 0.22, 0.09); g.add(bulb);
  g.userData.set = (k) => { const h = 0.15 + k * 1.6; fill.scale.y = h; fill.position.y = 0.25 + h / 2; }; g.userData.set(0.4); return g; }
export function canyon({sky = 'day', seed = 1, trackOpts = {}} = {}) {
  const scene = newScene({bg: 0xf0b070, env: 0.35, fog: new THREE.Fog(0xf0c090, 60, 420)}); const r = rng(seed);
  const skies = {day: Wd.gradientSky('#3f8ce0', '#8cc4f0', '#f4dcb0', 500), sunset: Wd.gradientSky('#3a2a6a', '#e0605a', '#ffb060', 500), night: Wd.gradientSky('#05081a', '#12204a', '#2a3a6a', 500), heat: Wd.gradientSky('#e08a3a', '#ffb860', '#fff0c0', 500)};
  for (const k in skies) { skies[k].visible = k === sky; scene.add(skies[k]); }
  const stars = Wd.starPoints(1500, 460, 21, 1.6); stars.visible = sky === 'night'; scene.add(stars);
  const sun = Wd.glow(0xfff2c0, 70, 1), sun2 = Wd.glow(0xffd890, 220, 0.4); sun.position.set(120, 160, -300); sun2.position.copy(sun.position); scene.add(sun, sun2);
  const moon = new THREE.Mesh(new THREE.SphereGeometry(12, 32, 20), new THREE.MeshBasicMaterial({color: 0xf4f0e0, fog: false})); moon.position.set(-80, 140, -360); moon.visible = sky === 'night'; scene.add(moon); const mg = Wd.glow(0xc8d8ff, 90, 0.5); mg.position.copy(moon.position); mg.visible = moon.visible; scene.add(mg);
  // desert floor
  const H = (x, z) => { const d = Math.abs(x); return d < 3 ? 0 : (d - 3) * 0.02 + 0.6 * (Wd.fbm(x * 0.03 + 5, z * 0.03, 4, 3) - 0.4) * Math.min(1, (d - 3) / 6); };
  const fg = new THREE.PlaneGeometry(240, 900, 120, 300); fg.rotateX(-Math.PI / 2); fg.translate(0, 0, -300); const fp = fg.attributes.position; for (let i = 0; i < fp.count; i++) fp.setY(i, H(fp.getX(i), fp.getZ(i))); fg.computeVertexNormals();
  const st = sandTex().clone(); st.needsUpdate = true; st.repeat.set(30, 110); const floor = new THREE.Mesh(fg, std(0xffffff, 0.95, 0, {map: st})); floor.receiveShadow = true; scene.add(floor);
  // canyon walls (strata cliffs with ledges)
  const wall = (side, dist) => { const geo = new THREE.PlaneGeometry(900, 70, 260, 50); const p = geo.attributes.position; const uv = geo.attributes.uv;
    for (let i = 0; i < p.count; i++) { const u = p.getX(i), v = p.getY(i) + 35; const ledge = Math.floor(v / 6) * 0.9 + Wd.fbm(u * 0.02, v * 0.05, 7, 3) * 9 + Wd.fbm(u * 0.1, v * 0.2, 9, 2) * 1.5; const lean = v * 0.18; p.setXYZ(i, u, v, -(ledge + lean)); uv.setXY(i, u / 70, v / 70); }
    geo.computeVertexNormals(); const t = strataTex().clone(); t.needsUpdate = true; t.wrapS = THREE.RepeatWrapping; const m = new THREE.Mesh(geo, std(0xffffff, 0.92, 0, {map: t, side: THREE.DoubleSide}));
    m.rotation.y = side * Math.PI / 2; m.position.set(side * -dist, -2, -300); m.receiveShadow = true; m.castShadow = true; return m; };
  scene.add(wall(1, 26), wall(-1, 34));
  // distant mesas
  for (let i = 0; i < 6; i++) { const t = strataTex().clone(); t.needsUpdate = true; t.repeat.set(2, 0.6); const m = new THREE.Mesh(new THREE.CylinderGeometry(20 + r() * 25, 30 + r() * 30, 30 + r() * 40, 7), std(0xffffff, 0.95, 0, {map: t})); m.position.set((r() - 0.5) * 120, 10, -480 - r() * 150); scene.add(m); }
  // scatter: cacti, shrubs, rocks (avoid track & buildings)
  const ok = (x, z) => Math.abs(x) > 4 && !(x < -3 && x > -12 && z < 2 && z > -14) && !(x < -6 && x > -16 && z < -24 && z > -38);
  for (let i = 0; i < 60; i++) { const x = (r() < 0.5 ? -1 : 1) * (4.5 + r() * 18), z = 20 - r() * 260; if (!ok(x, z)) continue; const c = cactus(i + seed * 10, 0.7 + r() * 0.6); c.position.set(x, H(x, z), z); c.rotation.y = r() * 6; scene.add(c); }
  for (let i = 0; i < 110; i++) { const x = (r() < 0.5 ? -1 : 1) * (3.6 + r() * 20), z = 25 - r() * 240; if (!ok(x, z)) continue; const s = shrub(i + 300, 0.5 + r() * 0.7); s.position.set(x, H(x, z), z); scene.add(s); }
  for (let i = 0; i < 70; i++) { const x = (r() < 0.5 ? -1 : 1) * (3.4 + r() * 20), z = 25 - r() * 240; if (!ok(x, z)) continue; const k = Wd.rock(0.2 + Math.pow(r(), 2) * 1.6, [0xb86a44, 0xa85a3a, 0xc8845a][i % 3], 200 + i, 1, 0.5 + r() * 0.4); k.position.set(x, H(x, z), z); k.rotation.y = r() * 6; scene.add(k); }
  // telegraph line along the right side, wires sag between poles
  const poles = []; for (let z = 30; z > -330; z -= SEC) { const pl = pole(); pl.position.set(4.2, H(4.2, z), z); scene.add(pl); poles.push(pl); }
  const wireM = new THREE.MeshBasicMaterial({color: 0x2a2420}); for (let i = 0; i < poles.length - 1; i++) for (const x of [-0.65, 0.65]) { const a = poles[i].position.clone().add(V(x, 6.6, 0)), b = poles[i + 1].position.clone().add(V(x, 6.6, 0)); const mid = a.clone().lerp(b, 0.5); mid.y -= 0.6;
    scene.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, mid, b), 12, 0.015, 4), wireM)); }
  const shack = stationShack(); shack.position.set(-7.4, 0, -6); shack.rotation.y = Math.PI / 2; scene.add(shack);
  const tower = waterTower(); tower.position.set(-11, 0, -31); scene.add(tower);
  const trk = track({seed, ...trackOpts}); scene.add(trk);
  // near-track pebbles for macro shots
  const NP = 1800; const peb = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), std(0xffffff, 0.9, 0, {flatShading: true}), NP); const C = new THREE.Color(); const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Sv = new THREE.Vector3();
  for (let i = 0; i < NP; i++) { const x = (r() - 0.5) * 4.4, z = 12 - r() * 70; const y = Math.abs(x) > 1.75 ? 0.3 - (Math.abs(x) - 1.75) * 0.46 : 0.31; const s = 0.02 + Math.pow(r(), 2) * 0.045; Q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, r() * 6)); M4.compose(V(x, Math.max(0.02, y), z), Q, Sv.set(s, s * 0.75, s)); peb.setMatrixAt(i, M4);
    C.setRGB(0.26 + r() * 0.12, 0.21 + r() * 0.1, 0.17 + r() * 0.08); peb.setColorAt(i, C); } peb.castShadow = true; scene.add(peb);
  // lights
  const sunL = Wd.sunLight(scene, {color: 0xfff0d8, intensity: 2.6, pos: [14, 22, 8], target: [0, 0, -4], size: 14, map: 2048}); const hemi = new THREE.HemisphereLight(0xcfe4ff, 0xc8905a, 1.0); scene.add(hemi);
  const dust = Wd.dust(140, V(30, 6, 40), 5, 0xffe0b0, 0.05); scene.add(dust);
  const S = {scene, H, track: trk, skies, stars, sun, sun2, moon, mg, sunL, hemi, shack, tower, poles};
  S.lampL = new THREE.PointLight(0xffc070, 0, 9, 1.6); shack.userData.lamp.add(S.lampL); S.f = [0, -4]; S.focus = (x, z, size) => { S.f = [x, z]; if (size) { Object.assign(sunL.shadow.camera, {left: -size, right: size, top: size, bottom: -size}); sunL.shadow.camera.updateProjectionMatrix(); } S.setSky(S.sky); };
  S.setSky = (k) => { S.sky = k; for (const q in skies) skies[q].visible = q === k; stars.visible = moon.visible = mg.visible = k === 'night'; sun.visible = sun2.visible = k !== 'night';
    const P = {day: [0xfff0d8, 2.2, [14, 22, 8], 0xcfe4ff, 0xc8905a, 0.9, 0xf0c090, 0xfff2c0], sunset: [0xff9a60, 2.1, [-26, 9, -10], 0x8a7ac8, 0x8a5a4a, 0.8, 0xd88a70, 0xff8a40], night: [0x9ab0ff, 0.55, [-12, 20, -8], 0x2a3a6a, 0x1a1a2a, 0.45, 0x1a2440, 0xffffff], heat: [0xffe0b0, 2.9, [6, 26, 4], 0xffd8a0, 0xd08850, 1.2, 0xf8c080, 0xfff6d0]}[k];
    sunL.color.setHex(P[0]); sunL.intensity = P[1]; sunL.position.set(P[2][0] + S.f[0], P[2][1], P[2][2] + S.f[1] + 4); sunL.target.position.set(S.f[0], 0, S.f[1]); hemi.color.setHex(P[3]); hemi.groundColor.setHex(P[4]); hemi.intensity = P[5]; scene.fog.color.setHex(P[6]); sun.material.color.setHex(P[7]);
    sun.position.set(...(k === 'sunset' ? [-150, 40, -300] : k === 'heat' ? [40, 120, -260] : [120, 160, -300])); sun2.position.copy(sun.position); sun.scale.setScalar(k === 'heat' ? 110 : 70);
    shack.userData.lamp.material.emissiveIntensity = k === 'night' ? 3 : k === 'sunset' ? 1.2 : 0; scene.environmentIntensity = {day: 0.35, sunset: 0.22, night: 0.07, heat: 0.4}[k]; S.lampL.intensity = k === 'night' ? 6 : k === 'sunset' ? 1.5 : 0; };
  scene.userData.dimEnv = () => { const f = {day: 1, sunset: 0.55, night: 0.15, heat: 1.05}[S.sky]; scene.traverse(o => { if (!o.material) return; for (const m of (Array.isArray(o.material) ? o.material : [o.material])) if (m.envMap) { if (m.userData.e0 === undefined) m.userData.e0 = m.envMapIntensity; m.envMapIntensity = m.userData.e0 * f; } }); };
  S.setSky(sky); return S;
}

// ---------------------------------------------------------------- train
export function train({cars = ['gondola', 'box', 'box'], color = 0x2a9a8a} = {}) {
  const g = new THREE.Group(); const wheels = []; const body = std(color, 0.45, 0.1), cream = std(0xf4e6c8, 0.5), dark = std(0x26262c, 0.5, 0.4), red = std(0xd8402a, 0.5);
  const wheelGeo = new THREE.CylinderGeometry(0.46, 0.46, 0.12, 24); wheelGeo.rotateZ(Math.PI / 2); const wheelM = std(0x3a3432, 0.45, 0.7); const rimM = std(0xc83a2a, 0.5, 0.3);
  const truck = (z) => { const t = new THREE.Group(); t.position.z = z; const fr = outlined(new THREE.BoxGeometry(1.2, 0.35, 3.0), dark, 0.02); fr.position.y = 1.0; t.add(fr);
    for (const az of [-0.95, 0.95]) for (const sx of [-1, 1]) { const w = new THREE.Mesh(wheelGeo, wheelM); w.position.set(sx * GAUGE, 1.06, az); t.add(w); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.14, 12), rimM); hub.rotation.z = Math.PI / 2; w.add(hub); wheels.push(w); } return t; };
  // locomotive (cab-forward cartoon diesel)
  const loco = new THREE.Group(); g.add(loco); const LL = 11;
  loco.add(truck(-3.4), truck(3.4));
  const deck = outlined(new THREE.BoxGeometry(2.8, 0.35, LL), dark, 0.02); deck.position.y = 1.5; loco.add(deck);
  const hood = outlined(new THREE.BoxGeometry(2.2, 2.3, 7.2), body, 0.03); hood.position.set(0, 2.85, -1.6); loco.add(hood);
  const cab = outlined(new THREE.BoxGeometry(2.8, 3.1, 3.2), body, 0.03); cab.position.set(0, 3.25, 3.4); loco.add(cab);
  const cabRoof = outlined(new THREE.BoxGeometry(3.0, 0.25, 3.5), cream, 0.02); cabRoof.position.set(0, 4.9, 3.4); loco.add(cabRoof);
  const stripe = new THREE.Mesh(new THREE.BoxGeometry(2.86, 0.3, LL - 0.2), cream); stripe.position.y = 2.0; loco.add(stripe);
  for (const sx of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.9, 1.2), std(0x2a3a4a, 0.1, 0.2, {envMapIntensity: 1.3})); w.position.set(sx * 1.42, 3.9, 3.4); loco.add(w); }
  const fw = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.9, 0.06), std(0x2a3a4a, 0.1, 0.2, {envMapIntensity: 1.3})); fw.position.set(0, 3.9, 5.02); loco.add(fw);
  const nose = outlined(new THREE.BoxGeometry(2.6, 1.6, 1.0), body, 0.03); nose.position.set(0, 2.5, 5.4); loco.add(nose);
  const hl = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.2, 20), new THREE.MeshStandardMaterial({color: 0xfff6d0, emissive: 0xfff0b0, emissiveIntensity: 1.5})); hl.rotation.x = Math.PI / 2; hl.position.set(0, 2.8, 5.95); loco.add(hl);
  const hlr = new THREE.Mesh(new THREE.TorusGeometry(0.38, 0.06, 8, 20), dark); hlr.position.set(0, 2.8, 5.96); loco.add(hlr);
  const plate = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.5), new THREE.MeshStandardMaterial({map: labelTex(['PB-1'], {w: 256, h: 112, font: 'bold 70px Pop', bg: '#f2c14e'}), roughness: 0.6})); plate.position.set(0, 2.1, 5.91); loco.add(plate);
  const pilot = outlined(new THREE.CylinderGeometry(0.01, 1.3, 1.2, 4, 1, false, Math.PI / 4), red, 0.02); pilot.rotation.set(Math.PI / 2, 0, 0); pilot.scale.set(1.0, 0.7, 0.55); pilot.position.set(0, 1.0, 6.05); loco.add(pilot);
  const stack = outlined(new THREE.CylinderGeometry(0.22, 0.3, 0.9, 12), dark, 0.015); stack.position.set(0, 4.3, -2.6); loco.add(stack);
  const bell = outlined(new THREE.SphereGeometry(0.22, 12, 8, 0, TAU, 0, Math.PI / 2), std(0xd8b040, 0.3, 0.8), 0.01); bell.position.set(0, 4.05, 0.6); loco.add(bell);
  const sideT = labelTex(['PIP & BOLT RAILWAY'], {w: 1024, h: 128, font: 'bold 70px Pop', bg: '#2a9a8a', fg: '#f4e6c8', border: '#2a9a8a'});
  for (const sx of [-1, 1]) { const st = new THREE.Mesh(new THREE.PlaneGeometry(6.2, 0.75), new THREE.MeshStandardMaterial({map: sideT, roughness: 0.6})); st.position.set(sx * 1.115, 3.1, -1.6); st.rotation.y = sx * Math.PI / 2; loco.add(st); }
  loco.position.z = 0; g.userData.loco = loco; g.userData.stack = stack; g.userData.headlight = hl;
  // cars
  let zc = -LL / 2 - 0.8; const carCols = {gondola: 0xa8442e, box: 0x8a5a3a};
  cars.forEach((type, i) => { const c = new THREE.Group(); const CL = type === 'gondola' ? 14 : 12.5; c.position.z = zc - CL / 2; zc -= CL + 0.8; g.add(c);
    c.add(truck(-CL / 2 + 2.2), truck(CL / 2 - 2.2)); const m = std(carCols[type], 0.75, 0.1);
    const fl = outlined(new THREE.BoxGeometry(2.8, 0.3, CL), dark, 0.02); fl.position.y = 1.5; c.add(fl);
    if (type === 'gondola') { for (const sx of [-1, 1]) { const s = outlined(new THREE.BoxGeometry(0.12, 1.5, CL), m, 0.02); s.position.set(sx * 1.34, 2.4, 0); c.add(s); for (let k = -5; k <= 5; k++) { const rib = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1.5, 0.12), std(0x7a3020, 0.8)); rib.position.set(sx * 1.42, 2.4, k * CL / 11); c.add(rib); } }
      for (const sz of [-1, 1]) { const e = outlined(new THREE.BoxGeometry(2.8, 1.5, 0.12), m, 0.02); e.position.set(0, 2.4, sz * (CL / 2 - 0.06)); c.add(e); } }
    else { const b = outlined(new THREE.BoxGeometry(2.8, 3.0, CL), m, 0.03); b.position.y = 3.15; c.add(b); const rf = outlined(new THREE.BoxGeometry(3.0, 0.15, CL + 0.1), std(0x5a3a2a, 0.8), 0.02); rf.position.y = 4.72; c.add(rf);
      for (const sx of [-1, 1]) { const d = outlined(new THREE.BoxGeometry(0.06, 2.4, 2.4), std(0x6a4028, 0.8), 0.012); d.position.set(sx * 1.43, 3.0, 0); c.add(d); const lt = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.5), new THREE.MeshStandardMaterial({map: labelTex(['P&B'], {w: 256, h: 64, font: 'bold 44px Pop', bg: '#8a5a3a', fg: '#f4e6c8', border: '#8a5a3a'}), roughness: 0.7})); lt.position.set(sx * 1.415, 3.9, -3.6); lt.rotation.y = sx * Math.PI / 2; c.add(lt); } }
    for (const sz of [-1, 1]) { const cp = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.3, 0.5), dark); cp.position.set(0, 1.4, sz * (CL / 2 + 0.2)); c.add(cp); } });
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.userData.wheels = wheels; g.userData.length = -zc;
  // smoke puffs from the stack
  const puffs = []; for (let i = 0; i < 10; i++) { const p = outlined(new THREE.IcosahedronGeometry(0.4, 1), std(0xe8e4dc, 0.95), 0.02); p.userData.ph = i / 10; g.add(p); puffs.push(p); }
  g.userData.run = (z, t, speed = 1, bounce = 0) => { g.position.z = z; wheels.forEach(w => w.rotation.x = -z / 0.46); loco.position.y = bounce;
    puffs.forEach(p => { const u = (t * 1.2 * Math.max(0.3, speed) + p.userData.ph) % 1; p.position.set(Math.sin(u * 9 + p.userData.ph * 20) * 0.3, 4.8 + u * 3.5, -2.6 + u * 6 * Math.min(1, speed)); p.scale.setScalar(0.4 + u * 1.6); p.visible = u < 0.95; }); };
  return g;
}
// wheel/joint clack pulses: returns 0..1 when any axle is crossing a joint near zFocus
export function clackAt(trainZ, axles, joints) { let v = 0; for (const a of axles) { const z = trainZ + a; for (const j of joints) { const d = Math.abs(z - j); if (d < 0.25) v = Math.max(v, 1 - d / 0.25); } } return v; }
export function axleOffsets(cars = ['gondola', 'box', 'box']) { const out = [-4.35, -2.45, 2.45, 4.35]; let zc = -5.5 - 0.8; cars.forEach(type => { const CL = type === 'gondola' ? 14 : 12.5; const cz = zc - CL / 2; for (const t of [-CL / 2 + 2.2, CL / 2 - 2.2]) out.push(cz + t - 0.95, cz + t + 0.95); zc -= CL + 0.8; }); return out; }

// ---------------------------------------------------------------- cast
function hardHat(color, label, rough = 0.35) { const g = new THREE.Group(); const m = std(color, rough, 0.05, {envMapIntensity: 0.8});
  const dome = outlined(new THREE.SphereGeometry(0.56, 32, 16, 0, TAU, 0, Math.PI / 2), m, 0.025); dome.scale.set(1, 0.85, 1.02); g.add(dome);
  const ridge = outlined(new THREE.BoxGeometry(0.12, 0.08, 1.05), m, 0.01); ridge.position.y = 0.46; g.add(ridge);
  const brim = outlined(new THREE.CylinderGeometry(0.66, 0.66, 0.04, 32), m, 0.015); brim.scale.set(1, 1, 1.12); brim.position.set(0, 0.0, 0.07); g.add(brim);
  if (label) { const t = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.16), new THREE.MeshBasicMaterial({map: labelTex([label], {w: 256, h: 92, font: 'bold 62px Pop', bg: '#' + new THREE.Color(color).getHexString(), border: '#' + new THREE.Color(color).getHexString(), fg: '#2a2018'}), transparent: true})); t.position.set(0, 0.22, 0.52); t.rotation.x = -0.35; g.add(t); }
  g.position.set(0, 0.17, -0.02); g.rotation.x = -0.12; return g; }
function vestBands(ch, color = 0xd8ff40) { const m = new THREE.MeshStandardMaterial({color, roughness: 0.3, emissive: color, emissiveIntensity: 0.15}); for (const y of [0.18, 0.38]) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.025, 6, 28), m); b.rotation.x = Math.PI / 2; b.position.y = y; b.scale.set(1.02, 1.02, 1); ch.spine.add(b); } }
export function makePip(seed = 81) { const p = makeChar({seed}); const hat = hardHat(0xff8a1a); p.head.add(hat); p.tuftPiv.position.y = 0.6; p.tuftPiv.scale.setScalar(1.15); vestBands(p); p.hat = hat; return p; }
export function makeBoss(seed = 91) { const b = makeChar({seed, shirt: 0xff7a1a, hair: 0x3a3436}); b.scaler.scale.set(1.28, 0.9, 1.2); b.tuftPiv.visible = false;
  const hat = hardHat(0xeeeae0, 'BOSS', 0.62); hat.scale.setScalar(1.05); b.head.add(hat); vestBands(b, 0xf4f4f4); b.hat = hat;
  const mm = std(0x4a4044, 0.8); const mus = new THREE.Group(); for (const sx of [-1, 1]) { const s = outlined(new THREE.CapsuleGeometry(0.075, 0.2, 6, 12), mm, 0.018); s.rotation.z = sx * 1.25; s.position.set(sx * 0.12, 0, 0); mus.add(s); const tip = outlined(new THREE.SphereGeometry(0.06, 10, 8), mm, 0.014); tip.position.set(sx * 0.25, 0.04, -0.02); mus.add(tip); }
  mus.position.set(0, -0.07, 0.49); b.head.add(mus); b.mus = mus;
  b.brows.forEach(br => { br.scale.set(1.7, 1.25, 1.7); }); b.root.traverse(o => { if (o.isMesh) o.castShadow = true; }); return b; }
// props
export function clipboard() { const g = new THREE.Group(); const bd = outlined(new THREE.BoxGeometry(0.42, 0.56, 0.03), std(0x9a6a3a, 0.8), 0.012); g.add(bd);
  const pap = new THREE.Mesh(new THREE.PlaneGeometry(0.36, 0.46), new THREE.MeshStandardMaterial({map: labelTex(['JOB:', 'CLOSE', 'EVERY', 'GAP!'], {w: 256, h: 320, font: 'bold 54px Pop', bg: '#fbf8f0', border: '#fbf8f0', fg: '#c82a1a'}), roughness: 0.8})); pap.position.z = 0.017; g.add(pap);
  const clip = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.06, 0.04), std(0xb8bcc4, 0.3, 0.8)); clip.position.set(0, 0.27, 0.02); g.add(clip); return g; }
export function mug() { const g = new THREE.Group(); const m = outlined(new THREE.CylinderGeometry(0.14, 0.125, 0.28, 18), std(0xd83a2a, 0.3), 0.014); g.add(m); const h = outlined(new THREE.TorusGeometry(0.08, 0.024, 8, 16), std(0xd83a2a, 0.3), 0.008); h.position.x = 0.16; g.add(h);
  const cof = new THREE.Mesh(new THREE.CircleGeometry(0.085, 18), std(0x4a2a14, 0.2)); cof.rotation.x = -Math.PI / 2; cof.position.y = 0.085; g.add(cof); const lab = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.08), new THREE.MeshBasicMaterial({map: labelTex(['#1'], {w: 128, h: 96, font: 'bold 70px Pop', bg: '#f4f0e8', border: '#f4f0e8', fg: '#c82a1a'})})); lab.position.set(0, 0, 0.101); g.add(lab); return g; }
export function torch() { const g = new THREE.Group(); const h = outlined(new THREE.CylinderGeometry(0.04, 0.045, 0.34, 10), std(0x3a3a40, 0.4, 0.6), 0.01); h.rotation.x = Math.PI / 2; g.add(h);
  const n = outlined(new THREE.CylinderGeometry(0.014, 0.022, 0.2, 8), std(0xc8a040, 0.3, 0.9), 0.006); n.rotation.x = Math.PI / 2 + 0.5; n.position.set(0, -0.04, 0.24); g.add(n);
  const flame = Wd.glow(0x8ac8ff, 0.35, 1); flame.position.set(0, -0.1, 0.33); g.add(flame); const core = Wd.glow(0xffffff, 0.14, 1); core.position.copy(flame.position); g.add(core); g.userData.flame = [flame, core]; g.userData.tip = flame; return g; }
export function sparks(n = 90) { const pos = new Float32Array(n * 3); const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({color: 0xffc060, size: 0.05, map: Wd.glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); pts.frustumCulled = false; const r = rng(4); const D = []; for (let i = 0; i < n; i++) D.push([r() * TAU, 0.6 + r() * 1.6, r(), 1.5 + r() * 2.5]);
  pts.userData.emit = (o, t, on = 1) => { for (let i = 0; i < n; i++) { const [a, sp, ph, up] = D[i]; const u = (t * 2.2 + ph) % 1; const k = on * (u < 0.98 ? 1 : 0); pos[i * 3] = o.x + Math.cos(a) * sp * u * k; pos[i * 3 + 1] = o.y + (up * u - 4.9 * u * u) * 0.5 * k; pos[i * 3 + 2] = o.z + Math.sin(a) * sp * u * k; } geo.attributes.position.needsUpdate = true; pts.visible = on > 0.01; };
  return pts; }
export function dustBurst(n = 60, col = 0xd8b088, {size = 1, rise = 1, spread = 1, op = 0.8} = {}) { const g = new THREE.Group(); const r = rng(9); const parts = []; for (let i = 0; i < n; i++) { const p = new THREE.Mesh(new THREE.IcosahedronGeometry((0.18 + r() * 0.2) * size, 2), std(col, 0.95, 0, {transparent: true, opacity: op, depthWrite: false})); p.userData.v = V((r() - 0.5) * 2 * spread, (0.4 + r()) * rise, (r() - 0.5) * 2 * spread); p.userData.op = op; g.add(p); parts.push(p); }
  g.userData.at = (o, k) => { parts.forEach((p, i) => { p.visible = k > 0 && k < 1; p.position.copy(o).addScaledVector(p.userData.v, EASE.out(k) * 2.2); p.position.y = o.y + p.userData.v.y * Math.sin(k * Math.PI) * 1.2; p.scale.setScalar(0.5 + k * 1.6); p.material.opacity = p.userData.op * (1 - k); }); }; return g; }
export {blobShadow};
