"""HQ-00 design plates. The three orthogonal projections are for blockout only."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1] / "rig"))
import render as rig
from house import build


def paper():
    block = build("block", 73)
    obj = block.mesh("Paper", dict.fromkeys(("stone", "plaster", "glass", "clay", "edge"), (0, 0, 1, 1)))
    mat = bpy.data.materials.new("Paper")
    nodes = mat.node_tree.nodes
    mat.node_tree.links.new(nodes.new("ShaderNodeVertexColor").outputs[0],
                            nodes.get("Principled BSDF").inputs[0])
    obj.data.materials.append(mat)
    obj.data.materials.append(mat)


def plates(out, name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    if name == "baseline":
        rig.subject(rig.ROOT / "frontend/specimens/quality/baseline/close.glb", None)
    else:
        paper()
    cam = rig.studio()
    rig.lamps(scene)("day")
    scene.render.engine = 'CYCLES'
    rig.gpu(scene)
    scene.cycles.samples = 5
    scene.cycles.seed = 0
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = True
    scene.render.resolution_x = round(rig.RIG["width"] * rig.RIG["dpr"])
    scene.render.resolution_y = round(rig.RIG["height"] * rig.RIG["dpr"])
    scene.render.resolution_percentage = 100
    scene.render.dither_intensity = 0
    scene.view_settings.view_transform = "AgX"
    scene.render.use_persistent_data = True
    for label, yaw, pitch in (("front", 0, 0), ("side", 90, 0), ("quarter", 28, 45), ("top", 0, 90)):
        rig.aim(cam, dict(rig.RIG["views"]["close"], yaw=yaw, pitch=pitch))
        scene.render.filepath = str(out / name / (label + ".png"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    for subject in ("baseline", "paper"):
        plates(Path(sys.argv[-1]), subject)
