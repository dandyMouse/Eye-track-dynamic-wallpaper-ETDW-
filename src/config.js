// Every physical measurement lives here. Units are centimetres and degrees.
// Coordinates: origin at the centre of the screen, +x right, +y up, +z towards you.
export const config = {
  // Leave null to use the on-page calibration. Set it to force an exact width.
  screen: { widthCm: null },

  // Where the eyes are assumed to be when nothing is tracking them.
  restingEye: { x: 0, y: 0, z: 60 },
};
