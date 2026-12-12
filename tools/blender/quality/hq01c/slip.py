"""Paint the trim sheet in Blender with its bundled NumPy. UVs have a 6 px bleed."""

from pathlib import Path

import bpy
import numpy as np

N = 1024
RECTS = {
    **{f"tile{i}": (256 * i, 0, 256, 256) for i in range(4)},
    "wood": (0, 256, 1024, 160),
    "edge": (0, 416, 1024, 96),
    "stone": (0, 512, 384, 256),
    "glass": (384, 512, 256, 256),
    "clay": (640, 512, 256, 256),
    "metal": (896, 512, 128, 256),
    "plaster": (0, 768, 512, 256),
    "boards": (512, 768, 512, 256),
}
PATCHES = {key: ((x + 6) / N, (y + 6) / N, (w - 12) / N, (h - 12) / N)
           for key, (x, y, w, h) in RECTS.items()}


def bell(x):
    return np.exp(-x * x)


def sheet(seed):
    rng = np.random.default_rng(seed)
    color = np.ones((N, N, 3))
    height = np.zeros((N, N))
    rough = np.ones_like(height)
    for key, (x, y, w, h) in RECTS.items():
        v, u = np.indices((h, w))
        u = (u - 5.5) / (w - 12)
        v = (v - 5.5) / (h - 12)
        # Long, soft changes in the wash alongside crisp cuts and a few tiny pits.
        wash = sum(np.cos(u * rng.uniform(-17, 17) + v * rng.uniform(-15, 15)
                          + rng.uniform(0, 6.28)) for _ in range(10)) / 9
        grain = rng.standard_normal((h, w))
        pit = np.maximum(-grain - 2.15, 0)
        pigment = 0.906 + 0.092 * wash + 0.019 * grain - 0.2 * pit
        relief = 0.29 * wash + 0.063 * grain - 0.31 * pit
        drag = 0.81
        tint = (1, 1, 1)
        if key.startswith("tile"):
            # Recessed hand-cut border and a rubbed, brighter bottom edge.
            d = np.minimum(np.minimum(u, 1 - u), v)
            toe = np.maximum(abs(u - 0.5) - 0.31, 0) * 0.54
            line = v - toe + wash * 0.009
            relief += 1.9 * np.tanh(d * 22) - 0.8 * bell((line - 0.087) * 85)
            pigment += 0.18 * bell((line - 0.054) * 25) - 0.18 * bell((line - 0.087) * 90)
            pigment -= 0.25 * np.clip((v - 0.47) / 0.34, 0, 1) + 0.205 * bell(d * 22)
            for _ in range(13):
                u0, v0 = rng.uniform(0, 1), rng.uniform(0.13, 0.75)
                streak = bell((u - u0 + 0.016 * wash) * rng.uniform(45, 165))
                stroke = streak * bell((v - v0) * rng.uniform(4, 16))
                relief += 0.28 * stroke
                pigment += rng.choice([-0.12, 0.15]) * stroke
            drag = 0.68 - 0.18 * bell((line - 0.048) * 19)
            tint = (0.87, 1, 1)
        elif key in ("wood", "boards"):
            across, along = (v, u) if key == "wood" else (u, v)
            knots = np.hypot((along - 0.31) * 19, (across - 0.39) * 8)
            flow = across + 0.028 * wash + (across - 0.39) * bell(knots * 0.54)
            fibres = np.sin(86 * flow + 2.3 * np.sin(47 * flow + along * 4))
            cut = np.maximum(fibres, 0) ** 8
            pigment += 0.054 * np.sin(24 * flow) - 0.147 * cut - 0.27 * bell(knots * 1.6)
            relief -= 0.33 * cut
            if key == "boards":
                joint = np.abs((u * 8 + 0.5) % 1 - 0.5)
                pigment -= 0.36 * bell(joint * 17)
                relief -= 2 * bell(joint * 17)
            tint = (1, 0.98, 0.95)
        elif key == "stone":
            pigment += wash * 0.083 - pit * 0.14
            relief *= 3.8
            drag = 0.93
        elif key == "glass":
            glint = bell((u - v * 0.52 + 0.035) * 15) + 0.5 * bell((u - v * 0.52 - 0.08) * 41)
            glint += 0.52 * bell((u - v * 0.52 - 0.48) * 23)
            pigment = 1 - 0.31 * v ** 2 + 0.23 * glint
            relief *= 0.15
            drag = 0.32
            tint = np.stack([np.ones_like(v), 1.06 - 0.48 * v + 0.16 * glint,
                             1.09 - 0.61 * v + 0.32 * glint], axis=-1)
        elif key == "clay":
            # A handful of coarse inclusions on fired clay.
            flecks = np.random.default_rng(seed + 1)
            for u0, v0, radius in flecks.uniform((0, 0, 0.002), (1, 1, 0.009), (142, 3)):
                dot = bell(np.hypot(u - u0, v - v0) / radius)
                pigment -= 0.39 * dot
                relief -= 0.63 * dot
        elif key == "metal":
            drag = 0.37
            relief *= 0.58
        elif key == "plaster":
            relief *= 2.5
            pigment += 0.033 * wash - 0.05 * pit
        elif key == "edge":
            pigment *= 0.88 + 0.09 * v
            drag = 0.71
        target = np.s_[y:y + h, x:x + w]
        color[target] = pigment[..., None] * tint
        height[target] = relief
        rough[target] = drag + 0.05 * wash + 0.026 * grain
    dy, dx = np.gradient(height)
    normal = np.stack([-dx, -dy, np.ones_like(dx)], axis=-1)
    normal = 0.5 + 0.5 * normal / np.linalg.norm(normal, axis=-1, keepdims=True)
    packed = np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], axis=-1)
    return {"wash": color, "cut": normal, "drag": packed}


def image(path: Path, pixels):
    h, w, _ = pixels.shape
    img = bpy.data.images.new(path.stem, w, h, alpha=False, is_data=True)
    img.pixels.foreach_set(np.dstack((np.clip(pixels, 0, 1), np.ones((h, w)))).astype('f').ravel())
    img.file_format = "PNG"
    img.filepath_raw = str(path)
    img.save()
    if path.stem == "wash":
        img.colorspace_settings.name = 'sRGB'
    return img


def materials(stop, directory, seed):
    body = bpy.data.materials.new("Salt wash")
    glass = bpy.data.materials.new("Lamplight")
    pane = glass.node_tree.nodes.get("Principled BSDF")
    pane.inputs["Emission Color"].default_value = (1, 0.36, 0.062, 1)
    pane.inputs["Emission Strength"].default_value = 0.26
    pane.inputs["Roughness"].default_value = 0.32
    if stop != "map":
        tree = body.node_tree
        bsdf = tree.nodes.get("Principled BSDF")
        maps = {}
        for name, im in sheet(seed).items():
            # Downsample inside the bleed. Mid reads the same sheet at half scale.
            if stop == "mid":
                im = im.reshape(N // 2, 2, N // 2, 2, 3).mean(axis=(1, 3))
            tex = tree.nodes.new("ShaderNodeTexImage")
            tex.image = image(directory / f"{name}.png", im)
            maps[name] = tex.outputs[0]
        tree.links.new(maps["wash"], bsdf.inputs["Base Color"])
        lights = glass.node_tree
        panes = lights.nodes.new("ShaderNodeTexImage")
        panes.image = maps["wash"].node.image
        lights.links.new(panes.outputs[0], pane.inputs["Base Color"])
        normal = tree.nodes.new("ShaderNodeNormalMap")
        tree.links.new(maps["cut"], normal.inputs["Color"])
        tree.links.new(normal.outputs[0], bsdf.inputs["Normal"])
        separate = tree.nodes.new("ShaderNodeSeparateColor")
        tree.links.new(maps["drag"], separate.inputs[0])
        tree.links.new(separate.outputs[1], bsdf.inputs["Roughness"])
        tree.links.new(separate.outputs[2], bsdf.inputs["Metallic"])
    else:
        body.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.8
    return body, glass
