"""Unscored orthographic design sheet. Read the HQ-00 setup, keep the rig files intact."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rig import render

# Only the design elevations need additional directions. Scored images all use render.py directly.
ANGLES = {"front": (0, 0), "side": (90, 0), "top": (0, 90), "street": (28, 45)}
work = Path(sys.argv[sys.argv.index("--") + 1])
baseline = render.ROOT / "frontend/specimens/quality/baseline/close.glb"
for name, source in [("baseline", baseline), ("mass", work / "close-0.blend")]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    render.subject(source, "Tidekeeper")
    camera = render.studio()
    render.lamps(scene)("day")
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 4
    scene.cycles.use_denoising = True
    scene.render.use_persistent_data = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = round(render.RIG["width"] * render.RIG["dpr"])
    scene.render.resolution_y = round(render.RIG["height"] * render.RIG["dpr"])
    scene.render.dither_intensity = 0
    scene.view_settings.view_transform = "AgX"
    for angle, (yaw, pitch) in ANGLES.items():
        render.aim(camera, {**render.RIG["views"]["close"], "yaw": yaw, "pitch": pitch})
        scene.render.filepath = str(work / "sketch" / f"{name}-{angle}.png")
        bpy.ops.render.render(write_still=True)
