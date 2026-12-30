import assert from 'node:assert/strict';
import test from 'node:test';
import { PerspectiveCamera, Vector3 } from 'three';
import { applyOffAxis } from '../src/offaxis.js';

const view = { widthCm: 60, heightCm: 34 };
const eyes = [{ x: 0, y: 0, z: 60 }, { x: 25, y: -12, z: 45 }, { x: -40, y: 20, z: 90 }];

function project(eye, x, y, z) {
  const camera = new PerspectiveCamera();
  applyOffAxis(camera, eye, view);
  return new Vector3(x, y, z).project(camera);
}
const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-6, `${a} is not ${b}`);

test('points on the glass never move', () => {
  for (const eye of eyes) {
    const corner = project(eye, 30, 17, 0);
    near(corner.x, 1);
    near(corner.y, 1);
    const inside = project(eye, -15, 8.5, 0);
    near(inside.x, -0.5);
    near(inside.y, 0.5);
  }
});

test('points behind the glass land where the sight line crosses it', () => {
  for (const eye of eyes) {
    const p = { x: 5, y: -4, z: -30 };
    const t = eye.z / (eye.z - p.z);
    const seen = project(eye, p.x, p.y, p.z);
    near(seen.x, (eye.x + (p.x - eye.x) * t) / 30);
    near(seen.y, (eye.y + (p.y - eye.y) * t) / 17);
  }
});

test('moving right shifts deep things right and near things left on screen', () => {
  const right = { x: 10, y: 0, z: 60 };
  assert.ok(project(right, 0, 0, -30).x > 0);
  assert.ok(project(right, 0, 0, 10).x < 0);
});
