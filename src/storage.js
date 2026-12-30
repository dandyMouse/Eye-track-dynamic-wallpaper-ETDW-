// Calibration belongs to this computer, so it stays in the browser and out of git.
const KEY = 'etdw-calibration';

function readAll() {
  try {
    return JSON.parse(localStorage.getItem(KEY)) ?? {};
  } catch {
    return {};
  }
}

export const load = (name) => readAll()[name];

export function save(values) {
  try {
    localStorage.setItem(KEY, JSON.stringify({ ...readAll(), ...values }));
  } catch (error) {
    console.warn('Calibration could not be saved', error);
  }
}
