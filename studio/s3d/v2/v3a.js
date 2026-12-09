import * as THREE from 'three';
import {ENV, renderer, lerp, clamp, ss, sss, track, V, rng, canvasTex, noise1, EASE, noiseCanvas} from './engine.js';
import {makeChar, poseAt, P, pose, outlined, BLACK, OUTLINE} from './char.js';
import * as Wd from './world.js';
import {milkyWaySky} from './shots3.js';
import {spaceBase, redX, brackets, crosshair, dino, shotView} from './shots_alien.js';
import {newScene, newCam, aim, camPath, toScreen, callout, pill, bigNumber, fmt, ring} from './kit.js';

const W = 1080, H = 1920;
export function hud(ctx, a, lines = [], scanT = 0, lock = 0) {
  ctx.save(); ctx.globalAlpha = a;
  // scope vignette ring is from the iris; add UI
  ctx.strokeStyle = 'rgba(140,255,200,0.6)'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.arc(540, 960, 330, 0, 7); ctx.stroke();
  for (let i = 0; i < 36; i++) { const a2 = i / 36 * Math.PI * 2, r0 = i % 3 ? 340 : 325; ctx.beginPath(); ctx.moveTo(540 + Math.cos(a2) * r0, 960 + Math.sin(a2) * r0); ctx.lineTo(540 + Math.cos(a2) * 352, 960 + Math.sin(a2) * 352); ctx.stroke(); }
  ctx.beginPath(); ctx.moveTo(540, 960 - 300); ctx.lineTo(540, 960 - 40); ctx.moveTo(540, 960 + 40); ctx.lineTo(540, 960 + 300); ctx.moveTo(240, 960); ctx.lineTo(500, 960); ctx.moveTo(580, 960); ctx.lineTo(840, 960); ctx.stroke();
  const sy = 960 - 420 + ((scanT * 380) % 840); ctx.fillStyle = 'rgba(140,255,200,0.12)'; ctx.fillRect(110, sy, 860, 6);
  ctx.font = '30px Pop'; ctx.fillStyle = '#9affc8'; ctx.textAlign = 'left'; lines.forEach((l, i) => ctx.fillText(l, 300, 1420 + i * 40));
  if (lock > 0) { const r = lerp(260, 110, EASE.out(clamp(lock))); ctx.strokeStyle = lock >= 1 ? '#ff5a6a' : '#ffe15a'; ctx.lineWidth = 7; const L = 40;
    for (const [sx, sy2] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { ctx.beginPath(); ctx.moveTo(540 + sx * r, 960 + sy2 * (r - L)); ctx.lineTo(540 + sx * r, 960 + sy2 * r); ctx.lineTo(540 + sx * (r - L), 960 + sy2 * r); ctx.stroke(); }
    if (lock >= 1) { ctx.font = '40px Pop'; ctx.fillStyle = '#ff5a6a'; ctx.textAlign = 'center'; ctx.fillText('TARGET LOCKED', 540, 960 + 170); } }
  ctx.restore();
}
function screenMat(hue = 0.5) {
  return new THREE.ShaderMaterial({ uniforms: {time: {value: 0}, hue: {value: hue}},
    vertexShader: `varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float time, hue; varying vec2 v; vec3 hsv(float h,float s,float vv){ vec3 k=vec3(1.,2./3.,1./3.); vec3 p=abs(fract(vec3(h)+k)*6.-3.); return vv*mix(vec3(1.),clamp(p-1.,0.,1.),s); }
      void main(){ float bars=step(0.5,fract(v.y*14.+floor(v.x*6.)*0.37+time*0.4))*step(fract(v.x*6.),0.85); float g=sin(v.x*40.+time*3.)*0.5+0.5; float wave=smoothstep(0.02,0.0,abs(v.y-0.5-0.25*sin(v.x*12.+time*2.)));
        vec3 c=hsv(hue,0.6,0.25)+hsv(hue,0.7,0.9)*bars*0.35*(v.y<0.45?1.:0.)+hsv(hue+0.1,0.5,1.)*wave; gl_FragColor=vec4(c*1.6,1.); }` });
}
function holoMat(color = 0x6affff) {
  return new THREE.MeshBasicMaterial({color, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide});
}
const tickers = [];
function tickMats(scene, t) { scene.traverse(o => { if (o.material && o.material.uniforms && o.material.uniforms.time && !o.isPoints) o.material.uniforms.time.value = t; }); }

// =============================================================== 1. HOOK: targeting screen locks on Earth
export function shotHook() {
  const scene = newScene({bg: 0, env: 0.1}); const cam = newCam(30, 0.05, 3000); spaceBase(scene, {seed: 3});
  const earth = Wd.planet(1, {seed: 3, w: 2048, atmoS: 1.6}); scene.add(earth);
  const moon = Wd.planet(0.27, {seed: 17, ocean: [150, 150, 150], deep: [120, 120, 125], land: [190, 188, 180], land2: [160, 158, 150], snow: false, clouds: false, atmo: 0, atmoS: 0, w: 512}); moon.position.set(2.2, 0.6, -1.5); scene.add(moon);
  const sunL = new THREE.DirectionalLight(0xfff4e0, 2.8); sunL.position.set(-4, 2, 5); scene.add(sunL); scene.add(new THREE.AmbientLight(0x303050, 0.5));
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); earth.userData.spin(lt, 0.08);
    const k = EASE.out(clamp(lt / 1.3)); const d = lerp(40, 4.2, k);
    aim(cam, V(0.4, 0.3, 1).normalize().multiplyScalar(d).add(V(Math.sin(lt * 9) * 0.02 * (1 - k), 0, 0)), V(0, 0, 0), lerp(12, 34, k));
    const overlay = (ctx) => hud(ctx, 1, ['SCANNING SECTOR 7G…', lt > 1.0 ? 'SIGNAL: PLANET 3' : ''], lt, clamp((lt - 0.3) / 0.8) + (lt > 1.1 ? 1 : 0));
    return {look: {ao: false, aperture: 0, bloom: 0.6, bloomThreshold: 1.0, exposure: 1.05, vig: 0.6, iris: 0.5}, overlay}; }};
}

// =============================================================== 2. ECU alien eye at the eyepiece
export function shotEye() {
  const scene = newScene({bg: 0x05030e, env: 0.2}); const cam = newCam(34, 0.02, 200);
  const alien = makeChar({skinC: 0x8ae07a, shirt: 0x8a4ae0, alien: true, seed: 41}); alien.root.rotation.y = -0.3; scene.add(alien.root);
  const ep = outlined(new THREE.CylinderGeometry(0.09, 0.12, 0.5, 24), Wd.std(0xd9a640, 0.25, 0.9), 0.008); ep.rotation.x = Math.PI / 2; ep.position.set(-0.2, 1.93, 0.78); scene.add(ep);
  const glowE = Wd.glow(0x7affc0, 0.6, 0.8); glowE.position.set(-0.2, 1.93, 0.55); scene.add(glowE);
  const tube = outlined(new THREE.CylinderGeometry(0.55, 0.55, 6, 32), Wd.std(0xeae6f8, 0.3, 0.3), 0.03); tube.rotation.x = Math.PI / 2 - 0.3; tube.position.set(-0.2, 2.6, 4.1); scene.add(tube);
  for (let i = 0; i < 14; i++) { const l = Wd.glow([0xff6af0, 0x6affff, 0xb8ff6a][i % 3], 0.25 + Math.random() * 0.3, 0.8); l.position.set(-3 + i * 0.45, 0.6 + (i % 4) * 0.6, -3); scene.add(l); l.userData.ph = i; tickers.push(l); }
  const key = new THREE.SpotLight(0x7affc0, 6, 6, 0.6, 0.5); key.position.set(-0.2, 1.95, 0.9); key.target.position.set(-0.2, 1.9, 0); scene.add(key, key.target);
  scene.add(new THREE.HemisphereLight(0x8a6aff, 0x1a1030, 0.7)); const rim = new THREE.DirectionalLight(0xff8af0, 1.6); rim.position.set(-3, 3, -4); scene.add(rim);
  const PK = [[0, pose({headX: 0.12, headY: 0.25, mouth: 'flat', eyeX: 0.03})], [0.6, pose({headX: 0.12, headY: 0.25, mouth: 'smirk', eyeX: -0.02, browAng: 0.25})], [1.2, pose({headX: 0.1, headY: 0.3, mouth: 'smirk', eyeX: 0.03, browAng: 0.3})]];
  return {scene, cam, update(lt) { scene.traverse(o => { if (o.userData && o.userData.ph !== undefined && o.isSprite) o.material.opacity = 0.4 + 0.4 * Math.sin(lt * 5 + o.userData.ph * 2); });
    alien.apply(lt + 2, poseAt(PK, lt));
    const e = new THREE.Vector3(); alien.eyes[1].getWorldPosition(e);
    const k = EASE.out(clamp(lt / 0.35));
    aim(cam, e.clone().add(V(1.9 + (1 - k) * 2.5, 0.05, 2.3 - lt * 0.3)), e.clone().add(V(-0.3, -0.1, 0.15)), 34, (1 - k) * 0.6);
    return {look: {ao: false, focus: cam.position.distanceTo(e), aperture: 0.003, maxblur: 0.012, bloom: 0.6, bloomThreshold: 1.5, exposure: 1.1, vig: 0.45}}; }};
}

// =============================================================== 3. Moon walk
export function shotMoonWalk() {
  const scene = newScene({bg: 0, env: 0.15}); const cam = newCam(38, 0.05, 1500); spaceBase(scene, {seed: 11});
  const crater = (x, z) => { let h = 0; for (const [cx, cz, r] of [[6, -8, 4], [-9, -14, 6], [3, 9, 3], [-12, 4, 2.5], [14, 3, 5], [-18, -3, 4]]) { const d = Math.hypot(x - cx, z - cz) / r; h += d < 1 ? (d * d - 1) * r * 0.25 : (d < 1.35 ? Math.sin((d - 1) / 0.35 * Math.PI) * r * 0.08 : 0); } return h + 0.4 * (Wd.fbm(x * 0.08, z * 0.08, 7, 4) - 0.5); };
  const ter = Wd.terrain(260, 220, crater, (x, y, z) => { const n = Wd.fbm(x * 0.3, z * 0.3, 2, 3); const c = 0.46 + n * 0.25 + y * 0.03; return new THREE.Color(c, c, c * 1.03); }, {flat: false}); scene.add(ter);
  const rr = rng(4); for (let i = 0; i < 40; i++) { const x = (rr() - .5) * 50, z = (rr() - .5) * 40 - 5; if (Math.abs(z) < 1.5 && Math.abs(x) < 8) continue; const r = Wd.rock(0.12 + rr() * 0.7, 0x8a8a90, i + 10, 1, 0.6); r.position.set(x, crater(x, z), z); scene.add(r); }
  const earth = Wd.planet(9, {seed: 3, w: 2048, atmoS: 1.6}); earth.position.set(-20, 30, -80); scene.add(earth);
  // lander
  const lander = new THREE.Group(); { const goldT = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#e8b840'; g.fillRect(0, 0, w, h); const r = rng(5); for (let i = 0; i < 120; i++) { g.strokeStyle = `rgba(${r() < .5 ? '255,240,180' : '120,70,10'},0.4)`; g.beginPath(); const x = r() * w, y = r() * h; g.moveTo(x, y); g.lineTo(x + (r() - .5) * 40, y + (r() - .5) * 40); g.stroke(); } });
    const body = outlined(new THREE.CylinderGeometry(1.0, 1.0, 1.0, 8), new THREE.MeshStandardMaterial({map: goldT, roughness: 0.3, metalness: 0.9, envMap: ENV, envMapIntensity: 1.2}), 0.03); body.position.y = 1.6; lander.add(body);
    const top = outlined(new THREE.CylinderGeometry(0.7, 0.9, 0.9, 6), Wd.std(0xd8d8dc, 0.5, 0.3), 0.025); top.position.y = 2.55; lander.add(top);
    for (let i = 0; i < 4; i++) { const a = i / 4 * 6.28 + 0.4; const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.8), Wd.std(0xb8b8c0, 0.4, 0.7)); leg.position.set(Math.cos(a) * 1.1, 0.8, Math.sin(a) * 1.1); leg.rotation.set(Math.sin(a) * 0.45, 0, -Math.cos(a) * 0.45); lander.add(leg);
      const pad = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.06, 16), Wd.std(0xb8b8c0, 0.4, 0.7)); pad.position.set(Math.cos(a) * 1.5, 0.03, Math.sin(a) * 1.5); lander.add(pad); }
    lander.traverse(o => { if (o.isMesh) o.castShadow = true; }); }
  lander.position.set(-6.5, crater(-6.5, -4), -4); scene.add(lander);
  const rover = new THREE.Group(); { const b = Wd.box(1.6, 0.25, 1.0, Wd.std(0xc8c8cc, 0.4, 0.5), 0.02); b.position.y = 0.6; rover.add(b);
    for (const [x, z] of [[-0.6, 0.55], [0, 0.55], [0.6, 0.55], [-0.6, -0.55], [0, -0.55], [0.6, -0.55]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.14, 16), BLACK); w.rotation.x = Math.PI / 2; w.position.set(x, 0.24, z); rover.add(w); }
    const dish = new THREE.Mesh(new THREE.SphereGeometry(0.3, 16, 8, 0, 6.28, 0, 1.0), Wd.std(0xeeeeee, 0.4, 0.2, {side: THREE.DoubleSide})); dish.position.set(0.5, 1.2, 0); dish.rotation.z = -0.6; rover.add(dish);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.6), BLACK); pole.position.set(0.5, 0.95, 0); rover.add(pole); rover.traverse(o => { if (o.isMesh) o.castShadow = true; }); }
  rover.position.set(5.5, crater(5.5, -3), -3); rover.rotation.y = 0.6; scene.add(rover);
  const flag = new THREE.Group(); { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.8), Wd.std(0xdddddd, 0.3, 0.6)); p.position.y = 0.9; flag.add(p); const f = Wd.box(0.8, 0.48, 0.02, Wd.std(0x5b7cf0, 0.7), 0.01); f.position.set(0.41, 1.5, 0); flag.add(f); }
  flag.position.set(-3, crater(-3, -1.5), -1.5); scene.add(flag);
  const sun = Wd.sunLight(scene, {color: 0xffffff, intensity: 2.6, pos: [8, 6, 5], target: [0, 0, 0], size: 10}); scene.add(new THREE.AmbientLight(0x303050, 0.6));
  const es = new THREE.DirectionalLight(0x7aa8ff, 0.8); es.position.set(-20, 30, -80); scene.add(es);
  const pip = makeChar({seed: 21}); scene.add(pip.root);
  // footprints + dust
  const prints = [], puffs = [];
  for (let i = 0; i < 12; i++) { const fp = new THREE.Mesh(new THREE.CircleGeometry(0.09, 12), new THREE.MeshStandardMaterial({color: 0x404048, roughness: 1})); fp.rotation.x = -Math.PI / 2; fp.scale.y = 1.8; fp.visible = false; scene.add(fp); prints.push(fp); }
  for (let i = 0; i < 12; i++) { const s = Wd.softCloud(0.6, 0, 0xc8c8cc); scene.add(s); puffs.push(s); }
  const xAt = (lt) => -4.6 + 3.9 * EASE.out(clamp(lt / 1.0)) ;
  const PK = [[0, pose('happy', {headX: -0.2})], [0.9, pose('happy')], [1.0, pose({squash: 0.95, mouth: 'flat'}), 'io'], [1.2, pose('worried', {mouth: 'flat'}), 'io'], [1.32, pose('pointFwd', {squash: 0.96, mouth: 'open'}), 'back'], [2.6, pose('pointFwd', {mouth: 'smirk', rShF: 1.55})]];
  const step = 0.42;
  return {scene, cam, update(lt) { Wd.tickAll(scene, lt); earth.userData.spin(lt, 0.03);
    const x = xAt(lt); const walking = lt < 1.0; const ph = lt / step * Math.PI;
    const hop = walking ? Math.abs(Math.sin(ph)) * 0.22 : 0;
    pip.root.position.set(x, crater(x, 0) + hop, 0);
    pip.root.rotation.y = lt < 0.95 ? Math.PI / 2 : lerp(Math.PI / 2, 0.1, EASE.back(clamp((lt - 0.95) / 0.3)));
    const p = poseAt(PK, lt); p.walk = ph; p.walkAmt = walking ? 0.8 : 0; pip.apply(lt, p);
    for (let i = 0; i < prints.length; i++) { const px = -4.6 + i * 0.36; prints[i].position.set(px, crater(px, i % 2 ? 0.13 : -0.13) + 0.01, i % 2 ? 0.13 : -0.13); prints[i].visible = x > px + 0.15; }
    puffs.forEach((s, i) => { const t0 = i * step; const a = lt - t0; const px = xAt(t0); if (a < 0 || a > 0.9 || t0 > 1.0) { s.material.opacity = 0; return; } s.position.set(px - 0.1, crater(px, 0) + 0.1 + a * 0.25, 0.1); s.scale.setScalar(0.3 + a * 1.2); s.material.opacity = 0.5 * (1 - a / 0.9); });
    let pos, look;
    if (lt < 1.0) { pos = V(x + 0.6, crater(x, 0) + 1.3, 5.2); look = V(x + 0.3, crater(x, 0) + 1.3, 0); }
    else { const k = sss(1.0, 2.45, lt); const x0 = xAt(1.0); pos = V(lerp(x0 + 0.6, x0 + 0.25, k), crater(x0, 0) + lerp(1.3, 1.7, k), lerp(5.2, 3.0, k)); look = V(x0 + 0.1 * k, crater(x0, 0) + lerp(1.3, 1.65, k), 0); }
    aim(cam, pos, look, 38);
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position) , aperture: 0.0008, maxblur: 0.006, bloom: 0.5, bloomThreshold: 1.6, exposure: 1.0, vig: 0.38}}; }};
}

// =============================================================== alien megacity (shots 4, 5, 6)
export function alienCity() {
  const scene = newScene({bg: 0x2a0a40, env: 0.3, fog: new THREE.Fog(0x8a3aa0, 50, 320)});
  scene.add(Wd.gradientSky('#12052e', '#6a2a8a', '#ff9ac0', 900));
  const st = Wd.starPoints(1500, 880, 31, 2.0); st.material.uniforms.fade.value = 0.6; scene.add(st);
  for (const [x, y, z, s, sd, oc] of [[-160, 200, -500, 70, 41, [80, 220, 200]], [240, 120, -600, 36, 42, [255, 170, 90]]]) { const p = Wd.planet(s, {seed: sd, ocean: oc, deep: oc.map(v => v * 0.7), land: [240, 220, 250], land2: [200, 160, 230], outline: false, clouds: false, atmo: 0xffffff, atmoS: 0.5, w: 512}); p.position.set(x, y, z); scene.add(p); }
  const tileT = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#3a2a5a'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 32) for (let x = 0; x < w; x += 32) { g.fillStyle = ((x + y) / 32) % 2 ? '#43316a' : '#382858'; g.fillRect(x + 1, y + 1, 30, 30); } g.fillStyle = 'rgba(106,255,255,0.35)'; g.fillRect(0, 126, w, 4); }, {repeat: [60, 60]});
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.MeshStandardMaterial({map: tileT, roughness: 0.35, metalness: 0.3, envMap: ENV, envMapIntensity: 0.6})); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(600, 6), new THREE.MeshStandardMaterial({color: 0x1a1430, roughness: 0.25, metalness: 0.5, envMap: ENV, envMapIntensity: 0.8})); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.01, -4); scene.add(road);
  for (const z of [-7.05, -0.95]) { const strip = new THREE.Mesh(new THREE.PlaneGeometry(600, 0.12), new THREE.MeshBasicMaterial({color: 0x6affff})); strip.rotation.x = -Math.PI / 2; strip.position.set(0, 0.02, z); scene.add(strip); }
  const glowM = (c, i = 2.2) => new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: i, roughness: 0.3});
  const r = rng(77); const towers = [];
  const placeTower = (x, z, h, col) => { const g = new THREE.Group(); const rad = 1.4 + r() * 1.8;
    const body = outlined(new THREE.CylinderGeometry(rad * 0.7, rad, h, 8), Wd.std([0x3a2a6a, 0x2a3a6a, 0x4a2a5a][Math.floor(r() * 3)], 0.3, 0.6), 0.08); body.position.y = h / 2; g.add(body);
    const winT = canvasTex(64, 256, (c, w, hh) => { c.fillStyle = '#000'; c.fillRect(0, 0, w, hh); for (let y = 4; y < hh; y += 10) for (let x = 4; x < w; x += 10) if (r() < 0.45) { c.fillStyle = ['#6affff', '#ff9af0', '#ffe16a'][Math.floor(r() * 3)]; c.fillRect(x, y, 5, 6); } }, {repeat: [3, Math.ceil(h / 8)]});
    const wins = new THREE.Mesh(new THREE.CylinderGeometry(rad * 0.72, rad * 1.02, h * 0.92, 8, 1, true), new THREE.MeshBasicMaterial({map: winT, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false})); wins.position.y = h / 2; g.add(wins);
    for (let k = 1; k < 4; k++) { const rg = new THREE.Mesh(new THREE.TorusGeometry(rad * 0.95, 0.12, 8, 24), glowM(col)); rg.rotation.x = Math.PI / 2; rg.position.y = h * k / 4; g.add(rg); }
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.6, 16, 10), glowM(col)); tip.position.y = h + 0.6; g.add(tip); const tg = Wd.glow(col, 6, 0.7); tg.position.y = h + 0.6; g.add(tg);
    g.position.set(x, 0, z); scene.add(g); towers.push({g, h, x, z}); return g; };
  for (let i = 0; i < 26; i++) { const side = i % 2 ? -1 : 1; const x = -70 + (i >> 1) * 11 + r() * 4; const z = side > 0 ? -16 - r() * 30 : 10 + r() * 10; placeTower(x, z, 14 + r() * 45, [0x6affff, 0xff6af0, 0xb8ff6a][i % 3]); }
  for (let i = 0; i < 14; i++) { const a = r() * 6.28, d = 90 + r() * 120; placeTower(Math.cos(a) * d, Math.sin(a) * d - 40, 30 + r() * 70, [0x6affff, 0xff6af0, 0xb8ff6a][i % 3]); }
  // sky bridges
  for (let i = 0; i < 10; i++) { const a = towers[Math.floor(r() * 26)], b = towers[Math.floor(r() * 26)]; if (a === b) continue; const y = 8 + r() * Math.min(a.h, b.h) * 0.6; const p0 = V(a.x, y, a.z), p1 = V(b.x, y, b.z); const len = p0.distanceTo(p1); if (len > 30) continue;
    const br = new THREE.Mesh(new THREE.BoxGeometry(len, 0.4, 1.2), Wd.std(0x5a4a8a, 0.3, 0.5)); br.position.copy(p0).lerp(p1, 0.5); br.lookAt(p1); br.rotateY(Math.PI / 2); scene.add(br);
    const strip = new THREE.Mesh(new THREE.BoxGeometry(len, 0.08, 1.3), glowM(0x6affff, 1.5)); strip.position.copy(br.position).add(V(0, -0.22, 0)); strip.quaternion.copy(br.quaternion); scene.add(strip); }
  // domes
  for (const [x, z, s, c] of [[-22, -12, 6, 0x6affff], [26, -14, 8, 0xff6af0], [8, 16, 5, 0xb8ff6a]]) { const d = new THREE.Mesh(new THREE.SphereGeometry(s, 32, 16, 0, 6.28, 0, Math.PI / 2), new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: 0.35, transparent: true, opacity: 0.55, roughness: 0.1})); d.position.set(x, 0, z); scene.add(d); }
  // hover traffic (instanced)
  const NC = 160; const carG = new THREE.CapsuleGeometry(0.35, 1.0, 4, 8); carG.rotateZ(Math.PI / 2);
  const cars = new THREE.InstancedMesh(carG, Wd.std(0xd8d8f0, 0.2, 0.7), NC); const tails = new THREE.InstancedMesh(new THREE.SphereGeometry(0.22, 8, 6), new THREE.MeshBasicMaterial({color: 0xffffff}), NC);
  const lanes = []; for (let i = 0; i < NC; i++) { const lane = i % 8; lanes.push({y: 7 + (lane % 4) * 4.5, z: -10 - Math.floor(lane / 4) * 8 + (lane % 2) * 2, dir: lane % 2 ? 1 : -1, x0: r() * 300, sp: 14 + r() * 10, c: new THREE.Color([0x6affff, 0xff6af0, 0xffe16a][i % 3])}); tails.setColorAt(i, lanes[i].c); }
  scene.add(cars, tails);
  // ground traffic
  const NG = 10; const gcars = []; for (let i = 0; i < NG; i++) { const c = new THREE.Group(); const b = outlined(new THREE.CapsuleGeometry(0.5, 1.6, 6, 12), Wd.std([0xe24a8a, 0x4ae0d0, 0xe0d04a][i % 3], 0.25, 0.5), 0.02); b.rotation.z = Math.PI / 2; b.position.y = 0.9; c.add(b);
    const under = Wd.glow(0x6affff, 2.0, 0.7); under.position.y = 0.3; c.add(under); c.userData = {x0: i * 30, dir: i % 2 ? 1 : -1, z: i % 2 ? -5.5 : -2.5, sp: 10 + (i % 3) * 3}; scene.add(c); gcars.push(c); }
  // hologram billboards
  const holoTex = (txt, sub) => canvasTex(512, 256, (g, w, h) => { g.fillStyle = 'rgba(0,30,40,0.5)'; g.fillRect(0, 0, w, h); g.strokeStyle = '#6affff'; g.lineWidth = 8; g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = '#9affff'; g.font = '64px Pop'; g.textAlign = 'center'; g.fillText(txt, w / 2, 120); g.font = '36px Pop'; g.fillStyle = '#ff9af0'; g.fillText(sub, w / 2, 190); for (let y = 0; y < h; y += 6) { g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, y, w, 2); } });
  const bills = [];
  for (const [x, y, z, ry, t1, t2, s] of [[4, 6.5, -8.2, 0, '70,000,000', 'LIGHT-YEARS FROM EARTH', 1.0], [-14, 9, -14, 0.2, '⌬ ZORB-COLA ⌬', 'NOW 4D', 0.8], [20, 11, -16, -0.3, 'TELESCOPE', 'TOURS TODAY', 0.9], [-30, 14, 8, 2.8, '◈◈◈', 'VISIT PLANET 3', 1.0]]) {
    const b = new THREE.Mesh(new THREE.PlaneGeometry(8 * s, 4 * s), new THREE.MeshBasicMaterial({map: holoTex(t1, t2), transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide})); b.position.set(x, y, z); b.rotation.y = ry; scene.add(b); bills.push(b);
    const pr = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.3, y - 2, 8), Wd.std(0x3a2a5a, 0.4, 0.6)); pr.position.set(x, (y - 2) / 2, z - 0.3); scene.add(pr); }
  // street lamps, alien plants
  for (let x = -40; x <= 40; x += 8) for (const z of [-0.2, -7.8]) { const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 3.4), Wd.std(0x3a2a5a, 0.4, 0.6)); pole.position.set(x, 1.7, z); scene.add(pole);
    const orb = new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 8), glowM(0xffe16a, 3)); orb.position.set(x, 3.5, z); scene.add(orb); const og = Wd.glow(0xffd06a, 2.2, 0.6); og.position.copy(orb.position); scene.add(og); }
  const plants = []; for (let i = 0; i < 18; i++) { const g = new THREE.Group(); const n = 4 + Math.floor(r() * 3); for (let k = 0; k < n; k++) { const c = outlined(new THREE.ConeGeometry(0.6 - k * 0.1, 0.8, 8), Wd.std([0xff7ac0, 0x7affd0, 0xb08aff][i % 3], 0.6), 0.02); c.position.y = 0.5 + k * 0.5; c.rotation.y = k; g.add(c); }
    const x = -36 + i * 4.3 + r(), z = i % 2 ? 1.6 : -9.6; g.position.set(x, 0, z); scene.add(g); plants.push(g); }
  // pedestrians
  const peds = []; const cols = [0x8a4ae0, 0xe04a8a, 0x4ae0a0, 0xe0a04a, 0x4a8ae0, 0xd04ae0, 0x4ad0e0];
  for (let i = 0; i < 9; i++) { const a = makeChar({skinC: [0x8ae07a, 0x7ad0e0, 0xe0a07a][i % 3], shirt: cols[i % cols.length], alien: true, seed: 60 + i}); a.root.scale.setScalar(0.85 + (i % 3) * 0.1); scene.add(a.root); peds.push({a, x0: -14 + i * 4, z: i % 2 ? 0.9 : -9.0, dir: i % 2 ? -1 : 1, sp: 0.9 + (i % 4) * 0.2}); }
  const sun = Wd.sunLight(scene, {color: 0xffd0f0, intensity: 2.2, pos: [-8, 12, 7], target: [0, 1, -3], size: 14}); scene.add(new THREE.HemisphereLight(0xd8a0ff, 0x2a2a5a, 0.8));
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(1, 1, 1);
  const tick = (t) => { Wd.tickAll(scene, t);
    for (let i = 0; i < NC; i++) { const L = lanes[i]; let x = ((L.x0 + L.dir * L.sp * t) % 300 + 300) % 300 - 150; q.setFromAxisAngle(V(0, 1, 0), L.dir > 0 ? 0 : Math.PI); m4.compose(V(x, L.y + Math.sin(t * 2 + i) * 0.1, L.z), q, sc); cars.setMatrixAt(i, m4); m4.compose(V(x - L.dir * 0.9, L.y, L.z), q, sc); tails.setMatrixAt(i, m4); }
    cars.instanceMatrix.needsUpdate = true; tails.instanceMatrix.needsUpdate = true;
    gcars.forEach(c => { const u = c.userData; const x = ((u.x0 + u.dir * u.sp * t) % 160 + 160) % 160 - 80; c.position.set(x, 0.25 + Math.sin(t * 3 + u.x0) * 0.06, u.z); c.rotation.y = u.dir > 0 ? 0 : Math.PI; });
    bills.forEach((b, i) => { b.material.opacity = 0.75 + 0.2 * Math.sin(t * 7 + i) * (Math.sin(t * 13 + i * 3) > 0.9 ? 1 : 0.2); });
    peds.forEach((p, i) => { const x = p.x0 + p.dir * p.sp * t; p.a.root.position.set(x, 0, p.z); p.a.root.rotation.y = p.dir > 0 ? Math.PI / 2 : -Math.PI / 2; p.a.apply(t + i, Object.assign(poseAt([[0, pose(i % 3 === 0 ? 'happy' : 'idle')]], 0), {walk: t * 6 * p.sp + i, walkAmt: 0.9})); });
    plants.forEach((g, i) => g.rotation.z = Math.sin(t * 1.2 + i) * 0.04);
  };
  return {scene, tick, peds};
}
export function shotCityReveal() {
  const C = alienCity(); const {scene} = C; const cam = newCam(48, 0.05, 2000);
  const pip = makeChar({seed: 22}); scene.add(pip.root);
  const puffs = []; const r = rng(3); for (let i = 0; i < 20; i++) { const s = Wd.softCloud(14 + r() * 10, 0.8, 0xffd8f0); s.position.set((r() - .5) * 30, 40 + r() * 30, 20 + (r() - .5) * 20); scene.add(s); puffs.push(s); }
  return {scene, cam, update(lt) { C.tick(lt + 2);
    const x = 2 - lt * 1.0; pip.root.position.set(x, 0, -1.6); pip.root.rotation.y = -Math.PI / 2 + 0.4; pip.apply(lt, Object.assign(poseAt([[0, pose('happy', {headX: -0.3, headY: 0.4})]], 0), {walk: lt * 6.5, walkAmt: 0.9}));
    const k = sss(0, 1.95, lt);
    aim(cam, V(lerp(18, 6, k), lerp(80, 3.5, Math.pow(k, 0.8)), lerp(60, 9, k)), V(lerp(-6, x - 1, k), lerp(0, 3.2, k), lerp(-30, -2, k)), lerp(55, 44, k), (1 - k) * 0.25);
    return {look: {ao: false, aperture: 0, bloom: 0.75, bloomThreshold: 1.3, bloomRadius: 0.6, exposure: 1.0, vig: 0.35, flash: 0.7 * (1 - ss(0, 0.25, lt))}}; }};
}
export function shotStreetWalk() {
  const C = alienCity(); const {scene} = C; const cam = newCam(42, 0.05, 2000);
  const pip = makeChar({seed: 22}); scene.add(pip.root);
  const PK = [[0, pose('happy', {headY: 0.5, headX: -0.3})], [0.9, pose('happy', {headY: 0.4, headX: -0.35})], [1.15, pose('happy', {squash: 0.95}), 'io'], [1.45, pose('imagine', {squash: 1.03}), 'back'], [2.2, pose('imagine', {headX: -0.2})]];
  return {scene, cam, update(lt) { C.tick(lt + 4);
    const x = 0.05 - lt * 1.0 * (1 - ss(1.2, 1.6, lt) * 0.85); pip.root.position.set(x, 0, -1.6);
    pip.root.rotation.y = lerp(-Math.PI / 2 + 0.35, 0.25, sss(1.1, 1.5, lt));
    const p = poseAt(PK, lt); p.walk = lt * 6.5; p.walkAmt = 0.9 * (1 - ss(1.2, 1.5, lt)); pip.apply(lt, p);
    aim(cam, V(x - 3.4 + lt * 0.3, 1.5 + lt * 0.15, 3.8 + lt * 0.4), V(x - 0.2, 2.1 + lt * 0.4, -2.2), 44);
    const overlay = (ctx) => { const a = ss(0.25, 0.5, lt); pill(ctx, '70,000,000 LIGHT-YEARS AWAY', 540, 1480, {size: 48, a, bg: '#ffe15a', scale: 0.85 + 0.15 * EASE.back(clamp((lt - 0.25) / 0.3))}); };
    return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position), aperture: 0.0012, maxblur: 0.008, bloom: 0.75, bloomThreshold: 1.3, bloomRadius: 0.6, exposure: 1.0, vig: 0.35}, overlay}; }};
}
export function shotCompare() {
  const C = alienCity(); const {scene} = C; const cam = newCam(40, 0.05, 2000);
  C.peds.forEach(p => p.z = (p.z > 0 ? 7.5 : -11));
  const pip = makeChar({seed: 22}); pip.root.position.set(-0.9, 0, 0.4); pip.root.rotation.y = 0.9; scene.add(pip.root);
  const alien = makeChar({skinC: 0x8ae07a, shirt: 0x8a4ae0, alien: true, seed: 33}); alien.root.position.set(0.9, 0, 0.0); alien.root.rotation.y = -0.9; scene.add(alien.root);
  const phone = new THREE.Group(); { const b = outlined(new THREE.BoxGeometry(0.16, 0.3, 0.025), Wd.std(0x1a1a22, 0.3, 0.4), 0.006); phone.add(b); const s = new THREE.Mesh(new THREE.PlaneGeometry(0.13, 0.26), new THREE.MeshBasicMaterial({color: 0x6ab0ff})); s.position.z = 0.014; phone.add(s); }
  phone.position.set(0, -0.05, 0.09); phone.rotation.x = -0.3; pip.arms[1].hand.add(phone);
  const holo = new THREE.Group(); { const disc = Wd.galaxy(3.2, 3, {arm: [120, 255, 255], arms: 3}); disc.rotation.x = -Math.PI / 2 + 0.3; holo.add(disc);
    for (let i = 0; i < 4; i++) { const rg = new THREE.Mesh(new THREE.TorusGeometry(0.9 + i * 0.45, 0.025, 6, 64), holoMat(i % 2 ? 0x6affff : 0xff9af0)); rg.rotation.x = Math.PI / 2 + i * 0.25; holo.add(rg); }
    for (let i = 0; i < 6; i++) { const pn = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.5), new THREE.MeshBasicMaterial({map: canvasTex(128, 80, (g, w, h) => { g.fillStyle = 'rgba(0,60,80,0.6)'; g.fillRect(0, 0, w, h); g.strokeStyle = '#6affff'; g.lineWidth = 4; g.strokeRect(2, 2, w - 4, h - 4); g.fillStyle = '#9affff'; for (let k = 0; k < 6; k++) g.fillRect(10, 12 + k * 10, 20 + Math.random() * 90, 4); }), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide}));
      const a = i / 6 * 6.28; pn.position.set(Math.cos(a) * 2.2, 0.6 + (i % 2) * 0.5, Math.sin(a) * 2.2); pn.lookAt(0, 0.8, 0); holo.add(pn); }
    const hg = Wd.glow(0x6affff, 4, 0.5); holo.add(hg); }
  holo.position.set(0.9, 3.1, 0); holo.scale.setScalar(0.001); scene.add(holo);
  const beamUp = Wd.beam(1.6, 0.05, 0.5, 0x6affff, 0.6); beamUp.position.set(0.75, 2.9, 0.1); beamUp.rotation.x = Math.PI; scene.add(beamUp);
  const PKp = [[0, pose('happy')], [0.15, pose('happy', {squash: 0.95}), 'io'], [0.45, pose('happy', {rShF: 1.5, rShR: 0.1, rEl: 1.2, mouth: 'open', spineX: -0.08, squash: 1.03, browUp: 0.05}), 'back'], [1.4, pose('happy', {rShF: 1.5, rShR: 0.1, rEl: 1.2, mouth: 'open', headX: -0.1})],
    [1.55, pose('shock', {rShF: 1.2, rShR: 0.1, rEl: 1.2, headX: -0.45, lShR: 0.4, lEl: 0.3}), 'back'], [1.85, pose('worried', {rShF: 0.3, rEl: 0.8, headX: -0.25, spineX: 0.15, squash: 0.94, lShR: 0.1}), 'io'], [2.3, pose('worried', {rShF: 0.2, rEl: 0.6, headX: -0.15, spineX: 0.18, squash: 0.94, mouth: 'frown'})]];
  const PKa = [[0, pose('hips', {mouth: 'smirk'})], [0.7, pose('hips', {mouth: 'smirk', browAng: 0.2})], [0.85, pose({lShR: 0.5, lEl: 1.8, rShR: 0.55, rEl: 1.9, rShF: -0.2, mouth: 'smirk', squash: 0.96}), 'io'], [1.1, pose({lShR: 0.5, lEl: 1.8, rShF: 1.8, rShR: 0.3, rEl: 0.6, mouth: 'smirk', spineX: -0.1}), 'back'], [2.3, pose({lShR: 0.5, lEl: 1.8, rShF: 1.9, rShR: 0.3, rEl: 0.6, mouth: 'smirk', spineX: -0.1})]];
  return {scene, cam, update(lt) { C.tick(lt + 8);
    pip.apply(lt, poseAt(PKp, lt)); alien.apply(lt, poseAt(PKa, lt));
    const hk = EASE.back(clamp((lt - 1.1) / 0.45)); holo.scale.setScalar(Math.max(0.001, hk)); holo.rotation.y = lt * 0.8; beamUp.visible = lt > 1.05; beamUp.scale.y = clamp((lt - 1.05) / 0.2);
    let pos, look, fov;
    if (lt < 1.75) { const k = sss(0, 1.75, lt); pos = V(lerp(0.2, 0.1, k), lerp(0.7, 0.55, k), lerp(5.2, 5.6, k)); look = V(0, lerp(1.7, 2.6, sss(0.9, 1.6, lt)), 0); fov = lerp(44, 52, sss(0.9, 1.6, lt)); }
    else { const k = sss(1.75, 2.3, lt); pos = V(lerp(0.1, -1.4, k), lerp(0.55, 1.5, k), lerp(5.6, 4.4, k)); look = V(lerp(0, -0.3, k), lerp(2.6, 2.5, k), 0.2); fov = lerp(52, 44, k); }
    aim(cam, pos, look, fov);
    return {look: {ao: false, focus: cam.position.distanceTo(V(-0.9, 1.8, 0.4)), aperture: lt > 1.75 ? 0.0015 : 0, maxblur: 0.008, bloom: 0.85, bloomThreshold: 1.2, bloomRadius: 0.6, exposure: 1.0, vig: 0.35}}; }};
}

// =============================================================== observatory (alien) + live monitor
export function observatory({human = false} = {}) {
  const scene = newScene({bg: 0x05030e, env: 0.2});
  scene.add(milkyWaySky(500)); const st = Wd.starPoints(2000, 480, 81, 2.2); scene.add(st);
  const R = 9;
  const shellM = new THREE.MeshStandardMaterial({color: human ? 0xd8d8e0 : 0x4a3a7a, roughness: 0.5, metalness: 0.4, side: THREE.DoubleSide, envMap: ENV, envMapIntensity: 0.4});
  const slitW = 0.55;
  const dome = new THREE.Mesh(new THREE.SphereGeometry(R, 64, 24, 1.5 * Math.PI + slitW / 2, 2 * Math.PI - slitW, 0, Math.PI / 2), shellM); dome.position.y = 3; scene.add(dome);
  const ribM = Wd.std(human ? 0x9a9aa4 : 0x2a1a4a, 0.4, 0.6);
  for (let i = 0; i < 16; i++) { const rb = new THREE.Mesh(new THREE.TorusGeometry(R - 0.05, 0.08, 6, 32, Math.PI / 2), ribM); rb.rotation.set(0, i / 16 * Math.PI * 2, Math.PI / 2); rb.position.y = 3; scene.add(rb); }
  const shPiv = new THREE.Group(); shPiv.position.y = 3; scene.add(shPiv);
  const shutter = new THREE.Mesh(new THREE.SphereGeometry(R - 0.1, 16, 24, 1.5 * Math.PI - slitW / 2 - 0.02, slitW + 0.04, 0, Math.PI / 2), new THREE.MeshStandardMaterial({color: human ? 0xc8c8d0 : 0x5a4a8a, roughness: 0.4, metalness: 0.5, side: THREE.DoubleSide})); shPiv.add(shutter);
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 3, 64, 1, true), new THREE.MeshStandardMaterial({color: human ? 0xb8b8c0 : 0x3a2a5a, roughness: 0.6, side: THREE.DoubleSide})); wall.position.y = 1.5; scene.add(wall);
  const led = new THREE.Mesh(new THREE.TorusGeometry(R - 0.1, 0.06, 6, 96), new THREE.MeshStandardMaterial({color: human ? 0xffc070 : 0x6affff, emissive: human ? 0xffa040 : 0x6affff, emissiveIntensity: 2})); led.rotation.x = Math.PI / 2; led.position.y = 3; scene.add(led);
  const floorT = canvasTex(256, 256, (g, w, h) => { g.fillStyle = human ? '#5a5a62' : '#2a2440'; g.fillRect(0, 0, w, h); g.strokeStyle = human ? '#6a6a74' : '#3a3460'; g.lineWidth = 3; for (let i = 0; i < w; i += 16) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } }, {repeat: [8, 8]});
  const floor = new THREE.Mesh(new THREE.CircleGeometry(R, 64), new THREE.MeshStandardMaterial({map: floorT, roughness: 0.5, metalness: 0.5, envMap: ENV, envMapIntensity: 0.5})); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  // telescope
  const az = new THREE.Group(); az.position.set(0, 0, -1.5); scene.add(az);
  const pier = outlined(new THREE.CylinderGeometry(0.9, 1.3, 2.6, 24), Wd.std(human ? 0x8a8a94 : 0x5a4a8a, 0.4, 0.6), 0.04); pier.position.y = 1.3; az.add(pier);
  const fork = outlined(new THREE.BoxGeometry(0.4, 2.2, 3.0), Wd.std(human ? 0x6a6a74 : 0x6a5a9a, 0.35, 0.6), 0.03); fork.position.y = 3.2; az.add(fork);
  const tilt = new THREE.Group(); tilt.position.y = 3.6; az.add(tilt);
  const tube = outlined(new THREE.CylinderGeometry(1.0, 0.85, 8, 40), Wd.std(human ? 0xf2f2f6 : 0xeae6f8, 0.3, 0.3), 0.05); tube.rotation.x = Math.PI / 2; tube.position.z = -2; tilt.add(tube);
  for (const z of [-5.6, -2, 1.6]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(1.06, 1.06, 0.3, 40), Wd.std(0xe0b040, 0.25, 0.9)); b.rotation.x = Math.PI / 2; b.position.z = z; tilt.add(b); }
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.98, 40), new THREE.MeshStandardMaterial({color: 0x2a6aff, emissive: 0x2a8aff, emissiveIntensity: 1.2, roughness: 0.05, metalness: 0.4})); lens.position.z = -6.02; lens.rotation.y = Math.PI; tilt.add(lens);
  const eyepiece = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.13, 0.5, 20), Wd.std(0xd9a640, 0.25, 0.9)); eyepiece.position.set(0.8, 0, 1.6); eyepiece.rotation.z = Math.PI / 2; tilt.add(eyepiece);
  az.traverse(o => { if (o.isMesh && o.material !== OUTLINE) o.castShadow = true; });
  // consoles + lever + monitor
  const consoles = []; for (let i = 0; i < 3; i++) { const g = new THREE.Group(); const b = Wd.box(1.6, 1.0, 0.8, Wd.std(human ? 0x4a4a54 : 0x3a2a6a, 0.4, 0.5), 0.02); b.position.y = 0.5; g.add(b);
    const sc = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.6), screenMat(human ? 0.1 : 0.45 + i * 0.1)); sc.position.set(0, 1.25, -0.1); sc.rotation.x = -0.35; g.add(sc);
    for (let k = 0; k < 6; k++) { const bt = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.04, 10), new THREE.MeshStandardMaterial({color: [0xff4a6a, 0x6aff9a, 0xffe16a][k % 3], emissive: [0xff4a6a, 0x6aff9a, 0xffe16a][k % 3], emissiveIntensity: 1.5})); bt.position.set(-0.6 + k * 0.24, 1.02, 0.2); g.add(bt); bt.userData.blink = k; }
    const a = -0.5 + i * 0.5; g.position.set(Math.sin(a) * 6.5, 0, Math.cos(a) * 6.5 - 1); g.lookAt(0, 0, -1.5); scene.add(g); consoles.push(g); }
  const lever = new THREE.Group(); lever.position.set(1.6, 1.0, 1.6); scene.add(lever);
  const lbase = Wd.box(0.4, 1.0, 0.4, Wd.std(0x3a3a44, 0.4, 0.6), 0.01); lbase.position.y = -0.5; lever.add(lbase);
  const larm = new THREE.Group(); lever.add(larm); const lstick = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.7), Wd.std(0xc8c8d0, 0.3, 0.8)); lstick.position.y = 0.35; larm.add(lstick);
  const lknob = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 8), new THREE.MeshStandardMaterial({color: 0xff3a4a, emissive: 0xff2a3a, emissiveIntensity: 0.8})); lknob.position.y = 0.72; larm.add(lknob);
  const rt = new THREE.WebGLRenderTarget(768, 432, {samples: 2}); rt.texture.colorSpace = THREE.SRGBColorSpace;
  const monFrame = Wd.box(4.6, 2.8, 0.2, Wd.std(0x1a1a22, 0.3, 0.6), 0.03); monFrame.position.set(4.2, 3.0, 2.2); monFrame.lookAt(0, 3, 3.5); scene.add(monFrame);
  const staticM = new THREE.ShaderMaterial({uniforms: {time: {value: 0}}, vertexShader: `varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float time; varying vec2 v; float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233))+time*91.)*43758.5); } void main(){ float n=h(floor(v*vec2(160.,90.))); float band=step(0.9,fract(v.y*3.+time*2.)); gl_FragColor=vec4(vec3(n*0.8+band*0.2),1.); }`});
  const feedM = new THREE.MeshBasicMaterial({map: rt.texture, toneMapped: false});
  const mon = new THREE.Mesh(new THREE.PlaneGeometry(4.3, 2.5), feedM); mon.position.copy(monFrame.position); mon.quaternion.copy(monFrame.quaternion); mon.translateZ(0.11); scene.add(mon);
  const monGlow = new THREE.PointLight(human ? 0xffd8a0 : 0x9adfff, 3, 8, 1.5); monGlow.position.copy(mon.position).add(V(-1, 0, 0.5)); scene.add(monGlow);
  // lights
  const slitBeam = Wd.beam(9, 0.6, 1.6, human ? 0xbfd0ff : 0xb8a8ff, 0.25); slitBeam.position.set(0, 11.5, -6.5); slitBeam.rotation.x = 0.55; scene.add(slitBeam);
  scene.add(new THREE.HemisphereLight(human ? 0x8a9ab0 : 0x8a6aff, 0x1a1030, 0.8));
  const key = new THREE.SpotLight(human ? 0xfff0e0 : 0xd8c0ff, human ? 14 : 40, 20, 0.6, 0.6, 1.2); key.position.set(3, 9, 5); key.target.position.set(0, 1, 0); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); scene.add(key, key.target);
  const rimL = new THREE.PointLight(human ? 0x8ab0ff : 0xff6af0, 6, 14, 1.4); rimL.position.set(-4, 4, -3); scene.add(rimL);
  const dust = Wd.dust(300, V(10, 6, 10), 6, 0xe0d8ff, 0.03); dust.position.y = 3; scene.add(dust);
  const pip = makeChar({seed: 26}); scene.add(pip.root);
  const alien = human ? null : makeChar({skinC: 0x8ae07a, shirt: 0x8a4ae0, alien: true, seed: 33}); if (alien) scene.add(alien.root);
  let feed = null;
  const O = {scene, pip, alien, az, tilt, shPiv, larm, mon, feedM, staticM, rt, lever, consoles, slitBeam, lens};
  O.setFeed = (f) => { feed = f; if (f) { f.cam.aspect = 16 / 9; f.cam.updateProjectionMatrix(); } };
  O.tick = (t, feedT, useStatic = false) => {
    Wd.tickAll(scene, t); tickMats(scene, t); staticM.uniforms.time.value = t;
    consoles.forEach(g => g.traverse(o => { if (o.userData.blink !== undefined) o.material.emissiveIntensity = (Math.sin(t * 6 + o.userData.blink * 2) > 0 ? 2 : 0.3); }));
    if (useStatic || !feed) { mon.material = staticM; }
    else { mon.material = feedM; const res = feed.update(feedT, 0); feed.cam.aspect = 16 / 9; feed.cam.updateProjectionMatrix(); const prev = renderer.getRenderTarget(); renderer.setRenderTarget(rt); renderer.render(feed.scene, feed.cam); renderer.setRenderTarget(prev); }
  };
  return O;
}
export function shotObservatory() {
  const O = observatory(); const {scene, pip, alien, az, tilt, shPiv, larm} = O; const cam = newCam(44, 0.05, 1000);
  pip.root.position.set(3.4, 0, 1.4); pip.root.rotation.y = -1.6; alien.root.position.set(1.6, 0, 1.9); alien.root.rotation.y = -2.4;
  const PKa = [[0, pose({rShF: 1.3, rShR: 0.2, rEl: 0.5, mouth: 'smirk'})], [0.15, pose({rShF: 1.6, rShR: 0.2, rEl: 0.3, mouth: 'smirk', spineX: -0.1})], [0.45, pose({rShF: 0.7, rShR: 0.2, rEl: 0.8, mouth: 'open', spineX: 0.15, squash: 0.95}), 'back'], [2.9, pose({rShF: 0.7, rShR: 0.2, rEl: 0.8, mouth: 'open', headX: -0.6})]];
  const PKp = [[0, pose('curious', {headX: -0.3})], [0.8, pose('shock', {headX: -0.6, lShR: 0.6, rShR: 0.6, lEl: 0.3, rEl: 0.3}), 'back'], [2.9, pose('shock', {headX: -0.7, lShR: 0.6, rShR: 0.6})]];
  return {scene, cam, update(lt) { O.tick(lt, 0, true);
    larm.rotation.x = lerp(-0.6, 0.7, EASE.back(clamp((lt - 0.15) / 0.3)));
    shPiv.rotation.x = lerp(0, 1.3, sss(0.4, 1.6, lt)); O.slitBeam.material.uniforms.k.value = 0.25 * ss(0.8, 1.6, lt);
    az.rotation.y = lerp(0.6, 0, sss(0.7, 1.9, lt)); tilt.rotation.x = lerp(0, 0.75, sss(1.0, 2.4, lt));
    alien.apply(lt, poseAt(PKa, lt)); pip.apply(lt, poseAt(PKp, lt));
    const lensW = new THREE.Vector3(); O.lens.getWorldPosition(lensW);
    let pos, look, fov;
    if (lt < 1.0) { const k = sss(0, 1.0, lt); pos = V(lerp(6.6, 6.2, k), lerp(1.4, 1.6, k), lerp(6.6, 6.0, k)); look = V(1.2, 1.8, 0.6); fov = 48; }
    else { const k = sss(1.0, 2.6, lt); pos = V(lerp(6.2, 0.6, k), lerp(1.3, 2.6, k), lerp(5.0, 2.0, k)); look = V(0, 3.6, -1.5).lerp(lensW.clone().add(V(0, 6, -4)), k); fov = lerp(44, 56, k); }
    aim(cam, pos, look, fov);
    const iris = lt > 2.5 ? lerp(2, 0.5, sss(2.5, 2.9, lt)) : 2;
    return {look: {ao: false, focus: 5, aperture: 0, bloom: 0.8, bloomThreshold: 1.2, bloomRadius: 0.6, exposure: 1.1, vig: 0.4, iris}}; }};
}
// reaction shots inside the observatory, monitor shows the live feed
export function shotObsReact(kind) {
  return () => {
    const O = observatory(); const {scene, pip, alien, az, tilt, shPiv} = O; const cam = newCam(38, 0.05, 1000);
    shPiv.rotation.x = 1.3; az.rotation.y = 0; tilt.rotation.x = 0.75; O.slitBeam.material.uniforms.k.value = 0.25;
    pip.root.position.set(1.4, 0, 3.9); pip.root.rotation.y = 2.4; alien.root.position.set(3.6, 0, 3.6); alien.root.rotation.y = 2.2;
    const feedKind = kind === 'no' ? 'city' : kind === 'five' ? 'jungle' : 'jungle';
    O.setFeed(shotView(feedKind)());
    const PK = {
      no: [[0, pose('worried', {mouth: 'frown'})], [0.6, pose('worried', {mouth: 'frown'})]],
      grab: [[0, pose('worried')], [0.25, pose('worried', {squash: 0.94}), 'io'], [0.55, pose('grab', {squash: 1.03}), 'back'], [1.2, pose('grab')]],
      jump: [[0, pose('grab')], [0.06, pose('grab', {squash: 0.86}), 'io'], [0.22, pose('shock', {squash: 1.12}), 'back'], [0.6, pose('shock')]],
      five: [[0, pose('cheer')], [0.15, pose('happy', {rShF: 2.0, rShR: 0.9, rEl: 0.2, squash: 0.95}), 'io'], [0.35, pose('happy', {rShF: 2.9, rShR: 0.25, rEl: 0.05, squash: 1.04, mouth: 'open'}), 'back'], [1.1, pose('cheer')]],
    }[kind];
    const PKa = {no: pose('hips', {mouth: 'smirk'}), grab: pose('hips', {mouth: 'open'}), jump: pose('shock', {}), five: pose({lShF: 2.4, lShR: 0.4, lEl: 0.1, mouth: 'open'})}[kind];
    if (kind === 'five') { pip.root.position.set(2.4, 0, 3.0); pip.root.rotation.y = 0.85; alien.root.position.set(3.7, 0, 3.0); alien.root.rotation.y = -0.85; }
    const sparks = Wd.glow(0xffe16a, 0.01, 1); scene.add(sparks);
    return {scene, cam, update(lt) {
      const feedT = kind === 'no' ? 0.9 + lt : kind === 'grab' ? 0.0 : 0.95 + lt * 0.3;
      O.tick(lt + 3, feedT, kind === 'grab' && lt < 0.75);
      const p = poseAt(PK, lt); if (kind === 'no') p.headY += Math.sin(lt * 17) * 0.45 * (1 - ss(0.35, 0.55, lt) * 0.7);
      let hop = 0; if (kind === 'jump') hop = Math.max(0, Math.sin(clamp((lt - 0.08) / 0.42) * Math.PI)) * 0.6; if (kind === 'five') hop = Math.max(0, Math.sin(clamp((lt - 0.2) / 0.45) * Math.PI)) * 0.35;
      pip.root.position.y = hop; alien.root.position.y = kind === 'jump' ? Math.max(0, Math.sin(clamp((lt - 0.12) / 0.42) * Math.PI)) * 0.5 : hop;
      pip.apply(lt + 5, p); alien.apply(lt + 5, kind === 'five' ? poseAt([[0, pose('happy')], [0.15, pose('happy', {lShF: 2.0, lShR: 0.9, lEl: 0.2, squash: 0.95}), 'io'], [0.35, pose('happy', {lShF: 2.9, lShR: 0.25, lEl: 0.05, squash: 1.04, mouth: 'open'}), 'back'], [1.1, pose('cheer')]], lt) : poseAt([[0, PKa]], lt));
      if (kind === 'five') { const s = Math.max(0, Math.sin(clamp((lt - 0.33) / 0.35) * Math.PI)); sparks.scale.setScalar(0.01 + s * 2.2); sparks.position.set(3.05, 2.75 + hop, 3.35); }
      const mp = O.mon.position;
      let pos, look, fov = 38, roll = 0;
      if (kind === 'no') { pos = V(-0.4, 2.3, 8.0 - lt * 0.2); look = V(2.8, 2.4, 3.0); }
      else if (kind === 'grab') { pos = V(0.4, 2.4, 7.6 - lt * 0.5); look = V(2.6, 2.3, 3.0); fov = 40; }
      else if (kind === 'jump') { pos = V(0.0, 1.0, 7.2); look = V(2.6, 2.4, 3.0); fov = 44; roll = 0.18; }
      else { pos = V(3.05, 1.5, 7.4 - lt * 0.4); look = V(3.05, 2.35, 3.0); fov = 46; }
      aim(cam, pos, look, fov, roll);
      return {look: {ao: false, focus: cam.position.distanceTo(pip.root.position.clone().add(V(0, 1.8, 0))), aperture: 0.0012, maxblur: 0.008, bloom: 0.8, bloomThreshold: 1.2, bloomRadius: 0.6, exposure: 1.1, vig: 0.4}}; }};
  };
}
