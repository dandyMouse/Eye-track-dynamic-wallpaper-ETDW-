/** Frame-rate independent glide of `current` towards `target`. Mutates `current`. */
export function glide(current, target, dt, seconds) {
  const k = 1 - Math.exp(-dt / seconds);
  for (const axis of ['x', 'y', 'z']) current[axis] += (target[axis] - current[axis]) * k;
}
