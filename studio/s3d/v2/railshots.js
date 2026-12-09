// "Why Train Tracks Have Gaps" — shots. Original cast: Pip (rookie track worker) and Boss Bolt (foreman).
import * as THREE from 'three';
import {lerp, clamp, ss, sss, V, rng, EASE} from './engine.js';
import {poseAt, pose as poseRaw, outlined, BASE} from './char.js';
const pose = (...a) => Object.assign({}, BASE, poseRaw(...a));
import * as Wd from './world.js';
import {newCam, aim, toScreen, callout, pill, bigNumber} from './kit.js';
import {reach, walkPlan, turn, blobShadow} from './rig.js';
import {canyon, train, axleOffsets, clackAt, makePip, makeBoss, clipboard, mug, torch, sparks, dustBurst, thermometer, RAIL_TOP, GAUGE, SEC, GAP, labelTex} from './rail.js';
import {WORDS, S, END} from './timing_rail.js';
const TAU = Math.PI * 2;
const at = (li, re) => { const w = WORDS.find(w => w.l === li && re.test(w.w)); return w ? w.t : S[li]; };
const L = (li, re) => at(li, re) - S[li];
export const M8 = 33.35; const JOINTS = []; for (let s = 1; s < 30; s++) JOINTS.push(40 - s * SEC);   // 27, 14, 1, -12, -25, ...
const LOOK = (cam, focusP, x = {}) => ({ao: false, focus: cam.position.distanceTo(focusP), aperture: 0.0016, maxblur: 0.007, bloom: 0.25, bloomThreshold: 2.2, bloomRadius: 0.5, exposure: 1.0, vig: 0.36, ...x});
const STAT_Y = 330;
const stat = (ctx, big, sub, a, o = {}) => bigNumber(ctx, big, 540, STAT_Y, {size: o.size || 112, a, sub, color: o.color || '#ffe15a', scale: 0.9 + 0.1 * EASE.out(clamp(a)) + 0.06 * (o.pulse || 0)});
// comic sound word (the clack is part of the picture, not a caption)
function sfxWord(ctx, txt, x, y, a, {size = 92, col = '#ffffff', rot = -0.12, stroke = '#1a1418'} = {}) { if (a <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.rotate(rot); const s = 0.7 + 0.3 * EASE.back(clamp(a * 1.4)); ctx.scale(s, s); ctx.globalAlpha = clamp(a * 3) * (a > 0.75 ? (1 - a) * 4 : 1);
  ctx.font = `${size}px Pop`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.lineWidth = 18; ctx.strokeStyle = stroke; ctx.strokeText(txt, 0, 0); ctx.fillStyle = col; ctx.fillText(txt, 0, 0); ctx.restore(); }
const head = (ch) => ch.head.getWorldPosition(new THREE.Vector3());
const place = (ch, x, z, S0) => { ch.root.position.set(x, S0.H(x, z) + (Math.abs(x) < 2.2 ? 0.3 : 0), z); };
function hold(obj, ch, k, off = V(0, -0.08, 0.06)) { ch.root.updateMatrixWorld(true); obj.position.copy(off).applyMatrix4(ch.arms[k].hand.matrixWorld); }
// train helper: rotated to run toward -z (away from the default camera direction)
function addTrain(S0, cars, dir = -1) { const tr = train({cars}); if (dir < 0) tr.rotation.y = Math.PI; S0.scene.add(tr); tr.userData.axles = axleOffsets(cars).map(a => dir < 0 ? -a : a); return tr; }
const clacks = (tr, joints) => clackAt(tr.position.z, tr.userData.axles, joints);

// ============================================================ 0. HOOK — a wheel slams over the gap at rail level; crane up to reveal a gap every 39 feet
export function shotHook() {
  const S0 = canyon({sky: 'day', seed: 1}); const {scene} = S0; const cam = newCam(38, 0.03, 2000);
  const tr = addTrain(S0, ['box', 'gondola'], 1); const sp = sparks(60); scene.add(sp);
  const t39 = L(0, /^thirty/), tt = L(0, /^tiny/); const d = S[1]; const J = V(GAUGE, RAIL_TOP, 1);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); const tz = -16 + 30 * lt; tr.userData.run(tz, lt, 1); tr.visible = tz < 70; const c = clacks(tr, [1]);
    sp.userData.emit(J, lt, c > 0.3 ? 1 : 0);
    const kp = sss(tt - 0.2, tt + 0.7, lt), k = sss(t39 - 0.55, d - 0.05, lt); const shake = c * 0.03 * (1 - kp);
    const pA = V(3.3, 1.2, 5.2), lA = V(GAUGE, 1.5, -1.5), pB = V(1.85, 1.2, 1.5), lB = V(GAUGE, 0.58, 0.97), pC = V(2.4, 12.5, 14), lC = V(0, 0, -40);
    const cp = pA.clone().lerp(pB, kp).lerp(pC, Math.pow(k, 0.85)); const lk = lA.clone().lerp(lB, kp).lerp(lC, k); cp.x += shake * Math.sin(lt * 90); cp.y += shake * Math.cos(lt * 77);
    aim(cam, cp, lk, lerp(lerp(40, 34, kp), 44, k), lerp(0.04, 0, k));
    const jp = JOINTS.slice(2, 9).map(z => toScreen(V(0, RAIL_TOP, z), cam)); const gs = toScreen(J, cam);
    return {look: LOOK(cam, lk.clone().lerp(J, 1 - k), {aperture: lerp(lerp(0.002, 0.005, kp), 0.0004, k), maxblur: 0.008}), overlay: (ctx) => {
      if (c > 0.05 && kp < 0.2) { sfxWord(ctx, 'CLACK!', clamp(gs.x, 260, 820), clamp(gs.y - 330, 260, 1000), 1 - c * 0.6 + 0.1, {size: 120}); }
      const ga = ss(1.7, 1.9, lt) * (1 - ss(t39 - 0.35, t39 - 0.1, lt)); if (ga > 0) { ctx.save(); ctx.globalAlpha = ga; ctx.strokeStyle = '#ffe15a'; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(gs.x, gs.y, 90 + 20 * (1 - EASE.back(ga)), 0, TAU); ctx.stroke(); ctx.restore(); pill(ctx, 'TINY GAP', clamp(gs.x, 240, 840), gs.y - 170, {size: 56, bg: '#ffe15a', a: ga}); }
      jp.forEach((p, i) => { const a = ss(t39 - 0.3 + i * 0.12, t39 - 0.1 + i * 0.12, lt) * k; if (a <= 0 || !p.vis || p.y > 1150) return; ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = '#ffe15a'; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(p.x, p.y, Math.max(16, 34 - i * 3) * (1.4 - 0.4 * a), 0, TAU); ctx.stroke(); ctx.restore();
        if (i < 4 && jp[i + 1].vis) { const q = jp[i + 1]; pill(ctx, '39 FT', (p.x + q.x) / 2 + 90 - i * 12, (p.y + q.y) / 2, {size: Math.max(34, 54 - i * 6), a: a * ss(t39 + i * 0.12, t39 + 0.2 + i * 0.12, lt), bg: '#ffe15a'}); } }); }}; }};
}
// ============================================================ 1. BOSS BOLT — low-angle reveal, glare at the gap, stomp
export function shotBoss() {
  const S0 = canyon({sky: 'day', seed: 2}); const {scene} = S0; const cam = newCam(40, 0.03, 2000); const B = makeBoss(); scene.add(B.root); place(B, 0.0, -10.6, S0); B.root.rotation.y = Math.PI;
  const dust = dustBurst(22, 0xd8b088, {size: 0.5, rise: 0.25, spread: 0.8, op: 0.55}); scene.add(dust); const puffs = []; for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.IcosahedronGeometry(0.12, 2), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 1, transparent: true, depthWrite: false})); p.userData.s = i % 2 ? 1 : -1; p.userData.ph = i / 6; scene.add(p); puffs.push(p); }
  const tr = L(1, /^rid/), tb = L(1, /^boss/); const d = S[2] - S[1];
  const PK = [[0, pose('hips', {headX: 0.45, browAng: 0.3, mouth: 'frown'})], [tb, pose('hips', {headX: 0.4, browAng: 0.35, mouth: 'frown'})], [tb + 0.35, pose('hips', {headX: -0.05, headY: -0.15, browAng: 0.45, mouth: 'flat', eyeS: 0.85})],
    [tr - 0.2, pose('hips', {squash: 0.9, lHip: 0.6, lKnee: 0.5, browAng: 0.5, mouth: 'frown'})], [tr + 0.05, pose('point', {rShF: 0.3, rShR: 0.5, rEl: 0.1, headX: 0.35, squash: 1.06, mouth: 'open', browAng: 0.55}), 'back'], [d, pose('point', {rShF: 0.25, rShR: 0.45, rEl: 0.1, headX: 0.4, mouth: 'frown', browAng: 0.5})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); B.root.rotation.y = 0; B.apply(lt, poseAt(PK, lt)); B.mus.rotation.z = Math.sin(lt * 20) * 0.04 * ss(tr - 0.3, tr, lt);
    const stomp = clamp((lt - tr) / 0.6); dust.userData.at(B.root.position.clone().add(V(0.15, 0.08, 0.1)), stomp > 0 ? stomp : -1);
    const hp = head(B); puffs.forEach(p => { const u = (lt * 1.4 + p.userData.ph) % 1; p.visible = lt > tr - 0.1; p.position.copy(hp).add(V(p.userData.s * (0.62 + u * 0.4), 0.05 + u * 0.6, 0)); p.scale.setScalar(0.5 + u * 1.5); p.material.opacity = 1 - u; });
    const k = sss(0, d, lt); const sh = stomp > 0 && stomp < 0.3 ? Math.sin(lt * 80) * 0.03 * (1 - stomp / 0.3) : 0;
    aim(cam, V(lerp(1.3, 0.85, k) + sh, lerp(0.55, 0.75, k), lerp(-6.4, -7.9, k)), V(0, lerp(1.6, 1.9, k), -10.6), lerp(46, 38, k), 0.03);
    return {look: LOOK(cam, hp, {flash: 0.5 * (1 - ss(0, 0.15, lt))})}; }};
}
// ============================================================ 2. PIP — tracking shot as he walks the ties, stops, waves; proud first day
export function shotPip() {
  const S0 = canyon({sky: 'day', seed: 3}); S0.focus(0, -27); const {scene} = S0; const cam = newCam(40, 0.03, 2000); const P = makePip(); scene.add(P.root); const sh = blobShadow(0.5, 0.3); scene.add(sh);
  const box = new THREE.Group(); const bm = new THREE.MeshStandardMaterial({color: 0xd8402a, roughness: 0.5}); box.add(outlined(new THREE.BoxGeometry(0.42, 0.24, 0.2), bm, 0.012)); const hd = outlined(new THREE.TorusGeometry(0.08, 0.015, 6, 12, Math.PI), new THREE.MeshStandardMaterial({color: 0x333333}), 0.004); hd.position.y = 0.12; box.add(hd); scene.add(box);
  const tp = L(2, /^Pip/), tf = L(2, /^First/), tr = L(2, /^railroad/); const d = S[3] - S[2];
  const from = V(0, 0.42, -31), to = V(0, 0.42, -24.5); const walk = walkPlan(from, to, -0.5, tp - 0.05, {stride: 0.72});
  const PK = [[0, pose('happy')], [tp, pose('happy')], [tp + 0.2, pose('wave', {mouth: 'open'})], [tf - 0.1, pose('wave', {mouth: 'smile', rShR: 2.3})], [tf + 0.25, pose('hips', {spineX: -0.12, headX: -0.1, mouth: 'smile', squash: 1.04, browUp: 0.05})], [tr, pose('hips', {spineX: -0.15, headX: -0.12, mouth: 'open'})], [d, pose('cheer', {mouth: 'open', lShR: 0.3, lEl: 0.5, lShF: 0.3})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 2); const w = walk(lt); P.root.position.copy(w.pos); P.root.rotation.y = 0;
    const p = poseAt(PK, lt); p.walk = w.phase; p.walkAmt = w.amt; if (lt > tp + 0.2 && lt < tf) p.rShR += Math.sin(lt * 11) * 0.28; P.apply(lt, p); hold(box, P, 0, V(0, -0.2, 0)); box.rotation.set(0, 0, P.root.rotation.z);
    sh.position.set(P.root.position.x, 0.44, P.root.position.z + 0.05);
    // side-tracking while he walks, then swing around to the front as he stops
    const k = sss(tp - 0.4, tp + 0.5, lt), k2 = sss(tp, d, lt); const pz = P.root.position.z;
    aim(cam, V(lerp(3.6, 1.6, k), lerp(1.5, 1.3, k), pz + lerp(1.0, 4.2 - k2 * 0.4, k)), V(0, 1.35, pz - lerp(0.3, 0, k)), 40, 0);
    return {look: LOOK(cam, head(P), {flash: 0.35 * (1 - ss(0, 0.15, lt))}), overlay: (ctx) => { const hp = toScreen(head(P).add(V(0.4, 0.6, 0)), cam); pill(ctx, 'NEW HIRE', Math.min(880, hp.x + 120), hp.y - 60, {size: 40, bg: '#7cff9a', a: ss(tf - 0.05, tf + 0.2, lt)}); }}; }};
}
// ============================================================ 3. WHY 39 FT — a crane lowers a 39-ft rail into a 40-ft gondola; Pip guides it in
export function shotRailcar() {
  const S0 = canyon({sky: 'day', seed: 4}); const {scene} = S0; const cam = newCam(42, 0.03, 2000);
  S0.focus(-2, -50, 16); const tr = addTrain(S0, ['gondola'], 1); tr.userData.run(-38, 0, 0); tr.userData.loco.visible = false; tr.userData.stack.visible = false; const gz = -38 - 6.3 - 7;   // gondola center z
  const R = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.18, 13), new THREE.MeshStandardMaterial({color: 0x8a8c94, roughness: 0.3, metalness: 0.85})); scene.add(R);
  const stackM = new THREE.MeshStandardMaterial({color: 0x7a7c84, roughness: 0.4, metalness: 0.8}); for (let i = 0; i < 6; i++) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.18, 13), stackM); s.position.set(-4.4 + (i % 3) * 0.2, 0.09 + Math.floor(i / 3) * 0.18, gz); scene.add(s); }
  // jib crane beside the car
  const cr = new THREE.Group(); const cm = new THREE.MeshStandardMaterial({color: 0xf2c14e, roughness: 0.5}); const post = outlined(new THREE.BoxGeometry(0.4, 8, 0.4), cm, 0.02); post.position.y = 4; cr.add(post);
  const boom = outlined(new THREE.BoxGeometry(5.2, 0.35, 0.35), cm, 0.02); boom.position.set(2.4, 7.8, 0); cr.add(boom); cr.position.set(-4.8, 0, gz); scene.add(cr);
  const cab = new THREE.MeshBasicMaterial({color: 0x222222}); const cables = [0, 1].map(() => { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1, 6), cab); scene.add(c); return c; });
  const P = makePip(); scene.add(P.root); place(P, -2.5, gz + 6.8, S0); P.root.rotation.y = -0.55;
  const t39 = L(3, /^thirty/), tfit = L(3, /^fit/), t40 = L(3, /^forty/); const d = S[4] - S[3];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 4);
    const lower = EASE.io(ss(tfit - 0.9, tfit + 0.25, lt)); const swing = EASE.io(ss(0.2, tfit - 0.9, lt)); const rx = lerp(-3.4, 0, swing), ry = lerp(5.5, 1.85, lower) + (1 - swing) * 0.5;
    R.position.set(rx, ry, gz); R.rotation.z = Math.sin(lt * 2.2) * 0.04 * (1 - lower);
    cables.forEach((c, i) => { const z = gz + (i ? 4 : -4); const top = V(-4.8 + lerp(1.4, 4.8, swing), 7.6, z), bot = V(rx, ry + 0.09, z); c.position.copy(top).lerp(bot, 0.5); c.scale.y = top.distanceTo(bot); c.lookAt(bot); c.rotateX(Math.PI / 2); });
    cr.children[1].position.x = lerp(1.6, 2.4, swing);
    const PK = [[0, pose('cheer', {mouth: 'open', headX: -0.3, headY: 0.45, spineY: 0.2})], [tfit - 0.3, pose('worried', {headX: -0.35, headY: 0.4, spineY: 0.2, mouth: 'flat'})], [tfit + 0.4, pose('cheer', {mouth: 'open'}), 'back'], [d, pose('cheer', {mouth: 'smile'})]]; P.apply(lt, poseAt(PK, lt));
    const k = sss(0, d, lt); aim(cam, V(lerp(-9.5, -7.4, k), lerp(9.5, 11.5, k), gz + lerp(18, 13.5, k)), V(lerp(-1.4, -0.4, k), lerp(2.4, 1.4, k), gz + lerp(-0.5, -1.5, k)), 42, 0);
    const re = [toScreen(V(rx, ry + 0.4, gz - 6.5), cam), toScreen(V(rx, ry + 0.4, gz + 6.5), cam)]; const ce = [toScreen(V(1.45, 3.25, gz - 7), cam), toScreen(V(1.45, 3.25, gz + 7), cam)];
    const bracket = (ctx, a, b, txt, col, al, up, f = 0.5) => { if (al <= 0) return; ctx.save(); ctx.globalAlpha = al; ctx.strokeStyle = col; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(a.x, a.y + up); ctx.lineTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.lineTo(b.x, b.y + up); ctx.stroke(); ctx.restore(); pill(ctx, txt, clamp(lerp(a.x, b.x, f), 200, 880), lerp(a.y, b.y, f) + (up > 0 ? -50 : 50), {size: 48, bg: col, a: al}); };
    return {look: LOOK(cam, V(0, 2, gz), {aperture: 0.0008}), overlay: (ctx) => { bracket(ctx, re[0], re[1], '39 FT RAIL', '#ffe15a', ss(t39 - 0.2, t39 + 0.2, lt) * (1 - ss(tfit - 0.2, tfit, lt)), 22); bracket(ctx, ce[0], ce[1], '40 FT CAR', '#7cd8ff', ss(t40 - 0.2, t40 + 0.15, lt), -22, 0.25);
      if (lt > tfit + 0.3) bracket(ctx, re[0], re[1], '39 FT', '#ffe15a', ss(tfit + 0.3, tfit + 0.5, lt), 22, 0.7); }}; }};
}
// ============================================================ 4. CLICKETY-CLACK — wheels pound the joints; then "All. Day. Long." on the porch bench
export function shotClack() {
  const S0 = canyon({sky: 'day', seed: 5}); S0.focus(0, -8, 16); const {scene} = S0; const cam = newCam(38, 0.03, 2000); const tr = addTrain(S0, ['box', 'box', 'gondola', 'box'], 1); const sp = sparks(60); scene.add(sp);
  const tcc = L(4, /^clickety/); const d = 16.40 - S[4]; const JJ = [-12, 1];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); const tz = -44 + 22 * lt; tr.userData.run(tz, lt, 1); let c = 0, jz = JJ[0]; for (const j of JJ) { const v = clacks(tr, [j]); if (v > c) { c = v; jz = j; } }
    sp.userData.emit(V(GAUGE, RAIL_TOP, jz), lt, c > 0.3 ? 1 : 0); tr.userData.loco.position.y = c * 0.03;
    const k = sss(0, d, lt); const sh = c * 0.012 * ss(0.8, 1.2, lt); aim(cam, V(lerp(3.3, 2.7, k) + Math.sin(lt * 70) * sh, lerp(0.75, 0.62, k), lerp(6.5, 5.2, k)), V(0.4, lerp(1.4, 1.7, k), -12), 38, 0.04);
    const js = toScreen(V(GAUGE, RAIL_TOP, jz), cam); const hits = Math.floor(lt * 22 / 1.9);
    return {look: LOOK(cam, V(0.6, 1.2, Math.max(-12, tz + 4)), {aperture: 0.0012, flash: 0.0}), overlay: (ctx) => { if (c > 0.05) { const ph = hits % 2; sfxWord(ctx, ph ? 'CLACK!' : 'CLICK!', clamp(js.x + (ph ? 120 : -120), 240, 840), clamp(js.y - 380 - ph * 70, 300, 1050), 1 - c * 0.7, {size: lt > tcc - 0.2 ? 124 : 96, rot: ph ? 0.12 : -0.12}); } }}; }};
}
export function shotPorch(sky, idx) {
  return () => { const S0 = canyon({sky, seed: 6}); const {scene, shack} = S0; const cam = newCam(38, 0.03, 2000); const tr = addTrain(S0, ['box', 'box', 'gondola', 'box', 'box'], -1);
    const bench = shack.userData.bench; bench.updateMatrixWorld(true); const bp = bench.getWorldPosition(new THREE.Vector3());
    const P = makePip(), B = makeBoss(); scene.add(P.root, B.root); const sit = {lHip: 1.5, rHip: 1.5, lKnee: 1.45, rKnee: 1.45};
    P.root.position.set(bp.x + 0.1, 0.33, bp.z + 0.55); B.root.position.set(bp.x + 0.1, 0.36, bp.z - 0.6); P.root.rotation.y = B.root.rotation.y = Math.PI / 2;
    const face = [['worried', {lidHalf: 0.3, mouth: 'frown'}], ['worried', {lidHalf: 0.6, mouth: 'flat', browAng: 0.35}], ['bored', {lidHalf: 0.95, mouth: 'flat', headZ: 0.25, spineX: 0.2}]][idx];
    const bface = [{browAng: 0.4, mouth: 'frown'}, {browAng: 0.55, mouth: 'frown', eyeS: 0.8}, {browAng: 0.6, mouth: 'flat', eyeS: 0.7, lidHalf: 0.5}][idx];
    const mg = mug(); scene.add(mg); if (sky === 'night') tr.userData.headlight.material.emissiveIntensity = 4;
    return {scene, cam, update(lt) { Wd.tickAll(scene, lt + idx * 3); const tz = 70 - 26 * (lt + idx * 0.37); tr.userData.run(tz, lt, 1); const c = clacks(tr, [1, -12, 14]);
      const p = pose(face[0], {...sit, ...face[1]}); P.apply(lt, p); reach(P, 0, head(P).add(V(0, -0.02, 0.46)), p, lt); reach(P, 1, head(P).add(V(0, -0.02, -0.46)), p, lt);
      const q = pose('hips', {...sit, ...bface, headZ: c * 0.05}); q.rShR = 0.3; q.rShF = 0.9; q.rEl = 1.3; B.apply(lt, q); hold(mg, B, 1, V(0, -0.05, 0.08)); mg.rotation.set(0, 0, 0);
      const k = lt * 0.2; aim(cam, V(bp.x + 6.2 - k, 1.5, bp.z + 1.4 + k), V(bp.x, 1.45, bp.z - 0.1), 38, 0);
      return {look: LOOK(cam, V(bp.x, 1.4, bp.z), {aperture: 0.0012, flash: 0.35 * (1 - ss(0, 0.1, lt)), exposure: sky === 'night' ? 1.2 : 1}), overlay: (ctx) => { if (c > 0.05) sfxWord(ctx, 'CLACK!', 760, 1500, 1 - c * 0.7, {size: 96, rot: 0.1}); }}; }}; };
}
// ============================================================ 5. ONE JOB — Boss's eye twitches; hands Pip the clipboard; points down the endless track
export function shotTwitch() {
  const S0 = canyon({sky: 'day', seed: 7}); const {scene, shack} = S0; const cam = newCam(36, 0.03, 2000); const B = makeBoss(); scene.add(B.root); place(B, -3.2, -7.2, S0); B.root.position.y = 0.36; B.root.rotation.y = Math.PI / 2;
  const puffs = []; for (let i = 0; i < 8; i++) { const p = new THREE.Mesh(new THREE.IcosahedronGeometry(0.16, 2), new THREE.MeshStandardMaterial({color: 0xc8d4e4, roughness: 1, transparent: true, depthWrite: false})); p.userData.s = i % 2 ? 1 : -1; p.userData.ph = i / 8; scene.add(p); puffs.push(p); }
  const tr = addTrain(S0, ['box', 'box', 'box'], -1); const tn = L(5, /^noise/); const d = 20.85 - S[5];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 8); tr.userData.run(60 - 25 * lt, lt, 1); const c = clacks(tr, [1, -12]);
    const tw = Math.sin(lt * 30) > 0.6 ? 0.6 : 0; const p = pose('hips', {browAng: 0.5, mouth: 'frown', headZ: c * 0.06, squash: 1 + c * 0.03}); p.lidHalf = tw; B.apply(lt, p); B.mus.rotation.z = Math.sin(lt * 26) * 0.05;
    const hp = head(B); puffs.forEach(q => { const u = (lt * 1.6 + q.userData.ph) % 1; q.visible = lt > tn - 0.6; q.position.copy(hp).add(V(0.1, -0.05 + u * 0.8, q.userData.s * (0.62 + u * 0.5))); q.scale.setScalar(0.7 + u * 1.8); q.material.opacity = 1 - u; });
    const k = sss(0, tn + 0.2, lt); aim(cam, V(lerp(1.6, 0.5, k), lerp(1.7, 1.95, k), lerp(-6.2, -6.9, k)), hp.clone().add(V(0, lerp(-0.5, 0.05, k), 0)), lerp(40, 36, k), 0);
    const es = toScreen(hp.clone().add(V(0.4, 0.1, 0.3)), cam);
    return {look: LOOK(cam, hp, {flash: 0.4 * (1 - ss(0, 0.12, lt))}), overlay: (ctx) => { if (c > 0.05) sfxWord(ctx, 'CLACK!', 300, 1520, 1 - c * 0.7, {size: 90}); if (tw) sfxWord(ctx, '*twitch*', es.x + 90, es.y - 40, 0.5, {size: 50, col: '#ffe15a', rot: 0.2}); }}; }};
}
export function shotJob() {
  const S0 = canyon({sky: 'day', seed: 8}); const {scene} = S0; const cam = newCam(38, 0.03, 2000); const P = makePip(), B = makeBoss(); scene.add(P.root, B.root);
  place(P, 2.9, -4.5, S0); place(B, 2.9, -7.0, S0); P.root.rotation.y = Math.PI; B.root.rotation.y = 0; const cb = clipboard(); scene.add(cb);
  const tj = 22.405 - 20.85, tc = 22.91 - 20.85; const d = S[6] - 20.85; const tE = at(5, /^every/) - 20.85;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 10);
    const push = EASE.back(clamp((lt - 0.15) / 0.5));
    const q = pose('hips', {browAng: 0.45, mouth: 'flat', headX: 0.1}); q.lShF = lerp(0.4, 1.35, push); q.lShR = 0.15; q.lEl = lerp(1.2, 0.25, push); if (lt > tc - 0.1) { const pk = EASE.back(clamp((lt - tc + 0.1) / 0.35)); q.rShF = lerp(0.1, 1.45, pk); q.rShR = lerp(0.2, -0.15, pk); q.rEl = 0.05; q.mouth = 'open'; q.headY = lerp(0, -0.7, pk); q.squash = 1 + pk * 0.04; }
    B.apply(lt, q); const handoff = lt > tj;
    const p = pose('curious', {headX: 0.15, mouth: lt > tj ? 'o' : 'flat', eyeS: lt > tj ? 1.15 : 1}); P.apply(lt, p);
    if (!handoff) { hold(cb, B, 0, V(0, -0.1, 0.1)); cb.quaternion.copy(B.root.quaternion); reach(P, 1, cb.position.clone().add(V(0.2, 0.05, 0.12)), p, lt, ss(tj - 0.6, tj - 0.1, lt)); }
    else { reach(P, 1, P.root.position.clone().add(V(-0.25, 1.25, -0.35)), p, lt); reach(P, 0, P.root.position.clone().add(V(0.25, 1.2, -0.35)), p, lt); hold(cb, P, 1, V(0.12, 0.05, -0.12)); cb.quaternion.copy(P.root.quaternion); cb.rotateY(Math.PI); cb.rotateX(-0.6); }
    // OTS behind Pip; on "close every gap" whip around to look down the endless track
    const w = EASE.io(ss(tc - 0.05, tc + 0.7, lt)); const ots = V(4.95, 2.4, -2.75), down = V(0.6, 2.4, -1.6); const cp = ots.clone().lerp(down, w);
    const lk = head(B).clone().add(V(-0.3, -0.25, 0)).lerp(V(-0.3, 0.2, -60), w); aim(cam, cp, lk, lerp(38, 44, w), 0);
    const xs = JOINTS.slice(3, 10).map(z => toScreen(V(-GAUGE, RAIL_TOP, z), cam));
    return {look: LOOK(cam, w > 0.5 ? V(0, 0, -20) : head(B), {aperture: w > 0.5 ? 0.0004 : 0.0016, exposure: lerp(0.88, 1, w)}), overlay: (ctx) => {
      xs.forEach((p, i) => { const a = ss(tE + i * 0.09, tE + 0.12 + i * 0.09, lt); if (a <= 0 || !p.vis) return; const s = 34 * (1.2 - i * 0.1) * (0.6 + 0.4 * EASE.back(a)); ctx.save(); ctx.lineCap = 'round'; for (const [lw, col] of [[18, '#1a1418'], [10, '#ff4a3a']]) { ctx.lineWidth = lw * (1 - i * 0.08); ctx.strokeStyle = col; ctx.beginPath(); ctx.moveTo(p.x - s, p.y - s); ctx.lineTo(p.x + s, p.y + s); ctx.moveTo(p.x + s, p.y - s); ctx.lineTo(p.x - s, p.y + s); ctx.stroke(); } ctx.restore(); }); }}; }};
}
// ============================================================ 6. WELD — sparks at rail level; welds light up down the line; silent train; Boss dances
export function shotWeld() {
  const S0 = canyon({sky: 'day', seed: 9, trackOpts: {}}); const {scene, track} = S0; const cam = newCam(38, 0.03, 2000); const P = makePip(); scene.add(P.root);
  const T = torch(); scene.add(T); const sp = sparks(120); scene.add(sp); const fl = new THREE.PointLight(0x9ad0ff, 0, 6, 1.5); scene.add(fl);
  const visor = outlined(new THREE.BoxGeometry(0.62, 0.42, 0.08), new THREE.MeshStandardMaterial({color: 0x1a2a2a, roughness: 0.1, metalness: 0.5}), 0.015); visor.position.set(0, 0.02, 0.5); 
  const J = track.userData.joints; const j0 = J.findIndex(j => Math.abs(j.z - 1) < 0.1); const GL = J.map(j => [-1, 1].map(sx => { const g = Wd.glow(0xffa040, 1, 1); g.position.set(sx * GAUGE, RAIL_TOP + 0.05, j.z); scene.add(g); return g; })); const d = S[6] + 1.66 - S[6];
  P.root.position.set(-1.62, 0.3, 1.0); P.root.rotation.y = Math.PI / 2; const kneel = {lHip: 1.6, lKnee: 2.1, rHip: 0.6, rKnee: 1.7, spineX: 0.35, headX: 0.22};
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 12); P.root.position.y = -0.05;
    const p = pose('idle', {...kneel, lidHalf: 0.45, browAng: 0.3, mouth: 'flat'}); P.apply(lt, p); const tip = V(-GAUGE - 0.02, RAIL_TOP - 0.03, 1.0); reach(P, 1, tip.clone().add(V(-0.28, 0.25, 0.22)), p, lt); reach(P, 0, tip.clone().add(V(-0.36, 0.12, 0.42)), p, lt);
    hold(T, P, 1, V(0, -0.02, 0.05)); T.lookAt(tip); const on = lt > 0.15 ? 1 : 0; sp.userData.emit(tip, lt, on); fl.position.copy(tip).add(V(0, 0.2, 0)); fl.intensity = on * (1.6 + 0.8 * Math.sin(lt * 60) * Math.sin(lt * 23));
    // welds glow at this joint, then down the line
    J.forEach((j, i) => { const order = i - j0; const tW = 0.25 + Math.max(0, order) * 0.13; const g = ss(tW, tW + 0.15, lt); j.welds.forEach(wm => { wm.visible = order >= 0 && g > 0; wm.scale.z = Math.max(0.001, g); wm.material.emissiveIntensity = order >= 0 ? 2.5 * (1 - ss(tW + 0.3, tW + 1.2, lt)) + 0.2 : 0; }); GL[i].forEach(q => { const hot = order >= 0 ? g * (1 - 0.6 * ss(tW + 0.6, tW + 2.5, lt)) : 0; q.visible = hot > 0.01 && order > 0; q.scale.setScalar(0.6 + 2.6 * hot); q.material.opacity = hot; }); });
    const k = sss(0.75, d, lt); aim(cam, V(lerp(1.25, 2.0, k), lerp(1.15, 3.8, k), lerp(1.25, 6.5, k)), V(lerp(-1.35, -0.3, k), lerp(1.05, 0.6, k), lerp(0.95, -14, k)), lerp(46, 40, k), 0.03);
    return {look: LOOK(cam, tip, {aperture: lerp(0.0022, 0.0006, k), bloom: 0.6, bloomThreshold: 1.15, flash: 0.3 * (1 - ss(0, 0.12, lt))})}; }};
}
export function shotSilent() {
  const S0 = canyon({sky: 'day', seed: 10, trackOpts: {style: 'welded'}}); const {scene} = S0; const cam = newCam(36, 0.03, 2000); const tr = addTrain(S0, ['box', 'gondola', 'box', 'box', 'box'], -1);
  const P = makePip(), B = makeBoss(); scene.add(P.root, B.root); place(P, 3.1, -2.4, S0); place(B, 3.3, -4.0, S0); P.root.rotation.y = 1.35; B.root.rotation.y = 1.75;
  const mg = mug(); scene.add(mg); const d = S[6] + 3.46 - (S[6] + 1.66);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 14); tr.userData.run(4 - 20 * lt, lt, 1, 0);
    const p = pose('idle', {mouth: 'o', eyeS: 1.2, browUp: 0.15, headY: -0.5 + Math.sin(lt * 1.6) * 0.15}); P.apply(lt, p);
    const q = pose('hips', {lidHalf: ss(0.3, 0.9, lt) * 0.95, mouth: 'smile', headX: -0.25, browAng: -0.15}); q.rShR = 0.3; q.rShF = 0.9; q.rEl = 1.3; B.apply(lt, q); hold(mg, B, 1, V(0, -0.05, 0.08));
    B.mus.rotation.z = Math.sin(lt * 3) * 0.05;
    const k = sss(0, d, lt); aim(cam, V(lerp(9.4, 8.6, k), lerp(1.6, 1.7, k), lerp(-2.6, -3.0, k)), V(2.6, 1.5, -3.2), 36, 0);
    return {look: LOOK(cam, head(P), {aperture: 0.0016, flash: 0.3 * (1 - ss(0, 0.12, lt))}), overlay: (ctx) => { pill(ctx, '...silence...', 540, STAT_Y, {size: 56, bg: '#ffffff', a: ss(0.25, 0.5, lt)}); }}; }};
}
export function shotDance() {
  const S0 = canyon({sky: 'day', seed: 11, trackOpts: {style: 'welded'}}); const {scene} = S0; const cam = newCam(38, 0.03, 2000); const P = makePip(), B = makeBoss(); scene.add(P.root, B.root);
  place(B, 3.2, -3.5, S0); place(P, 2.9, -2.0, S0); B.root.rotation.y = 1.5; P.root.rotation.y = 1.0; const mg = mug(); scene.add(mg); const d = S[7] - (S[6] + 3.46); const y0 = B.root.position.y;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 16); const beat = lt * 3.2 * TAU / 2; const on = ss(0.1, 0.35, lt); const hop = Math.max(0, Math.sin(beat)) * 0.3 * on;
    B.root.position.y = y0 + hop; const q = pose('cheer', {mouth: 'open', squash: 1 + (hop > 0.02 ? 0.06 : -0.08) * on, lHip: hop * 1.5, rHip: hop * 1.5, lKnee: hop * 2, rKnee: hop * 2, headZ: Math.sin(beat) * 0.15, lidHalf: 0.4});
    q.rShF = 1.0 + Math.sin(beat) * 0.4; q.rShR = 1.6; q.rEl = 0.6; q.lShR = 2.4 + Math.sin(beat + 1) * 0.3; B.apply(lt, q); hold(mg, B, 1, V(0, -0.05, 0.08)); mg.rotation.z = Math.sin(beat) * 0.4; B.mus.rotation.z = Math.sin(beat) * 0.12;
    P.apply(lt, pose('shrug', {mouth: 'smirk', headZ: -0.15, headY: 0.4}));
    const k = sss(0, d, lt); aim(cam, V(lerp(8.6, 7.6, k), lerp(1.4, 1.6, k), lerp(-2.4, -2.9, k)), V(3.0, 1.6, -2.9), 38, 0.03);
    const bh = toScreen(head(B).add(V(0, 1.0, 0)), cam);
    return {look: LOOK(cam, head(B), {flash: 0.3 * (1 - ss(0, 0.12, lt))}), overlay: (ctx) => { for (let i = 0; i < 3; i++) { const u = (lt * 0.9 + i / 3) % 1; sfxWord(ctx, '♪', bh.x - 140 + i * 140 + Math.sin(u * 6) * 20, bh.y - u * 200, Math.min(0.7, u + 0.1) * on, {size: 80, col: '#7cff9a', rot: 0.2}); } }}; }};
}
// ============================================================ 7. SUMMER — the sun swells; the thermometer shoots up; everything sweats
export function shotSummer() {
  const S0 = canyon({sky: 'heat', seed: 12, trackOpts: {style: 'welded'}}); const {scene, sun, sun2, poles} = S0; const cam = newCam(44, 0.03, 2000); const th = thermometer(); const pl = poles[2]; th.position.copy(pl.position).add(V(-0.15, 1.2, 0.12)); th.rotation.y = -0.6; scene.add(th);
  const P = makePip(); scene.add(P.root); place(P, 2.6, pl.position.z + 1.2, S0); P.root.rotation.y = -0.4; const d = S[8] - S[7];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 20); const k = sss(0, d, lt); sun.scale.setScalar(lerp(80, 150, k)); sun2.scale.setScalar(lerp(220, 420, k)); th.userData.set(lerp(0.35, 0.95, EASE.out(ss(0.2, d - 0.1, lt))));
    P.apply(lt, pose('worried', {sweat: 1, mouth: 'open', lidHalf: 0.4, headX: -0.25, rShF: 1.6, rShR: 0.3, rEl: 2.2}));
    aim(cam, V(lerp(5.5, 4.4, k), lerp(4.0, 2.0, k), pl.position.z + lerp(6.5, 4.8, k)), V(lerp(30, 3.2, k), lerp(60, 2.4, k), lerp(-260, pl.position.z, k)).lerp(V(3.6, 2.3, pl.position.z), k * k), 44, 0);
    return {look: LOOK(cam, th.position, {aperture: 0.0008, bloom: 0.8, bloomThreshold: 1.05, exposure: 1.06, flash: 0.5 * (1 - ss(0, 0.2, lt))}), overlay: (ctx) => { const tp = toScreen(th.position.clone().add(V(0, 2.3, 0)), cam); const deg = Math.round(lerp(72, 118, EASE.out(ss(0.2, d - 0.1, lt)))); if (tp.vis && tp.x > 120 && tp.x < 960 && tp.y > 200) pill(ctx, `${deg}°F`, clamp(tp.x + 140, 200, 880), tp.y, {size: 54, bg: '#ff8a5a', a: ss(0.15, 0.35, lt) * ss(0.45, 0.65, k)}); }}; }};
}
// ============================================================ 8. STEEL GROWS — heat-glow on the rail, the rail mark creeps past Pip's chalk line; then the long view: +1 inch per 10°F
function tapeTex() { return labelTex([''], {w: 64, h: 1024, bg: '#f2c14e', border: '#2a2018'}); }
export function shotGrow() {
  const S0 = canyon({sky: 'heat', seed: 13, trackOpts: {style: 'welded'}}); const {scene, track} = S0; const cam = newCam(38, 0.03, 2000); const P = makePip(); scene.add(P.root);
  const rm = track.userData.railMat; rm.emissive = new THREE.Color(1, 0.22, 0.03); rm.emissiveIntensity = 0.25; rm.roughness = 0.55; rm.metalness = 0.6;
  // spare rail lying on the sand beside the track, its end on a tape measure
  const sm = new THREE.MeshStandardMaterial({color: 0x8a8c94, roughness: 0.3, metalness: 0.85, emissive: new THREE.Color(1, 0.3, 0.05), emissiveIntensity: 0}); const spare = new THREE.Group();
  const prof = [[0.13, 0.07, 0.6], [0.04, 0.1, 0.5], [0.2, 0.03, 0.3]]; const parts = prof.map(([w, h]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 1), sm); m.castShadow = true; spare.add(m); return m; });
  parts[0].position.y = 0.165; parts[1].position.y = 0.08; parts[2].position.y = 0.015; scene.add(spare);
  const X = 2.5, Z0 = -3.0, L0 = 5.0; const tex = canvasTexT(); const tape = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 2.6), new THREE.MeshStandardMaterial({map: tex, roughness: 0.6})); tape.rotation.x = -Math.PI / 2; tape.position.set(X + 0.22, 0.012, Z0 + L0 + 0.2); scene.add(tape);
  const red = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.006, 0.025), new THREE.MeshBasicMaterial({color: 0xe0281a})); red.position.set(X + 0.1, 0.02, Z0 + L0); scene.add(red);
  P.root.position.set(X - 1.25, 0.3, Z0 + L0 - 0.15); P.root.rotation.y = Math.PI / 2; const kneel = {lHip: 1.6, lKnee: 2.1, rHip: 0.6, rKnee: 1.7, spineX: 0.35, headX: 0.35};
  const d = M8 - S[8]; const tg = L(8, /^grows/);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 22); const heat = ss(0, d, lt); sm.emissiveIntensity = 0.05 + heat * 0.7;
    const grow = EASE.io(ss(tg - 0.1, d - 0.15, lt)) * 0.32; const Ln = L0 + grow; parts.forEach(m => { m.scale.z = Ln; m.position.z = 0; }); spare.position.set(X, 0, Z0 + Ln / 2);
    const p = pose('worried', {sweat: 1, spineX: 0.3, headX: 0.35, mouth: grow > 0.08 ? 'O' : 'flat', eyeS: 1 + grow * 0.6, browUp: grow * 0.4, lShF: 0.5, rShF: 0.5, lEl: 1.2, rEl: 1.2}); P.apply(lt, p);
    const k = sss(0, d, lt); aim(cam, V(lerp(X + 3.0, X + 2.6, k), lerp(1.4, 1.3, k), Z0 + L0 + 0.1), V(X - 0.55, lerp(1.0, 0.95, k), Z0 + L0 + 0.1), 50, 0);
    const e0 = toScreen(V(X, 0.2, Z0 + L0), cam), e1 = toScreen(V(X, 0.2, Z0 + Ln), cam);
    return {look: LOOK(cam, V(X, 0.1, Z0 + L0), {aperture: 0.0025, maxblur: 0.007, bloom: 0.6, bloomThreshold: 1.2, flash: 0.3 * (1 - ss(0, 0.12, lt))}), overlay: (ctx) => {
      if (grow > 0.02) { ctx.save(); ctx.strokeStyle = '#ffe15a'; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.beginPath(); const dx = e1.x - e0.x, dy = e1.y - e0.y, n = Math.hypot(dx, dy) || 1, ux = dx / n, uy = dy / n; const ox = -uy * 90, oy = ux * 90; ctx.moveTo(e0.x + ox, e0.y + oy); ctx.lineTo(e1.x + ox, e1.y + oy); ctx.stroke(); ctx.fillStyle = '#ffe15a'; ctx.beginPath(); ctx.moveTo(e1.x + ox + ux * 30, e1.y + oy + uy * 30); ctx.lineTo(e1.x + ox - uy * 22, e1.y + oy + ux * 22); ctx.lineTo(e1.x + ox + uy * 22, e1.y + oy - ux * 22); ctx.fill(); ctx.restore(); }
      pill(ctx, 'STEEL GROWS', 540, STAT_Y, {size: 64, bg: '#ff8a5a', a: ss(tg - 0.15, tg + 0.1, lt)}); }}; }};
}
function canvasTexT() { const c = document.createElement('canvas'); c.width = 64; c.height = 1024; const g = c.getContext('2d'); g.fillStyle = '#f2c14e'; g.fillRect(0, 0, 64, 1024); g.fillStyle = '#1a1418';
  for (let i = 0; i <= 64; i++) { const y = i * 16; const L = i % 8 === 0 ? 40 : i % 4 === 0 ? 26 : 14; g.fillRect(0, y - 2, L, 4); } g.font = 'bold 22px Pop'; for (let i = 8; i < 64; i += 8) { g.save(); g.translate(50, i * 16); g.rotate(Math.PI / 2); g.textAlign = 'center'; g.fillText(String(i / 8), 0, 0); g.restore(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
export function shotStretch() {
  const S0 = canyon({sky: 'heat', seed: 14, trackOpts: {style: 'welded'}}); const {scene, track} = S0; const cam = newCam(40, 0.05, 2000); const rm = track.userData.railMat; rm.emissive = new THREE.Color(1, 0.22, 0.03); rm.emissiveIntensity = 0.25; rm.metalness = 0.5; rm.roughness = 0.6;
  const t0 = M8; const tin = at(8, /^inch/) - t0, tten = at(8, /^ten/) - t0, tdeg = at(8, /^degrees/) - t0; const d = S[9] - t0;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 24); const k = sss(0, d, lt); aim(cam, V(lerp(-3.2, -2.6, k), lerp(18, 14, k), lerp(14, 9, k)), V(0, 0, lerp(-50, -40, k)), 40, -0.04);
    const steps = [tin - 0.4, tten - 0.25, tdeg + 0.25]; const n = steps.filter(s => lt > s).length;
    const a = toScreen(V(0, 0.6, 1), cam), b = toScreen(V(0, 0.6, -120), cam);
    return {look: LOOK(cam, V(0, 0, -40), {aperture: 0, bloom: 0.8, bloomThreshold: 1.05}), overlay: (ctx) => {
      // arrows pushing outward at both ends of the long stretch
      const pushA = n * 0.33; for (const [p, dir] of [[a, 1], [b, -1]]) { ctx.save(); ctx.fillStyle = '#ff5a3a'; ctx.strokeStyle = '#1a1418'; ctx.lineWidth = 8; const L0 = 60 + pushA * 60; ctx.translate(p.x, p.y); ctx.rotate(Math.atan2(b.y - a.y, b.x - a.x) + (dir > 0 ? Math.PI : 0)); ctx.beginPath(); ctx.moveTo(0, -14); ctx.lineTo(L0, -14); ctx.lineTo(L0, -34); ctx.lineTo(L0 + 44, 0); ctx.lineTo(L0, 34); ctx.lineTo(L0, 14); ctx.lineTo(0, 14); ctx.closePath(); ctx.stroke(); ctx.fill(); ctx.restore(); }
      stat(ctx, `+${n} INCH${n === 1 ? '' : 'ES'}`, `${80 + n * 10}°F — EVERY 10° ADDS ABOUT AN INCH`, ss(tin - 0.5, tin - 0.2, lt), {color: '#ff9a6a', pulse: n ? Math.sin(clamp((lt - steps[n - 1]) / 0.3) * Math.PI) : 0});
      ctx.save(); ctx.font = '34px Pop'; ctx.textAlign = 'center'; ctx.fillStyle = '#ffffff'; ctx.strokeStyle = '#1a1418'; ctx.lineWidth = 8; const t = '(on about a quarter mile of track)'; ctx.globalAlpha = ss(tten, tten + 0.3, lt); ctx.strokeText(t, 540, 470); ctx.fillText(t, 540, 470); ctx.restore(); }}; }};
}
// ============================================================ 9. SUN KINK — strain, then the rails snap sideways; a train screeches to a stop; coffee everywhere
function kinkScene(seed) { const S0 = canyon({sky: 'heat', seed, trackOpts: {style: 'welded', bendSeg: 60}}); S0.focus(0, -12, 16); const rm = S0.track.userData.railMat; rm.emissive = new THREE.Color(1, 0.22, 0.03); rm.emissiveIntensity = 0.3; rm.color.setHex(0x8a6a5a); rm.metalness = 0.5; rm.roughness = 0.6;
  const bend = (A) => (z) => { const u = (z + 16) / 9; return Math.abs(u) > 1.6 ? 0 : A * Math.sin(u * Math.PI) * Math.exp(-u * u * 0.9); }; return {S0, bend}; }
export function shotStrain() {
  const {S0, bend} = kinkScene(15); const {scene, track} = S0; const cam = newCam(40, 0.03, 2000); const P = makePip(), B = makeBoss(); scene.add(P.root, B.root); place(P, 2.0, -6.4, S0); place(B, 3.0, -7.6, S0); P.root.rotation.y = 0.45; B.root.rotation.y = 0.25;
  const mg = mug(); scene.add(mg); const d = S[9] + 3.07 - S[9];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 26); const j = ss(0.2, d, lt); track.userData.setBend(z => bend(0.06 * j)(z) + Math.sin(lt * 70 + z) * 0.007 * j);
    const back = ss(1.6, 2.4, lt); P.root.position.z = -6.4 + back * 0.5; B.root.position.z = -7.6 + back * 0.45;
    const p = pose('worried', {sweat: 1, mouth: 'O', eyeS: 1.2, headY: 0, lShF: 0.9, rShF: 0.9, lEl: 1.4, rEl: 1.4, squash: 1 - back * 0.05}); P.apply(lt, p);
    const q = pose('worried', {mouth: 'frown', sweat: 1, browAng: -0.2}); q.rShR = 0.3; q.rShF = 0.9; q.rEl = 1.3; B.apply(lt, q); hold(mg, B, 1, V(0, -0.05, 0.08));
    const sh = Math.sin(lt * 50) * 0.006 * j; const k = sss(0, d, lt); aim(cam, V(lerp(4.8, 4.5, k) + sh, lerp(2.5, 2.3, k), lerp(-0.9, -1.6, k)), V(0.6, 0.8, -12), 42, 0.02);
    const kp = toScreen(V(0, 0.8, -16), cam);
    return {look: LOOK(cam, V(2.8, 1.4, -6.8), {aperture: 0.0012, exposure: 0.92, flash: 0.3 * (1 - ss(0, 0.12, lt))}), overlay: (ctx) => { if (lt > 0.8) sfxWord(ctx, 'creeeak...', 380 + ((lt * 3) | 0) % 2 * 260, 1470, ((lt - 0.8) % 1.1) / 1.1, {size: 74, col: '#ffd0a0', rot: -0.06}); }}; }};
}
export function shotBend() {
  const {S0, bend} = kinkScene(16); const {scene, track} = S0; const cam = newCam(44, 0.03, 2000); const db = dustBurst(70); scene.add(db); const t0 = S[9] + 3.07; const tb = at(9, /^bent/) - t0; const d = 42.5 - t0;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 28); const A = 1.5 * EASE.back(clamp((lt - tb + 0.15) / 0.45)); track.userData.setBend(bend(A)); db.userData.at(V(0.6, 0.4, -16), clamp((lt - tb + 0.1) / 1.2));
    const sh = clamp(1 - Math.abs(lt - tb - 0.1) / 0.5) * 0.06; aim(cam, V(3.0 + Math.sin(lt * 60) * sh, 6.6, -3.0), V(0.3, 0.4, -17), 44, 0);
    return {look: LOOK(cam, V(0, 0.5, -16), {aperture: 0, bloom: 0.45, bloomThreshold: 1.5}), overlay: (ctx) => { sfxWord(ctx, 'BWANG!', 560, 1450, ss(tb - 0.1, tb + 0.2, lt) * (1 - ss(tb + 0.8, tb + 1.1, lt)) * 0.7, {size: 120, col: '#ff8a5a'}); }}; }};
}
export function shotKink() {
  const {S0, bend} = kinkScene(17); const {scene, track} = S0; track.userData.setBend(bend(1.5)); const cam = newCam(40, 0.03, 2000); const tr = addTrain(S0, ['box', 'box'], -1);
  const B = makeBoss(); scene.add(B.root); place(B, 2.7, -11.5, S0); B.root.rotation.y = -0.6; const mg = mug(); scene.add(mg); const sp = sparks(100); scene.add(sp);
  const splash = []; for (let i = 0; i < 18; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.05 + (i % 4) * 0.015, 8, 6), new THREE.MeshStandardMaterial({color: 0x5a3218, roughness: 0.2})); scene.add(s); splash.push(s); }
  const stain = new THREE.Mesh(new THREE.CircleGeometry(0.2, 16), new THREE.MeshStandardMaterial({color: 0x5a3218, roughness: 0.3})); B.spine.add(stain); stain.position.set(0.05, 0.3, 0.31); stain.scale.setScalar(0.001);
  const t0 = 42.5; const ts = at(9, /^sun/) - t0; const d = S[10] - t0; const stopT = 1.5;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 30);
    const uu = clamp(lt / stopT); const z = 4 + 24 * (1 - uu) * (1 - uu); const v = 48 * (1 - uu) / stopT; tr.userData.run(z, lt, v / 16, 0);
    sp.userData.emit(V(GAUGE, RAIL_TOP, z - 4.4), lt, v > 1 ? 1 : 0);
    const jolt = ss(stopT - 0.05, stopT + 0.1, lt); const spill = clamp((lt - stopT) / 0.7);
    const q = pose(spill > 0 ? 'shock' : 'worried', {mouth: spill > 0 ? 'O' : 'frown', eyeS: spill > 0 ? 1.3 : 1, sweat: 1, squash: 1 + jolt * (1 - spill) * 0.06}); q.rShR = 0.35; q.rShF = lerp(0.9, 1.6, spill); q.rEl = lerp(1.3, 0.5, spill); B.apply(lt, q); hold(mg, B, 1, V(0, -0.05, 0.08)); mg.rotation.x = -spill * 1.8;
    const mp = mg.position.clone(); splash.forEach((s, i) => { const a = i * 2.4; const u = spill; s.visible = u > 0 && u < 1; s.position.copy(mp).add(V(Math.cos(a) * 0.4 * u, 0.3 * Math.sin(u * Math.PI) + 0.1 - u * 0.5, 0.3 + Math.sin(a) * 0.2 * u)); }); stain.scale.setScalar(Math.max(0.001, ss(0.3, 0.8, spill)));
    const k = sss(0, d, lt); aim(cam, V(lerp(0.6, 1.0, k), lerp(2.3, 2.0, k), lerp(-25, -23.5, k)), V(lerp(0.8, 1.3, k), 1.4, -6), 40, 0);
    const kp = toScreen(V(1.2, 0.6, -16), cam);
    return {look: LOOK(cam, V(1.5, 1, -11), {aperture: 0.0006, bloom: 0.45, bloomThreshold: 1.5}), overlay: (ctx) => { if (v > 1) sfxWord(ctx, 'SCREEECH!', 540, 1460, 0.35, {size: 96, col: '#ffe15a'}); callout(ctx, 'SUN KINK', kp, clamp(kp.x + 160, 240, 840), clamp(kp.y + 260, 300, 1560), ss(ts - 0.1, ts + 0.25, lt), {size: 52, bg: '#ff8a5a'});
      if (spill > 0.2) { const bp = toScreen(head(B).add(V(0, 0.9, 0)), cam); sfxWord(ctx, 'SPLASH!', bp.x, bp.y, ss(0.2, 0.4, spill) * 0.6, {size: 70, col: '#c8a080', rot: 0.15}); } }}; }};
}
// ============================================================ 10. ROOM TO GROW — evening; Pip at an old jointed gap; the rail end grows into it
export function shotRoom() {
  const S0 = canyon({sky: 'sunset', seed: 18}); const JZ = -51; S0.focus(-1, JZ, 12); const {scene, track} = S0; const cam = newCam(40, 0.03, 2000); const P = makePip(), B = makeBoss(); scene.add(P.root, B.root);
  place(B, -3.1, JZ - 1.0, S0); B.root.rotation.y = Math.PI / 2 + 0.2;
  const stain = new THREE.Mesh(new THREE.CircleGeometry(0.2, 16), new THREE.MeshStandardMaterial({color: 0x5a3218, roughness: 0.3})); B.spine.add(stain); stain.position.set(0.05, 0.3, 0.31);
  const rail = track.userData.rails.find(m => m.userData.sx < 0 && Math.abs(m.position.z - (JZ + SEC / 2)) < 0.3); const baseZ = rail ? rail.position.z : 0;
  P.root.position.set(-1.75, -0.08, JZ - 0.35); P.root.rotation.y = Math.PI / 2 + 0.25; const kneel = {lHip: 1.6, lKnee: 2.1, rHip: 0.6, rKnee: 1.7, spineX: 0.3, headX: 0.15}; const tg = at(10, /^room/) - S[10]; const tgr = at(10, /^grow/) - S[10]; const d = S[11] - S[10];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 32); const grow = EASE.out(ss(tgr - 0.45, tgr + 0.3, lt)); if (rail) { rail.scale.z = 1 + grow * (GAP * 0.94) / (SEC - GAP); rail.position.z = baseZ - grow * GAP * 0.47; }
    const p = pose('idle', {...kneel, mouth: grow > 0.5 ? 'open' : 'smile', eyeS: grow > 0.5 ? 1.2 : 1, browUp: grow * 0.2}); P.apply(lt, p); reach(P, 1, V(-GAUGE - 0.05, RAIL_TOP + 0.16, JZ + 0.02), p, lt, ss(tg - 0.9, tg - 0.5, lt) * (1 - ss(tgr - 0.5, tgr - 0.25, lt)));
    B.apply(lt, pose('hips', {mouth: grow > 0.5 ? 'smile' : 'flat', headX: 0.3 + Math.sin(lt * 5) * 0.06 * grow, browAng: -0.25}));
    const k = sss(0, d, lt); aim(cam, V(lerp(2.9, 2.5, k), lerp(1.35, 1.2, k), JZ + lerp(1.1, 0.7, k)), V(-1.25, lerp(1.15, 1.05, k), JZ - 0.25), lerp(42, 38, k), 0.02);
    const gp = toScreen(V(-GAUGE, RAIL_TOP + 0.05, JZ), cam);
    return {look: LOOK(cam, V(-GAUGE, RAIL_TOP, JZ), {aperture: 0.002, exposure: 1.08, flash: 0.4 * (1 - ss(0, 0.2, lt))}), overlay: (ctx) => { callout(ctx, 'ROOM TO GROW', gp, clamp(gp.x + 140, 240, 840), clamp(gp.y + 320, 300, 1180), ss(tg - 0.2, tg + 0.1, lt), {size: 54, bg: '#7cff9a'}); }}; }};
}
// ============================================================ 11. TODAY — modern welded track; clips clamp down one after another as the camera glides along
export function shotModern() {
  const S0 = canyon({sky: 'day', seed: 19, trackOpts: {style: 'modern'}}); const {scene, track} = S0; const cam = newCam(44, 0.03, 2000);
  const tc = at(11, /^clamp/) - S[11], tw = at(11, /^weld/) - S[11]; const d = S[12] - S[11]; const zA = 3, zB = -9; track.userData.hideClips(z => z < zA && z > zB); track.userData.ties.material.color.setHex(0x9a968e);
  const clips = []; const cm = new THREE.MeshStandardMaterial({color: 0x30343a, roughness: 0.4, metalness: 0.7}); const tz = track.userData.tieZ.filter(z => z < zA && z > zB).sort((a, b) => b - a);
  tz.forEach((z, i) => { for (const sx of [-1, 1]) for (const m of [0, 1]) { const c = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.02, 6, 12, Math.PI), cm); c.userData = {i, z, x: sx * GAUGE + (m ? 0.11 : -0.11), m}; c.castShadow = true; scene.add(c); clips.push(c); } });
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 34);
    clips.forEach(c => { const {i, z, x, m} = c.userData; const u = EASE.back(clamp((lt - tc + 0.15 - i * 0.04) / 0.16)); c.position.set(x, 0.47 + (1 - u) * 0.25, z); c.rotation.set(0, Math.PI / 2, m ? -Math.PI / 2 : Math.PI / 2); c.rotateZ((1 - u) * 1.2); });
    const k = sss(0, d, lt); const z = lerp(5, -3, k); aim(cam, V(-1.9, lerp(1.25, 1.05, k), z), V(-0.1, 0.42, z - 5.5), 42, -0.03);
    return {look: LOOK(cam, V(-0.5, 0.5, z - 3.5), {aperture: 0.0014, flash: 0.35 * (1 - ss(0, 0.15, lt))}), overlay: (ctx) => { stat(ctx, 'WELDED + CLAMPED', 'MODERN TRACK', ss(tw - 0.1, tw + 0.2, lt), {size: 92, color: '#7cd8ff'});
      for (let i = 0; i < 4; i++) { const tt = tc + i * 0.18; sfxWord(ctx, 'CLAMP!', 300 + i * 160, 1460 + (i % 2) * 80, ss(tt, tt + 0.1, lt) * (1 - ss(tt + 0.4, tt + 0.6, lt)) * 0.6, {size: 64, rot: (i % 2 ? 0.1 : -0.1)}); } }}; }};
}
// ============================================================ 12. OUTRO — sunset porch; Boss finally grooves to the clickety-clack
export function shotOutro() {
  const S0 = canyon({sky: 'sunset', seed: 20}); const {scene, shack} = S0; const cam = newCam(38, 0.03, 2000);
  const bench = shack.userData.bench; bench.updateMatrixWorld(true); const bp = bench.getWorldPosition(new THREE.Vector3());
  const P = makePip(), B = makeBoss(); scene.add(P.root, B.root); const sit = {lHip: 1.5, rHip: 1.5, lKnee: 1.45, rKnee: 1.45};
  P.root.position.set(bp.x + 0.1, 0.33, bp.z - 0.6); B.root.position.set(bp.x + 0.1, 0.36, bp.z + 0.55); P.root.rotation.y = B.root.rotation.y = Math.PI / 2; const mg = mug(); scene.add(mg);
  const stain = new THREE.Mesh(new THREE.CircleGeometry(0.2, 16), new THREE.MeshStandardMaterial({color: 0x5a3218, roughness: 0.3})); B.spine.add(stain); stain.position.set(0.05, 0.3, 0.31);
  const tB = at(12, /^Bolt/) - S[12], tl = at(12, /^love/) - S[12]; const d = END - S[12];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 40); const c = Math.max(0, 1 - Math.abs(((lt * 2.6) % 1) - 0.5) * 6);
    const groove = ss(tl - 0.4, tl, lt); const nod = Math.sin(lt * 7) * 0.12 * groove;
    const q = pose(groove > 0.5 ? 'happy' : 'hips', {...sit, mouth: groove > 0.5 ? 'open' : 'flat', headX: nod, lidHalf: groove * 0.6, browAng: lerp(0.3, -0.2, groove)}); q.rShR = 0.3; q.rShF = 1.0 + Math.sin(lt * 7) * 0.3 * groove; q.rEl = 1.2; q.rKnee = 1.45 + Math.max(0, Math.sin(lt * 7)) * 0.3 * groove; B.apply(lt, q); hold(mg, B, 1, V(0, -0.05, 0.08)); B.mus.rotation.z = Math.sin(lt * 7) * 0.1 * groove;
    const p = pose('happy', {...sit, mouth: 'smile', headY: lt < tB + 0.3 ? -0.5 : 0.1, headX: 0.05}); P.apply(lt, p);
    const k = sss(0, d - 1.5, lt); aim(cam, V(bp.x + lerp(3.7, 4.4, k), lerp(1.95, 2.15, k), bp.z + lerp(3.0, 3.7, k)), V(bp.x, lerp(1.9, 1.95, k), bp.z), 38, 0);
    const fade = ss(d - 0.8, d, lt); const bh = toScreen(head(B).add(V(0, 0.9, 0)), cam);
    return {look: LOOK(cam, head(B), {aperture: 0.0012, fade, flash: 0.35 * (1 - ss(0, 0.15, lt))}), overlay: (ctx) => {
      if (c > 0.05) sfxWord(ctx, Math.floor(lt * 3) % 2 ? 'CLACK' : 'CLICK', 820, 1480, (1 - c * 0.7) * (1 - fade), {size: 80, rot: 0.1});
      for (let i = 0; i < 3; i++) { const u = (lt * 0.8 + i / 3) % 1; sfxWord(ctx, '♪', bh.x - 120 + i * 120 + Math.sin(u * 6) * 20, bh.y - u * 220, Math.min(0.7, u + 0.1) * groove * (1 - fade), {size: 78, col: '#7cff9a', rot: 0.2}); }
      pill(ctx, 'FOLLOW PIP FOR MORE', 540, STAT_Y + 20, {size: 64, bg: '#ffe15a', a: ss(d - 2.4, d - 2.0, lt) * (1 - fade)}); }}; }};
}
