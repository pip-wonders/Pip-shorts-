import * as THREE from 'three';
import {ENV, rng, canvasTex, lerp, clamp, noise1} from './engine.js';
import {outlined, OUTLINE, BLACK} from './char.js';

// ---------- value noise / fbm for textures ----------
function hash2(x, y, s) { const n = Math.sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453; return n - Math.floor(n); }
export function vnoise(x, y, s = 0) {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi, s), b = hash2(xi + 1, yi, s), c = hash2(xi, yi + 1, s), d = hash2(xi + 1, yi + 1, s);
  return lerp(lerp(a, b, u), lerp(c, d, u), v);
}
export function fbm(x, y, s = 0, oct = 5) { let f = 0, a = 0.5, fr = 1; for (let i = 0; i < oct; i++) { f += a * vnoise(x * fr, y * fr, s + i * 13); fr *= 2.03; a *= 0.5; } return f; }
// seamless spherical-ish fbm for equirect textures: sample on cylinder
function sfbm(u, v, s, scale, oct) { const a = u * Math.PI * 2; return fbm(Math.cos(a) * scale + 50, Math.sin(a) * scale + 50 + v * scale * 2.2, s, oct) ; }

const texCache = {};
export function planetTextures({seed = 3, ocean = [40, 110, 200], deep = [20, 60, 150], land = [90, 175, 85], land2 = [165, 150, 95], snow = true, landAmt = 0.5, w = 1024, lights = false} = {}) {
  const key = JSON.stringify(arguments[0] || {}); if (texCache[key]) return texCache[key];
  const h = w / 2;
  const col = document.createElement('canvas'); col.width = w; col.height = h;
  const rgh = document.createElement('canvas'); rgh.width = w; rgh.height = h;
  const em = document.createElement('canvas'); em.width = w; em.height = h;
  const g = col.getContext('2d'), gr = rgh.getContext('2d'), ge = em.getContext('2d');
  const id = g.createImageData(w, h), ir = gr.createImageData(w, h), ie = ge.createImageData(w, h);
  const R = rng(seed);
  for (let y = 0; y < h; y++) {
    const v = y / h, lat = Math.abs(v - 0.5) * 2;
    for (let x = 0; x < w; x++) {
      const u = x / w;
      const n = sfbm(u, v, seed, 2.2, 6);
      const th = 0.5 + (0.5 - landAmt) * 0.3;
      let c, rough;
      const i = (y * w + x) * 4;
      if (n > th) {
        const m = clamp((n - th) * 5), d = sfbm(u, v, seed + 9, 6, 3);
        c = [lerp(land[0], land2[0], m * d * 1.4), lerp(land[1], land2[1], m * d * 1.4), lerp(land[2], land2[2], m * d * 1.4)];
        rough = 230;
        if (lights) { const L = sfbm(u, v, seed + 21, 18, 2); const on = L > 0.58 && n > th + 0.02 ? (L - 0.58) * 5 : 0; ie.data[i] = 255 * on; ie.data[i + 1] = 190 * on; ie.data[i + 2] = 110 * on; }
      } else {
        const dd = clamp((th - n) * 4);
        c = [lerp(ocean[0], deep[0], dd), lerp(ocean[1], deep[1], dd), lerp(ocean[2], deep[2], dd)];
        rough = 70;
      }
      if (snow && lat > 0.82 + (sfbm(u, v, seed + 3, 8, 2) - 0.5) * 0.1) { c = [240, 245, 250]; rough = 160; }
      id.data[i] = c[0]; id.data[i + 1] = c[1]; id.data[i + 2] = c[2]; id.data[i + 3] = 255;
      ir.data[i] = ir.data[i + 1] = ir.data[i + 2] = rough; ir.data[i + 3] = 255;
      ie.data[i + 3] = 255;
    }
  }
  g.putImageData(id, 0, 0); gr.putImageData(ir, 0, 0); ge.putImageData(ie, 0, 0);
  const map = new THREE.CanvasTexture(col); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
  const roughnessMap = new THREE.CanvasTexture(rgh);
  const emissiveMap = lights ? new THREE.CanvasTexture(em) : null; if (emissiveMap) emissiveMap.colorSpace = THREE.SRGBColorSpace;
  return texCache[key] = {map, roughnessMap, emissiveMap};
}
export function cloudTexture(seed = 5, w = 1024, cover = 0.52) {
  const key = 'c' + seed + w + cover; if (texCache[key]) return texCache[key];
  const h = w / 2, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); const id = g.createImageData(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const n = sfbm(x / w, y / h, seed, 3, 6); const a = clamp((n - cover) * 4.5);
    const i = (y * w + x) * 4; id.data[i] = id.data[i + 1] = id.data[i + 2] = 255; id.data[i + 3] = a * 255;
  }
  g.putImageData(id, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return texCache[key] = t;
}
export function atmosphere(radius, color = 0x6fb4ff, power = 3.0, strength = 1.4) {
  return new THREE.Mesh(new THREE.SphereGeometry(radius * 1.06, 64, 32), new THREE.ShaderMaterial({
    uniforms: {c: {value: new THREE.Color(color)}, p: {value: power}, s: {value: strength}},
    vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.); vN=normalize(normalMatrix*normal); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 c; uniform float p, s; varying vec3 vN; varying vec3 vV; void main(){ float f=exp2(p*log2(clamp(1.-abs(dot(normalize(vN),normalize(vV))),1e-4,1.))); gl_FragColor=vec4(c*f*s, clamp(f,0.,1.)); }`,
    blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, side: THREE.FrontSide,
  }));
}
export function planet(radius, opts = {}) {
  const g = new THREE.Group();
  const T = planetTextures(opts);
  const mat = new THREE.MeshStandardMaterial({map: T.map, roughnessMap: T.roughnessMap, roughness: 1, metalness: 0, envMap: ENV, envMapIntensity: opts.env ?? 0.04,
    emissiveMap: T.emissiveMap, emissive: T.emissiveMap ? new THREE.Color(1, 1, 1) : new THREE.Color(0), emissiveIntensity: T.emissiveMap ? 1.4 : 0});
  const seg = opts.seg || 96;
  const body = new THREE.Mesh(new THREE.SphereGeometry(radius, seg, seg / 2), mat); body.castShadow = true; body.receiveShadow = true; g.add(body);
  if (opts.outline !== false) { const o = new THREE.Mesh(new THREE.SphereGeometry(radius, 48, 24), OUTLINE); o.scale.setScalar(1 + (opts.outlineW || 0.012)); g.add(o); }
  let clouds = null;
  if (opts.clouds !== false) {
    clouds = new THREE.Mesh(new THREE.SphereGeometry(radius * 1.012, seg, seg / 2), new THREE.MeshStandardMaterial({map: cloudTexture(opts.seed + 40 || 45, 1024, opts.cloudCover || 0.52), transparent: true, depthWrite: false, roughness: 1}));
    g.add(clouds);
  }
  const atm = atmosphere(radius, opts.atmo || 0x6fb4ff, 2.6, opts.atmoS || 1.3); g.add(atm);
  g.userData = {body, clouds, atm, mat};
  g.userData.spin = (t, sp = 0.05) => { body.rotation.y = t * sp; if (clouds) clouds.rotation.y = t * sp * 1.35; };
  return g;
}

// ---------- space ----------
export function starPoints(n = 4000, R = 600, seed = 3, size = 2.2) {
  const r = rng(seed), pos = [], col = [], ph = [];
  for (let i = 0; i < n; i++) {
    const u = r() * 2 - 1, th = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
    pos.push(R * s * Math.cos(th), R * u, R * s * Math.sin(th));
    const t = r(); const c = t < 0.15 ? [1, 0.82, 0.65] : t < 0.3 ? [0.7, 0.8, 1] : [1, 1, 1];
    const b = 0.35 + Math.pow(r(), 3) * 1.6; col.push(c[0] * b, c[1] * b, c[2] * b); ph.push(r() * 6.28);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute('ph', new THREE.Float32BufferAttribute(ph, 1));
  const m = new THREE.ShaderMaterial({
    uniforms: {time: {value: 0}, size: {value: size}, fade: {value: 1}},
    vertexShader: `attribute vec3 color; attribute float ph; uniform float time, size; varying vec3 vC; void main(){ vC=color*(0.75+0.25*sin(time*2.5+ph)); vec4 mv=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mv; gl_PointSize=size*(0.8+0.6*fract(ph)); }`,
    fragmentShader: `uniform float fade; varying vec3 vC; void main(){ vec2 p=gl_PointCoord-.5; float d=length(p); float a=smoothstep(.5,.0,d)*fade; gl_FragColor=vec4(vC*a*1.4, a); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
  });
  const p = new THREE.Points(g, m); p.frustumCulled = false; p.userData.tick = t => m.uniforms.time.value = t; return p;
}
export function gradientSky(top, mid, bot, R = 800, extra) {
  const t = canvasTex(32, 1024, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, top); gr.addColorStop(0.5, mid); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillRect(0, 0, w, h); if (extra) extra(g, w, h); });
  const m = new THREE.Mesh(new THREE.SphereGeometry(R, 48, 32), new THREE.MeshBasicMaterial({map: t, side: THREE.BackSide, fog: false, depthWrite: false}));
  m.renderOrder = -10; return m;
}
export function nebulaTexture(seed, hue1, hue2) {
  return canvasTex(512, 512, (g, w, h) => {
    const id = g.createImageData(w, h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const dx = x / w - 0.5, dy = y / h - 0.5, r = Math.sqrt(dx * dx + dy * dy) * 2;
      const n = fbm(x / 90, y / 90, seed, 6), n2 = fbm(x / 40, y / 40, seed + 5, 4);
      const a = clamp((n - 0.35) * 2.2) * clamp(1 - r) ** 1.5;
      const m = clamp(n2 * 1.4 - 0.2);
      const i = (y * w + x) * 4;
      id.data[i] = lerp(hue1[0], hue2[0], m); id.data[i + 1] = lerp(hue1[1], hue2[1], m); id.data[i + 2] = lerp(hue1[2], hue2[2], m); id.data[i + 3] = a * 255;
    }
    g.putImageData(id, 0, 0);
  });
}
export function nebula(seed, hue1, hue2, size, opacity = 0.6) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map: nebulaTexture(seed, hue1, hue2), transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, fog: false}));
  s.scale.setScalar(size); return s;
}
export function glowTex() {
  if (texCache.glow) return texCache.glow;
  return texCache.glow = canvasTex(128, 128, g => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.45)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.08)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); });
}
export function glow(color, size, opacity = 0.8) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map: glowTex(), color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, fog: false}));
  s.scale.setScalar(size); return s;
}
export function galaxyTexture(seed = 1, core = [255, 230, 190], arm = [150, 180, 255], arms = 2) {
  const key = 'gal' + seed + arms + core + arm; if (texCache[key]) return texCache[key];
  return texCache[key] = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'lighter';
    const r = rng(seed);
    for (let i = 0; i < 9000; i++) {
      const a = Math.floor(r() * arms) * (Math.PI * 2 / arms), d = Math.pow(r(), 1.5) * 0.46;
      const ang = a + d * 9 + (r() - 0.5) * 0.7 * (1 - d);
      const sp = (r() - 0.5) * 0.05;
      const x = w / 2 + Math.cos(ang) * (d + sp) * w, y = h / 2 + Math.sin(ang) * (d + sp) * h;
      const c = d < 0.08 ? core : arm; const b = 0.25 + r() * 0.6;
      g.fillStyle = `rgba(${c[0]},${c[1]},${c[2]},${b * 0.5})`; const s = 0.6 + r() * 1.8; g.fillRect(x, y, s, s);
    }
    for (let i = 0; i < 60; i++) { const a = r() * 6.28, d = 0.08 + r() * 0.35, ang = a; const x = w / 2 + Math.cos(ang) * d * w, y = h / 2 + Math.sin(ang) * d * h;
      g.fillStyle = 'rgba(255,120,200,0.15)'; g.beginPath(); g.arc(x, y, 3 + r() * 5, 0, 7); g.fill(); }
    const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w * 0.18); gr.addColorStop(0, `rgba(${core},0.95)`); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  }, {srgb: true});
}
export function galaxy(size, seed = 1, opts = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({map: galaxyTexture(seed, opts.core, opts.arm, opts.arms || 2), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false}));
  return m;
}
// a volumetric-looking galaxy as points (for close views)
export function galaxyPoints(radius, n = 30000, seed = 2, arms = 4, colors = {core: [1, 0.85, 0.6], arm: [0.55, 0.7, 1], pink: [1, 0.45, 0.75]}) {
  const r = rng(seed), pos = [], col = [];
  for (let i = 0; i < n; i++) {
    const arm = Math.floor(r() * arms), d = Math.pow(r(), 1.3), ang = arm * Math.PI * 2 / arms + d * 6 + (r() - 0.5) * 0.6 * (1.2 - d);
    const rr = d * radius + (r() - 0.5) * radius * 0.06;
    pos.push(Math.cos(ang) * rr, (r() - 0.5) * radius * 0.05 * (1.3 - d), Math.sin(ang) * rr);
    const c = d < 0.15 ? colors.core : (r() < 0.07 ? colors.pink : colors.arm); const b = 0.5 + r() * 0.8; col.push(c[0] * b, c[1] * b, c[2] * b);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  const p = new THREE.Points(g, new THREE.PointsMaterial({size: radius * 0.012, vertexColors: true, transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending, map: glowTex(), fog: false}));
  p.add(glow(0xffd9a0, radius * 0.9, 0.9));
  return p;
}

// ---------- terrain & nature ----------
export function terrain(size, seg, heightFn, colorFn, {flat = true, rough = 0.95} = {}) {
  const geo = new THREE.PlaneGeometry(size, size, seg, seg); geo.rotateX(-Math.PI / 2);
  const p = geo.attributes.position, cols = [];
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = heightFn(x, z); p.setY(i, y); const c = colorFn(x, y, z); cols.push(c.r, c.g, c.b); }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
  let g2 = geo; if (flat) g2 = geo.toNonIndexed();
  g2.computeVertexNormals();
  const m = new THREE.Mesh(g2, new THREE.MeshStandardMaterial({vertexColors: true, roughness: rough, flatShading: flat, envMap: ENV, envMapIntensity: 0.2}));
  m.receiveShadow = true; m.castShadow = true; return m;
}
// wind-swayed instanced grass blades
export function grassField(count, area, heightAt, {color = 0x5fb84a, tip = 0xb8e86a, h = 0.28, seed = 4, exclude = null} = {}) {
  const blade = new THREE.PlaneGeometry(0.05, h, 1, 3); blade.translate(0, h / 2, 0);
  const p = blade.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) / h; p.setX(i, p.getX(i) * (1 - y * 0.9)); }
  const mat = new THREE.MeshStandardMaterial({color, roughness: 0.85, side: THREE.DoubleSide, envMap: ENV, envMapIntensity: 0.25});
  const u = {time: {value: 0}, tipC: {value: new THREE.Color(tip)}};
  mat.onBeforeCompile = sh => { Object.assign(sh.uniforms, u);
    sh.vertexShader = 'uniform float time;\nvarying float vH;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vH = position.y / ${h.toFixed(3)};
      vec4 wp = instanceMatrix * vec4(0.,0.,0.,1.);
      float sway = sin(time*2.2 + wp.x*0.8 + wp.z*0.6) * 0.5 + sin(time*3.7 + wp.x*2.1) * 0.25;
      transformed.x += sway * 0.09 * vH * vH; transformed.z += sway * 0.05 * vH * vH;`);
    sh.fragmentShader = 'uniform vec3 tipC;\nvarying float vH;\n' + sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb = mix(diffuseColor.rgb*0.55, tipC, vH*vH);');
  };
  const im = new THREE.InstancedMesh(blade, mat, count); im.receiveShadow = true;
  const r = rng(seed), m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), e = new THREE.Euler();
  let k = 0;
  for (let i = 0; i < count * 3 && k < count; i++) {
    const x = (r() - 0.5) * area, z = (r() - 0.5) * area; if (exclude && exclude(x, z)) continue;
    e.set((r() - 0.5) * 0.3, r() * Math.PI, (r() - 0.5) * 0.3); q.setFromEuler(e); const sc = 0.6 + r() * 0.8; s.set(sc, sc, sc);
    m.compose(new THREE.Vector3(x, heightAt(x, z), z), q, s); im.setMatrixAt(k++, m);
  }
  im.count = k; im.userData.tick = t => u.time.value = t; return im;
}
export function tree({trunk = 0x7a5232, leaves = 0x4caf50, leaves2 = 0x3d9142, seed = 1, scale = 1} = {}) {
  const g = new THREE.Group(); const r = rng(seed);
  const tr = outlined(new THREE.CylinderGeometry(0.12, 0.2, 1.6, 8), new THREE.MeshStandardMaterial({color: trunk, roughness: 0.9}), 0.02); tr.position.y = 0.8; g.add(tr);
  const crown = new THREE.Group(); crown.position.y = 1.7; g.add(crown);
  for (let i = 0; i < 6; i++) {
    const rad = 0.45 + r() * 0.35;
    const b = outlined(new THREE.IcosahedronGeometry(rad, 2), new THREE.MeshStandardMaterial({color: i % 2 ? leaves : leaves2, roughness: 0.85, flatShading: false, envMap: ENV, envMapIntensity: 0.25}), 0.025);
    b.position.set((r() - 0.5) * 0.9, (r() - 0.2) * 0.7, (r() - 0.5) * 0.9); crown.add(b);
  }
  g.scale.setScalar(scale);
  g.traverse(o => { if (o.isMesh && o.material !== OUTLINE) { o.castShadow = true; o.receiveShadow = true; } });
  const ph = seed * 1.7;
  g.userData.tick = t => { crown.rotation.z = Math.sin(t * 1.3 + ph) * 0.04; crown.rotation.x = Math.sin(t * 1.1 + ph * 2) * 0.03; };
  return g;
}
export function rock(radius, color, seed, detail = 1, squash = 0.7) {
  const geo = new THREE.IcosahedronGeometry(radius, detail);
  const r = rng(seed), p = geo.attributes.position, map = new Map();
  for (let i = 0; i < p.count; i++) {
    const k = `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`;
    if (!map.has(k)) map.set(k, 0.82 + r() * 0.3);
    const s = map.get(k); p.setXYZ(i, p.getX(i) * s, p.getY(i) * s * squash, p.getZ(i) * s);
  }
  geo.computeVertexNormals();
  return outlined(geo, new THREE.MeshStandardMaterial({color, roughness: 0.9, flatShading: true, envMap: ENV, envMapIntensity: 0.2}), radius * 0.03);
}
export function puffyCloud(seed, scale = 1, color = 0xffffff) {
  const g = new THREE.Group(), r = rng(seed);
  const mat = new THREE.MeshStandardMaterial({color, roughness: 1, envMap: ENV, envMapIntensity: 0.5, emissive: color, emissiveIntensity: 0.12});
  for (let i = 0; i < 7; i++) { const rad = 0.5 + r() * 0.6; const s = new THREE.Mesh(new THREE.SphereGeometry(rad, 24, 16), mat); s.position.set((i - 3) * 0.55 + (r() - 0.5) * 0.3, r() * 0.35 + (i % 2) * 0.2, (r() - 0.5) * 0.5); s.scale.y = 0.75; g.add(s); }
  g.scale.setScalar(scale); return g;
}
// soft cloud billboard (for fly-through transitions)
export function softCloudTex() {
  if (texCache.softc) return texCache.softc;
  return texCache.softc = canvasTex(256, 256, (g, w, h) => {
    const id = g.createImageData(w, h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const dx = x / w - .5, dy = y / h - .5, r = Math.sqrt(dx * dx + dy * dy) * 2; const n = fbm(x / 40, y / 40, 7, 5);
      const a = clamp((n * 1.3 - r * 0.9) * 1.6); const i = (y * w + x) * 4; id.data[i] = id.data[i + 1] = id.data[i + 2] = 255; id.data[i + 3] = a * 255; }
    g.putImageData(id, 0, 0);
  });
}
export function softCloud(size, opacity = 1, color = 0xffffff) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map: softCloudTex(), color, transparent: true, opacity, depthWrite: false, fog: false}));
  s.scale.setScalar(size); return s;
}
// light beam (fake volumetric)
export function beam(len, r0, r1, color = 0xa8c4ff, intensity = 0.35) {
  const geo = new THREE.CylinderGeometry(r0, r1, len, 32, 1, true); geo.translate(0, -len / 2, 0);
  const m = new THREE.ShaderMaterial({
    uniforms: {c: {value: new THREE.Color(color)}, k: {value: intensity}, time: {value: 0}},
    vertexShader: `varying vec3 vN; varying vec3 vV; varying float vY; varying vec3 vP; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.); vN=normalize(normalMatrix*normal); vV=normalize(-mv.xyz); vY=-position.y/${len.toFixed(2)}; vP=position; gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 c; uniform float k, time; varying vec3 vN; varying vec3 vV; varying float vY; varying vec3 vP;
      void main(){ float f=clamp(abs(dot(normalize(vN),normalize(vV))),0.,1.); f*=f; float fade=smoothstep(0.,.15,vY)*(1.-smoothstep(.55,1.,vY));
      float n=0.75+0.25*sin(vP.x*6.+time*.6)*sin(vP.z*5.-time*.4); gl_FragColor=vec4(c*f*fade*k*n,1.); }`,
    blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, side: THREE.DoubleSide,
  });
  const mesh = new THREE.Mesh(geo, m); mesh.userData.tick = t => m.uniforms.time.value = t; return mesh;
}
export function dust(n, box, seed = 3, color = 0xfff2d0, size = 0.02) {
  const r = rng(seed), pos = []; const base = [];
  for (let i = 0; i < n; i++) { const p = [(r() - .5) * box.x, (r() - .5) * box.y, (r() - .5) * box.z]; base.push(p, r() * 6.28); pos.push(...p); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  const pts = new THREE.Points(g, new THREE.PointsMaterial({color, size, map: glowTex(), transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending}));
  pts.userData.tick = t => { const a = g.attributes.position; for (let i = 0; i < n; i++) { const p = base[i * 2], ph = base[i * 2 + 1];
    a.setXYZ(i, p[0] + Math.sin(t * 0.3 + ph) * 0.15, ((p[1] + t * 0.05 + box.y / 2) % box.y) - box.y / 2, p[2] + Math.cos(t * 0.25 + ph) * 0.15); } a.needsUpdate = true; };
  return pts;
}
export function std(color, rough = 0.7, metal = 0, extra = {}) { return new THREE.MeshStandardMaterial({color, roughness: rough, metalness: metal, envMap: ENV, envMapIntensity: 0.4, ...extra}); }
export function box(w, h, d, mat, outline = 0.015) { return outlined(new THREE.BoxGeometry(w, h, d), mat, outline); }
export function sunLight(scene, {color = 0xfff0d8, intensity = 2.5, pos = [5, 8, 4], target = [0, 0, 0], size = 8, map = 2048, bias = -0.0005} = {}) {
  const d = new THREE.DirectionalLight(color, intensity); d.position.set(...pos); d.target.position.set(...target);
  d.castShadow = true; d.shadow.mapSize.set(map, map); Object.assign(d.shadow.camera, {left: -size, right: size, top: size, bottom: -size, near: 0.5, far: 80});
  d.shadow.bias = bias; d.shadow.normalBias = 0.02; d.shadow.radius = 3; scene.add(d, d.target); return d;
}
export function tickAll(obj, t) { obj.traverse(o => { if (o.userData && o.userData.tick) o.userData.tick(t); }); }
