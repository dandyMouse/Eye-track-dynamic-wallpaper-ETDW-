import { Color, PerspectiveCamera, Scene, WebGLRenderer } from 'three';
import { config } from './config.js';
import { buildGreybox, disposeGroup } from './greybox.js';
import { applyOffAxis } from './offaxis.js';
import { viewportCm } from './screen.js';

const renderer = new WebGLRenderer({ canvas: document.querySelector('#view'), antialias: true });
const scene = new Scene();
scene.background = new Color(0x1a1b1e);
const camera = new PerspectiveCamera();

const eye = { ...config.restingEye };
let view = viewportCm();
let world = null;

function resize() {
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setSize(innerWidth, innerHeight, false);
  view = viewportCm();
  if (world) {
    scene.remove(world);
    disposeGroup(world);
  }
  world = buildGreybox(view);
  scene.add(world);
}
addEventListener('resize', resize);
resize();

renderer.setAnimationLoop(() => {
  applyOffAxis(camera, eye, view);
  renderer.render(scene, camera);
});
