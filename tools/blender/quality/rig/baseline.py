"""Extract the three original GLB primitives without re-exporting or rounding them."""
import argparse
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "frontend/specimens/quality/baseline"


def extract(source, binary, suffix, file):
    node = next(n for n in source["nodes"] if n["name"] == "shore_cottage" + suffix)
    mesh = source["meshes"][node["mesh"]]
    accessors, views, data = [], [], bytearray()

    def take(index):
        accessor = source["accessors"][index].copy()
        view = source["bufferViews"][accessor["bufferView"]].copy()
        offset = view.get("byteOffset", 0)
        data.extend(bytes(-len(data) % 4))
        view["byteOffset"] = len(data)
        data.extend(binary[offset:offset + view["byteLength"]])
        accessor["bufferView"] = len(views)
        views.append(view)
        accessors.append(accessor)
        return len(accessors) - 1

    primitive, = mesh["primitives"]
    primitive["attributes"] = {name: take(i) for name, i in primitive["attributes"].items()}
    primitive["indices"] = take(primitive["indices"])
    gltf = dict(asset=source["asset"], scene=0, scenes=[{"nodes": [0]}],
                nodes=[dict(node, mesh=0)], meshes=[mesh], materials=source["materials"],
                accessors=accessors, bufferViews=views, buffers=[{"byteLength": len(data)}])
    text = json.dumps(gltf, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    data.extend(bytes(-len(data) % 4))
    total = 28 + len(text) + len(data)
    file.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, total, len(text), b"JSON")
                     + text + struct.pack("<I4s", len(data), b"BIN\0") + data)
    return {"file": file.name, "triangles": accessors[primitive["indices"]]["count"] // 3}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("village", type=Path)
    raw = parser.parse_args().village.read_bytes()
    if raw != (ROOT / "frontend/specimens/clay/village.glb").read_bytes():
        parser.error("village.glb differs from the checked-in kit")
    size, = struct.unpack_from("<I", raw, 12)
    source = json.loads(raw[20:20 + size])
    OUT.mkdir(parents=True, exist_ok=True)
    stops = {name: extract(source, raw[28 + size:], suffix, OUT / f"{name}.glb")
             for name, suffix in [("close", ""), ("mid", "_mid"), ("map", "_map")]}
    manifest = dict(id="baseline", title="Shore cottage", approach="VIS-10 · Copper Cove",
                    watchClay=True, stops=stops, textures=[], footprint=[3, 2],
                    anchor="centred, ground y=0, street +Z")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                       encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
