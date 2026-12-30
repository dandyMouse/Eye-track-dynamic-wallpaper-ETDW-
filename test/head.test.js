import assert from 'node:assert/strict';
import test from 'node:test';
import { cameraToScreen, eyeInCamera, solveAim, solveFocal } from '../src/head.js';
import { OneEuro } from '../src/one-euro.js';

const near = (a, b, tolerance = 1e-6) => assert.ok(Math.abs(a - b) < tolerance, `${a} is not ${b}`);
const ASPECT = 4 / 3;
const SPACING = 6.3;

/** Landmarks a pinhole camera would see for eyes centred on `p`, with the head turned by `turn`. */
function face(p, focal, turn = 0) {
  const landmarks = [];
  const put = (indices, side) => {
    const dx = (side * SPACING * Math.cos(turn)) / 2;
    const dz = (side * SPACING * Math.sin(turn)) / 2;
    for (const i of indices) {
      landmarks[i] = {
        x: 0.5 - (focal * (p.x + dx)) / p.z,
        y: 0.5 - (focal * p.y * ASPECT) / p.z,
        z: (focal * dz) / p.z,
      };
    }
  };
  put([33, 133], 1);
  put([263, 362], -1);
  return landmarks;
}

test('recovers eye position, even with the head turned', () => {
  for (const turn of [0, 0.6]) {
    const p = { x: 12, y: -8, z: 70 };
    const seen = eyeInCamera(face(p, 0.8, turn), ASPECT, 0.8, SPACING);
    for (const axis of ['x', 'y', 'z']) near(seen[axis], p[axis]);
  }
});

test('moving right in the room moves the eye right', () => {
  assert.ok(eyeInCamera(face({ x: 10, y: 0, z: 60 }, 0.8), ASPECT, 0.8, SPACING).x > 0);
});

test('one calibration recovers a tilted, turned, off-centre webcam with unknown zoom', () => {
  const mount = { x: 4, y: 18, z: 0 };
  const truth = { pitch: 0.25, yaw: -0.08 };
  const focal = 0.92;
  const toCamera = (s) => {
    const v = { x: s.x - mount.x, y: s.y - mount.y, z: s.z - mount.z };
    const x = v.x * Math.cos(truth.yaw) - v.z * Math.sin(truth.yaw);
    const z = v.x * Math.sin(truth.yaw) + v.z * Math.cos(truth.yaw);
    return { x, y: v.y * Math.cos(truth.pitch) + z * Math.sin(truth.pitch), z: -v.y * Math.sin(truth.pitch) + z * Math.cos(truth.pitch) };
  };

  const guess = 0.8;
  const seen = eyeInCamera(face(toCamera({ x: 0, y: 0, z: 60 }), focal), ASPECT, guess, SPACING);
  const solved = solveFocal(seen, mount, guess, 60);
  near(solved, focal);
  const aim = solveAim({ ...seen, z: (seen.z * solved) / guess }, mount);

  const target = { x: 15, y: 6, z: 48 };
  const p = cameraToScreen(eyeInCamera(face(toCamera(target), focal), ASPECT, solved, SPACING), mount, aim);
  for (const axis of ['x', 'y', 'z']) near(p[axis], target[axis]);
});

test('One Euro filter calms noise at rest and keeps up in motion', () => {
  const dt = 1 / 30;
  const still = new OneEuro({ minCutoff: 1.2, beta: 0.2 });
  let worst = 0;
  for (let i = 0; i < 120; i++) {
    const v = still.next(i % 2 ? 0.1 : -0.1, dt);
    if (i > 30) worst = Math.max(worst, Math.abs(v));
  }
  assert.ok(worst < 0.05, `residual jitter ${worst}`);

  const moving = new OneEuro({ minCutoff: 1.2, beta: 0.2 });
  let v;
  for (let i = 0; i <= 30; i++) v = moving.next(i * dt * 40, dt);
  assert.ok(40 - v < 2, `lags by ${40 - v} cm at 40 cm/s`);
});
