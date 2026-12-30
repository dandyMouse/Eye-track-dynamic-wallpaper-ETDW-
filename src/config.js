// Every physical measurement lives here. Units are centimetres and degrees.
// Coordinates: origin at the centre of the screen, +x right, +y up, +z towards you.
export const config = {
  // Leave null to use the on-page calibration. Set it to force an exact width.
  screen: { widthCm: null },

  // Where the eyes are assumed to be when nothing is tracking them.
  restingEye: { x: 0, y: 0, z: 60 },

  // The eye is never allowed closer or further than this.
  limits: { minZ: 20, maxZ: 200 },

  // How far the pointer moves the eye at the edges of the window.
  mouse: { reachX: 30, reachY: 18 },

  webcam: {
    offsetX: 0, // lens position relative to the screen's centre
    aboveScreen: 1, // lens height above the top edge of the picture
    defaultHfov: 65, // horizontal field of view, replaced by calibration
    eyeSpacingCm: 6.3, // adult average
    smoothing: {
      sideways: { minCutoff: 1.2, beta: 0.2 },
      distance: { minCutoff: 0.6, beta: 0.08 }, // noisier, so smoothed harder
    },
  },
};
