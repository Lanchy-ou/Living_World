"""Blockout only. Run with -- /path/to/scratch. Final evidence uses HQ-00."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from house import build


def look(obj):
    obj.rotation_euler = (Vector((0, 0, 1.44)) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def plates(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    block = build("block", 73)
    obj = block.mesh("Paper", dict.fromkeys(("stone", "plaster", "glass", "clay", "edge"), (0, 0, 1, 1)))
    mat = bpy.data.materials.new("Paper")
    nodes = mat.node_tree.nodes
    mat.node_tree.links.new(nodes.new("ShaderNodeVertexColor").outputs[0],
                            nodes.get("Principled BSDF").inputs[0])
    obj.data.materials.append(mat)
    obj.data.materials.append(mat)
    scene.world = bpy.data.worlds.new("Overcast")
    scene.world.color = (0.75, 0.82, 0.95)
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.ops.object.light_add(type='AREA', location=(-3, -4, 7))
    key = bpy.context.object
    key.data.energy = 790
    key.data.size = 4
    look(key)
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 4.6
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 4
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.resolution_percentage = 100
    for name, eye in (("front", (0, -8, 1.44)), ("side", (8, 0, 1.44)),
                      ("quarter", (4.69, -8.83, 11.44)), ("top", (0, 0, 10))):
        cam.location = eye
        look(cam)
        scene.render.filepath = str(out / (name + ".png"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    plates(Path(sys.argv[-1]))
