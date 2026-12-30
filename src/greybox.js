import {
  BoxGeometry, BufferGeometry, DirectionalLight, Float32BufferAttribute, Group,
  HemisphereLight, LineBasicMaterial, LineSegments, Mesh, MeshBasicMaterial,
  MeshStandardMaterial, PlaneGeometry,
} from 'three';

const DIVISIONS = 8;

/** Grid lines on the back, side, top and bottom walls of an open-fronted box. */
function roomLines(w, h, d) {
  const p = [];
  const x = w / 2;
  const y = h / 2;
  for (let i = 0; i <= DIVISIONS; i++) {
    const t = i / DIVISIONS;
    const gx = -x + w * t;
    const gy = -y + h * t;
    const gz = -d * t;
    p.push(gx, -y, 0, gx, -y, -d, gx, y, 0, gx, y, -d, gx, -y, -d, gx, y, -d);
    p.push(-x, gy, 0, -x, gy, -d, x, gy, 0, x, gy, -d, -x, gy, -d, x, gy, -d);
    p.push(-x, -y, gz, x, -y, gz, -x, y, gz, x, y, gz);
    p.push(-x, -y, gz, -x, y, gz, x, -y, gz, x, y, gz);
  }
  return new BufferGeometry().setAttribute('position', new Float32BufferAttribute(p, 3));
}

/**
 * Test scene, sized to the screen so it works on any display.
 * Orange = exactly at screen depth, so it must never move.
 * Grey = behind the glass. Blue = in front of the glass.
 */
export function buildGreybox({ widthCm: w, heightCm: h }) {
  const group = new Group();
  const depth = h * 1.2;
  const grey = new MeshStandardMaterial({ color: 0xa9adb5, roughness: 0.8 });
  const blue = new MeshStandardMaterial({ color: 0x4aa3ff, roughness: 0.6 });
  const orange = new MeshBasicMaterial({ color: 0xff8a1f });

  group.add(new LineSegments(roomLines(w, h, depth), new LineBasicMaterial({ color: 0x6d727c })));

  const box = (material, size, x, y, z) => {
    const mesh = new Mesh(new BoxGeometry(size, size, size), material);
    mesh.position.set(x * w, y * h, z * h);
    group.add(mesh);
  };
  box(grey, h * 0.2, -0.27, -0.2, -0.25);
  box(grey, h * 0.24, 0.02, 0.05, -0.6);
  box(grey, h * 0.2, 0.3, 0.22, -0.95);
  box(blue, h * 0.08, 0.2, -0.2, 0.15);

  // Crosses on the glass itself.
  const arm = h * 0.05;
  const line = h * 0.006;
  for (const [x, y] of [[0, 0], [-0.4, 0.38], [0.4, 0.38], [-0.4, -0.38], [0.4, -0.38]]) {
    for (const [cw, ch] of [[arm, line], [line, arm]]) {
      const bar = new Mesh(new PlaneGeometry(cw, ch), orange);
      bar.position.set(x * w, y * h, 0);
      group.add(bar);
    }
  }

  const sun = new DirectionalLight(0xffffff, 2);
  sun.position.set(-w, h * 1.5, h * 2);
  group.add(new HemisphereLight(0xffffff, 0x3a3d45, 1.4), sun);
  return group;
}

export function disposeGroup(group) {
  group.traverse((o) => {
    o.geometry?.dispose();
    o.material?.dispose();
  });
}
