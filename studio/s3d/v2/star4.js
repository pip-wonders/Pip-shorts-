// "How Big Is the Biggest Star?" — cinematic overhaul.
// Every shot: a purpose, a motivated camera move, a foreground/mid/background layer, Pip interacting, a motivated transition.
import * as THREE from 'three';
import {ENV, lerp, clamp, ss, sss, V, rng, canvasTex, EASE} from './engine.js';
import {makeChar, poseAt, pose, outlined, BLACK, OUTLINE} from './char.js';
import * as Wd from './world.js';
import {spaceBase} from './shots_alien.js';
import {newScene, newCam, aim, toScreen, callout, pill, bigNumber, fmt} from './kit.js';
import {garden, helmet} from './apple.js';
import {makeStar3, jupiter, earthP, surfaceScene, rulerMesh, crowd, rocket, clock} from './star3d.js';
import {reach, walkPlan, turn, blobShadow} from './rig.js';
import {WORDS, S, END} from './timing_star.js';
const TAU = Math.PI * 2;
const at = (li, re) => { const w = WORDS.find(w => w.l === li && re.test(w.w)); return w ? w.t : S[li]; };
const SPACE = (x = {}) => ({ao: false, aperture: 0, bloom: 0.85, bloomThreshold: 0.85, bloomRadius: 0.65, exposure: 1.0, vig: 0.42, ...x});
const STAT_Y = 330;
const clockTop = (ctx, prog) => { const h = clamp(prog) * 8.7; const hh = Math.floor(h), mm = Math.floor((h - hh) * 60); pill(ctx, `${hh}h ${String(mm).padStart(2, '0')}m`, 540, 1490, {size: 58, bg: '#ffffff'}); };
const stat = (ctx, big, sub, a, {pulse = 0, color = '#ffe15a', size = 118} = {}) => bigNumber(ctx, big, 540, STAT_Y, {size, a, sub, color, scale: 0.9 + 0.1 * EASE.out(clamp(a)) + 0.06 * pulse});
// space backdrop that travels with the camera (no parallax errors, never left behind)
function spaceBG(scene, seed, {neb = true} = {}) { const g = new THREE.Group(); scene.add(g); spaceBase(g, {seed, sky: 2400});
  if (neb) [[-900, 420, -1800, 1300, seed + 1, [255, 80, 160], [120, 80, 255]], [1000, -260, -2000, 1500, seed + 2, [80, 160, 255], [160, 90, 255]]].forEach(([x, y, z, s, sd, a, b]) => { const n = Wd.nebula(sd, a, b, s, 0.32); n.position.set(x, y, z); g.add(n); });
  return g; }
// slow drifting dust near the camera: foreground parallax in space
function nearDust(scene, seed, n = 160, box = 6, col = 0xcfd8ff, size = 0.025) { const r = rng(seed), p = []; for (let i = 0; i < n; i++) p.push((r() - 0.5) * box, (r() - 0.5) * box, (r() - 0.5) * box);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); const m = new THREE.Points(g, new THREE.PointsMaterial({color: col, size, map: Wd.glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.8})); m.frustumCulled = false; scene.add(m); return m; }
function spacePip(scene, seed = 70) { const p = makeChar({seed}); helmet(p); scene.add(p.root); return p; }
// 2D cloud wipe (environmental transition): soft cloud mass sweeps up through the frame
function cloudWipe(ctx, k) { if (k <= 0 || k >= 1) return; const r = rng(7); ctx.save();
  for (let i = 0; i < 46; i++) { const x = r() * 1300 - 110, y0 = 2300 + r() * 900, rad = 160 + r() * 260; const y = lerp(y0, -900 - r() * 400, EASE.io(k)); const g = ctx.createRadialGradient(x, y, 0, x, y, rad);
    g.addColorStop(0, 'rgba(255,255,255,0.97)'); g.addColorStop(0.6, 'rgba(240,246,255,0.85)'); g.addColorStop(1, 'rgba(230,240,255,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, rad, 0, TAU); ctx.fill(); }
  ctx.fillStyle = `rgba(245,250,255,${Math.sin(k * Math.PI) ** 3})`; ctx.fillRect(0, 0, 1080, 1920); ctx.restore(); }
// richer backyard: garden + sun disc, stepping stones, varied rocks, bushes, foreground flowers, mailbox, distant hills, birds; optional dusk
function backyard({dusk = false, crowdN = 0} = {}) {
  const G = garden(false); G.grow(10, 0); const {scene, H} = G; const r = rng(dusk ? 12 : 5);
  if (dusk) { scene.children.filter(o => o.isMesh && o.renderOrder === -10).forEach(o => scene.remove(o)); scene.add(Wd.gradientSky('#141238', '#5a3f8a', '#ff9a5a', 300)); scene.fog.color.setHex(0xb88a8a);
    scene.traverse(o => { if (o.isDirectionalLight) { o.color.setHex(0xffa070); o.intensity = 2.0; o.position.set(-9, 4, -2); } if (o.isHemisphereLight) { o.color.setHex(0x8a7ac8); o.groundColor.setHex(0x3a2a3a); o.intensity = 0.8; } });
    const st = Wd.starPoints(700, 280, 33, 1.6); st.material.uniforms && st.material.uniforms.fade && (st.material.uniforms.fade.value = 0.5); st.position.y = 20; scene.add(st);
    const red = Wd.glow(0xff5a3a, 7, 1.0); red.position.set(-28, 62, -116); scene.add(red); G.red = red; const rc = Wd.glow(0xffd0c0, 2.2, 1); rc.position.copy(red.position); scene.add(rc); }
  else { const sun = Wd.glow(0xfff4d0, 60, 1.0), sun2 = Wd.glow(0xffe8a0, 160, 0.35); sun.position.set(60, 100, 50); sun2.position.copy(sun.position); scene.add(sun, sun2); G.sun = sun; }
  // stepping-stone path, varied rocks, bushes, mailbox
  for (let i = 0; i < 9; i++) { const x = 1.6 + Math.sin(i * 0.8) * 0.25, z = 4.8 - i * 0.85; const s = outlined(new THREE.CylinderGeometry(0.28 + r() * 0.08, 0.32, 0.07, 9), Wd.std(0xa8a4a0, 0.85), 0.012); s.position.set(x, H(x, z) + 0.02, z); s.rotation.y = r() * 3; s.receiveShadow = true; scene.add(s); }
  for (let i = 0; i < 14; i++) { const a = r() * TAU, d = 2.5 + r() * 9; const x = Math.cos(a) * d, z = Math.sin(a) * d * 0.8 + 1; if (Math.abs(x - 1.6) < 0.8 && z > -3) continue; const k = Wd.rock(0.12 + r() * 0.35, [0x8a8690, 0x9a9488, 0x7a7884][i % 3], 50 + i, 1, 0.55 + r() * 0.3); k.position.set(x, H(x, z), z); k.rotation.y = r() * 6; scene.add(k); }
  for (let i = 0; i < 7; i++) { const x = -4.6 + i * 1.5 + r() * 0.4; const b = outlined(new THREE.IcosahedronGeometry(0.45 + r() * 0.3, 1), Wd.std([0x3d9142, 0x4caf50, 0x358a3e][i % 3], 0.85), 0.02); b.position.set(x, H(x, -4.3) + 0.3, -4.3 + r() * 0.3); b.scale.y = 0.7 + r() * 0.25; b.castShadow = true; scene.add(b); }
  const mb = new THREE.Group(); mb.position.set(-1.6, H(-1.6, 2.2), 2.2); mb.rotation.y = 0.5; scene.add(mb); const post = outlined(new THREE.BoxGeometry(0.09, 1.0, 0.09), Wd.std(0x7a5232, 0.8), 0.01); post.position.y = 0.5; mb.add(post);
  const box = outlined(new THREE.CapsuleGeometry(0.17, 0.35, 4, 10), Wd.std(0x5b7cf0, 0.4), 0.012); box.rotation.x = Math.PI / 2; box.position.y = 1.1; mb.add(box); const flag = outlined(new THREE.BoxGeometry(0.03, 0.2, 0.1), Wd.std(0xe84a5f, 0.5), 0.006); flag.position.set(0.19, 1.2, -0.05); mb.add(flag);
  // foreground flower clumps near the camera paths (depth framing)
  const fc = [0xff6a8a, 0xffd84a, 0xffffff, 0xb08aff, 0xff9a4a];
  for (const [cx, cz] of [[2.5, 4.4], [0.6, 4.9], [3.1, 3.2], [-0.2, 3.6]]) for (let i = 0; i < 9; i++) { const x = cx + (r() - 0.5) * 0.7, z = cz + (r() - 0.5) * 0.6; const f = new THREE.Group(); const h = 0.18 + r() * 0.22;
    const stm = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.01, h), Wd.std(0x3f8a3a)); stm.position.y = h / 2; f.add(stm); const hd = outlined(new THREE.SphereGeometry(0.055 + r() * 0.03, 10, 8), Wd.std(fc[(i + cx * 3) % 5 | 0], 0.5), 0.008); hd.scale.y = 0.55; hd.position.y = h; f.add(hd);
    const ct = new THREE.Mesh(new THREE.SphereGeometry(0.022, 8, 6), Wd.std(0xffc020)); ct.position.y = h + 0.02; f.add(ct); f.position.set(x, H(x, z), z); f.rotation.z = (r() - 0.5) * 0.3; f.userData.ph = r() * 6; f.userData.tick = t => f.rotation.z = Math.sin(t * 1.6 + f.userData.ph) * 0.08; scene.add(f); }
  // distant hill silhouettes ring (cheap low-poly layers for depth)
  for (let i = 0; i < 12; i++) { const a = i / 12 * TAU + r() * 0.3, d = 70 + r() * 25; const hm = new THREE.Mesh(new THREE.SphereGeometry(14 + r() * 12, 12, 6, 0, TAU, 0, Math.PI / 2), Wd.std(dusk ? 0x4a3a5a : 0x5a9a58, 1)); hm.scale.y = 0.35 + r() * 0.2; hm.position.set(Math.cos(a) * d, -0.5, Math.sin(a) * d); scene.add(hm); }
  // birds
  for (let i = 0; i < 4; i++) { const b = new THREE.Group(); for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.12), new THREE.MeshBasicMaterial({color: 0x2a2a3a, side: THREE.DoubleSide})); w.position.x = s * 0.25; const p = new THREE.Group(); p.add(w); p.userData.s = s; b.add(p); }
    b.userData.tick = t => { b.position.set(-40 + ((t * 4 + i * 23) % 80), 14 + i * 2 + Math.sin(t + i) * 0.8, -30 - i * 5); b.children.forEach(p => p.rotation.z = p.userData.s * Math.sin(t * 8 + i) * 0.6); }; scene.add(b); }
  const pip = makeChar({seed: 64}); scene.add(pip.root); const sh = blobShadow(0.55, 0.32); scene.add(sh);
  const ruler = rulerMesh(); scene.add(ruler);
  let cr = null; if (crowdN) { cr = crowd(crowdN); scene.add(cr); }
  return {...G, pip, sh, ruler, crowd: cr};
}

// ============================================================ 0. HOOK — awe, then the pull-back that shrinks the star to a dot
export function shotHook() {
  const X = surfaceScene(); const {scene, pip, board, trail} = X; board.visible = false; trail.forEach(d => d.visible = false); scene.remove(pip.root);
  const cam = newCam(50, 0.05, 1e5); const P = spacePip(scene, 71); P.root.position.set(0, 3, 0);
  const arch = new THREE.Mesh(new THREE.TorusGeometry(9, 0.9, 16, 60, Math.PI), new THREE.MeshBasicMaterial({color: 0xffa050, fog: true})); arch.position.set(-1.5, -1, -11); arch.rotation.y = 0.35; scene.add(arch); const ag = Wd.glow(0xff8a40, 30, 0.35); ag.position.set(-1.5, 7, -11); scene.add(ag);
  const far = Wd.glow(0xff6a3a, 2600, 0.9), far2 = Wd.glow(0xffb070, 900, 1); far.position.set(0, -300, 0); far2.position.copy(far.position); scene.add(far, far2);
  const rim = new THREE.DirectionalLight(0x9ab8ff, 1.6); rim.position.set(-2, 6, -4); scene.add(rim);
  const tq = at(0, /^star/), tz = at(0, /^zoom/);
  const PK = [[0, pose('float', {headX: -0.38, eyeY: 0.03, mouth: 'O', mouthS: 0.8, browUp: 0.05})], [tq - 0.1, pose('float', {headX: -0.42, eyeY: 0.03, mouth: 'O', browUp: 0.06})],
    [tq + 0.25, pose('float', {headX: 0.02, headY: 0.15, mouth: 'open', browUp: 0.08, eyeS: 1.15})], [tz - 0.35, pose('float', {headX: 0.02, headY: 0.1, mouth: 'smile', squash: 0.95, lShR: 0.9, rShR: 0.9, lEl: 1.4, rEl: 1.4})],
    [tz, pose('imagine', {mouth: 'open', squash: 1.04})], [5, pose('imagine', {mouth: 'open'})]];
  const head = new THREE.Vector3();
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); X.st.offset.x = lt * 0.002; X.ct.offset.x = lt * 0.004;
    P.root.position.y = 3 + Math.sin(lt * 1.3) * 0.08; P.root.rotation.set(0, 0.25, Math.sin(lt * 0.8) * 0.06); P.apply(lt, poseAt(PK, lt)); P.head.getWorldPosition(head);
    // dolly-in on the face, then an accelerating exponential pull-back (motion blur does the rest)
    const din = sss(0, tz, lt); const pk = Math.pow(ss(tz + 0.1, S[1], lt), 1.7); const d = lerp(lerp(5.2, 3.4, din), 3.4 * 12000, pk === 0 ? 0 : (Math.exp(pk * Math.log(12000)) - 1) / 11999);
    const dir = V(0.42, -0.12 + 0.85 * pk, 1).normalize(); const look = head.clone().lerp(V(0, -300, 0), Math.min(1, pk * 1.4));
    aim(cam, head.clone().add(V(0.15, -0.25, 0)).addScaledVector(dir, d), look, lerp(50, 38, pk), lerp(-0.08, 0, pk)); cam.near = Math.max(0.05, d * 0.004); cam.updateProjectionMatrix();
    X.cells.visible = d < 2500; arch.visible = d < 4000; X.bgG.position.copy(cam.position); scene.fog.near = 30 + d * 0.9; scene.fog.far = 190 + d * 1.6;
    return {look: {ao: false, focus: cam.position.distanceTo(head), aperture: pk > 0.02 ? 0 : 0.0022, maxblur: 0.012, bloom: 0.9, bloomThreshold: 0.9, bloomRadius: 0.7, exposure: 1.0, vig: 0.45}}; }};
}
// ============================================================ 1. INTRO — match cut from the star-dot to the Sun in the sky; crane down; Pip walks in, stops, waves, reaches for the ruler
export function shotIntro() {
  const B = backyard(); const {scene, pip, sh, ruler, H} = B; const cam = newCam(42, 0.05, 2000); const d = S[2] - S[1];
  const P1 = V(1.6, 0, 1.7); P1.y = H(P1.x, P1.z); const P0 = V(2.1, 0, 0.1); P0.y = H(P0.x, P0.z);
  const tp = at(1, /^Pip/) - S[1], tm = at(1, /^meter/) - S[1], th = at(1, /^He/) - S[1];
  const walk = walkPlan(P0, P1, -0.6, tp - 0.05, {stride: 0.72});
  const RP = P1.clone().add(V(0.72, 0, 0.12)); RP.y = H(RP.x, RP.z);
  const PK = [[0, pose('happy')], [tp, pose('happy', {mouth: 'smile'})], [tp + 0.2, pose('wave', {mouth: 'open', squash: 0.97})], [th - 0.05, pose('wave', {mouth: 'smile', rShR: 2.3})], [th + 0.35, pose('hips', {mouth: 'smile', headY: 0.0})], [d, pose('hips', {mouth: 'smirk', browUp: 0.04, headZ: -0.08})]];
  const top = new THREE.Vector3();
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 3);
    const w = walk(lt); pip.root.position.copy(w.pos); pip.root.position.y = H(w.pos.x, w.pos.z); pip.root.rotation.y = lerp(w.yaw, 0.15, ss(tp - 0.25, tp + 0.15, lt));
    const p = poseAt(PK, lt); p.walk = w.phase; p.walkAmt = w.amt; if (lt > tp + 0.2 && lt < th) p.rShR += Math.sin((lt - tp) * 11) * 0.28;
    // ruler springs out of the ground beside him, then his left hand comes to rest on its top
    const rk = EASE.back(clamp((lt - th - 0.05) / 0.4)); ruler.position.set(RP.x, RP.y + 0.95 * rk, RP.z); ruler.scale.set(1, Math.max(0.001, rk), 1); ruler.rotation.z = (1 - rk) * 0.2;
    top.set(RP.x - 0.04, RP.y + 1.9 * rk + 0.06, RP.z);
    pip.apply(lt, p); reach(pip, 1, top, p, lt, ss(th + 0.4, tm - 0.05, lt) * (rk > 0.9 ? 1 : 0));
    sh.position.set(pip.root.position.x, pip.root.position.y + 0.02, pip.root.position.z + 0.05);
    // tilt down from the Sun (same screen spot as the shrinking star) to Pip, then a low push-in
    const k1 = sss(0, 1.35, lt), k2 = sss(0.9, d, lt);
    const camP = V(lerp(2.7, 2.55, k2), lerp(0.55, 1.1, k2), lerp(6.4, 5.5, k2)); const look = B.sun.position.clone().lerp(V(1.75, 1.0 + 0.2 * (1 - k2), 1.2), k1);
    aim(cam, camP, look, lerp(42, 38, k2), 0);
    const tt = toScreen(V(RP.x, RP.y + 1.95, RP.z), cam);
    return {look: {ao: true, focus: cam.position.distanceTo(pip.root.position), aperture: 0.0022 * k1, maxblur: 0.012, bloom: 0.6, bloomThreshold: 1.3, bloomRadius: 0.6, exposure: 1.0, vig: 0.38},
      overlay: (ctx) => { callout(ctx, '1 METER', tt, Math.min(880, tt.x + 170), tt.y - 140, ss(tm - 0.2, tm + 0.1, lt), {size: 46}); }}; }};
}
// ============================================================ 2. CROWD — over-the-shoulder, Pips pop into a line; crane up into the clouds
export function shotCrowd() {
  const N = 300; const B = backyard({crowdN: N}); const {scene, pip, sh, ruler, H} = B; const cam = newCam(44, 0.05, 3000);
  const P1 = V(1.6, 0, 1.7); P1.y = H(P1.x, P1.z); ruler.position.set(P1.x + 0.72, H(P1.x + 0.72, P1.z + 0.12) + 0.95, P1.z + 0.12);
  const dir = V(0.72, 0, -0.69).normalize(); const yaw1 = Math.atan2(dir.x, dir.z); const right = V(-dir.z, 0, dir.x);
  const M4 = new THREE.Matrix4(), Sc = new THREE.Vector3(), Pp = new THREE.Vector3(), Q = new THREE.Quaternion();
  const tl = at(2, /^line/) - S[2], tw = at(2, /^twelve/) - S[2]; const tEnd = 10.0 - S[2];
  const PK = [[0, pose('hips')], [0.45, pose('pointFwd', {rShF: 1.6, rShR: 0.2, mouth: 'open', headX: -0.05})], [tl, pose('pointFwd', {rShF: 1.7, rShR: 0.25, mouth: 'smile'})], [tl + 0.4, pose('cheer', {mouth: 'open'})], [9, pose('cheer')]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 6);
    const tr = turn(0.15, yaw1, 0.05, 0.6, lt); pip.root.position.copy(P1); pip.root.rotation.y = tr.root; const p = poseAt(PK, lt); p.headY += tr.headY; p.spineY += tr.spineY; pip.apply(lt, p); sh.position.set(P1.x, P1.y + 0.02, P1.z + 0.05);
    const k = clamp((lt - tl + 0.1) / (tEnd - tl)); const shown = N * Math.pow(k, 1.25);
    B.crowd.userData.ms.forEach(m => { for (let i = 0; i < N; i++) { const ap = clamp(shown - i); const s = EASE.back(ap) * (ap > 0 ? 1 : 0) + 1e-4; const dd = 1.2 + i * 1.1;
      const x = P1.x + dir.x * dd + right.x * Math.sin(i * 0.21) * 0.25, z = P1.z + dir.z * dd + right.z * Math.sin(i * 0.21) * 0.25; const hop = (1 - ap) * 0.4;
      Pp.set(x, H(x, z) + hop, z); Q.setFromEuler(new THREE.Euler(0, yaw1 + Math.PI + Math.sin(i) * 0.25, 0)); Sc.set(s, s * (1 + (1 - ap) * 0.25), s); M4.compose(Pp, Q, Sc); m.setMatrixAt(i, M4); } m.instanceMatrix.needsUpdate = true; });
    // OTS behind Pip's shoulder -> crane up high over the line -> up into the clouds
    const c = sss(tl - 0.2, tEnd, lt); const base = P1.clone().addScaledVector(dir, -3.4).addScaledVector(right, -1.05);
    const hiP = P1.clone().addScaledVector(dir, 6).addScaledVector(right, -9); const camP = base.clone().lerp(hiP, c * c); camP.y = P1.y + lerp(2.15, 30, Math.pow(c, 0.85));
    const look = P1.clone().addScaledVector(dir, lerp(6, 40, c)).add(V(0, lerp(1.4, 0, c), 0)); aim(cam, camP, look, lerp(44, 52, c), lerp(0, 0.06, c));
    const n = Math.round(Math.min(N, shown)) + Math.round(12e6 * Math.pow(clamp((lt - tw) / (tEnd - tw)), 4));
    return {look: {ao: true, focus: 6 + c * 20, aperture: 0.0005, maxblur: 0.006, bloom: 0.5, bloomThreshold: 1.4, bloomRadius: 0.5, exposure: 1.0, vig: 0.35},
      overlay: (ctx) => { stat(ctx, fmt(n), 'PIPS IN A LINE', ss(tl, tl + 0.3, lt)); cloudWipe(ctx, clamp((lt - (tEnd - 0.45)) / 0.9)); }}; }};
}
// ============================================================ 2b. EARTH — clouds part onto Earth; a real 3D line of Pips grows across its face
export function shotEarth() {
  const scene = newScene({bg: 0, env: 0.05}); const bg = spaceBG(scene, 101); const cam = newCam(38, 0.01, 6000);
  const E = earthP(1, {seg: 128, w: 2048}); scene.add(E); const moon = Wd.planet(0.27, {seed: 9, ocean: [150, 150, 150], deep: [120, 120, 120], land: [180, 180, 175], land2: [140, 140, 140], snow: false, clouds: false, atmoS: 0.15, w: 512, seg: 48}); moon.position.set(-3.2, 1.4, -6); scene.add(moon);
  const L = new THREE.DirectionalLight(0xfff4e8, 2.8); L.position.set(-4, 1.5, 3); scene.add(L); scene.add(new THREE.AmbientLight(0x30406a, 0.25));
  const sunG = Wd.glow(0xfff0c0, 120, 0.8); sunG.position.set(-400, 150, 300); scene.add(sunG);
  // satellite crossing the foreground
  const sat = new THREE.Group(); const sb = outlined(new THREE.BoxGeometry(0.06, 0.04, 0.04), Wd.std(0xd8d8e0, 0.3, 0.6), 0.004); sat.add(sb);
  for (const s of [-1, 1]) { const pnl = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.004, 0.05), new THREE.MeshStandardMaterial({color: 0x2a4aa0, roughness: 0.3, metalness: 0.6, envMap: ENV})); pnl.position.x = s * 0.1; sat.add(pnl); } scene.add(sat);
  // the line of Pips: tiny bright beads on the equator from limb to limb (facing the camera)
  const NB = 220; const beads = new THREE.InstancedMesh(new THREE.SphereGeometry(0.008, 8, 6), new THREE.MeshBasicMaterial({color: 0xffe15a}), NB); beads.frustumCulled = false; scene.add(beads);
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Sv = new THREE.Vector3(), Pv = new THREE.Vector3(); const dust = nearDust(scene, 4, 120, 4);
  const d = S[3] - 10.0;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); E.userData.spin(lt, 0.05);
    const k = sss(0, d, lt); const a = lerp(0.55, 0.25, k); aim(cam, V(Math.sin(a) * lerp(6.4, 5.4, k), lerp(0.55, 0.35, k), Math.cos(a) * lerp(6.4, 5.4, k)), V(0, 0.32, 0), 38, -0.05);
    bg.position.copy(cam.position); dust.position.copy(cam.position).add(V(0, 0, -0.5)); dust.rotation.y = lt * 0.05;
    sat.position.set(lerp(1.6, -0.9, lt / d), 0.9 - lt * 0.05, 2.3); sat.rotation.set(lt * 0.4, lt * 0.3, 0.2);
    // beads along the visible equator arc (from camera's left limb to right limb)
    const cdir = cam.position.clone().setY(0).normalize(); const ang0 = Math.atan2(cdir.x, cdir.z); const g = ss(0.15, d - 0.15, lt);
    for (let i = 0; i < NB; i++) { const u = i / (NB - 1); const an = ang0 - Math.PI / 2 + u * Math.PI; Pv.set(Math.sin(an) * 1.006, 0, Math.cos(an) * 1.006); Sv.setScalar(u <= g ? 1 : 1e-4); M4.compose(Pv, Q, Sv); beads.setMatrixAt(i, M4); } beads.instanceMatrix.needsUpdate = true;
    const lp = toScreen(V(Math.sin(ang0 - Math.PI / 2 + g * Math.PI), 0, Math.cos(ang0 - Math.PI / 2 + g * Math.PI)), cam);
    return {look: SPACE({flash: 0}), overlay: (ctx) => { stat(ctx, '12,000,000', 'PIPS ACROSS EARTH', 1); cloudWipe(ctx, 0.5 + clamp(lt / 0.45) * 0.5); if (g > 0.1 && g < 0.98) { ctx.save(); ctx.fillStyle = '#ffe15a'; ctx.beginPath(); ctx.arc(lp.x, lp.y, 10, 0, TAU); ctx.fill(); ctx.restore(); } }}; }};
}
// ============================================================ 3. JUPITER — start on the Great Red Spot, pull back until Earth appears beside it; Earths (and Pip) fly in past the lens
export function shotJupiter() {
  const scene = newScene({bg: 0, env: 0.05}); const bg = spaceBG(scene, 111); const cam = newCam(40, 0.005, 6000);
  const J = jupiter(1); J.rotation.y = 5 * Math.PI / 4; scene.add(J); const io = Wd.planet(0.026, {seed: 12, ocean: [230, 200, 90], deep: [200, 150, 60], land: [240, 220, 120], land2: [180, 120, 50], snow: false, clouds: false, atmoS: 0.05, w: 256, seg: 24}); scene.add(io);
  const ER = 6371 / 69911; const EP = V(-1.06, -0.98, 0.95); const E = earthP(ER, {seg: 64, w: 1024}); E.position.copy(EP); scene.add(E);
  const L = new THREE.DirectionalLight(0xfff4e8, 2.7); L.position.set(-3, 1.2, 4); scene.add(L); scene.add(new THREE.AmbientLight(0x30406a, 0.3));
  const NE = 170; const mini = new THREE.InstancedMesh(new THREE.SphereGeometry(ER, 24, 16), E.userData.mat, NE); mini.frustumCulled = false; scene.add(mini);
  const r = rng(3); const paths = []; for (let i = 0; i < NE; i++) { const a = r() * TAU, rr = 0.6 + r() * 2.2; const tgt = V((r() - 0.5) * 1.2, (r() - 0.5) * 1.2, 0.8).normalize().multiplyScalar(0.85); paths.push({s: V(Math.cos(a) * rr, Math.sin(a) * rr * 1.2, 6.5 + r() * 2), tgt, d: r() * 0.55, spin: r() * 6}); }
  // Pip riding one Earth right past the camera
  const ride = earthP(ER, {seg: 48, w: 512}); scene.add(ride); const rp = makeChar({seed: 72}); rp.root.scale.setScalar(ER * 0.55); scene.add(rp.root);
  const d = S[4] - S[3], tsw = at(3, /^swallow/) - S[3], tth = at(3, /^thirteen/) - S[3], tE = at(3, /^Earths/) - S[3];
  const grs = V(0, Math.sin(-0.39), Math.cos(-0.39)); const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Sv = new THREE.Vector3(), Pv = new THREE.Vector3(); const dust = nearDust(scene, 8, 140, 5);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); J.userData.body.rotation.y = lt * 0.012; E.userData.spin(lt, 0.2); io.position.set(Math.cos(lt * 0.7 + 1) * 1.7, 0.1, Math.sin(lt * 0.7 + 1) * 1.7);
    // continuous dolly-out from the storm to the two-planet composition, then a slow drift; final fast pull-back = transition
    const k = sss(0, tsw + 0.2, lt), kf = Math.pow(ss(d - 0.55, d, lt), 2);
    const near = grs.clone().multiplyScalar(1.75).add(V(0.05, 0.02, 0)), mid = V(-0.25, -0.05, 6.1), farP = V(-0.1, 0.25, 16);
    const cp = near.clone().lerp(mid, k).lerp(farP, kf); const lk = grs.clone().lerp(V(-0.42, -0.22, 0), Math.min(1, k * 1.3)); aim(cam, cp.add(V(Math.sin(lt * 0.5) * 0.08, 0, 0)), lk, lerp(34, 40, k), -0.04 + 0.04 * k);
    bg.position.copy(cam.position); dust.position.copy(cam.position).add(V(0, 0, -1)); dust.rotation.z = lt * 0.03;
    const sk = clamp((lt - tsw + 0.15) / (tE - tsw + 0.3));
    for (let i = 0; i < NE; i++) { const pth = paths[i]; const u = clamp(sk * 1.5 - pth.d); Pv.copy(pth.s).lerp(pth.tgt, EASE.in(u)); const s = u > 0 && u < 0.985 ? 1 : 1e-4; Sv.setScalar(s); Q.setFromEuler(new THREE.Euler(0, pth.spin + lt, 0)); M4.compose(Pv, Q, Sv); mini.setMatrixAt(i, M4); }
    mini.instanceMatrix.needsUpdate = true;
    const ru = clamp((lt - tsw + 0.05) / 1.25); const rpos = V(lerp(0.9, 0.05, ru), lerp(-0.3, -0.1, ru), lerp(5.0, 0.8, EASE.in(ru))); ride.position.copy(rpos); ride.visible = ru > 0 && ru < 0.98; rp.root.visible = ride.visible;
    rp.root.position.copy(rpos).add(V(0, ER * 0.95, 0)); rp.root.rotation.y = -0.4; rp.apply(lt, pose('wave', {lHip: 1.4, rHip: 1.4, lKnee: 1.4, rKnee: 1.4, mouth: 'open', rShR: 2.4 + Math.sin(lt * 12) * 0.3}));
    const n = Math.round(1300 * Math.pow(ss(tsw, tE, lt), 1.2));
    const es = toScreen(EP, cam);
    return {look: SPACE({flash: 0.85 * kf, aperture: 0}), overlay: (ctx) => { if (k > 0.6) callout(ctx, 'EARTH', es, Math.max(170, es.x + 40), es.y + 220, ss(tsw - 0.4, tsw, lt) * (1 - kf), {size: 40}); stat(ctx, fmt(n), 'EARTHS INSIDE JUPITER', ss(tsw, tsw + 0.25, lt), {pulse: Math.sin(clamp((lt - tE) / 0.3) * Math.PI)}); }}; }};
}
// ============================================================ 4. SUN — towering reveal, then orbit to a sliced-open Sun packed with Earths
export function shotSun() {
  const scene = newScene({bg: 0, env: 0.05}); const bg = spaceBG(scene, 121); const cam = newCam(40, 0.005, 6000);
  const sun = makeStar3('sun', {seg: 128}); scene.add(sun); const sb = sun.userData.body;
  const c1 = new THREE.Plane(V(-1, 0, 0), 1.05), c2 = new THREE.Plane(V(0, 0, -1), 1.05);
  sb.material.clippingPlanes = [c1, c2]; sb.material.clipIntersection = true; sb.material.side = THREE.DoubleSide; const rimM = sun.userData.rim.material; rimM.clipping = true; rimM.clippingPlanes = [c1, c2]; rimM.clipIntersection = true;
  if (sun.userData.cells) { sun.userData.cells.material.clippingPlanes = [c1, c2]; sun.userData.cells.material.clipIntersection = true; }
  // the cut faces: hot gradient discs (quarter discs on two planes)
  const faceT = canvasTex(256, 256, (g, w, h) => { const gr = g.createRadialGradient(0, h, 0, 0, h, w); gr.addColorStop(0, '#fffbe0'); gr.addColorStop(0.35, '#ffd060'); gr.addColorStop(0.8, '#ff8a20'); gr.addColorStop(1, '#e05a10'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const qd = (rotY) => { const m = new THREE.Mesh(new THREE.CircleGeometry(0.998, 48, 0, Math.PI), new THREE.MeshBasicMaterial({map: faceT, side: THREE.DoubleSide})); m.rotation.set(0, rotY, Math.PI / 2); return m; };
  const f1 = new THREE.Mesh(new THREE.CircleGeometry(0.998, 64), new THREE.MeshBasicMaterial({color: 0xffc050, side: THREE.DoubleSide})); f1.visible = false;
  const faceA = new THREE.Mesh(new THREE.CircleGeometry(0.998, 64, -Math.PI / 2, Math.PI), new THREE.MeshBasicMaterial({map: faceT, side: THREE.DoubleSide})); faceA.rotation.y = -Math.PI / 2; scene.add(faceA);  // plane x=0, half z>0
  const faceB = new THREE.Mesh(new THREE.CircleGeometry(0.998, 64, -Math.PI / 2, Math.PI), new THREE.MeshBasicMaterial({map: faceT, side: THREE.DoubleSide})); scene.add(faceB);                           // plane z=0, half x>0
  // Earths packed on the two cut faces
  const er = 0.016, sp = 0.036; const pts = []; for (let y = -0.98; y <= 0.98; y += sp) for (let a = sp / 2; a <= 0.99; a += sp) { if (a * a + y * y > 0.95) continue; pts.push([0.012, y, a, a * a + y * y]); pts.push([a, y, 0.012, a * a + y * y]); }
  const NE = pts.length; const E0 = earthP(er, {seg: 16, w: 256}); const eM = new THREE.MeshBasicMaterial({map: E0.userData.mat.map}); const em = new THREE.InstancedMesh(new THREE.SphereGeometry(er, 12, 8), eM, NE); em.frustumCulled = false; scene.add(em);
  const J = jupiter(0.1); J.position.set(-0.55, -0.82, 1.25); scene.add(J); const E = earthP(0.0091 * 2.2, {seg: 32, w: 512}); E.position.set(-0.78, -0.9, 1.35); scene.add(E);
  const L = new THREE.DirectionalLight(0xfff0d0, 2.4); L.position.set(0.2, 0.5, -1); scene.add(L); const L2 = new THREE.PointLight(0xffd080, 3, 0, 0); L2.position.set(0.3, 0.2, 0.3); scene.add(L2); scene.add(new THREE.AmbientLight(0x404050, 0.5));
  const d = S[5] - S[4], tov = at(4, /^over/) - S[4], tmil = at(4, /^million/) - S[4], tin = at(4, /^inside/) - S[4];
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Sv = new THREE.Vector3(), Pv = new THREE.Vector3();
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); J.userData.body.rotation.y = lt * 0.2;
    // 1) low angle from behind Jupiter, the Sun towers  2) orbit right to the sliced side
    const k1 = sss(0, 1.2, lt), k2 = sss(tov - 0.8, tin + 0.2, lt);
    const a = lerp(-0.12, 0.78, k2), r = lerp(lerp(1.6, 3.4, k1), 3.7, k2), y = lerp(lerp(-0.85, -0.6, k1), 1.35, k2);
    aim(cam, V(Math.sin(a) * r, y, Math.cos(a) * r), V(lerp(-0.4, 0.15, k2), lerp(lerp(-0.7, -0.05, k1), 0.0, k2), 0), lerp(46, 40, k1), 0);
    bg.position.copy(cam.position);
    const cut = EASE.out(ss(tov - 0.3, tov + 0.45, lt)); const c = lerp(1.05, 0.0, cut); c1.constant = c; c2.constant = c; faceA.visible = faceB.visible = cut > 0.98;
    faceA.position.x = 0; faceB.position.z = 0; sun.userData.g1.material.opacity = lerp(0.75, 0.25, cut); sun.userData.g2.material.opacity = lerp(0.3, 0.1, cut);
    const fill = ss(tov + 0.3, tin, lt);
    for (let i = 0; i < NE; i++) { const p = pts[i]; const u = clamp(fill * 1.35 - Math.sqrt(p[3]) * 0.35); const s = EASE.back(u) * (u > 0 ? 1 : 0) + 1e-4; Pv.set(p[0], p[1], p[2]); Sv.setScalar(s); Q.setFromEuler(new THREE.Euler(0, i, 0)); M4.compose(Pv, Q, Sv); em.setMatrixAt(i, M4); } em.instanceMatrix.needsUpdate = true;
    const n = Math.round(1.3e6 * Math.pow(fill, 1.6));
    const js = toScreen(J.position, cam), es = toScreen(E.position, cam);
    return {look: SPACE({flash: 0.85 * (1 - ss(0, 0.35, lt)), bloomThreshold: 0.95}), overlay: (ctx) => {
      if (k2 < 0.3) { callout(ctx, 'JUPITER', js, js.x + 170, js.y + 180, ss(0.4, 0.8, lt) * (1 - ss(tov - 0.9, tov - 0.6, lt)), {size: 40}); callout(ctx, 'EARTH', es, es.x - 120, es.y + 260, ss(0.6, 1.0, lt) * (1 - ss(tov - 0.9, tov - 0.6, lt)), {size: 40}); }
      stat(ctx, fmt(n), 'EARTHS INSIDE THE SUN', ss(tov + 0.2, tov + 0.5, lt), {pulse: Math.sin(clamp((lt - tin) / 0.3) * Math.PI)}); }}; }};
}
// ============================================================ 5+6. GIANTS — Pip holds the tiny Sun; rack-focus to Arcturus; 25 Suns span it; whip-pan to Rigel
function giants() {
  const scene = newScene({bg: 0, env: 0.15}); const bg = spaceBG(scene, 131); const cam = newCam(42, 0.02, 8000);
  const SR = 0.12; const ARC = makeStar3('arcturus', {seed: 2}); ARC.scale.setScalar(SR * 25.4); ARC.position.set(2.0, 3.3, -9.5); scene.add(ARC);
  const RIG = makeStar3('rigel', {seed: 3}); RIG.scale.setScalar(SR * 78.9); RIG.position.set(-10, 7, -34); scene.add(RIG);
  const pip = spacePip(scene, 73); const ball = makeStar3('sun', {seg: 48}); ball.scale.setScalar(SR); scene.add(ball); ball.userData.g2.visible = false; ball.userData.g1.material.opacity = 0.45; ball.userData.g1.scale.setScalar(2.2);
  const bl = new THREE.PointLight(0xffd890, 0.9, 2.5, 1.5); scene.add(bl); const key = new THREE.DirectionalLight(0xffc080, 1.4); key.position.set(0.3, 0.5, -1); scene.add(key); const fillL = new THREE.DirectionalLight(0x8ab0ff, 0.7); fillL.position.set(-1, 0.4, 1); scene.add(fillL); scene.add(new THREE.AmbientLight(0x404058, 0.45));
  // row of 25 suns across Arcturus (and a measuring bracket for Rigel)
  const row = []; for (let i = 0; i < 25; i++) { const s = makeStar3('sun', {seg: 32}); s.scale.setScalar(SR); s.userData.g2.visible = false; s.userData.g1.material.opacity = 0.6; s.visible = false; scene.add(s); row.push(s); }
  const brM = new THREE.MeshBasicMaterial({color: 0xffffff}); const bracket = new THREE.Group(); const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1, 10), brM); bar.rotation.z = Math.PI / 2; bracket.add(bar);
  const capL = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.6, 10), brM), capR = capL.clone(); bracket.add(capL, capR); scene.add(bracket); bracket.visible = false;
  const dust = nearDust(scene, 12, 160, 6, 0xffe0c0);
  return {scene, bg, cam, ARC, RIG, pip, ball, bl, row, bracket, bar, capL, capR, SR, dust};
}
export function shotArcturus() {
  const X = giants(); const {scene, cam, pip, ball, bl, row, ARC, SR} = X; const d = S[6] - S[5]; X.RIG.visible = false;
  const ttiny = at(5, /^tiny/) - S[5], tarc = at(5, /^Arcturus/) - S[5], t25 = at(5, /^twenty/) - S[5], ttimes = at(5, /^times/) - S[5];
  pip.root.position.set(0, 0, 0);
  const PK = [[0, pose('float', {mouth: 'smirk', headX: 0.25, headY: 0.35, eyeX: 0.02, eyeY: -0.02})], [ttiny, pose('float', {mouth: 'smirk', headX: 0.3, headY: 0.35, browAng: 0.15, lShR: 0.7, lEl: 1.6})], [ttiny + 0.3, pose('float', {mouth: 'smile', headX: 0.25, headY: 0.3, lShR: 0.9, lEl: 2.0, browTilt: 0.12})],
    [tarc - 0.1, pose('float', {mouth: 'smile', headX: 0.2, headY: 0.25})], [tarc + 0.5, pose('float', {mouth: 'O', headX: -0.45, headY: -0.15, eyeY: 0.03, browUp: 0.07, eyeS: 1.15})], [d, pose('shock', {mouth: 'O', headX: -0.5, headY: -0.2, eyeY: 0.03})]];
  const hand = new THREE.Vector3(), tgt = new THREE.Vector3(); const rowStart = ARC.position.clone().add(V(-ARC.scale.x + SR, 0, ARC.scale.x + 0.35));
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 20); pip.root.position.y = Math.sin(lt * 1.2) * 0.06; pip.root.rotation.set(0, 0.35, Math.sin(lt * 0.9) * 0.04);
    const p = poseAt(PK, lt); pip.apply(lt, p);
    // right hand holds the Sun in front of his chest (IK), until he tosses it into the row at "twenty-five"
    tgt.copy(pip.root.position).add(V(0.38, 1.15, 0.45)); reach(pip, 1, tgt, p, lt, 1 - ss(t25 - 0.25, t25, lt));
    pip.arms[1].hand.getWorldPosition(hand); const toss = EASE.io(clamp((lt - t25 + 0.15) / 0.45)); const bp = hand.clone().add(V(0, SR + 0.05, 0)); const arcP = bp.clone().lerp(rowStart, toss); arcP.y += Math.sin(toss * Math.PI) * 1.2;
    ball.position.copy(arcP); bl.position.copy(ball.position); bl.intensity = 0.9 * (1 - toss);
    row.forEach((s, i) => { const u = clamp((lt - t25 - 0.25 - i * 0.022) / 0.18); s.visible = i > 0 && u > 0; s.scale.setScalar(SR * EASE.back(u) + 1e-4); s.position.copy(rowStart).add(V(i * SR * 2.02, 0, 0)); });
    // medium on Pip (Arcturus soft behind) -> rack focus + crane down to a low angle under the giant
    const k = sss(tarc - 0.25, tarc + 1.0, lt); const cp = V(lerp(1.15, 1.0, k), lerp(1.55, 0.2, k), lerp(4.4, 4.6, k)); const lk = V(lerp(0.2, 0.2, k), lerp(1.3, 2.6, k), lerp(0, -8, k));
    aim(cam, cp, lk, lerp(40, 48, k), lerp(0, 0.04, k)); X.bg.position.copy(cam.position); X.dust.position.copy(cam.position);
    const focus = lerp(cam.position.distanceTo(pip.head.getWorldPosition(new THREE.Vector3())), cam.position.distanceTo(ARC.position) - 3, k);
    const bs = toScreen(ball.position, cam);
    return {look: {ao: false, focus, aperture: lerp(0.004, 0.0012, k), maxblur: 0.014, bloom: 0.75, bloomThreshold: 1.15, bloomRadius: 0.65, exposure: 1.0, vig: 0.42, flash: 0.35 * (1 - ss(0, 0.2, lt))},
      overlay: (ctx) => { if (lt < tarc - 0.1) callout(ctx, 'THE SUN', bs, Math.min(900, bs.x + 160), bs.y + 260, ss(0.2, 0.5, lt) * (1 - ss(tarc - 0.4, tarc - 0.1, lt)), {size: 42});
        stat(ctx, '25× WIDER', 'ARCTURUS = 25 SUNS ACROSS', ss(ttimes - 0.1, ttimes + 0.2, lt)); }}; }};
}
export function shotRigel() {
  const X = giants(); const {scene, cam, pip, ball, row, ARC, RIG, SR, bracket, bar, capL, capR} = X; const d = S[7] - S[6];
  ball.visible = false; X.bl.intensity = 0; const rowStart = ARC.position.clone().add(V(-ARC.scale.x + SR, 0, ARC.scale.x + 0.35)); row.forEach((s, i) => { s.visible = true; s.position.copy(rowStart).add(V(i * SR * 2.02, 0, 0)); });
  const t80 = at(6, /^eighty/) - S[6], ttm = at(6, /^times/) - S[6]; pip.root.position.set(0, 0, 0);
  const PK = [[0, pose('shock', {mouth: 'O', headX: -0.45, headY: -0.2})], [0.35, pose('float', {headX: -0.35, headY: 0.45, mouth: 'O'})], [0.9, pose('shade', {headX: -0.35, headY: 0.4, mouth: 'flat', lidHalf: 0.65})], [d, pose('shade', {headX: -0.38, headY: 0.42, mouth: 'O', lidHalf: 0.7})]];
  const RR = RIG.scale.x; bracket.position.copy(RIG.position).add(V(0, -RR * 0.15, RR + 0.5));
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 24); pip.root.position.y = Math.sin(lt * 1.2) * 0.06; pip.root.rotation.set(0, lerp(0.35, -0.35, sss(0.1, 0.8, lt)), Math.sin(lt * 0.9) * 0.04); pip.apply(lt, poseAt(PK, lt));
    // whip-pan from Arcturus to Rigel (motion blur from the sub-frame shutter), then a slow push
    const w = EASE.io(clamp(lt / 0.42)); const k = sss(0.42, d, lt);
    const lkA = V(0.2, 2.6, -8), lkR = V(-3.5, 4.2, -24); const cp = V(lerp(1.0, -0.3, w), lerp(0.2, 0.75, w), lerp(4.6, 4.0, w) - k * 0.6);
    aim(cam, cp, lkA.clone().lerp(lkR, w), lerp(48, 50, w), lerp(0.04, -0.05, w)); X.bg.position.copy(cam.position); X.dust.position.copy(cam.position);
    const g = EASE.out(ss(t80 - 0.1, t80 + 0.45, lt)); bracket.visible = g > 0.01; const half = RR * g; bar.scale.y = Math.max(1e-3, half * 2); bar.position.x = 0; capL.position.x = -half; capR.position.x = half;
    const bs = toScreen(bracket.position, cam);
    return {look: {ao: false, aperture: 0, bloom: 0.9, bloomThreshold: 0.85, bloomRadius: 0.7, exposure: 1.0, vig: 0.42},
      overlay: (ctx) => { if (g > 0.95) pill(ctx, '79 SUNS', Math.max(190, Math.min(890, bs.x)), bs.y - 70, {size: 44, bg: '#cfe0ff', a: ss(t80 + 0.4, t80 + 0.6, lt)}); stat(ctx, '79× WIDER', 'RIGEL', ss(ttm - 0.1, ttm + 0.2, lt), {color: '#cfe0ff'}); }}; }};
}
// ============================================================ 7. BETELGEUSE — skim the asteroid belt, the Sun is replaced, planets swallowed on each spoken name; crane to overhead; push into the red giant
export function shotBetel() {
  const scene = newScene({bg: 0, env: 0.1}); const bg = spaceBG(scene, 141); const cam = newCam(46, 0.005, 6000); const li = 7;
  const sun = makeStar3('sun'); sun.scale.setScalar(0.08); scene.add(sun); const betel = makeStar3('betel', {seed: 4}); betel.scale.setScalar(0.001); scene.add(betel);
  const PL = [['MERCURY', 0.39, 0.03, 0xb8a890], ['VENUS', 0.72, 0.045, 0xf0d090], ['EARTH', 1.0, 0.05, null], ['MARS', 1.52, 0.04, 0xe0603a], ['JUPITER', 5.2, 0.14, 'j']];
  const planets = PL.map(([n, a, r, c], i) => { const ring = new THREE.Mesh(new THREE.TorusGeometry(a, 0.005 + a * 0.002, 6, 220), new THREE.MeshBasicMaterial({color: 0x8a96c8, transparent: true, opacity: 0.6})); ring.rotation.x = Math.PI / 2; scene.add(ring);
    const m = c === null ? earthP(r, {seg: 48, w: 512}) : c === 'j' ? jupiter(r) : outlined(new THREE.SphereGeometry(r, 32, 16), new THREE.MeshStandardMaterial({color: c, roughness: 0.8}), 0.004); scene.add(m); return {name: n, a, r, m, ring, ph: i * 1.3 + 0.4}; });
  // asteroid belt: a few hundred instanced low-poly rocks (varied scale/rotation) + dust
  const NA = 600, rr = rng(5); const ast = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), new THREE.MeshStandardMaterial({color: 0x8a8090, roughness: 0.9, flatShading: true}), NA); ast.frustumCulled = false; scene.add(ast);
  const AD = []; for (let i = 0; i < NA; i++) AD.push([rr() * TAU, 2.2 + rr() * 1.1, (rr() - 0.5) * 0.08, 0.004 + Math.pow(rr(), 3) * 0.03, rr() * 6]);
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Sv = new THREE.Vector3(), Pv = new THREE.Vector3(), E3 = new THREE.Euler();
  const L = new THREE.PointLight(0xfff0d0, 6, 0, 1.2); scene.add(L); scene.add(new THREE.AmbientLight(0x404060, 0.5));
  const rk = rocket(); rk.scale.setScalar(0.07); rk.visible = false; scene.add(rk); const rp = makeChar({seed: 74}); rp.root.scale.setScalar(0.018); scene.add(rp.root);
  const tN = {}; for (const [n, re] of [['MERCURY', /^Mercury/], ['VENUS', /^Venus/], ['EARTH', /^Earth/], ['MARS', /^Mars/]]) tN[n] = at(li, re) - S[li];
  const tGrow = at(li, /^replaced/) - S[li]; const d = S[8] - S[7];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    const keys = [[tGrow - 0.1, 0.08], [tN.MERCURY, 0.40], [tN.VENUS, 0.73], [tN.EARTH, 1.01], [tN.MARS, 1.53], [d, 3.0]];
    let R = 0.001; if (lt > keys[0][0]) { R = 3.0; for (let j = 1; j < keys.length; j++) if (lt < keys[j][0]) { const u = (lt - keys[j - 1][0]) / (keys[j][0] - keys[j - 1][0]); R = lerp(keys[j - 1][1], keys[j][1], j === keys.length - 1 ? EASE.out(u) : u); break; } }
    betel.scale.setScalar(Math.max(R, 0.001)); betel.visible = lt > keys[0][0] - 0.05; sun.visible = R < 0.085; L.color.setHex(R > 0.1 ? 0xff7a50 : 0xfff0d0);
    planets.forEach(p => { const an = p.ph + lt * 0.25 / Math.pow(p.a, 1.5); p.m.position.set(Math.cos(an) * p.a, 0, Math.sin(an) * p.a); p.m.visible = R < p.a - p.r * 0.5; p.ring.visible = R < p.a; if (p.m.userData.spin) p.m.userData.spin(lt, 0.3); });
    for (let i = 0; i < NA; i++) { const [a0, rad, y, s, sp] = AD[i]; const a = a0 + lt * 0.05 / Math.pow(rad, 1.5); const gone = R > rad; Pv.set(Math.cos(a) * rad, y, Math.sin(a) * rad); E3.set(sp + lt * 0.5, sp * 2 + lt * 0.3, 0); Q.setFromEuler(E3); Sv.set(s, s * 0.7, s * 0.85).multiplyScalar(gone ? 1e-4 : 1); M4.compose(Pv, Q, Sv); ast.setMatrixAt(i, M4); } ast.instanceMatrix.needsUpdate = true;
    // Pip's escape: he jumps in the rocket on Earth and blasts outward just before Earth is swallowed
    const e = planets[2].m.position; const tl = tN.EARTH - 1.15; const ru = clamp((lt - tl) / 2.6); rk.visible = lt > tl; rp.root.visible = lt > tl - 1.0 && lt < tl;
    rp.root.position.copy(e).add(V(0, 0.05, 0)); rp.root.lookAt(cam.position.x, rp.root.position.y, cam.position.z); rp.apply(lt, pose('shock', {mouth: 'O'}));
    if (rk.visible) { const dir = e.clone().normalize(); rk.position.copy(e).addScaledVector(dir, EASE.out(ru) * 3.6).add(V(0, 0.07 + ru * 0.6, 0)); rk.lookAt(rk.position.clone().add(dir)); rk.rotateX(Math.PI / 2); rk.userData.fl.scale.setScalar(1.2 + 0.4 * Math.sin(lt * 40)); }
    // low skim through the belt toward the Sun -> crane up to overhead as it grows -> push into Betelgeuse (transition)
    const kc = sss(tGrow - 0.6, tN.MARS + 0.2, lt), kp = Math.pow(ss(d - 0.7, d, lt), 2);
    const a0 = 0.6 + lt * 0.035; const rad0 = lerp(3.4, 3.0, sss(0, tGrow, lt)); const low = V(Math.cos(a0) * rad0, 0.07, Math.sin(a0) * rad0); const high = V(1.4, 9.6, 11.6);
    const cp = low.clone().lerp(high, kc); const lk = V(0, 0, 0).lerp(V(0, -0.4, 0), kc); cp.lerp(V(0.4, 1.8, 3.25), kp); aim(cam, cp, lk, lerp(46, 44, kc), lerp(0.08, 0.03, kc));
    bg.position.copy(cam.position);
    return {look: SPACE({bloomThreshold: 0.8}), overlay: (ctx) => {
      for (const p of planets.slice(0, 4)) { const tn = tN[p.name]; const a = ss(tn - 0.05, tn + 0.12, lt) * (1 - ss(tn + 0.7, tn + 0.9, lt)); const pm = toScreen(p.m.position, cam); pill(ctx, p.name, pm.x, pm.y - 90, {size: 42, bg: '#ff8a6a', a, scale: 0.75 + 0.25 * EASE.back(clamp((lt - tn) / 0.2))}); }
      const spn = toScreen(V(0, 0, 0), cam); if (lt < tGrow + 0.2) callout(ctx, 'THE SUN', spn, Math.min(860, spn.x + 200), spn.y - 300, ss(0.3, 0.7, lt) * (1 - ss(tGrow - 0.1, tGrow + 0.2, lt)), {size: 42});
      if (rk.visible && ru < 1) { const q = toScreen(rk.position, cam); callout(ctx, 'PIP ESCAPES!', q, Math.min(840, q.x + 150), q.y + 210, ss(tl + 0.2, tl + 0.5, lt) * (1 - ss(tl + 2.2, tl + 2.5, lt)), {size: 40}); }
      pill(ctx, 'BETELGEUSE', 540, STAT_Y, {size: 60, bg: '#ff7a50', a: ss(tGrow, tGrow + 0.3, lt) * (1 - kp), scale: 0.85 + 0.15 * EASE.back(clamp((lt - tGrow) / 0.3))}); }}; }};
}
// ============================================================ 8. STEPHENSON 2-18 — from Betelgeuse filling frame, dolly-out + crane-down to a towering low angle; a line of 2,150 Suns
export function shotSt218() {
  const scene = newScene({bg: 0, env: 0.15}); const bg = spaceBG(scene, 151); const cam = newCam(44, 0.005, 8000);
  const B = makeStar3('betel', {seed: 4}); B.position.set(0, 1, -1); scene.add(B); const R2 = 2150 / 764; const ST = makeStar3('st218', {seed: 5}); ST.scale.setScalar(R2); ST.position.set(0, R2, -R2 * 1.15); scene.add(ST);
  const pip = spacePip(scene, 75); const key = new THREE.DirectionalLight(0xff8060, 1.8); key.position.set(0, 1, -1); scene.add(key); const rim = new THREE.DirectionalLight(0x8ab0ff, 0.8); rim.position.set(-1, 0.3, 1); scene.add(rim); scene.add(new THREE.AmbientLight(0x403040, 0.5));
  const NS = 2150; const sg = new THREE.BufferGeometry(); const sp = new Float32Array(NS * 3); for (let i = 0; i < NS; i++) { sp[i * 3] = -R2 + (i + 0.5) / NS * 2 * R2; sp[i * 3 + 1] = R2; sp[i * 3 + 2] = -R2 * 1.15 + R2 + 0.02; }
  sg.setAttribute('position', new THREE.BufferAttribute(sp, 3)); sg.setDrawRange(0, 0); const line = new THREE.Points(sg, new THREE.PointsMaterial({color: 0xfff0a0, size: 5, sizeAttenuation: false, map: Wd.glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); scene.add(line);
  const first = Wd.glow(0xffffff, 0.12, 1); first.position.set(sp[0], sp[1], sp[2] + 0.01); scene.add(first);
  const d = S[9] - S[8], tSt = at(8, /^Stephenson/) - S[8], t2k = at(8, /^thousand/) - S[8]; const dust = nearDust(scene, 15, 160, 5, 0xffc0a0);
  const PK = [[0, pose('float', {headX: -0.3, mouth: 'flat'})], [tSt - 0.1, pose('float', {headX: -0.45, mouth: 'O'})], [tSt + 0.3, pose('shock', {headX: -0.55, headY: 0.2, mouth: 'O', eyeY: 0.035})], [d, pose('shock', {headX: -0.58, headY: 0.25, mouth: 'O', eyeY: 0.035, eyeS: 1.4})]];
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt);
    const k = sss(0, t2k - 0.3, lt); const cp = V(lerp(0.15, 0.9, k), lerp(1.15, 0.35, k), lerp(0.6, 8.4, Math.pow(k, 0.8))); const lk = V(lerp(0, 0.1, k), lerp(1.0, 2.6, k), lerp(-1, -2.5, k)); aim(cam, cp, lk, lerp(40, 50, k), lerp(0, 0.04, k));
    bg.position.copy(cam.position); dust.position.copy(cam.position);
    // Pip floats into the foreground and gapes up at the giant
    const pin = sss(tSt - 0.6, tSt + 0.4, lt); pip.root.visible = pin > 0; const fwd = cam.getWorldDirection(new THREE.Vector3()); const rgt = fwd.clone().cross(cam.up).normalize();
    pip.root.position.copy(cam.position).addScaledVector(fwd, 4.5).addScaledVector(rgt, lerp(-2.4, -0.72, pin)).add(V(0, -2.3 + Math.sin(lt * 1.2) * 0.05, 0)); pip.root.rotation.set(0, Math.atan2(-fwd.x, -fwd.z) + 0.5, 0.05); pip.apply(lt, poseAt(PK, lt));
    const g = clamp((lt - t2k + 0.05) / 0.6); sg.setDrawRange(0, Math.floor(NS * EASE.out(g))); first.visible = g > 0;
    const fs = toScreen(first.position, cam);
    return {look: SPACE({flash: 0, bloomThreshold: 0.9}), overlay: (ctx) => { if (g > 0.5) callout(ctx, '1 SUN', fs, Math.max(150, fs.x + 40), fs.y + 230, ss(t2k + 0.3, t2k + 0.6, lt), {size: 40});
      stat(ctx, '2,150×', 'WIDER THAN THE SUN', ss(t2k - 0.05, t2k + 0.2, lt), {size: 140, pulse: Math.sin(clamp((lt - t2k) / 0.35) * Math.PI)}); }}; }};
}
// ============================================================ 9. LIGHT — a photon laps the giant (clock), then push-in to Pip surfing it
export function shotLap(tot) {
  return () => { const scene = newScene({bg: 0, env: 0.05}); const bg = spaceBG(scene, 161); const cam = newCam(44, 0.01, 6000);
    const st = makeStar3('st218', {seed: 5}); scene.add(st);
    const ph = Wd.glow(0xffffff, 0.32, 1); scene.add(ph); const trail = []; for (let i = 0; i < 160; i++) { const dd = Wd.glow(0xfff0b0, 0.13, 0.95 - i / 170); scene.add(dd); trail.push(dd); }
    const tilt = 0.32, Rp = 1.13; const on = (a) => V(Math.cos(a) * Rp, 0, Math.sin(a) * Rp).applyAxisAngle(V(1, 0, 0), tilt); const tn = at(9, /^nine/) - S[9];
    return {scene, cam, update(lt, gt, d) { Wd.tickAll(scene, lt); const prog = lt / tot; const a0 = -Math.PI / 2 + prog * TAU; ph.position.copy(on(a0)); trail.forEach((s, i) => s.position.copy(on(a0 - i * 0.008)));
      const kp = Math.pow(ss(d - 0.5, d, lt), 2); const cp = V(0.3 + lt * 0.05, 0.85, 5.4 - lt * 0.12).lerp(ph.position.clone().multiplyScalar(1.05).add(V(0, 0.04, 0.1)), kp); aim(cam, cp, V(0, -0.05, 0).lerp(ph.position, kp), 44 - kp * 10);
      bg.position.copy(cam.position); const ps = toScreen(ph.position, cam);
      return {look: SPACE({flash: 0.75 * kp}), overlay: (ctx) => { clockTop(ctx, prog); if (ps.vis && kp < 0.2) callout(ctx, 'LIGHT', ps, ps.x < 540 ? ps.x + 190 : ps.x - 190, ps.y - 210, ss(0.15, 0.45, lt), {size: 42});
        stat(ctx, 'ALMOST 9 HOURS', 'AT THE SPEED OF LIGHT', ss(tn - 0.1, tn + 0.2, lt) * (1 - kp)); }}; }}; };
}
export function shotSurf(t0f, tot) {
  return () => { const X = surfaceScene(); const {scene, pip, board, trail} = X; const cam = newCam(46, 0.05, 6000); board.add(pip.root); pip.root.position.y = 0.05;
    // foreground plasma loops that whip past the lens (parallax)
    const fm = new THREE.MeshBasicMaterial({color: 0xffb060}); const fl = []; for (let i = 0; i < 3; i++) { const l = new THREE.Mesh(new THREE.TorusGeometry(2.2, 0.18, 10, 32, Math.PI), fm); l.position.set(8 + i * 14, 0.6, 5.5 + i * 0.8); l.rotation.y = 0.3; scene.add(l); fl.push(l); }
    return {scene, cam, update(lt, gt, d) { Wd.tickAll(scene, lt); const sp = 26; X.st.offset.x = lt * sp * 30 / (TAU * 300); X.ct.offset.x = lt * sp * 10 / (TAU * 300);
      X.loops.forEach(l => { l.position.x = ((l.userData.x0 - lt * sp + 1200) % 200) - 100; }); fl.forEach((l, i) => l.position.x = ((8 + i * 14 - lt * sp * 1.4 + 300) % 42) - 21); X.sparks.position.x = -((lt * sp * 0.6) % 60);
      board.position.set(0, 3 + Math.sin(lt * 3) * 0.15, 0); board.rotation.set(0, 0, Math.sin(lt * 2.2) * 0.06);
      trail.forEach((dd, i) => dd.position.set(-0.9 - i * 0.45, board.position.y + Math.sin((lt - i * 0.02) * 3) * 0.15, Math.sin(i * 1.7 + lt * 9) * 0.05));
      pip.root.rotation.y = 0.85; const p = pose('happy', {lShR: 1.35, rShR: 1.35, lEl: 0.3, rEl: 0.3, lHip: 0.45, lKnee: 0.65, rHip: -0.2, rKnee: 0.4, spineX: 0.14, mouth: 'open', headZ: Math.sin(lt * 5) * 0.08, browUp: 0.05});
      p.lShR += Math.sin(lt * 7) * 0.15; pip.apply(lt, poseAt([[0, p]], 0)); if (pip.tuftPiv) pip.tuftPiv.rotation.z = -0.9 + Math.sin(lt * 30) * 0.12;
      const k = lt / d; aim(cam, V(lerp(3.4, 2.8, k), lerp(4.6, 4.3, k), lerp(6.6, 6.0, k)), V(-0.2, 4.7, 0), 46, 0.05 + Math.sin(lt * 2) * 0.015);
      return {look: {ao: false, focus: cam.position.distanceTo(board.position), aperture: 0.0018, maxblur: 0.012, bloom: 1.0, bloomThreshold: 0.9, bloomRadius: 0.7, exposure: 1.0, vig: 0.45, flash: 0.75 * (1 - ss(0, 0.3, lt)) + ss(d - 0.3, d, lt)},
        overlay: (ctx) => { clockTop(ctx, (lt + t0f) / tot); }}; }}; };
}
// ============================================================ 10. OUTRO — dusk; over-the-shoulder at the red dot in the sky; orbit to the front; hand on the ruler, shrug, wave
export function shotOutro() {
  const B = backyard({dusk: true}); const {scene, pip, sh, ruler, H} = B; const cam = newCam(40, 0.05, 3000); const d = END - S[10];
  const P1 = V(1.6, 0, 1.7); P1.y = H(P1.x, P1.z); const RP = P1.clone().add(V(0.72, 0, 0.12)); RP.y = H(RP.x, RP.z); ruler.position.set(RP.x, RP.y + 0.95, RP.z);
  const tP = at(10, /^Pip/) - S[10], tS = at(10, /^Still/) - S[10], tT = at(10, /^tall/) - S[10];
  const PK = [[0, pose('curious', {headX: -0.55, headY: 0.15, mouth: 'flat', eyeY: 0.03})], [tP, pose('curious', {headX: -0.5, headY: 0.1, mouth: 'flat'})], [tP + 0.45, pose('idle', {headX: 0.05, headY: 0.1, mouth: 'smile', browUp: 0.04})],
    [tS + 0.5, pose('idle', {mouth: 'smirk'})], [tT + 0.15, pose('shrug', {mouth: 'smirk', rShR: 0.75, rEl: 1.9})], [tT + 1.2, pose('shrug', {mouth: 'smirk'})], [tT + 1.55, pose('wave', {mouth: 'open'})], [9, pose('wave', {mouth: 'smile'})]];
  const top = V(RP.x - 0.04, RP.y + 1.96, RP.z);
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt + 9);
    const tr = turn(Math.PI + 0.25, -0.1, tP - 0.1, 0.75, lt); pip.root.position.copy(P1); pip.root.rotation.y = tr.root; const p = poseAt(PK, lt); p.headY += tr.headY; p.spineY += tr.spineY; if (lt > tT + 1.55) p.rShR += Math.sin(lt * 9) * 0.25;
    pip.apply(lt, p); reach(pip, 1, top, p, lt, ss(tS - 0.1, tS + 0.4, lt) * (1 - ss(tT + 1.0, tT + 1.4, lt))); sh.position.set(P1.x, P1.y + 0.02, P1.z + 0.05);
    // OTS looking up at the red star -> arc around to the front
    const k = sss(tP - 0.15, tS + 0.35, lt); const a = lerp(0.32, -0.25, k); const rad = lerp(2.6, 5.1, k);
    const cp = V(P1.x + Math.sin(a) * rad, P1.y + lerp(1.9, 1.3, k), P1.z + Math.cos(a) * rad); const head0 = V(P1.x, P1.y + 1.75, P1.z); const lk0 = cp.clone().addScaledVector(head0.clone().sub(cp).normalize().add(B.red.position.clone().sub(cp).normalize()).normalize(), 10); const lk = lk0.lerp(V(P1.x + 0.25, P1.y + 1.15, P1.z), EASE.io(k)); aim(cam, cp, lk, lerp(46, 38, k), 0);
    const fade = ss(d - 0.7, d, lt); const fa = ss(tT + 1.6, tT + 1.9, lt); const rs = toScreen(B.red.position, cam);
    return {look: {ao: k > 0.6, focus: k < 0.5 ? 60 : cam.position.distanceTo(pip.root.position), aperture: 0.0014, maxblur: 0.01, bloom: 0.7, bloomThreshold: 1.1, bloomRadius: 0.6, exposure: 1.0, vig: 0.4, fade, flash: 0.9 * (1 - ss(0, 0.35, lt))},
      overlay: (ctx) => { callout(ctx, 'STEPHENSON 2-18', rs, Math.min(820, rs.x + 120), rs.y + 260, ss(0.35, 0.7, lt) * (1 - ss(tP - 0.1, tP + 0.1, lt)), {size: 38});
        pill(ctx, 'FOLLOW PIP FOR MORE', 540, 1500, {size: 64, bg: '#ffe15a', a: fa * (1 - fade), scale: 0.88 + 0.12 * EASE.back(clamp((lt - tT - 1.6) / 0.35))}); }}; }};
}
