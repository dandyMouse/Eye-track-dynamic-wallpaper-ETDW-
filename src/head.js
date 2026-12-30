// Pure geometry from face landmarks to an eye position in screen space. No browser APIs.

const { sin, cos, atan2, acos, hypot, min, max } = Math;

// Inner and outer corners. Their midpoints ignore where the pupils are looking.
const ONE_EYE = [33, 133];
const OTHER_EYE = [263, 362];

const midpoint = (a, b) => ({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, z: (a.z + b.z) / 2 });

/**
 * Midpoint of the eyes in camera space: cm, +x to the viewer's right, +y up,
 * +z out of the lens. `focal` is the focal length as a fraction of image width.
 */
export function eyeInCamera(landmarks, aspect, focal, eyeSpacingCm) {
  const a = midpoint(...ONE_EYE.map((i) => landmarks[i]));
  const b = midpoint(...OTHER_EYE.map((i) => landmarks[i]));
  // Work in image widths. Landmark z shares x's scale; including it stops a
  // turned head from looking further away.
  const spacing = hypot(a.x - b.x, (a.y - b.y) / aspect, a.z - b.z);
  const cmPerUnit = eyeSpacingCm / spacing;
  return {
    x: -((a.x + b.x) / 2 - 0.5) * cmPerUnit, // the raw image is not mirrored
    y: -(((a.y + b.y) / 2 - 0.5) / aspect) * cmPerUnit,
    z: focal * cmPerUnit,
  };
}

/** Camera space to screen space, given where the camera sits and how it is turned. */
export function cameraToScreen(p, mount, { pitch, yaw }) {
  const y = p.y * cos(pitch) - p.z * sin(pitch);
  const z = p.y * sin(pitch) + p.z * cos(pitch);
  return {
    x: p.x * cos(yaw) + z * sin(yaw) + mount.x,
    y: y + mount.y,
    z: -p.x * sin(yaw) + z * cos(yaw) + mount.z,
  };
}

const safeAcos = (v) => acos(min(1, max(-1, v)));

/** Camera angles for which `p` lies straight in front of the screen's centre. */
export function solveAim(p, mount) {
  const pitch = safeAcos(-mount.y / hypot(p.y, p.z)) - atan2(p.z, p.y);
  const z = p.y * sin(pitch) + p.z * cos(pitch);
  const yaw = atan2(z, p.x) - safeAcos(-mount.x / hypot(p.x, z));
  return { pitch, yaw };
}

/** Focal length that makes `p` consistent with eyes a known distance from the screen's centre. */
export function solveFocal(p, mount, focal, distanceCm) {
  const range2 = mount.x ** 2 + mount.y ** 2 + (distanceCm - mount.z) ** 2;
  // x and y don't depend on the focal length, so only depth is unknown.
  const depth = Math.sqrt(max(1, range2 - p.x ** 2 - p.y ** 2));
  return (focal * depth) / p.z;
}
