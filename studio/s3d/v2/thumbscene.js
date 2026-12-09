import * as THREE from 'three';
import {lerp, V} from './engine.js';
import {makeChar, poseAt, pose, outlined} from './char.js';
import * as Wd from './world.js';
import {spaceBase, dino} from './shots_alien.js';
import {newScene, newCam, aim} from './kit.js';
export function shotThumb() {
  const scene = newScene({bg: 0, env: 0.15}); const cam = newCam(40, 0.05, 3000); spaceBase(scene, {seed: 5});
  const n1 = Wd.nebula(51, [120, 60, 255], [255, 80, 180], 900, 0.6); n1.position.set(-200, 250, -700); scene.add(n1);
  const n2 = Wd.nebula(52, [40, 200, 255], [120, 80, 255], 800, 0.45); n2.position.set(300, 80, -700); scene.add(n2);
  const earth = Wd.planet(3.2, {seed: 3, w: 2048, atmoS: 1.8}); earth.position.set(0.3, -1.3, -6); scene.add(earth);
  const d = dino({scale: 0.85}); d.position.set(0.0, 1.88, -6.2); d.rotation.y = -0.45; scene.add(d);
  d.userData.roarK = 1;
  const pip = makeChar({seed: 2}); pip.root.position.set(-1.05, -1.6, -1.2); pip.root.rotation.y = 0.35; scene.add(pip.root);
  const alien = makeChar({skinC: 0x8ae07a, shirt: 0x8a4ae0, alien: true, seed: 33}); alien.root.position.set(1.35, -1.75, -1.6); alien.root.rotation.y = -0.6; scene.add(alien.root);
  const scope = outlined(new THREE.CylinderGeometry(0.16, 0.12, 1.1, 24), Wd.std(0xeae6f8, 0.3, 0.3), 0.02); scope.rotation.set(0.25, 0, 0.75); scope.position.set(0.95, -0.05, -1.05); 
  const sunL = new THREE.DirectionalLight(0xfff4e0, 1.7); sunL.position.set(-3, 4, 6); scene.add(sunL);
  const rim = new THREE.DirectionalLight(0xff8af0, 2.2); rim.position.set(4, 2, -5); scene.add(rim);
  scene.add(new THREE.AmbientLight(0x505080, 0.9));
  return {scene, cam, update(lt) {
    earth.userData.spin(1.4, 0.3); d.userData.walk(0.3, 0);
    pip.apply(1.0, poseAt([[0, pose('grab', {eyeS: 1.4, headX: -0.15, headY: 0.25})]], 0));
    alien.apply(1.0, poseAt([[0, pose({lShF: 2.5, lShR: 0.5, lEl: 0.1, rShR: 0.9, rEl: 1.2, mouth: 'O', eyeS: 1.2, headX: -0.3, headY: -0.3, browUp: 0.06})]], 0));
    aim(cam, V(0, 0.2, 5.2), V(0, 1.05, -2), 50);
    return {look: {ao: false, aperture: 0.0, bloom: 0.6, bloomThreshold: 1.5, exposure: 1.0, vig: 0.35}}; }};
}
