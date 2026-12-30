// Puts the MediaPipe runtime and face model in public/, so tracking runs fully locally.
import { access, copyFile, mkdir, rename, writeFile } from 'node:fs/promises';

const root = new URL('../', import.meta.url);
const out = new URL('public/mediapipe/', root);
const wasm = new URL('node_modules/@mediapipe/tasks-vision/wasm/', root);
const MODEL_URL =
  'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task';

await mkdir(out, { recursive: true });
for (const name of ['vision_wasm_internal.js', 'vision_wasm_internal.wasm']) {
  await copyFile(new URL(name, wasm), new URL(name, out));
}

const model = new URL('face_landmarker.task', out);
const haveModel = await access(model).then(() => true, () => false);
if (!haveModel) {
  console.log('Downloading the face model (3.6 MB, once)...');
  try {
    const response = await fetch(MODEL_URL);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const partial = new URL('face_landmarker.part', out);
    await writeFile(partial, Buffer.from(await response.arrayBuffer()));
    await rename(partial, model);
  } catch (error) {
    // The mouse still works without it, so don't block the page from starting.
    console.warn(`Could not download the face model (${error.message}). Webcam tracking won't work until this succeeds.`);
  }
}
