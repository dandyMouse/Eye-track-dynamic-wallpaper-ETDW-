import { cmPerPx, saveCmPerPx, screenCm } from './screen.js';

const CARD_WIDTH_CM = 8.56; // ISO/IEC 7810 ID-1: every bank card and most ID cards

/** Panel where the user matches an on-screen card to a real one. */
export function createCalibration(onChange) {
  const panel = document.querySelector('#calibration');
  const card = document.querySelector('#card');
  const slider = document.querySelector('#card-size');
  const result = document.querySelector('#card-result');

  function draw() {
    const px = Number(slider.value);
    card.style.width = `${px}px`;
    const { widthCm, heightCm } = screenCm(CARD_WIDTH_CM / px);
    const inches = Math.hypot(widthCm, heightCm) / 2.54;
    result.textContent = `Screen: ${inches.toFixed(1)} inches, ${widthCm.toFixed(1)} x ${heightCm.toFixed(1)} cm`;
  }

  slider.addEventListener('input', () => {
    draw();
    saveCmPerPx(CARD_WIDTH_CM / Number(slider.value));
    onChange();
  });
  document.querySelector('#calibration-close').addEventListener('click', () => { panel.hidden = true; });

  return {
    toggle() {
      panel.hidden = !panel.hidden;
      if (panel.hidden) return;
      slider.value = CARD_WIDTH_CM / cmPerPx();
      draw();
    },
  };
}
