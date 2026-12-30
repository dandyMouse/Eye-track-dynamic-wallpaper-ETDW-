import { config } from './config.js';

// CSS defines 96 px per inch. Real screens differ, so this is only a first guess.
const GUESS_CM_PER_PX = 2.54 / 96;

export function cmPerPx() {
  if (config.screen.widthCm) return config.screen.widthCm / screen.width;
  return GUESS_CM_PER_PX;
}

/** Physical size of the part of the page we draw in. */
export function viewportCm() {
  const k = cmPerPx();
  return { widthCm: innerWidth * k, heightCm: innerHeight * k };
}
