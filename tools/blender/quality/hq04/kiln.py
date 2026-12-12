"""Bake reusable relief, wash and contact maps in part space, independent of the lot."""

from math import cos, sin

import bpy
import numpy as np
import relief  # HQ-01B, horizon integration and normal bake
from slip import image  # HQ-01C, Blender image writer

N = 512
SIZES = {"close": N, "mid": N // 2, "map": 0}
CELLS = {
    **{f"tile{i}": (128 * i, 0, 128, 128) for i in range(4)},
    "wood": (0, 128, 512, 64),
    "edge": (0, 192, 256, 48),
    "wave": (256, 192, 256, 48),
    "boards": (0, 240, 224, 272),
    "glass": (224, 240, 144, 144),
    "clay": (368, 240, 144, 144),
    "metal": (224, 384, 96, 128),
    "stone": (320, 384, 192, 128),
}
PATCHES = {
    name: ((x + 5) / N, (y + 5) / N, (w - 10) / N, (h - 10) / N) for name, (x, y, w, h) in CELLS.items()
}


def textures():
    return [
        {"file": f"{stop}.glb#{name}.png", "size": [side, side], "format": "PNG"}
        for stop, size in SIZES.items()
        if size
        for name, side in (("wash", size), ("press", size), ("orm", size // 2))
    ]


def soft(x):
    return np.exp(-x * x)


def stock(key, rng, w, h):
    """A local mould in tile units. Cut through the wash, keeping slip in the furrows."""
    v, u = np.indices((h, w))
    u = (u - 4.5) / (w - 10)
    v = (v - 4.5) / (h - 10)
    wash = (
        sum(
            np.cos(u * rng.uniform(-18, 18) + v * rng.uniform(-20, 20) + rng.uniform(0, 6.28))
            for _ in range(11)
        )
        / 9
    )
    sand = rng.standard_normal((h, w))
    pits = np.maximum(-sand - 2, 0)
    colour = 0.915 + 0.074 * wash + 0.02 * sand - 0.24 * pits
    # Heights start in texels so a chip is always represented at the bake resolution.
    z = 0.36 * wash + 0.067 * sand - 0.36 * pits
    drag = 0.79 + 0.065 * wash + 0.022 * sand
    tint = (1, 1, 1)
    if key.startswith("tile"):
        line = v - 0.111 * abs(2 * u - 1) ** 3 + 0.008 * wash
        side = np.minimum(u, 1 - u)
        z += 1.2 * np.tanh(20 * side) + 0.64 * soft(39 * (line - 0.033)) - 0.43 * soft(74 * (line - 0.074))
        colour += 0.14 * soft(30 * (line - 0.043)) - 0.17 * soft(58 * (line - 0.076))
        colour -= 0.183 * np.clip((v - 0.51) / 0.26, 0, 1) + 0.119 * soft(26 * side)
        # A comb dragged up the slope and lifted before the head.
        stroke = u + 0.01 * np.sin(v * 9 + u * 4) + 0.004 * wash
        marks = (0.5 + 0.5 * np.cos(119 * stroke)) ** 6 * soft((v - 0.4) * 3)
        z -= 0.28 * marks
        colour -= 0.071 * marks
        drag -= 0.04 + 0.13 * soft((line - 0.05) * 18)
        if key == "tile3":
            # Five ribs in a small impressed cockle. Give each rib a rounded end.
            x, y = u - 0.51, (v - 0.176) * 1.21
            cut = np.zeros_like(z)
            for i in range(-2, 3):
                angle = i * 0.442
                length = 0.199 - 0.014 * i * i
                along = np.clip(y * cos(angle) + x * sin(angle), 0.022, length)
                width = 0.008 + 0.064 * along
                cut = np.maximum(cut, soft(np.hypot(x - along * sin(angle), y - along * cos(angle)) / width))
            z -= 1.91 * cut
            colour -= 0.285 * cut
        tint = (0.9, 1, 1)
    elif key in ("boards", "wood"):
        along, cross = (v, u) if key == "boards" else (u, v)
        grain = cross + 0.018 * wash + 0.013 * np.cos(9 * along + 17 * cross)
        groove = (0.5 + 0.5 * np.sin(grain * (348 if key == "boards" else 44) + 1.3 * wash)) ** 7
        z -= 0.39 * groove
        colour -= 0.106 * groove
        if key == "boards":
            seam = abs((u * 7 + 0.5) % 1 - 0.5)
            z -= 2.47 * soft(seam * 12)
            colour -= 0.338 * soft(seam * 18)
            colour += 0.035 * np.cos(31 * u)
    elif key == "glass":
        light = soft((u - 0.55 * v + 0.06) * 14) + 0.49 * soft((u - 0.55 * v - 0.047) * 31)
        light += 0.45 * soft((u - 0.55 * v - 0.49) * 13)
        edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
        colour = 1 - 0.25 * v + 0.32 * light - 0.21 * soft(11 * edge)
        tint = np.stack(
            (np.ones_like(v), 1.09 - 0.44 * v + 0.16 * light, 1.14 - 0.58 * v + 0.3 * light), axis=-1
        )
        z *= 0.12
    elif key == "clay":
        for a, c, size in rng.uniform((0, 0, 0.003), (1, 1, 0.013), (88, 3)):
            mark = soft(np.hypot(u - a, v - c) / size)
            colour -= 0.35 * mark
            z -= 0.39 * mark
        z += 0.23 * np.sin(91 * u + 2 * wash)
    elif key == "metal":
        z *= 0.51
        tint = (0.98 + 0.12 * wash[..., None]) * np.array([0.989, 1, 0.99])
        drag -= 0.215
    elif key == "wave":
        line = 0.502 + 0.168 * np.sin(38 * u + 0.11 * wash)
        cut = soft((v - line) * 20) + soft((v - line - 0.126) * 21) * 0.68
        z -= 1.05 * cut
        colour -= 0.27 * cut
    elif key == "stone":
        z *= 2.45
        colour -= 0.085 * pits
        drag += 0.085
    else:
        colour *= 0.935
    normal, ao, curvature = relief.bake(z / N, (w - 1) / N, (h - 1) / N, None)
    wash = (colour + 0.19 * curvature)[..., None] * tint
    orm = np.stack([ao, drag, np.zeros_like(ao)], axis=-1)
    return wash, normal * 0.5 + 0.5, orm


def sheets(seed, size):
    rng = np.random.default_rng(seed)
    maps = [np.empty((N, N, 3)) for _ in range(3)]
    for key, (x, y, w, h) in CELLS.items():
        for sheet, cell in zip(maps, stock(key, rng, w, h)):
            sheet[y : y + h, x : x + w] = cell
    for name, sheet in zip(("wash", "press", "orm"), maps):
        side = size // 2 if name == "orm" else size
        ratio = N // side
        yield name, sheet.reshape(side, ratio, side, ratio, 3).mean(axis=(1, 3))


def materials(stop, scratch, seed):
    body = bpy.data.materials.new("Fired slip")
    glass = bpy.data.materials.new("Amber")
    pane = glass.node_tree.nodes.get("Principled BSDF")
    pane.inputs["Emission Color"].default_value = (1, 0.473, 0.134, 1)
    pane.inputs["Emission Strength"].default_value = 0.175
    pane.inputs["Roughness"].default_value = 0.33
    tree = body.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.82
    if stop == "map":
        return body, glass
    directory = scratch / stop
    directory.mkdir(parents=True, exist_ok=True)
    maps = {}
    for name, pixels in sheets(seed, SIZES[stop]):
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.image = image(directory / f"{name}.png", pixels)
        maps[name] = tex.outputs[0]
    tree.links.new(maps["wash"], shader.inputs["Base Color"])
    window = glass.node_tree.nodes.new("ShaderNodeTexImage")
    window.image = maps["wash"].node.image
    glass.node_tree.links.new(window.outputs[0], pane.inputs["Base Color"])
    normal = tree.nodes.new("ShaderNodeNormalMap")
    tree.links.new(maps["press"], normal.inputs["Color"])
    tree.links.new(normal.outputs[0], shader.inputs["Normal"])
    channels = tree.nodes.new("ShaderNodeSeparateColor")
    tree.links.new(maps["orm"], channels.inputs[0])
    tree.links.new(channels.outputs[1], shader.inputs["Roughness"])
    tree.links.new(channels.outputs[2], shader.inputs["Metallic"])
    # Blender glTF's reserved output encodes AO for direct use by Three.js.
    output = tree.nodes.new("ShaderNodeGroup")
    group = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    group.interface.new_socket(name="Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    output.node_tree = group
    tree.links.new(channels.outputs[0], output.inputs[0])
    return body, glass
