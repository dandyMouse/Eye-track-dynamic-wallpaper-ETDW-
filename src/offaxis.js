import { Matrix4 } from 'three';

/**
 * Turns `camera` into a window: the screen rectangle is fixed in the world at
 * z = 0 and the frustum is skewed so its edges always pass through the screen's
 * corners, wherever the eye is. The camera moves but never rotates.
 */
export function applyOffAxis(camera, eye, { widthCm, heightCm }, near = 1, far = 500) {
  const s = near / eye.z;
  camera.near = near;
  camera.far = far;
  camera.projectionMatrix.makePerspective(
    (-widthCm / 2 - eye.x) * s,
    (widthCm / 2 - eye.x) * s,
    (heightCm / 2 - eye.y) * s,
    (-heightCm / 2 - eye.y) * s,
    near,
    far,
    camera.coordinateSystem,
  );
  camera.projectionMatrixInverse = new Matrix4().copy(camera.projectionMatrix).invert();
  camera.position.set(eye.x, eye.y, eye.z);
  camera.quaternion.identity();
  camera.updateMatrixWorld();
}
