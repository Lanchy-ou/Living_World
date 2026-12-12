"""Test the eight original, live fruit poses, singly hidden at unchanged lighting."""

import argparse
import json
import sys
from base64 import b64decode
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hq05"))
from capture import STOPS, studio
from plates import FONT, INK, PAPER, SMALL, save

FRUIT = """
async ([lod,variant]) => {
  const {rig}=study;
  await study.show({board:"studio",subject:"tree_fruit",lod,variant,light:"day"});
  const apples=rig.scene.getObjectByName("apple");
  if (apples.count!==8) throw Error("Missing fruit");
  const gl=rig.renderer.getContext(), w=gl.drawingBufferWidth, h=gl.drawingBufferHeight;
  function pixels() {
    rig.paint();
    const rgba=new Uint8Array(w*h*4);
    gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
    return new Uint32Array(rgba.buffer);
  }
  const image=study.photo(), all=pixels(), matrix=apples.instanceMatrix, counts=[];
  for(let i=0;i<apples.count;i++) {
    const k=16*i, old=matrix.array[k+12];
    matrix.array[k+12]=999;
    matrix.needsUpdate=true;
    const missing=pixels();
    matrix.array[k+12]=old;
    matrix.needsUpdate=true;
    let n=0;
    for(let j=0;j<missing.length;j++) if (missing[j]!==all[j]) n++;
    counts.push(n);
  }
  const restored=pixels();
  if(!restored.every((x,i)=>x===all[i])) throw Error("Fruit matrix not restored");
  return {counts,image};
}
"""


def test(where, out):
    where.mkdir(exist_ok=True, parents=True)
    plate = Image.new("RGB", (964, 939), PAPER)
    draw = ImageDraw.Draw(plate)
    draw.text((22, 17), "Picking side    /    all eight slots", font=FONT, fill=INK)
    table = {}
    with studio(["hq11"], where / "server.log") as page:
        page.goto(page.url + "&fruit")
        page.wait_for_function("window.study !== undefined", timeout=60000)
        for stop, crop, y in zip(
            STOPS,
            [(785, 452, 1215, 858), (871, 547, 1129, 784), (935, 579, 1065, 706)],
            [72, 516, 790],
            strict=True,
        ):
            for j, version in enumerate(("original", "hq11")):
                data = page.evaluate(FRUIT, [stop, version])
                table[f"{stop}-{version}"] = data["counts"]
                print(stop, version, data["counts"])
                assert min(data["counts"]) > 0, (stop, version, "occluded apple")
                raw = b64decode(data["image"].split(",")[1])
                (where / (stop + "-" + version + ".png")).write_bytes(raw)
                image = Image.open(BytesIO(raw)).convert("RGB").crop(crop)
                x = 22 + j * 470
                draw.text((x, y - 22), stop.upper() + "  /  " + version.upper(), font=SMALL, fill=INK)
                plate.paste(image, (x + (430 - image.width) // 2, y))
        (where / "fruit.json").write_text(json.dumps(table, indent=2) + "\n", encoding="utf8")
    save(plate, out / "fruit.webp", 92)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    test(args.input, args.out)
