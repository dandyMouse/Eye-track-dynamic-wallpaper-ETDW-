import { config } from './config.js';

/** Stand-in for head tracking: pointer position moves the eye, wheel changes distance. */
export function createMouse() {
  const eye = { ...config.restingEye };
  addEventListener('pointermove', (e) => {
    eye.x = (e.clientX / innerWidth - 0.5) * 2 * config.mouse.reachX;
    eye.y = (0.5 - e.clientY / innerHeight) * 2 * config.mouse.reachY;
  });
  addEventListener('wheel', (e) => {
    const { minZ, maxZ } = config.limits;
    eye.z = Math.min(maxZ, Math.max(minZ, eye.z + Math.sign(e.deltaY) * 3));
  }, { passive: true });
  return { read: () => eye };
}
