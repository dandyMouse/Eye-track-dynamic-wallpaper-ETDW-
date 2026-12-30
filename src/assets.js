import { Group } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const loader = new GLTFLoader();
const model = async (name) =>
  (await loader.loadAsync(new URL(`models/${name}.glb`, document.baseURI).href)).scene;

// Scale and height for each candidate. They sink into the floor so the cut-off base never shows.
const MECHS = [
  { name: 'mech-a', scale: 1.32, y: -0.60 },
  { name: 'mech-b', scale: 1.22, y: -0.60 },
  { name: 'mech-c', scale: 1.18, y: -0.62 },
];
const ROOM_ASPECT = 16 / 9; // what the room was modelled at

// Positions in screen heights, z = 0 at the glass. x is a fraction of the window's width.
const PYLONS = [[-0.41, -0.1], [0.41, -0.1]];
const TAGS = [
  // design, x, y, z, scale
  ['Tag_A', -0.25, 0.30, -0.22, 1.0], ['Tag_A', 0.29, -0.06, -0.75, 1.2],
  ['Tag_B', 0.24, 0.31, -0.30, 1.0], ['Tag_B', -0.31, -0.02, -0.85, 1.3],
  ['Tag_C', 0.29, 0.13, -0.18, 0.9], ['Tag_C', -0.18, 0.12, -0.95, 1.2],
  ['Tag_D', -0.27, -0.16, 0.05, 0.8], ['Tag_D', 0.15, 0.40, -0.60, 1.1],
];

/**
 * The Blender-made scene. Everything is modelled in screen heights, so fitting a
 * different display only means calling fit() with its size in centimetres.
 */
export async function loadWorld() {
  const [room, pylon, tagSet, ...mechs] = await Promise.all(['room', 'pylon', 'tags', ...MECHS.map((m) => m.name)].map(model));
  const world = new Group();
  const spread = []; // things whose x follows the window's width

  const put = (object, x, y, z) => {
    object.position.set(0, y, z);
    spread.push({ object, x });
    world.add(object);
  };

  world.add(room);
  for (const [x, z] of PYLONS) put(pylon.clone(), x, 0, z);
  for (const [name, x, y, z, scale] of TAGS) {
    const tag = tagSet.getObjectByName(name).clone();
    tag.scale.setScalar(scale);
    put(tag, x, y, z);
  }
  mechs.forEach((mech, i) => {
    mech.scale.setScalar(MECHS[i].scale);
    mech.position.set(0, MECHS[i].y, -0.5);
    world.add(mech);
  });

  const showMech = (index) => mechs.forEach((mech, i) => { mech.visible = i === index; });
  showMech(0);

  return {
    object: world,
    showMech,
    fit({ widthCm, heightCm }) {
      const aspect = widthCm / heightCm;
      world.scale.setScalar(heightCm);
      room.scale.x = aspect / ROOM_ASPECT;
      for (const { object, x } of spread) object.position.x = x * aspect;
    },
  };
}
