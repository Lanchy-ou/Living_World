"""Run with Blender --background --factory-startup --python-exit-code 1 --python ... -- ..."""
import argparse
import json
from math import cos, pi, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Color, Vector

ROOT = Path(__file__).resolve().parents[4]
RIG = json.loads((ROOT / "frontend/src/kits/quality/rig.json").read_text())
LIGHTS = {"day": 1.0, "dusk": 0.5, "night": 0.0}
MODES = ["material", "grey", "wire"]
ENGINES = {"eevee": "BLENDER_EEVEE", "cycles": "CYCLES"}


def xyz(triple):
    x, y, z = triple
    return Vector((x, -z, y))


def load_glb(path):
    bpy.ops.import_scene.gltf(filepath=str(path), import_shading="NORMALS")
    return list(bpy.context.selected_objects)


def subject(path, collection):
    if path.suffix.lower() == ".glb":
        return load_glb(path)
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        if collection not in src.collections:
            raise ValueError(f"Name the house with --collection, available: {src.collections}")
        dst.collections = [collection]
    house, = dst.collections
    bpy.context.scene.collection.children.link(house)
    for obj in house.all_objects:
        if obj.type in {"LIGHT", "CAMERA"}:
            obj.hide_render = True
    return list(house.all_objects)


def studio():
    for obj in load_glb(ROOT / "frontend/public/clay/residents.glb"):
        if obj.name == "ella":
            obj.location = xyz(RIG["ella"])
        elif obj.name not in {"ella-face", "ella-clay"}:
            obj.hide_render = True
    bpy.ops.mesh.primitive_plane_add(size=250, location=(0, 0, -0.001))
    bpy.context.object.data.materials.append(matte("Floor", (0.48, 0.445, 0.39)))
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.clip_end = 320
    bpy.context.scene.camera = camera
    return camera


def matte(name, rgb):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = 0.86
    if name == "Wire":
        tree = material.node_tree
        wire = tree.nodes.new("ShaderNodeWireframe")
        wire.use_pixel_size = True
        wire.inputs[0].default_value = 1.15
        mix = tree.nodes.new("ShaderNodeMixRGB")
        mix.inputs[1].default_value = (*rgb, 1)
        mix.inputs[2].default_value = (0.012, 0.022, 0.035, 1)
        tree.links.new(wire.outputs[0], mix.inputs[0])
        tree.links.new(mix.outputs[0], shader.inputs["Base Color"])
    return material


def overrides(objects):
    grey = (0.52,) * 3
    materials = {"grey": matte("Grey", grey), "wire": matte("Wire", grey)}
    slots = []
    for obj in objects:
        if obj.type in {"MESH", "CURVE", "SURFACE", "FONT", "META", "CURVES"}:
            if not obj.material_slots:
                obj.data.materials.append(None)
            for slot in obj.material_slots:
                slots.append((slot, slot.material))

    def apply(mode):
        for slot, original in slots:
            slot.material = materials.get(mode, original)
    return apply


def aim(camera, view):
    yaw, pitch = radians(view["yaw"]), radians(view["pitch"])
    direction = xyz((sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)))
    camera.location = xyz(view["target"]) + direction * 100
    camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = view["height"] * RIG["width"] / RIG["height"]


def linear(code):
    colour = Color(tuple(channel / 255 for channel in bytes.fromhex(code)))
    return Vector(colour.from_srgb_to_scene_linear())


def lamps(scene):
    """Match Watch directions, linear-light interpolation and ratios, with a soft sun."""
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes["Background"]
    sources = []
    for name, angle in [("Key", 5), ("Fill", 22), ("Rim", 12)]:
        bpy.ops.object.light_add(type="SUN")
        lamp = bpy.context.object
        lamp.name = name
        lamp.data.angle = radians(angle)
        lamp.data.use_shadow = name == "Key"
        sources.append(lamp)

    def light(name):
        day = LIGHTS[name]
        twilight = 4 * day * (1 - day)

        def tint(night, noon):
            return linear(night).lerp(linear(noon), day)

        sky.inputs[0].default_value = (*tint("93A8C4", "D5E3F6"), 1)
        sky.inputs[1].default_value = (0.7 + 0.3 * day) / pi
        sun = tint("C4D4EC", "FFEBD0").lerp(linear("FFB786"), twilight)
        presets = [
            ((-0.5, 0.74 - 0.3 * twilight, 0.45), sun, 1.2 + 2.2 * day),
            ((1, 0.7, 0.65), tint("8FB0CF", "DCE9F7"), 0.26 + 0.14 * day),
            ((-0.45, 0.5, -0.74), tint("A9C3E4", "FFF1DC"), 0.5 + 0.55 * day),
        ]
        for lamp, (pos, colour, energy) in zip(sources, presets):
            lamp.rotation_euler = (-xyz(pos)).to_track_quat("-Z", "Y").to_euler()
            lamp.data.color = colour
            lamp.data.energy = energy
    return light


def gpu(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    for backend in ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"):
        if any(device.type == backend for device in prefs.devices):
            prefs.compute_device_type = backend
            for device in prefs.devices:
                device.use = device.type == backend
                if device.use:
                    print("Cycles", backend, device.name, flush=True)
            scene.cycles.device = "GPU"
            if backend == "OPTIX":
                scene.cycles.denoiser = "OPTIX"
            return
    raise RuntimeError("No Cycles GPU available")


def render(args, path, views):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    house = subject(path.resolve(), args.collection)
    apply = overrides(house)
    camera = studio()
    light = lamps(scene)
    scene.render.resolution_x = round(RIG["width"] * RIG["dpr"])
    scene.render.resolution_y = round(RIG["height"] * RIG["dpr"])
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.dither_intensity = 0
    scene.view_settings.view_transform = "AgX"
    scene.eevee.taa_render_samples = 16
    scene.cycles.samples = 64
    scene.cycles.seed = 0
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = True
    for engine in args.engine:
        scene.render.engine = ENGINES[engine]
        if engine == "cycles":
            gpu(scene)
        scene.render.use_persistent_data = engine == "cycles"
        for mode in args.mode:
            apply(mode)
            for view in views:
                aim(camera, RIG["views"][view])
                for time in args.light:
                    light(time)
                    file = args.out / args.task / f"{engine}-{mode}-{view}-{time}.png"
                    scene.render.filepath = str(file.resolve())
                    bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="GLB, .blend or manifest.json")
    parser.add_argument("--collection", help="house collection in .blend")
    parser.add_argument("--task", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--engine", nargs="+", choices=ENGINES, default=["eevee"])
    parser.add_argument("--mode", nargs="+", choices=MODES, default=["material"])
    parser.add_argument("--view", nargs="+", choices=RIG["views"], default=list(RIG["views"]))
    parser.add_argument("--light", nargs="+", choices=LIGHTS, default=["day"])
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.input.suffix == ".json":
        stops = json.loads(args.input.read_text(encoding="utf8"))["stops"]
        groups = {}
        for view in args.view:
            lod = view if view in {"mid", "map"} else "close"
            groups.setdefault(args.input.parent / stops[lod]["file"], []).append(view)
        for path, views in groups.items():
            render(args, path, views)
    else:
        render(args, args.input, args.view)


if __name__ == "__main__":
    main()
