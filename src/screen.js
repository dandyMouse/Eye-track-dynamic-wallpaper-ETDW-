import { config } from './config.js';
import { load, save } from './storage.js';

// CSS defines 96 px per inch. Real screens differ, so this is only a first guess.
const GUESS_CM_PER_PX = 2.54 / 96;

export const isCalibrated = () => Boolean(config.screen.widthCm || load('cmPerDevicePx'));

export function cmPerPx() {
  if (config.screen.widthCm) return config.screen.widthCm / screen.width;
  // Stored per hardware pixel so that Windows scaling doesn't invalidate it.
  const saved = load('cmPerDevicePx');
  return saved ? saved * devicePixelRatio : GUESS_CM_PER_PX;
}

export const saveCmPerPx = (value) => save({ cmPerDevicePx: value / devicePixelRatio });

export function screenCm(k = cmPerPx()) {
  return { widthCm: screen.width * k, heightCm: screen.height * k };
}

/**
 * Physical size of the part of the page we draw in, and where its centre is
 * relative to the centre of the screen (zero when fullscreen).
 */
export function viewportCm() {
  const k = cmPerPx();
  const size = { widthCm: innerWidth * k, heightCm: innerHeight * k };
  if (innerWidth >= screen.width && innerHeight >= screen.height) return { ...size, x: 0, y: 0 };
  const left = screenX - (screen.availLeft ?? 0) + (outerWidth - innerWidth) / 2;
  const top = screenY - (screen.availTop ?? 0) + (outerHeight - innerHeight);
  return {
    ...size,
    x: (left + innerWidth / 2 - screen.width / 2) * k,
    y: (screen.height / 2 - top - innerHeight / 2) * k,
  };
}
