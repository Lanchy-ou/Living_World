"""Pack a Blender GLB as shared material sheets and true linked mesh parts."""

import hashlib
import json
import math
import struct
from pathlib import Path

STOPS = ("close", "mid", "map")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def decode(data):
    magic, version, size, n, kind = struct.unpack_from("<4sIII4s", data)
    assert (magic, version, size, kind) == (b"glTF", 2, len(data), b"JSON")
    assert struct.unpack_from("<I4s", data, 20 + n) == (len(data) - 28 - n, b"BIN\0")
    return json.loads(data[20 : 20 + n]), data[28 + n :]


def encode(doc, blob):
    text = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    text += b" " * (-len(text) % 4)
    header = struct.pack("<4sIII4s", b"glTF", 2, 28 + len(text) + len(blob), len(text), b"JSON")
    return header + text + struct.pack("<I4s", len(blob), b"BIN\0") + blob


def view_data(doc, blob, i):
    view = doc["bufferViews"][i]
    start = view.get("byteOffset", 0)
    return blob[start : start + view["byteLength"]]


def signature(doc, blob, primitive):
    """Content identity including typed layout. A material choice goes in the draw key."""
    h = hashlib.sha256()
    for semantic, index in sorted({**primitive["attributes"], "indices": primitive["indices"]}.items()):
        acc = doc["accessors"][index]
        h.update(
            json.dumps(
                [semantic, acc["componentType"], acc["type"], acc["count"], acc.get("normalized", False)]
            ).encode()
        )
        h.update(view_data(doc, blob, acc["bufferView"]))
    return h.hexdigest()


def externalize(doc, blob, stop, sheets):
    """Only HQ-05 owns sheets. Other batches re-bake in scratch and compare."""
    omitted = set()
    for img in doc.get("images", []):
        index = img.pop("bufferView")
        omitted.add(index)
        file = f"{stop}-{img['name']}.png"
        img["uri"] = "../hq05/" + file
        data = view_data(doc, blob, index)
        if file in sheets:
            assert sheets[file] == data, f"material drift in {file}"
        sheets[file] = data
    new = bytearray()
    views, lookup = [], {}
    for i, view in enumerate(doc["bufferViews"]):
        if i in omitted:
            continue
        lookup[i] = len(views)
        views.append({**view, "byteOffset": len(new)})
        new.extend(view_data(doc, blob, i))
        new.extend(bytes(-len(new) % 4))
    for acc in doc["accessors"]:
        acc["bufferView"] = lookup[acc["bufferView"]]
    doc["bufferViews"] = views
    doc["buffers"] = [{"byteLength": len(new)}]
    return bytes(new)


def doorway(name, number, door):
    return socket(f"{name}_door_{number}", door)


def socket(name, transform):
    x, y, z, degrees = transform
    a = math.radians(degrees) / 2
    return {"name": name, "translation": [x, z, -y], "rotation": [0, math.sin(a), 0, math.cos(a)]}


def pack(source, output, stop, sheets, row, transforms):
    doc, blob = decode(source)
    blob = externalize(doc, blob, stop, sheets)
    # One Blender mesh per part, one glTF node per fitting. Strip session-specific suffixes.
    nodes = []
    triangles = 0
    for node in doc["nodes"]:
        mesh = doc["meshes"][node["mesh"]]
        label = node["name"].split(".")[0]
        mesh["name"] = label
        placements = transforms.get(label, [{}])
        for primitive in mesh["primitives"]:
            triangles += doc["accessors"][primitive["indices"]]["count"] // 3 * len(placements)
        mesh["extras"] = {"batch": "/".join(signature(doc, blob, p) for p in mesh["primitives"])}
        for n, place in enumerate(placements):
            nodes.append({"mesh": node["mesh"], "name": label if n == 0 else f"{label}_{n}", **place})
    nodes.extend(doorway(row["node"], i, d) for i, d in enumerate(row.get("doors", [])))
    nodes.extend(row.get("sockets", []))
    doc["nodes"] = nodes
    doc["scenes"][0]["nodes"] = list(range(len(nodes)))
    data = encode(doc, blob)
    output.write_bytes(data)
    count = sum(len(m["primitives"]) for m in doc["meshes"])
    print(output.name, triangles, "triangles", count, "primitives", len(data), "bytes", flush=True)
    return {
        "file": output.name,
        "triangles": triangles,
        "primitives": count,
        "bytes": len(data),
        "sha256": digest(data),
    }


def catalogue(root):
    assets = root / "frontend" / "specimens" / "clay"
    source = {}
    for name in ("village", "town", "biomes", "lands"):
        data = json.loads((assets / f"{name}.catalogue.json").read_bytes())
        for row in data if isinstance(data, list) else data["pieces"]:
            source[row["node"]] = {"kit": name, **row}
    return source


def write_json(path: Path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")
