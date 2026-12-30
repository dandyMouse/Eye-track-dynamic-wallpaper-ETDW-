# Eye-track dynamic wallpaper (ETDW)

A head-tracked "window into 3D" for one screen and one webcam. As you move your
head, the perspective shifts so the screen looks like a window into a room.

## Run it

Double-click `start.bat`, or:

    npm install
    npm run dev

Then open http://localhost:5173 in Chrome or Edge. Needs Node.js 22.12 or newer.

## Working on it

- One branch per feature, merged to `main` with a merge commit once it works.
- Each merged feature gets a `step-N-name` tag. Each accepted phase gets `phase-N`.
- Try an older step: `git switch --detach step-2-off-axis`
- Undo a merged feature: `git revert -m 1 <merge commit>`
- Run the maths tests: `npm test`
