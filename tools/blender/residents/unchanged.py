"""Compare two resident GLB files node by node.

A node is unchanged when its transform, every vertex attribute and index buffer, its
material values and its embedded paint image are byte-identical. Prints the changed, removed
and added node names and fails when a node of the first file changed or is missing.

    python tools/blender/residents/unchanged.py <before.glb> <after.glb>
"""

import hashlib
import json
import struct
import sys


def nodes(path):
    with open(path, "rb") as file:
        glb = file.read()
    length = struct.unpack_from("<I", glb, 12)[0]
    document = json.loads(glb[20:20 + length])
    binary = glb[20 + length + 8:]

    def view(index):
        item = document["bufferViews"][index]
        start = item.get("byteOffset", 0)
        return hashlib.sha256(binary[start:start + item["byteLength"]]).hexdigest()

    def accessor(index):
        item = document["accessors"][index]
        return [view(item["bufferView"]), item["count"], item["type"], item["componentType"]]

    result = {}
    for node in document["nodes"]:
        entry = {key: node[key] for key in ("translation", "rotation", "scale") if key in node}
        entry["children"] = sorted(document["nodes"][child]["name"] for child in node.get("children", []))
        if "mesh" in node:
            entry["primitives"] = []
            for primitive in document["meshes"][node["mesh"]]["primitives"]:
                material = json.loads(json.dumps(document["materials"][primitive["material"]]))
                texture = material.get("pbrMetallicRoughness", {}).pop("baseColorTexture", None)
                if texture is not None:
                    image = document["images"][document["textures"][texture["index"]]["source"]]
                    material["paint"] = view(image["bufferView"])
                entry["primitives"].append({
                    "attributes": {key: accessor(value) for key, value in sorted(primitive["attributes"].items())},
                    "indices": accessor(primitive["indices"]), "material": material})
        result[node["name"]] = entry
    return result


def main():
    before, after = nodes(sys.argv[1]), nodes(sys.argv[2])
    changed = sorted(name for name in before if name in after and before[name] != after[name])
    removed = sorted(name for name in before if name not in after)
    print(json.dumps({"unchanged": len(before) - len(changed) - len(removed), "changed": changed,
                      "removed": removed, "added": sorted(name for name in after if name not in before)}, indent=1))
    sys.exit(1 if changed or removed else 0)


if __name__ == "__main__":
    main()
