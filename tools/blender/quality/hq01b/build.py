"""Headless Blender entry point. Scratch is always explicit."""

import argparse
import json
import math
from pathlib import Path
import struct
import sys
import zlib

import bpy
from mathutils import Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import Clay
from house import sculpt
from stamps import Atlas


def chunk(tag, data):
    return struct.pack(">I", len(data))+tag+data+struct.pack(">I", zlib.crc32(tag+data))


def png(data):
    h, w, _ = data.shape
    scanlines = np.pad(data[::-1].reshape(h, w*3), ((0, 0), (1, 0)))
    return (bytes.fromhex("89504E470D0A1A0A")
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(scanlines.tobytes(), 6))+chunk(b"IEND", b""))


def material(out):
    mat = bpy.data.materials.new("Slip and burnish")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    clay = nodes.get("Principled BSDF")
    for key in ["slip", "orm"]:
        image = bpy.data.images.load(str(out/(key+".png")))
        image.colorspace_settings.name = "sRGB" if key == "slip" else "Non-Color"
        image.pack()
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image
        if key == "slip":
            link(tex.outputs[0], clay.inputs["Base Color"])
        else:
            split = nodes.new("ShaderNodeSeparateColor")
            link(tex.outputs[0], split.inputs[0])
            link(split.outputs[1], clay.inputs["Roughness"])
    return mat


def blender_mesh(data, faces, out, level):
    mesh = bpy.data.meshes.new("Tern House")
    mesh.vertices.add(len(data))
    mesh.vertices.foreach_set("co", data[:, :3].copy().ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set("vertex_index", faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, 3, dtype=np.int32))
    mesh.update()
    mesh.shade_smooth()
    layer = mesh.uv_layers.new(name="Slab")
    layer.uv.foreach_set("vector", data[faces.ravel(), 6:].ravel())
    if level != "high":
        mesh.normals_split_custom_set_from_vertices(data[:, 3:6].tolist())
    mesh.materials.append(material(out))
    coll = bpy.data.collections.new("Tern")
    bpy.context.scene.collection.children.link(coll)
    ob = bpy.data.objects.new("Tern House", mesh)
    coll.objects.link(ob)


def preview(out, level):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 5
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 960
    scene.render.resolution_y = 820
    scene.world = bpy.data.worlds.new("Paper")
    scene.world.color = (.62, .65, .73)
    bpy.ops.mesh.primitive_plane_add(size=60)
    bpy.ops.object.light_add(type="AREA", location=(-3, -4, 7))
    lamp = bpy.context.object
    lamp.data.energy = 690
    lamp.data.shape = "DISK"
    lamp.data.size = 4
    lamp.rotation_euler = (Vector((0, 0, 1))-lamp.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.camera_add()
    camera = scene.camera = bpy.context.object
    camera.data.type = "ORTHO"
    views = {"angle": (4, -7, 4.3), "front": (0, -7, 0), "side": (7, 0, 0), "top": (0, 0, 7)}
    for view, direction in views.items():
        camera.location = Vector(direction)+Vector((0, 0, 1.51))
        camera.rotation_euler = (-Vector(direction)).to_track_quat("-Z", "Y").to_euler()
        camera.data.ortho_scale = 5
        scene.render.filepath = str(out/f"{level}-{view}.png")
        bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--levels", nargs="+", default=["high", "close", "mid", "map"])
    parser.add_argument("--version", type=int, default=2)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    atlas = Atlas(args.version, args.levels == ["block"])
    for level in args.levels:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        model = Clay(level, atlas)
        sculpt(model)
        for key, image in atlas.maps.items():
            (out/f"{key}.png").write_bytes(png(image))
        data = np.concatenate(model.vertices)
        tris = np.concatenate(model.tris)
        del model
        print(level, "triangles", len(tris), data[:, :3].min(0), data[:, :3].max(0), flush=True)
        blender_mesh(data, tris, out, level)
        del data, tris
        bpy.ops.wm.save_as_mainfile(filepath=str(out/f"{level}.blend"), compress=True)
        if args.preview:
            preview(out, level)


if __name__ == "__main__":
    main()
