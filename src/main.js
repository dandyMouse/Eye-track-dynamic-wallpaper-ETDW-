import { Color, PerspectiveCamera, Scene, WebGLRenderer } from 'three';

const renderer = new WebGLRenderer({ canvas: document.querySelector('#view'), antialias: true });
const scene = new Scene();
scene.background = new Color(0x1a1b1e);
const camera = new PerspectiveCamera();

function resize() {
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setSize(innerWidth, innerHeight, false);
}
addEventListener('resize', resize);
resize();

renderer.setAnimationLoop(() => renderer.render(scene, camera));
