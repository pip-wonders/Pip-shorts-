// Rig helpers for Pip: arm IK (hands really touch things), planted-foot walking, blob contact shadows, overlapping turns.
import * as THREE from 'three';
import {lerp, clamp, sss, V, canvasTex} from './engine.js';

const _h = new THREE.Vector3();
// Solve shoulder-forward / shoulder-out / elbow so arm k's hand reaches `target` (world). Mutates pose p and re-applies.
export function reach(ch, k, target, p, t, w = 1, iters = 22) {
  if (w <= 0.001) { ch.apply(t, p); return p; }
  ch.apply(t, p); ch.root.updateMatrixWorld(true);
  const a = ch.arms[k], sx = k ? 1 : -1, pre = k ? 'r' : 'l';
  const keys = [pre + 'ShF', pre + 'ShR', pre + 'El'];
  const x = keys.map(q => p[q]); const x0 = x.slice();
  const err = () => { a.sh.rotation.set(-x[0], 0, sx * x[1]); a.el.rotation.set(-x[2], 0, 0); a.sh.updateMatrixWorld(true); a.hand.getWorldPosition(_h); return _h.distanceToSquared(target) + 0.002 * (x[2] < 0 ? x[2] * x[2] * 50 : 0); };
  let e = err(), step = 0.5;
  for (let it = 0; it < iters; it++) { let improved = false;
    for (let j = 0; j < 3; j++) for (const d of [step, -step]) { const old = x[j]; x[j] = old + d; if (j === 2) x[j] = clamp(x[j], 0, 2.6); const e2 = err(); if (e2 < e) { e = e2; improved = true; } else x[j] = old; }
    if (!improved) step *= 0.5; if (step < 0.004) break; }
  keys.forEach((q, j) => p[q] = lerp(x0[j], x[j], w));
  ch.apply(t, p); return p;
}
// Planted-foot walking along a straight line. Returns {pos, phase, amt, yaw} for time t.
// Distance follows a smooth accelerate/decelerate curve; leg phase is integrated from distance so feet don't skate.
export function walkPlan(from, to, t0, t1, {stride = 0.74, amt = 1} = {}) {
  const D = from.distanceTo(to), dir = to.clone().sub(from).normalize(); const N = 240; const tab = [];
  let ph = 0, prevS = 0;
  for (let i = 0; i <= N; i++) { const u = i / N; const s = D * sss(0, 1, u); const k = Math.min(1, Math.abs(s - prevS) / (D / N) * 0.62 + 0.02) * amt;
    ph += (s - prevS) * Math.PI / (stride * Math.max(0.35, k)); prevS = s; tab.push([s, ph, k]); }
  return (t) => { const u = clamp((t - t0) / (t1 - t0)); const f = u * N, i = Math.min(N - 1, Math.floor(f)), r = f - i; const A = tab[i], B = tab[i + 1];
    const s = lerp(A[0], B[0], r), phase = lerp(A[1], B[1], r); let a = lerp(A[2], B[2], r); if (u <= 0 || u >= 1) a = 0;
    return {pos: from.clone().addScaledVector(dir, s), phase, amt: a, yaw: Math.atan2(dir.x, dir.z)}; };
}
// overlapping turn: head leads, spine follows, root last. Returns extra {headY, spineY} and root yaw.
export function turn(yaw0, yaw1, t0, dur, t) { const uH = sss(t0 - 0.05, t0 + dur * 0.55, t), uS = sss(t0 + dur * 0.1, t0 + dur * 0.75, t), uR = sss(t0 + dur * 0.25, t0 + dur, t);
  const root = lerp(yaw0, yaw1, uR); return {root, headY: lerp(yaw0, yaw1, uH) - lerp(yaw0, yaw1, uS), spineY: lerp(yaw0, yaw1, uS) - root}; }
let _bt = null;
export function blobShadow(r = 0.55, o = 0.38) { if (!_bt) _bt = canvasTex(128, 128, (g, w, h) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(0,0,0,0.9)'); gr.addColorStop(0.5, 'rgba(0,0,0,0.45)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), new THREE.MeshBasicMaterial({map: _bt, transparent: true, opacity: o, depthWrite: false})); m.rotation.x = -Math.PI / 2; m.renderOrder = 2; return m; }
