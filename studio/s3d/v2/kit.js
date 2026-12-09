import * as THREE from 'three';
import {W, H, ENV, lerp, clamp, ss, sss, track, V, EASE} from './engine.js';

export const SCRIPT = [
  "Why haven't we gone to other universes yet?",
  "Problem one: nobody knows if other universes even exist. No one has ever seen one.",
  "But if space goes on forever, there could be another Earth out there. With another you. Maybe a cooler one.",
  "The catch? It would be so far away, just writing the distance would take longer than the universe has existed.",
  "And we're slow. Voyager 1 has been flying for almost 50 years... and it's still in our cosmic backyard.",
  "Earths like ours, though? We've found over 6,000 planets around other stars. Some are Earth-sized, at just the right distance for water.",
  "So other Earths? Probably out there. Other universes? Nobody knows. For now, this one's ours.",
];
export const WORD = 0.36;
export const DURS = SCRIPT.map(s => 0.35 + s.split(' ').length * WORD + 0.75);
export const B = DURS.reduce((a, d, i) => (a.push(a[i] + d), a), [0]); // beat starts, B[7] = end
export const END = B[7];

export function newScene({bg = 0x000000, env = 0.4, fog = null} = {}) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(bg);
  scene.environment = ENV; scene.environmentIntensity = env; if (fog) scene.fog = fog;
  return scene;
}
export function newCam(fov = 40, near = 0.05, far = 2000) { return new THREE.PerspectiveCamera(fov, W / H, near, far); }
export function aim(cam, pos, look, fov, roll = 0) {
  cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(look);
  if (roll) cam.rotateZ(roll);
  if (fov && cam.fov !== fov) { cam.fov = fov; cam.updateProjectionMatrix(); }
}
// keyed camera path: keys [[t, pos, look, fov, ease]]
export function camPath(cam, keys, t) {
  const pos = track(keys.map(k => [k[0], k[1], k[4]]), t);
  const look = track(keys.map(k => [k[0], k[2], k[4]]), t);
  const fov = track(keys.map(k => [k[0], k[3] ?? 40, k[4]]), t);
  aim(cam, pos, look, fov);
  return {pos, look};
}
export function toScreen(v, cam) {
  const p = v.clone().project(cam); return {x: (p.x * 0.5 + 0.5) * W, y: (-p.y * 0.5 + 0.5) * H, vis: p.z < 1 && p.z > -1};
}

// ---------- overlay drawing ----------
export const FONT = 'Pop';
export function captionWords(ctx, t, words) {
  let k = -1; for (let i = 0; i < words.length; i++) if (t >= words[i].t) k = i;
  if (k < 0) return; const w = words[k];
  const next = words[k + 1]; if (t > w.e + 0.75 && !(next && t >= next.t)) return;
  drawWord(ctx, w.w, t - w.t);
}
function drawWord(ctx, word, into) {
  const pop = EASE.back(clamp(into / 0.12));
  const s = 96 * (0.8 + 0.2 * pop);
  ctx.save(); ctx.translate(W / 2, H * 0.305);
  ctx.font = `${s}px ${FONT}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 6;
  ctx.lineWidth = 17; ctx.strokeStyle = '#120f18'; ctx.strokeText(word, 0, 0);
  ctx.shadowColor = 'transparent'; ctx.fillStyle = '#ffffff'; ctx.fillText(word, 0, 0);
  ctx.restore();
}
export function caption(ctx, gt) {
  let i = 0; while (i < 6 && gt >= B[i + 1]) i++;
  const lt = gt - B[i], words = SCRIPT[i].split(' ');
  let k = Math.floor((lt - 0.35) / WORD); if (k < 0) return; k = Math.min(k, words.length - 1);
  const into = (lt - 0.35) - k * WORD;
  const pop = EASE.back(clamp(into / 0.12));
  const s = 96 * (0.8 + 0.2 * pop);
  const y = H * 0.305;
  ctx.save(); ctx.translate(W / 2, y); ctx.rotate(-0.0);
  ctx.font = `${s}px ${FONT}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 6;
  ctx.lineWidth = 17; ctx.strokeStyle = '#120f18'; ctx.strokeText(words[k], 0, 0);
  ctx.shadowColor = 'transparent'; ctx.fillStyle = '#ffffff'; ctx.fillText(words[k], 0, 0);
  ctx.restore();
}
export function pill(ctx, text, x, y, {size = 46, bg = '#ffffff', fg = '#17141c', a = 1, scale = 1, align = 'center'} = {}) {
  if (a <= 0.01) return;
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.scale(scale, scale);
  ctx.font = `${size}px ${FONT}`; const w = ctx.measureText(text).width + size * 1.1, h = size * 1.55;
  const ox = align === 'left' ? 0 : align === 'right' ? -w : -w / 2;
  ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 6;
  ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect(ox, -h / 2, w, h, h * 0.32); ctx.fill();
  ctx.shadowColor = 'transparent'; ctx.lineWidth = 6; ctx.strokeStyle = '#17141c'; ctx.stroke();
  ctx.fillStyle = fg; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, ox + w / 2, 3);
  ctx.restore();
}
// callout: pill with leader line to a projected 3D point
export function callout(ctx, text, target, lx, ly, a = 1, opts = {}) {
  if (a <= 0.01 || !target.vis) return;
  ctx.save(); ctx.globalAlpha = a;
  ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 5; ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 8;
  const k = clamp(a * 1.4);
  ctx.beginPath(); ctx.moveTo(target.x, target.y); ctx.lineTo(lerp(target.x, lx, k), lerp(target.y, ly, k)); ctx.stroke();
  ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(target.x, target.y, 10, 0, 7); ctx.fill();
  ctx.restore();
  pill(ctx, text, lx, ly, {a, scale: 0.8 + 0.2 * EASE.back(clamp(a)), ...opts});
}
export function ring(ctx, x, y, r, a = 1, color = '#ffffff', w = 6) {
  if (a <= 0.01) return; ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = color; ctx.lineWidth = w; ctx.setLineDash([18, 12]);
  ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 8; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.stroke(); ctx.restore();
}
export function bigNumber(ctx, text, x, y, {size = 120, a = 1, scale = 1, color = '#ffe15a', sub = null} = {}) {
  if (a <= 0.01) return;
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.scale(scale, scale);
  ctx.font = `${size}px ${FONT}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 20; ctx.shadowOffsetY = 8;
  ctx.lineWidth = 18; ctx.strokeStyle = '#17141c'; ctx.strokeText(text, 0, 0); ctx.shadowColor = 'transparent';
  ctx.fillStyle = color; ctx.fillText(text, 0, 0);
  if (sub) { ctx.font = `${size * 0.36}px ${FONT}`; ctx.lineWidth = 9; ctx.strokeText(sub, 0, size * 0.78); ctx.fillStyle = '#ffffff'; ctx.fillText(sub, 0, size * 0.78); }
  ctx.restore();
}
export const fmt = n => Math.round(n).toLocaleString('en-US');
export function fmtBig(y) {
  if (y < 1e3) return `${Math.round(y)} years`;
  if (y < 1e6) return `${fmt(y)} years`;
  if (y < 1e9) return `${(y / 1e6).toFixed(y < 1e7 ? 1 : 0)} million years`;
  return `${(y / 1e9).toFixed(1)} billion years`;
}

// Phrase captions: 1-4 word chunks, spoken word highlighted, keywords colored
const KEY = /^(EARTH|DINOSAURS|ALIEN|ALIENS|TELESCOPE|SEVENTY|MILLION|LIGHT|LIGHT-YEARS|ANDROMEDA|GALAXY|PAST|TIME|ALIVE|LIFE|CITIES|HUMANS|STARS|ADVANCED|TRAVEL|PLANET|YOU)$/;
let _chunks = null;
function chunkWords(words) {
  const ch = []; let cur = [];
  words.forEach((w, i) => { cur.push(i); const nx = words[i + 1];
    const brk = /[.?,…:]$/.test(w.w) || cur.length >= 3 || !nx || (nx.t - w.e) > 0.25;
    if (brk) { ch.push(cur); cur = []; } });
  return ch;
}
let _cw = null;
export function captionPhrases(ctx, t, words, key = KEY) {
  if (_cw !== words) { _chunks = chunkWords(words); _cw = words; }
  let ci = -1; for (let i = 0; i < _chunks.length; i++) if (t >= words[_chunks[i][0]].t - 0.05) ci = i;
  if (ci < 0) return; const ch = _chunks[ci]; const last = words[ch[ch.length - 1]];
  const nextStart = _chunks[ci + 1] ? words[_chunks[ci + 1][0]].t : 1e9;
  if (t > last.e + 0.6 && t < nextStart) return;
  const into = t - words[ch[0]].t + 0.05; const pop = EASE.back(clamp(into / 0.14));
  const size = 84; ctx.save(); ctx.font = `${size}px ${FONT}`; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const toks = ch.map(i => words[i].w.toUpperCase().replace(/…/g, '…'));
  const widths = toks.map(s => ctx.measureText(s).width); const space = 36;
  // wrap into lines of max width 900
  const lines = [[]]; let lw = 0;
  toks.forEach((s, j) => { if (lw + widths[j] > 900 && lines[lines.length - 1].length) { lines.push([]); lw = 0; } lines[lines.length - 1].push(j); lw += widths[j] + space; });
  const y0 = H * 0.30 - (lines.length - 1) * size * 0.55;
  lines.forEach((ln, li) => {
    const tw = ln.reduce((a, j) => a + widths[j], 0) + space * (ln.length - 1); let x = W / 2 - tw / 2; const y = y0 + li * size * 1.1;
    ln.forEach(j => { const w = words[ch[j]]; const on = t >= w.t && t < (words[ch[j] + 1] ? Math.min(words[ch[j] + 1].t, w.e + 0.3) : w.e + 0.6);
      const isKey = key.test(toks[j].replace(/[^A-Z-]/g, ''));
      const sc = (on ? 1.12 : 1) * (0.85 + 0.15 * pop);
      ctx.save(); ctx.translate(x + widths[j] / 2, y); ctx.scale(sc, sc); ctx.textAlign = 'center';
      ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 6; ctx.lineWidth = 16; ctx.strokeStyle = '#120f18'; ctx.strokeText(toks[j], 0, 0);
      ctx.shadowColor = 'transparent'; ctx.fillStyle = on ? '#ffe15a' : (isKey ? '#7affc0' : '#ffffff'); ctx.fillText(toks[j], 0, 0); ctx.restore();
      x += widths[j] + space; });
  });
  ctx.restore();
}
// Clean single-line captions (1-2 words), placed low-middle, white with a dark outline; numbers in yellow. No bouncing.
let _cc = null, _ccw = null;
export function captionClean(ctx, t, words, {y = H * 0.665, size = 82, num = null} = {}) {
  if (_ccw !== words) { _ccw = words; _cc = []; let cur = [];
    words.forEach((w, i) => { cur.push(i); const brk = /[.,?!…]$/.test(w.w) || cur.length >= 2 || (words[i + 1] && words[i + 1].l !== w.l) || (words[i + 1] && words[i + 1].t - w.e > 0.25);
      const shortPair = cur.length === 2 && (w.w.length + words[cur[0]].w.length) > 15; if (shortPair) { cur.pop(); _cc.push(cur); cur = [i]; if (/[.,?!…]$/.test(w.w)) { _cc.push(cur); cur = []; } return; }
      if (brk) { _cc.push(cur); cur = []; } }); if (cur.length) _cc.push(cur); }
  let ci = -1; for (let i = 0; i < _cc.length; i++) if (t >= words[_cc[i][0]].t - 0.04) ci = i; if (ci < 0) return;
  const ch = _cc[ci], last = words[ch[ch.length - 1]], next = _cc[ci + 1] ? words[_cc[ci + 1][0]].t : 1e9; if (t > last.e + 0.45 && t < next) return;
  const pop = clamp((t - words[ch[0]].t + 0.04) / 0.1); const sc = 0.92 + 0.08 * EASE.out(pop);
  const txt = ch.map(i => words[i].w.toUpperCase()); ctx.save(); ctx.font = `${size}px ${FONT}`; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const sp = size * 0.28; const ws = txt.map(s => ctx.measureText(s).width); const tot = ws.reduce((a, b) => a + b, 0) + sp * (txt.length - 1);
  ctx.translate(W / 2, y); ctx.scale(sc, sc); let x = -tot / 2;
  txt.forEach((s, j) => { const isNum = num ? num.test(s) : /^(TWELVE|MILLION|THIRTEEN|HUNDRED|TWENTY-FIVE|EIGHTY|THOUSAND|NINE|ONE|TWO|HOURS|METER)/.test(s);
    ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 5; ctx.lineWidth = 15; ctx.strokeStyle = '#141118'; ctx.textAlign = 'left'; ctx.strokeText(s, x, 0);
    ctx.shadowColor = 'transparent'; ctx.fillStyle = isNum ? '#ffe15a' : '#ffffff'; ctx.fillText(s, x, 0); x += ws[j] + sp; });
  ctx.restore();
}
