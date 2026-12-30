import { Color, PerspectiveCamera, Scene, WebGLRenderer } from 'three';
import { createCalibration } from './calibration.js';
import { config } from './config.js';
import { buildGreybox, disposeGroup } from './greybox.js';
import { createMouse } from './mouse.js';
import { applyOffAxis } from './offaxis.js';
import { isCalibrated, viewportCm } from './screen.js';
import { glide } from './smoothing.js';
import { createWebcam } from './webcam.js';

const renderer = new WebGLRenderer({ canvas: document.querySelector('#view'), antialias: true });
const scene = new Scene();
scene.background = new Color(0x1a1b1e);
const camera = new PerspectiveCamera();

const mouse = createMouse();
const webcam = createWebcam();
let mode = 'mouse'; // 'mouse', 'starting' or 'webcam'
let notice = '';
const readout = document.querySelector('#readout');
const hud = document.querySelector('#hud');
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

const calibration = createCalibration(resize, (cm) => webcam.calibrate(cm));

async function toggleWebcam() {
  if (mode === 'starting') return;
  notice = '';
  if (mode === 'webcam') {
    webcam.stop();
    mode = 'mouse';
    return;
  }
  mode = 'starting';
  try {
    await webcam.start();
    mode = 'webcam';
  } catch (error) {
    console.error(error);
    notice = error.message;
    mode = 'mouse';
  }
}

/** Where the eye should be, relative to the centre of the area we draw in. */
function targetEye() {
  if (mode !== 'webcam') return { target: mouse.read(), seconds: 0.04 };
  const head = webcam.read();
  if (!head) return { target: config.restingEye, seconds: 0.6 }; // face lost: drift home
  const { x, y } = viewportCm();
  return { target: { x: head.x - x, y: head.y - y, z: head.z }, seconds: 0.025 };
}

function status() {
  if (mode === 'starting') return 'starting webcam...';
  if (mode === 'mouse') return 'mouse';
  if (!webcam.tracking()) return 'webcam, no face in view';
  const { cameraFps, detectMs } = webcam.stats;
  return `webcam ${cameraFps.toFixed(0)} fps, ${detectMs.toFixed(0)} ms`;
}

const keys = {
  w: toggleWebcam,
  c: () => { notice = webcam.centre() ? '' : 'Turn the webcam on and face it to centre.'; },
  k: () => calibration.toggle(),
  f: () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()),
  h: () => { hud.hidden = !hud.hidden; },
};
addEventListener('keydown', (e) => {
  if (e.repeat || e.ctrlKey || e.metaKey || e.altKey || e.target.matches('input[type=number]')) return;
  keys[e.key.toLowerCase()]?.();
});

let last = performance.now();
let fps = 60;
let nextReadout = 0;
renderer.setAnimationLoop(() => {
  const now = performance.now();
  const dt = Math.min(0.1, Math.max(0.001, (now - last) / 1000));
  last = now;
  fps += (1 / dt - fps) * 0.05;

  const { target, seconds } = targetEye();
  glide(eye, target, dt, seconds);
  applyOffAxis(camera, eye, view);
  renderer.render(scene, camera);

  if (now > nextReadout) {
    nextReadout = now + 200;
    readout.textContent = `${status()} | eye ${eye.x.toFixed(1)}, ${eye.y.toFixed(1)}, ${eye.z.toFixed(1)} cm | ${fps.toFixed(0)} fps${isCalibrated() ? '' : ' | screen size is a guess, press K'}${notice && ` | ${notice}`}`;
  }
});
