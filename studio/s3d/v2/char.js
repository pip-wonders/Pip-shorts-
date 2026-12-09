import * as THREE from 'three';
import {ENV, lerp, clamp, noise1, EASE, ss} from './engine.js';

const INK = 0x17141c;
export const BLACK = new THREE.MeshStandardMaterial({color: INK, roughness: 0.55, metalness: 0});
export const OUTLINE = new THREE.MeshBasicMaterial({color: INK, side: THREE.BackSide});

export function outlined(geo, mat, thick = 0.03) {
  const g = new THREE.Group();
  const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true;
  geo.computeBoundingSphere();
  const o = new THREE.Mesh(geo, OUTLINE); o.scale.setScalar(1 + thick / geo.boundingSphere.radius);
  g.add(m, o); g.userData.mesh = m; g.userData.outline = o; return g;
}
function limb(len, r = 0.036) {
  const g = new THREE.CylinderGeometry(r, r, len, 10); g.translate(0, -len / 2, 0); return g;
}

// Default pose (all fields numeric unless noted)
export const BASE = {
  spineX: 0, spineY: 0, spineZ: 0, headX: 0, headY: 0, headZ: 0,
  lShF: 0, lShR: 0.12, lEl: 0.15, rShF: 0, rShR: 0.12, rEl: 0.15,
  lHip: 0, lKnee: 0, rHip: 0, rKnee: 0,
  lift: 0, squash: 1, eyeX: 0, eyeY: 0, eyeS: 1, browUp: 0, browAng: 0, browTilt: 0,
  walk: 0, walkAmt: 0, lidHalf: 0, sweat: 0, beard: 0, gray: 0,
  mouth: 'smile', mouthS: 1,
};
// A library of poses (partial overrides)
export const P = {
  idle: {},
  curious: {headZ: 0.12, browTilt: 0.12, mouth: 'o', mouthS: 0.7, eyeX: 0.02},
  chin: {rShF: 1.0, rShR: 0.05, rEl: 2.2, headZ: 0.1, browTilt: 0.15, mouth: 'flat', lShR: 0.1},
  shrug: {lShR: 0.75, rShR: 0.75, lEl: 1.9, rEl: 1.9, lShF: 0.25, rShF: 0.25, headZ: -0.1, browUp: 0.02, browAng: -0.25, mouth: 'frown', spineZ: 0.03},
  worried: {browAng: -0.35, browUp: 0.03, mouth: 'frown', sweat: 1},
  shock: {lShR: 2.4, rShR: 2.4, lEl: 0.6, rEl: 0.6, browUp: 0.09, eyeS: 1.35, mouth: 'O', mouthS: 1.2, spineX: -0.08},
  point: {rShF: 2.3, rShR: 0.25, rEl: 0.15, headX: -0.25, mouth: 'open', browUp: 0.04},
  pointFwd: {rShF: 1.5, rShR: 0.1, rEl: 0.1, mouth: 'open', browUp: 0.04},
  wave: {rShR: 2.5, rEl: 0.5, rShF: 0.2, mouth: 'open', browUp: 0.03},
  hips: {lShR: 0.55, rShR: 0.55, lEl: 1.9, rEl: 1.9, lShF: -0.2, rShF: -0.2},
  imagine: {lShR: 1.25, rShR: 1.25, lEl: 0.35, rEl: 0.35, lShF: 0.35, rShF: 0.35, mouth: 'open', browUp: 0.06, headX: -0.15, spineX: -0.06},
  grab: {lShR: 1.9, rShR: 1.9, lEl: 2.3, rEl: 2.3, lShF: 0.5, rShF: 0.5, mouth: 'O', eyeS: 1.3, browUp: 0.08, browAng: -0.3, squash: 0.97},
  shade: {rShF: 2.0, rShR: 0.35, rEl: 2.35, lidHalf: 0.6, mouth: 'flat', browAng: 0.25, spineX: 0.05, headX: -0.05, lShR: 0.5, lEl: 1.9, lShF: -0.2},
  cheer: {lShR: 2.6, rShR: 2.6, lEl: 0.3, rEl: 0.3, mouth: 'open', browUp: 0.06, eyeS: 1.1},
  fingerguns: {lShF: 1.35, rShF: 1.35, lShR: 0.3, rShR: 0.3, lEl: 0.35, rEl: 0.35, mouth: 'smirk', spineZ: -0.08, headZ: -0.12, spineX: -0.05},
  bored: {lidHalf: 1, mouth: 'flat', browAng: 0.05, headZ: 0.1},
  yawn: {lidHalf: 1, mouth: 'O', mouthS: 1.4, rShF: 1.1, rEl: 2.4, rShR: 0.05, headX: -0.15},
  binoculars: {lShF: 1.4, rShF: 1.4, lShR: -0.25, rShR: -0.25, lEl: 2.0, rEl: 2.0, mouth: 'open'},
  telescope: {spineX: 0.28, lShF: 1.2, rShF: 1.0, lEl: 1.4, rEl: 1.2, lShR: -0.1, rShR: 0.0, headX: 0.25, mouth: 'flat'},
  write: {spineX: 0.35, rShF: 1.1, rEl: 1.2, lShF: 0.9, lEl: 1.5, rShR: -0.1, lShR: -0.15, headX: 0.45, mouth: 'flat'},
  sitWrite: {lHip: 1.55, rHip: 1.55, lKnee: 1.55, rKnee: 1.55},
  lie: {lShR: 2.7, rShR: 0.6, lEl: 2.2, rEl: 0.3},
  happy: {mouth: 'open', browUp: 0.04, eyeS: 1.05},
  float: {lShR: 0.6, rShR: 0.6, lEl: 0.6, rEl: 0.6, lHip: 0.25, rHip: -0.15, lKnee: 0.5, rKnee: 0.3},
};
export const pose = (...names) => Object.assign({}, ...names.map(n => typeof n === 'string' ? P[n] : n));

// keys: [[t, poseObj, ease], ...]  -> blended pose object at t
export function poseAt(keys, t) {
  const get = (k) => Object.assign({}, BASE, k);
  if (t <= keys[0][0]) return get(keys[0][1]);
  for (let i = 1; i < keys.length; i++) {
    if (t < keys[i][0]) {
      const a = get(keys[i - 1][1]), b = get(keys[i][1]);
      const e = keys[i][2] || 'back';
      const u = (t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0]);
      const k = EASE[e](clamp(u));
      const o = {};
      for (const f in a) o[f] = typeof a[f] === 'number' ? lerp(a[f], b[f], k) : (u < 0.35 ? a[f] : b[f]);
      return o;
    }
  }
  return get(keys[keys.length - 1][1]);
}

function skinMat(c) { return new THREE.MeshStandardMaterial({color: c, roughness: 0.62, metalness: 0, envMap: ENV, envMapIntensity: 0.35}); }

export function makeChar({shirt = 0x5b7cf0, glasses = false, hair = 0x7a4e2d, seed = 1, skinC = 0xf0ebe0, alien = false} = {}) {
  const root = new THREE.Group();
  const scaler = new THREE.Group(); root.add(scaler);
  const hipsY = 0.74;
  const hips = new THREE.Group(); hips.position.y = hipsY; scaler.add(hips);
  const skin = skinMat(skinC);
  const shirtM = new THREE.MeshStandardMaterial({color: shirt, roughness: 0.85, envMap: ENV, envMapIntensity: 0.3});
  // legs
  const legs = [];
  for (const sx of [-1, 1]) {
    const hip = new THREE.Group(); hip.position.set(sx * 0.12, 0, 0); hips.add(hip);
    const th = new THREE.Mesh(limb(0.37, 0.04), BLACK); th.castShadow = true; hip.add(th);
    const knee = new THREE.Group(); knee.position.y = -0.37; hip.add(knee);
    const kj = new THREE.Mesh(new THREE.SphereGeometry(0.04, 10, 8), BLACK); knee.add(kj);
    const sh = new THREE.Mesh(limb(0.34, 0.038), BLACK); sh.castShadow = true; knee.add(sh);
    const foot = new THREE.Mesh(new THREE.CapsuleGeometry(0.05, 0.1, 4, 10), BLACK);
    foot.rotation.x = Math.PI / 2; foot.position.set(0, -0.34, 0.05); foot.castShadow = true; knee.add(foot);
    legs.push({hip, knee});
  }
  const spine = new THREE.Group(); hips.add(spine);
  const torso = outlined(new THREE.CapsuleGeometry(0.29, 0.3, 10, 24), shirtM, 0.028); torso.position.y = 0.28; spine.add(torso);
    const zip = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.2, 0.02), BLACK); zip.position.set(0, 0.44, 0.285); spine.add(zip);
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.14, 0.035, 8, 24), shirtM); collar.rotation.x = Math.PI / 2; collar.position.y = 0.62; spine.add(collar);
  // arms
  const arms = [];
  for (const sx of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(sx * 0.27, 0.5, 0); sh.rotation.order = 'XYZ'; spine.add(sh);
    const up = new THREE.Mesh(limb(0.3), BLACK); up.castShadow = true; sh.add(up);
    const el = new THREE.Group(); el.position.y = -0.3; sh.add(el);
    el.add(new THREE.Mesh(new THREE.SphereGeometry(0.036, 10, 8), BLACK));
    const fo = new THREE.Mesh(limb(0.29), BLACK); fo.castShadow = true; el.add(fo);
    const hand = outlined(new THREE.SphereGeometry(0.068, 18, 12), skin, 0.018); hand.position.y = -0.31; el.add(hand);
    arms.push({sh, el, hand});
  }
  // head
  const neck = new THREE.Group(); neck.position.y = 0.66; spine.add(neck);
  const head = new THREE.Group(); head.position.y = 0.47; neck.add(head);
  const skull = outlined(new THREE.SphereGeometry(0.5, 48, 32), skin, 0.034); head.add(skull);
  const capInner = new THREE.Mesh(new THREE.SphereGeometry(0.47, 40, 28), new THREE.MeshStandardMaterial({color: 0xf28aa8, roughness: 0.8, side: THREE.BackSide})); capInner.visible = false; head.add(capInner);
  const hairM = new THREE.MeshStandardMaterial({color: hair, roughness: 0.75, envMap: ENV, envMapIntensity: 0.3});
  const hairCap = outlined(new THREE.SphereGeometry(0.522, 48, 24, 0, Math.PI * 2, 0, 1.08), hairM, 0.026); hairCap.rotation.x = -0.3; head.add(hairCap);
  const fringe = outlined(new THREE.SphereGeometry(0.2, 16, 10), hairM, 0.02); fringe.scale.set(1.5, 0.45, 0.8); fringe.position.set(0.12, 0.33, 0.34); fringe.rotation.z = -0.3; head.add(fringe);
  if (alien) { hairCap.visible = false; fringe.visible = false; }
  const tuftPiv = new THREE.Group(); tuftPiv.position.set(0.02, 0.5, -0.08); head.add(tuftPiv);
  const tuft = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.24, 10), hairM); tuft.position.y = 0.1; tuft.castShadow = true; tuftPiv.add(tuft);
  const face = new THREE.Group(); head.add(face);
  const eyes = [], brows = [], shines = [], lids = [];
  const lidM = skin;
  for (const sx of [-1, 1]) {
    const e = new THREE.Mesh(new THREE.SphereGeometry(1, 18, 12), BLACK); e.position.set(sx * 0.17, 0.04, 0.465); face.add(e); eyes.push(e);
    const s = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), new THREE.MeshBasicMaterial({color: 0xffffff})); s.scale.setScalar(0.016); face.add(s); shines.push(s);
    const lid = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), lidM); face.add(lid); lids.push(lid);
    const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.018, 0.11, 4, 8), BLACK); b.rotation.z = Math.PI / 2; face.add(b); brows.push(b);
  }
  const M = {};
  const R0 = 0.503;
  const sp = (x, y) => new THREE.Vector3(x, y, Math.sqrt(Math.max(0.001, R0 * R0 - x * x - y * y)));
  const tubeOn = (fn, x0, x1, r = 0.019) => {
    const pts = []; for (let i = 0; i <= 16; i++) { const x = lerp(x0, x1, i / 16); pts.push(sp(x, fn(x))); }
    const g = new THREE.Group();
    g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 32, r, 8), BLACK));
    for (const p of [pts[0], pts[pts.length - 1]]) { const c = new THREE.Mesh(new THREE.SphereGeometry(r, 8, 6), BLACK); c.position.copy(p); g.add(c); }
    return g;
  };
  M.smile = tubeOn(x => -0.12 - 0.06 * (1 - (x / 0.095) ** 2), -0.095, 0.095);
  M.frown = tubeOn(x => -0.2 + 0.045 * (1 - (x / 0.08) ** 2), -0.08, 0.08);
  M.flat = tubeOn(x => -0.165 + x * 0.05, -0.065, 0.065);
  M.smirk = tubeOn(x => -0.17 + 2.2 * (x - 0.02) * (x - 0.02) * (x > 0.02 ? 1.6 : 0.5), -0.05, 0.12);
  const blob = (sx, sy, col) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 18, 12), new THREE.MeshStandardMaterial({color: col, roughness: 0.8})); m.scale.set(sx, sy, 0.025); return m; };
  M.o = new THREE.Group(); { const b = blob(0.038, 0.048, INK); M.o.add(b); M.o.position.copy(sp(0, -0.16)); M.o.lookAt(sp(0, -0.16).multiplyScalar(3)); }
  M.O = new THREE.Group(); { const b = blob(0.065, 0.085, 0x4a1420); const rim = new THREE.Mesh(new THREE.TorusGeometry(1, 0.22, 8, 24), BLACK); rim.scale.set(0.065, 0.085, 0.07); M.O.add(b, rim); M.O.position.copy(sp(0, -0.17)); M.O.lookAt(sp(0, -0.17).multiplyScalar(3)); }
  M.open = new THREE.Group(); {
    const om = new THREE.Mesh(new THREE.CircleGeometry(0.105, 28, Math.PI, Math.PI), new THREE.MeshStandardMaterial({color: 0x5e1826, roughness: 0.8}));
    const tongue = new THREE.Mesh(new THREE.CircleGeometry(0.05, 16, Math.PI, Math.PI), new THREE.MeshStandardMaterial({color: 0xe8606e, roughness: 0.8})); tongue.position.set(0, -0.055, 0.002);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.016, 6, 28, Math.PI), BLACK); rim.rotation.z = Math.PI;
    const top = new THREE.Mesh(new THREE.CapsuleGeometry(0.016, 0.21, 4, 6), BLACK); top.rotation.z = Math.PI / 2;
    M.open.add(om, tongue, rim, top); M.open.position.copy(sp(0, -0.1)).multiplyScalar(1.01); M.open.lookAt(sp(0, -0.1).multiplyScalar(3));
  }
  for (const k in M) face.add(M[k]);
  const sweat = new THREE.Mesh(new THREE.SphereGeometry(0.055, 14, 10), new THREE.MeshStandardMaterial({color: 0x8fd3ff, roughness: 0.1, metalness: 0, envMap: ENV, envMapIntensity: 1}));
  sweat.scale.y = 1.4; sweat.position.set(0.43, 0.25, 0.2); head.add(sweat);
  const beard = outlined(new THREE.SphereGeometry(0.42, 32, 20, 0, Math.PI * 2, Math.PI * 0.45, Math.PI * 0.55), new THREE.MeshStandardMaterial({color: 0xe8e4dc, roughness: 0.9}), 0.02);
  beard.position.set(0, -0.08, 0.12); head.add(beard);
  let gl = null;
  if (glasses) {
    gl = new THREE.Group();
    const lensM = new THREE.MeshStandardMaterial({color: 0x08080e, roughness: 0.22, metalness: 0.3, envMap: ENV, envMapIntensity: 0.5});
    for (const sx of [-1, 1]) { const l = new THREE.Mesh(new THREE.CapsuleGeometry(0.06, 0.11, 4, 12), lensM); l.rotation.z = Math.PI / 2; l.scale.z = 0.35; gl.add(l); l.position.set(sx * 0.165, 0.06, 0.475); l.lookAt(sx * 0.165 * 3, 0.18, 1.5); l.rotateZ(Math.PI / 2); }
    const br = new THREE.Mesh(new THREE.CapsuleGeometry(0.014, 0.08, 4, 6), BLACK); br.rotation.z = Math.PI / 2; br.position.set(0, 0.08, 0.5); gl.add(br);
    const glint = new THREE.Mesh(new THREE.PlaneGeometry(0.18, 0.18), new THREE.MeshBasicMaterial({map: starTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}));
    glint.position.set(0.22, 0.12, 0.56); gl.add(glint); gl.userData.glint = glint;
    head.add(gl);
  }
  if (alien) { tuftPiv.visible = false;
    for (const sx of [-1, 1]) { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.4, 8), BLACK); st.position.set(sx * 0.16, 0.62, 0); st.rotation.z = -sx * 0.35; head.add(st);
      const ball = new THREE.Mesh(new THREE.SphereGeometry(0.06, 16, 10), new THREE.MeshStandardMaterial({color: 0xb8ff6a, emissive: 0x8aff40, emissiveIntensity: 2})); ball.position.set(sx * 0.23, 0.82, 0); head.add(ball); } }
  root.traverse(o => { if (o.isMesh && o.material !== OUTLINE) o.castShadow = true; });

  const blinkSeed = seed * 3.7;
  const S = {root, head, hips, spine, arms, legs, eyes, brows, lids, M, sweat, beard, gl, hairM, tuftPiv, scaler, neck, capInner, alien};
  S.apply = (t, p, opt = {}) => {
    // procedural walk
    const w = p.walkAmt, ph = p.walk;
    const step = Math.sin(ph), step2 = Math.cos(ph * 2);
    const lHip = p.lHip + w * 0.55 * step, rHip = p.rHip - w * 0.55 * step;
    const lKnee = p.lKnee + w * 0.7 * Math.max(0, -Math.cos(ph - 0.5)), rKnee = p.rKnee + w * 0.7 * Math.max(0, Math.cos(ph - 0.5));
    const bob = w * 0.035 * Math.abs(Math.cos(ph));
    // breathing + idle sway (secondary motion)
    const br = Math.sin(t * 2.1 + seed);
    hips.position.y = hipsY + p.lift - bob * 0 + w * 0.03 * step2 - 0.03 * (1 - p.squash);
    hips.position.y = hipsY + p.lift + w * 0.025 * Math.abs(step) ;
    const sq = p.squash; scaler.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
    spine.rotation.set(p.spineX + 0.015 * br + w * 0.06, p.spineY + w * 0.12 * step + noise1(t * 0.3, seed) * 0.03, p.spineZ + noise1(t * 0.25, seed + 3) * 0.025);
    torsoBreath(spine, br);
    legs[0].hip.rotation.x = -lHip; legs[1].hip.rotation.x = -rHip;
    legs[0].knee.rotation.x = lKnee; legs[1].knee.rotation.x = rKnee;
    const swing = w * 0.5 * step;
    const A = [[p.lShF - swing, p.lShR, p.lEl + w * 0.3], [p.rShF + swing, p.rShR, p.rEl + w * 0.3]];
    arms.forEach((a, k) => { const sx = k ? 1 : -1; const [f, r, e] = A[k];
      a.sh.rotation.set(-f, 0, sx * r + Math.sin(t * 2.1 + seed + k) * 0.02); a.el.rotation.set(-e, 0, 0); });
    // head with organic micro-motion
    neck.rotation.set(p.headX + noise1(t * 0.6, seed + 7) * 0.04 - w * 0.04 * step2, p.headY + noise1(t * 0.45, seed + 11) * 0.06, p.headZ + noise1(t * 0.5, seed + 13) * 0.03);
    // hair tuft lags behind head motion (follow-through)
    tuftPiv.rotation.set(Math.sin(t * 6.3 + seed) * 0.08 + p.spineX * 0.5 + w * 0.15 * Math.sin(ph * 2), 0, Math.sin(t * 4.1 + seed) * 0.1 - p.headZ * 0.6);
    // eyes: saccades + blink
    const sac = Math.floor(t * 1.3 + seed);
    const ex = p.eyeX + (noise1(sac * 1.7, seed) * 0.012), ey = p.eyeY + (noise1(sac * 2.3, seed + 1) * 0.008);
    const bt = (t + seed * 1.37) % 3.4; const blink = bt < 0.14 ? Math.sin(bt / 0.14 * Math.PI) : 0;
    eyes.forEach((e, k) => { const sx = k ? 1 : -1;
      const x = sx * 0.17 + ex, y = 0.04 + ey; const z = Math.sqrt(0.25 - x * x - y * y) - 0.018;
      const es = alien ? 1.75 : 1; e.position.set(x * (alien ? 1.1 : 1), y, z); e.scale.set(0.054 * p.eyeS * es, 0.078 * p.eyeS * es * 1.15 * (1 - 0.9 * blink), 0.03); e.visible = !glasses;
      shines[k].position.set(x + 0.018, y + 0.03 * p.eyeS * (1 - blink), z + 0.025); shines[k].visible = !glasses && blink < 0.5;
      const lid = lids[k]; lid.visible = !glasses && p.lidHalf > 0.02; lid.position.set(x, y + 0.004, z + 0.004); lid.scale.set(0.068, 0.055 * p.lidHalf + 0.001, 0.045); lid.rotation.set(0, 0, 0);
      const b = brows[k]; const bx = sx * 0.17 + ex * 0.5, by = 0.2 + p.browUp + (sx > 0 ? p.browTilt : 0);
      b.position.set(bx, by, Math.sqrt(0.25 - bx * bx - by * by) - 0.005); b.rotation.set(-by * 1.2, bx * 1.2, Math.PI / 2 + sx * p.browAng); b.visible = !glasses;
    });
    for (const k in M) M[k].visible = k === p.mouth;
    const ms = p.mouthS * (1 + 0.04 * Math.sin(t * 9));
    for (const k of ['o', 'O', 'open']) M[k].scale.setScalar(ms);
    sweat.visible = p.sweat > 0.5; sweat.position.y = 0.28 - ((t * 0.4) % 1) * 0.15;
    beard.visible = p.beard > 0.02; beard.scale.set(1, 0.4 + p.beard * 1.4, 1 + p.beard * 0.3); beard.position.y = -0.1 - p.beard * 0.28;
    hairM.color.set(hair).lerp(new THREE.Color(0xdedad2), p.gray);
    if (gl) gl.userData.glint.scale.setScalar(opt.glint || 0.001), gl.userData.glint.rotation.z = t * 2;
  };
  function torsoBreath(sp, br) { torso.scale.set(1 + 0.012 * br, 1 + 0.018 * br, 1 + 0.012 * br); }
  return S;
}

export function starTex() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.2, 'rgba(255,255,240,.6)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  g.fillStyle = '#fff'; g.beginPath(); g.moveTo(64, 0); g.lineTo(70, 58); g.lineTo(128, 64); g.lineTo(70, 70); g.lineTo(64, 128); g.lineTo(58, 70); g.lineTo(0, 64); g.lineTo(58, 58); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// Clip the whole head subtree with a plane; shows the pink inside + whatever is added to head.userData.brain
export function enableSlice(ch) {
  const plane = new THREE.Plane(new THREE.Vector3(1, 0, 0), 10);
  ch.head.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.clippingPlanes = [plane]; o.material.clipShadows = true; } });
  ch.capInner.visible = true; ch.capInner.material.clippingPlanes = [plane];
  ch.slicePlane = plane;
  ch.setSlice = (k, normal) => { // k 0 = closed, 1 = fully open (removes the part of the head on the normal side)
    const hc = new THREE.Vector3(); ch.head.getWorldPosition(hc);
    const n = normal.clone().normalize(); const off = 0.6 - k * 0.62;
    plane.normal.copy(n).negate(); plane.constant = n.dot(hc) + off;   // keep points where n.(p-hc) < off
  };
  return plane;
}
