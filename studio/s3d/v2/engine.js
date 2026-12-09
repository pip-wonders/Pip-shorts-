import * as THREE from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

export const W = 1080, H = 1920;
export const params = new URLSearchParams(location.search);
export const SCALE = parseFloat(params.get('scale') || '1');
const RW = Math.round(W * SCALE), RH = Math.round(H * SCALE);

export const canvas = document.getElementById('gl');
canvas.width = RW; canvas.height = RH;
export const renderer = new THREE.WebGLRenderer({canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'});
renderer.setPixelRatio(1);
renderer.setSize(RW, RH, false);
renderer.shadowMap.enabled = true;
renderer.localClippingEnabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;

const pmrem = new THREE.PMREMGenerator(renderer);
export const ENV = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ---- composer ----
const rt = new THREE.WebGLRenderTarget(RW, RH, {type: THREE.HalfFloatType, samples: 4});
export const composer = new EffectComposer(renderer, rt);
composer.renderToScreen = false;
const dummyScene = new THREE.Scene(), dummyCam = new THREE.PerspectiveCamera();
const renderPass = new RenderPass(dummyScene, dummyCam);
const gtao = new GTAOPass(dummyScene, dummyCam, RW, RH);
gtao.output = GTAOPass.OUTPUT.Default;
gtao.blendIntensity = 0.9;
gtao.updateGtaoMaterial({radius: 0.35, distanceExponent: 1.5, thickness: 1, scale: 1, samples: 12, distanceFallOff: 1});
gtao.updatePdMaterial({lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 16});
const bokeh = new BokehPass(dummyScene, dummyCam, {focus: 5, aperture: 0.002, maxblur: 0.006});
const bloom = new UnrealBloomPass(new THREE.Vector2(RW / 2, RH / 2), 0.35, 0.5, 0.86);
// subtle grade: vignette + warmth
const grade = new ShaderPass({
  uniforms: {tDiffuse: {value: null}, vig: {value: 0.28}, fade: {value: 0}, flash: {value: 0}, iris: {value: 2}, aspect: {value: W / H}},
  vertexShader: `varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float vig, fade, flash, iris, aspect; varying vec2 vUv;
  void main(){ vec4 c=texture2D(tDiffuse,vUv); vec2 p=vUv-.5; p.x*=aspect;
    float v=1.-vig*smoothstep(.25,.85,length(vUv-.5)*1.3); c.rgb*=v;
    c.rgb=mix(c.rgb,vec3(1.),flash); c.rgb*=1.-fade;
    float ir=smoothstep(iris, iris+0.012, length(p)); c.rgb*=1.-ir;
    gl_FragColor=c; }`,
});
const sanitizeShader = () => new ShaderPass({
  uniforms: {tDiffuse: {value: null}},
  vertexShader: `varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader: `uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c=texture2D(tDiffuse,vUv);
    if(any(isnan(c))||any(isinf(c))) c=vec4(0.,0.,0.,1.); gl_FragColor=clamp(c,0.,50.); }`,
});
const san1 = sanitizeShader(), san2 = sanitizeShader();
const output = new OutputPass();
composer.addPass(renderPass); composer.addPass(san1); composer.addPass(gtao); composer.addPass(san2); composer.addPass(bokeh); composer.addPass(bloom); composer.addPass(grade); composer.addPass(output);

// ---- motion blur accumulation ----
const accRT = new THREE.WebGLRenderTarget(RW, RH, {type: THREE.HalfFloatType});
const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const accMat = new THREE.ShaderMaterial({
  uniforms: {t: {value: null}, w: {value: 1}},
  vertexShader: `varying vec2 vUv; void main(){vUv=uv; gl_Position=vec4(position.xy,0.,1.);}`,
  fragmentShader: `uniform sampler2D t; uniform float w; varying vec2 vUv; void main(){ gl_FragColor=vec4(texture2D(t,vUv).rgb*w,1.); }`,
  blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false, transparent: true,
});
const showMat = new THREE.ShaderMaterial({
  uniforms: {t: {value: null}},
  vertexShader: `varying vec2 vUv; void main(){vUv=uv; gl_Position=vec4(position.xy,0.,1.);}`,
  fragmentShader: `uniform sampler2D t; varying vec2 vUv; void main(){ gl_FragColor=vec4(texture2D(t,vUv).rgb,1.); }`,
  depthTest: false, depthWrite: false,
});
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), accMat);
const quadScene = new THREE.Scene(); quadScene.add(quad);

export function setView(scene, cam, look) {
  if (window.DBG) look = Object.assign({}, look, window.DBG);
  renderPass.scene = scene; renderPass.camera = cam;
  gtao.scene = scene; gtao.camera = cam;
  if (gtao.setSceneClipBox) gtao.setSceneClipBox(null);
  bokeh.scene = scene; bokeh.camera = cam;
  const u = bokeh.uniforms;
  u.focus.value = look.focus ?? 5; u.aperture.value = look.aperture ?? 0.0;
  u.maxblur.value = look.maxblur ?? 0.006;
  u.nearClip.value = cam.near; u.farClip.value = cam.far; u.aspect.value = cam.aspect;
  bokeh.enabled = (look.aperture ?? 0) > 0;
  gtao.enabled = look.ao !== false;
  bloom.strength = look.bloom ?? 0.35; bloom.threshold = look.bloomThreshold ?? 0.86; bloom.radius = look.bloomRadius ?? 0.5;
  grade.uniforms.vig.value = look.vig ?? 0.28;
  grade.uniforms.fade.value = look.fade ?? 0;
  grade.uniforms.flash.value = look.flash ?? 0;
  grade.uniforms.iris.value = look.iris ?? 2;
  renderer.toneMappingExposure = look.exposure ?? 1.0;
}

// frame = function(subT) -> {scene, cam, look}
export function renderFrame(frameAt, t, dt, samples) {
  if (samples <= 1) {
    const f = frameAt(t); setView(f.scene, f.cam, f.look); composer.render();
    showMat.uniforms.t.value = composer.readBuffer.texture; quad.material = showMat;
    renderer.setRenderTarget(null); renderer.render(quadScene, quadCam); return;
  }
  renderer.setRenderTarget(accRT); renderer.setClearColor(0x000000, 1); renderer.clear();
  for (let s = 0; s < samples; s++) {
    const st = t + (s / samples - 0.5) * dt * 0.5; // 180-degree shutter
    const f = frameAt(st); setView(f.scene, f.cam, f.look); composer.render();
    accMat.uniforms.t.value = composer.readBuffer.texture; accMat.uniforms.w.value = 1 / samples; quad.material = accMat;
    renderer.setRenderTarget(accRT); renderer.autoClear = false; renderer.render(quadScene, quadCam); renderer.autoClear = true;
  }
  showMat.uniforms.t.value = accRT.texture; quad.material = showMat;
  renderer.setRenderTarget(null); renderer.render(quadScene, quadCam);
}

// ---- small helpers ----
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const sss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * t * (t * (t * 6 - 15) + 10); }; // smootherstep
export const easeInOutCubic = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
export const easeOutBack = (t, s = 1.70158) => 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2);
export const easeInBack = (t, s = 1.70158) => (s + 1) * t * t * t - s * t * t;
export const easeOutCubic = t => 1 - Math.pow(1 - t, 3);
export const easeInCubic = t => t * t * t;
export const easeInOutBack = (t, s = 1.4) => { const c = s * 1.525; return t < .5 ? (Math.pow(2 * t, 2) * ((c + 1) * 2 * t - c)) / 2 : (Math.pow(2 * t - 2, 2) * ((c + 1) * (t * 2 - 2) + c) + 2) / 2; };
export const EASE = {linear: t => t, io: t => sss(0, 1, t), out: easeOutCubic, in: easeInCubic, back: easeOutBack, anti: easeInOutBack, inback: easeInBack};
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export function rng(seed) { let s = seed % 2147483647; if (s <= 0) s += 2147483646; return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }

// interpolate keyed values: keys = [[t, value, ease?], ...]
export function track(keys, t) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (t <= keys[i][0]) {
      const [t0, v0] = keys[i - 1], [t1, v1, e] = keys[i];
      const k = (EASE[e || 'io'])((t - t0) / (t1 - t0));
      if (typeof v0 === 'number') return lerp(v0, v1, k);
      if (v0.isVector3) return v0.clone().lerp(v1, k);
      if (Array.isArray(v0)) return v0.map((a, j) => lerp(a, v1[j], k));
    }
  }
  return keys[keys.length - 1][1];
}
// smooth noise for handheld-free organic drift
export function noise1(x, seed = 0) {
  const i = Math.floor(x), f = x - i, h = n => { const s = Math.sin((n + seed * 57.3) * 127.1) * 43758.5453; return s - Math.floor(s); };
  const u = f * f * (3 - 2 * f); return lerp(h(i), h(i + 1), u) * 2 - 1;
}

// canvas textures
export function canvasTex(w, h, draw, {repeat = null, srgb = true} = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat[0], repeat[1]); }
  return t;
}
export function noiseCanvas(g, w, h, seed, base, spots, n = 900, rmin = 1, rmax = 6) {
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  const r = rng(seed);
  for (let i = 0; i < n; i++) { g.fillStyle = spots[i % spots.length]; g.globalAlpha = 0.08 + r() * 0.2;
    const x = r() * w, y = r() * h, s = rmin + r() * (rmax - rmin); g.beginPath(); g.ellipse(x, y, s * (1 + r()), s, r() * 3, 0, 7); g.fill(); }
  g.globalAlpha = 1;
}
