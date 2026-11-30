"""Render the exported GLB with orthographic cameras and a transparent film."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def render(glb, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 5
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.72, .72, .72, 1)
    bpy.ops.object.light_add(type="AREA", location=(-2, -3, 4))
    key = bpy.context.object
    key.rotation_euler = (-key.location).to_track_quat("-Z", "Y").to_euler()
    key.data.energy = 215
    key.data.shape, key.data.size = "DISK", 3
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    scene.camera = camera
    camera.data.type = "ORTHO"
    scene.render.resolution_x, scene.render.resolution_y = 400, 700
    scene.render.resolution_percentage = 100
    for name, sheet_height, tiles in [("ella", 642, 1), ("mia", 617, 1), ("ryan", 650, 1.05)]:
        root = bpy.data.objects[name]
        center = root.location + Vector((0, 0, tiles / 2))
        camera.data.ortho_scale = tiles * 700 / sheet_height
        # Ella faces left on the sheet, Mia and Ryan face right.
        side = 90 if name == "ella" else -90
        for view, yaw in [("front", 0), ("side", side), ("back", 180)]:
            a = math.radians(yaw)
            camera.location = center + Vector((4 * math.sin(a), -4 * math.cos(a), 0))
            camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
            # Other lineup members would overlap in profile.
            for other in ("ella", "mia", "ryan"):
                for part in bpy.data.objects[other].children_recursive:
                    part.hide_render = other != name
            scene.render.filepath = str(output / f"{name}-{view}.png")
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render(*(Path(arg) for arg in sys.argv[sys.argv.index("--") + 1:]))
