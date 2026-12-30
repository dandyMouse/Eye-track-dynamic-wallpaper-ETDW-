const alpha = (cutoff, dt) => 1 / (1 + 1 / (2 * Math.PI * cutoff * dt));

/**
 * One Euro filter (Casiez et al., 2012): smooths hard when still, barely when moving.
 * Lower minCutoff = less jitter at rest. Higher beta = less lag in motion.
 */
export class OneEuro {
  constructor({ minCutoff, beta, dCutoff = 1 }) {
    Object.assign(this, { minCutoff, beta, dCutoff });
    this.reset();
  }

  reset() {
    this.value = null;
    this.speed = 0;
  }

  next(raw, dt) {
    if (this.value === null) {
      this.value = raw;
      return raw;
    }
    this.speed += ((raw - this.value) / dt - this.speed) * alpha(this.dCutoff, dt);
    this.value += (raw - this.value) * alpha(this.minCutoff + this.beta * Math.abs(this.speed), dt);
    return this.value;
  }
}
