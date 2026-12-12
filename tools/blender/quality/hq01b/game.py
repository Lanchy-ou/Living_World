"""Pack one opaque glTF primitive per stop, with three embedded PNG images."""

import json
import struct
import zlib

import numpy as np


def chunk(tag, data):
    return struct.pack(">I", len(data))+tag+data+struct.pack(">I", zlib.crc32(tag+data))


def png(data):
    h, w, _ = data.shape
    scanlines = np.pad(data[::-1].reshape(h, w*3), ((0, 0), (1, 0)))
    return (bytes.fromhex("89504E470D0A1A0A")
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(scanlines.tobytes(), 6))+chunk(b"IEND", b""))


def sample(image, size, normal):
    k = len(image)//size
    if k == 1:
        return image
    patch = image.reshape(size, k, size, k, 3).mean(axis=(1, 3), dtype=np.float32)
    if normal:
        patch -= 127.5
        patch *= 127.5 / np.maximum(.001, np.linalg.norm(patch, axis=-1, keepdims=True))
        patch += 127.5
    return np.clip(patch.round(), 0, 255).astype(np.uint8)


def pack(out, level, data, faces, maps, manifest):
    size = {"close": 2048, "mid": 1024, "map": 512}[level]
    blob = bytearray()
    views, accessors, images = [], [], []

    def append(raw):
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(raw)))
        blob.extend(raw)
        blob.extend(bytes(-len(raw) % 4))
        return len(views)-1

    def attribute(raw, typ, **options):
        accessors.append(dict(bufferView=append(raw.tobytes()), componentType=5126,
                              count=len(raw), type=typ, **options))
        return len(accessors)-1

    # Rotate the source basis, flip V at the image boundary. glTF and Blender
    # both take the green channel of the normal map as OpenGL +Y.
    xyz = data[:, [0, 2, 1]].copy()
    xyz[:, 2] *= -1
    xyz[:, 1] = np.maximum(xyz[:, 1], 0)
    normal = data[:, [3, 5, 4]].copy()
    normal[:, 2] *= -1
    uv = data[:, 6:].copy()
    uv[:, 1] = 1-uv[:, 1]
    assert np.all(np.isfinite(data))
    assert np.allclose(np.linalg.norm(normal, axis=1), 1, atol=.0002)
    attrs = {
        "POSITION": attribute(xyz, "VEC3", min=xyz.min(0).tolist(), max=xyz.max(0).tolist()),
        "NORMAL": attribute(normal, "VEC3"),
        "TEXCOORD_0": attribute(uv, "VEC2"),
    }
    short = len(xyz) < 65535
    indices = faces.astype("<u2" if short else "<u4")
    accessors.append(dict(bufferView=append(indices.tobytes()), componentType=5123 if short else 5125,
                          count=faces.size, type="SCALAR"))
    for key in ["slip", "normal", "orm"]:
        file = f"{level}-{key}.png"
        image = png(sample(maps[key], size, key == "normal"))
        images.append(dict(bufferView=append(image), mimeType="image/png", name=file))
        manifest["textures"].append(dict(file=file, size=[size, size], format="PNG"))
    pbr = dict(baseColorTexture=dict(index=0), metallicFactor=0,
               metallicRoughnessTexture=dict(index=2))
    material = dict(name="Tern", pbrMetallicRoughness=pbr, normalTexture=dict(index=1),
                    occlusionTexture=dict(index=2), doubleSided=True)
    primitive = dict(attributes=attrs, indices=3, material=0)
    doc = dict(asset=dict(version="2.0", generator="Tern House"), scene=0,
               scenes=[dict(nodes=[0])], nodes=[dict(name="Tern", mesh=0)],
               meshes=[dict(primitives=[primitive])], materials=[material],
               textures=[dict(source=i) for i in range(3)], images=images,
               buffers=[dict(byteLength=len(blob))], bufferViews=views, accessors=accessors)
    raw = json.dumps(doc, separators=(",", ":")).encode()
    raw += b" "*(-len(raw) % 4)
    head = struct.pack("<4sIII4s", b"glTF", 2, len(raw)+len(blob)+28, len(raw), b"JSON")
    path = out/(level+".glb")
    path.write_bytes(head+raw+struct.pack("<I4s", len(blob), b"BIN\0")+blob)
    manifest["stops"][level] = dict(file=path.name, triangles=len(faces))
