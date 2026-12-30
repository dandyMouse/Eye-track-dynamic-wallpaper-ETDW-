import { FaceLandmarker, FilesetResolver } from '@mediapipe/tasks-vision';
import { config } from './config.js';
import { cameraToScreen, eyeInCamera, solveAim, solveFocal } from './head.js';
import { OneEuro } from './one-euro.js';
import { screenCm } from './screen.js';
import { load, save } from './storage.js';

const LOST_AFTER_MS = 700;
const BASE = new URL('mediapipe/', document.baseURI).href;

async function createLandmarker() {
  const model = `${BASE}face_landmarker.task`;
  const found = await fetch(model, { method: 'HEAD' });
  if (!found.ok) throw new Error('The face model is missing. Restart with an internet connection to download it.');
  const files = {
    wasmLoaderPath: `${BASE}vision_wasm_internal.js`,
    wasmBinaryPath: `${BASE}vision_wasm_internal.wasm`,
  };
  const create = (delegate) => FaceLandmarker.createFromOptions(files, {
    baseOptions: { modelAssetPath: model, delegate },
    runningMode: 'VIDEO',
    numFaces: 1,
  });
  try {
    return await create('GPU');
  } catch (error) {
    console.warn('GPU tracking unavailable, using the CPU', error);
    return create('CPU');
  }
}

function explain(error) {
  if (error.name === 'NotAllowedError') return new Error('Webcam access is blocked. Allow it from the address bar, then press W.');
  if (error.name === 'NotFoundError') return new Error('No webcam was found.');
  if (error.name === 'NotReadableError') return new Error('Another app is using the webcam.');
  return error;
}

export function createWebcam() {
  const { defaultHfov, eyeSpacingCm, smoothing } = config.webcam;
  const video = document.createElement('video');
  video.muted = true;
  video.playsInline = true;

  const filters = {
    x: new OneEuro(smoothing.sideways),
    y: new OneEuro(smoothing.sideways),
    z: new OneEuro(smoothing.distance),
  };
  let focal = load('focal') ?? 0.5 / Math.tan((defaultHfov * Math.PI) / 360);
  let aim = load('aim') ?? { pitch: 0, yaw: 0 };
  let landmarker = null;
  let raw = null; // camera space, unfiltered
  let eye = null; // screen space, filtered
  let seenAt = -Infinity;
  let frameAt = 0;
  let running = false;
  const stats = { detectMs: 0, cameraFps: 0 };

  const mount = () => ({
    x: config.webcam.offsetX,
    y: screenCm().heightCm / 2 + config.webcam.aboveScreen,
    z: 0,
  });

  function onFrame() {
    if (!running) return;
    const now = performance.now();
    const landmarks = landmarker.detectForVideo(video, now).faceLandmarks[0];
    const dt = Math.min(0.2, Math.max(0.001, (now - frameAt) / 1000));
    stats.detectMs += (performance.now() - now - stats.detectMs) * 0.1;
    stats.cameraFps += (1 / dt - stats.cameraFps) * 0.1;
    frameAt = now;

    if (landmarks) {
      if (now - seenAt > LOST_AFTER_MS) Object.values(filters).forEach((f) => f.reset());
      seenAt = now;
      raw = eyeInCamera(landmarks, video.videoWidth / video.videoHeight, focal, eyeSpacingCm);
      const p = cameraToScreen(raw, mount(), aim);
      const { minZ, maxZ } = config.limits;
      eye = {
        x: filters.x.next(p.x, dt),
        y: filters.y.next(p.y, dt),
        z: filters.z.next(Math.min(maxZ, Math.max(minZ, p.z)), dt),
      };
    }
    video.requestVideoFrameCallback(onFrame);
  }

  const tracking = () => performance.now() - seenAt < LOST_AFTER_MS;

  return {
    stats,
    tracking,
    /** Filtered eye position, or null while no face is visible. */
    read: () => (tracking() ? eye : null),

    async start() {
      let stream;
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: { width: { ideal: 640 }, height: { ideal: 480 }, frameRate: { ideal: 60 }, facingMode: 'user' },
        });
        landmarker ??= await createLandmarker();
        video.srcObject = stream;
        await video.play();
      } catch (error) {
        stream?.getTracks().forEach((track) => track.stop());
        throw explain(error);
      }
      running = true;
      video.requestVideoFrameCallback(onFrame);
    },

    stop() {
      running = false;
      seenAt = -Infinity;
      video.srcObject?.getTracks().forEach((track) => track.stop());
      video.srcObject = null;
    },

    /** The viewer is sitting straight in front of the screen's centre right now. */
    centre() {
      if (!tracking()) return false;
      aim = solveAim(raw, mount());
      save({ aim });
      return true;
    },

    /** As centre(), and the eyes are `distanceCm` from the screen. */
    calibrate(distanceCm) {
      if (!tracking()) return false;
      const solved = solveFocal(raw, mount(), focal, distanceCm);
      raw = { ...raw, z: (raw.z * solved) / focal };
      focal = solved;
      save({ focal });
      return this.centre();
    },
  };
}
