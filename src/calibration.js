import { cmPerPx, saveCmPerPx, screenCm } from './screen.js';

const CARD_WIDTH_CM = 8.56; // ISO/IEC 7810 ID-1: every bank card and most ID cards

/** Panel for matching a real bank card, then a measured viewing distance. */
export function createCalibration(onChange, onDistance) {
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
  document.querySelector('#distance-set').addEventListener('click', () => {
    const input = document.querySelector('#distance');
    const message = input.checkValidity() && input.value
      ? (onDistance(Number(input.value)) ? 'Saved.' : 'No face in view. Is the webcam on?')
      : 'Enter 25 to 150 cm.';
    document.querySelector('#distance-result').textContent = message;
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
