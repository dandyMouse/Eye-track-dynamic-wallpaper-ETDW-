"""Rebuilds every model: a .blend to edit and a .glb for the page.

    blender --background --factory-startup --python blender/build.py -- [set] [mech]

This overwrites blender/scenes/*.blend. Once you start sculpting one by hand, save
it somewhere else (for example blender/mech-custom.blend) and export from there.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_bulwark  # noqa: E402
import build_set  # noqa: E402

wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend_dir = HERE / "scenes"
glb_dir = HERE.parent / "public" / "models"
blend_dir.mkdir(exist_ok=True)
glb_dir.mkdir(parents=True, exist_ok=True)

for name, module in (("set", build_set), ("mech", build_bulwark)):
    if not wanted or name in wanted:
        module.build(blend_dir, glb_dir)
