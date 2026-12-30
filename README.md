# Eye-track dynamic wallpaper (ETDW)

A head-tracked "window into 3D" for one screen and one webcam. As you move your
head, the perspective shifts so the screen looks like a window into a room.

## Run it

Double-click `start.bat`, or:

    npm install
    npm run dev

Then open http://localhost:5173 in Chrome or Edge. Needs Node.js 22.12 or newer.

The first run downloads MediaPipe's face model (3.6 MB). After that nothing is sent
anywhere: webcam frames are processed in the page, and the page blocks MediaPipe's usage metrics.

## Set it up once

1. Press `K` and match the outline to a bank card.
2. Press `F` for fullscreen and `W` for the webcam.
3. Press `K` again, enter your measured distance from the screen and press Set.

Press `C` any time to re-centre on where you are sitting. Calibration is saved in the
browser. The webcam is assumed to be top centre; change that in `src/config.js`.

## Models

`G` shows the grey-box test pattern.

- `blender/scenes/*.blend` can be opened and edited; the page loads `public/models/*.glb`.
- `blender/build.py` regenerates both from code, overwriting `blender/scenes`:
  `blender --background --factory-startup --python blender/build.py`
- 1 Blender unit = 1 screen height. Front faces -Y. Keep the object names
  Head, Jaw, Armour, Frame and Lens: the page will animate them.

## Working on it

- One branch per feature, merged to `main` with a merge commit once it works.
- Each merged feature gets a `step-N-name` tag. Each accepted phase gets `phase-N`.
- Try an older step: `git switch --detach step-2-off-axis`
- Undo a merged feature: `git revert -m 1 <merge commit>`
- Run the maths tests: `npm test`
