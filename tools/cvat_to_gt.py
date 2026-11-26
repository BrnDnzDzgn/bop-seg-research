"""Convert a CVAT "COCO 1.0" export into data/gt/gt_coco.json and write dev/test splits.

- Reads scene/frame ids from file names made by prepare_annotation.py (s000001_f000123.png)
- Maps CVAT label names to object ids via data/object_names.json
- Converts polygons and CVAT mask RLEs (exported as iscrowd=1) to normal instance masks
- Parts without a CAD model in data/models/ (obj_XXXXXX.ply) are left out of the GT, because
  no method can predict them yet. Re-run this script after adding their models.

Usage:
  python tools/cvat_to_gt.py path/to/instances_default.json --test-scenes 3 4
  (frames from scenes 3 and 4 become the held-out test split; everything else is dev)
"""
import argparse, json, re
from pathlib import Path

import numpy as np
from pycocotools import mask as mask_utils

ROOT = Path(__file__).resolve().parents[1]
NAME_RE = re.compile(r"s(\d+)_f(\d+)")


def to_rle(seg, h, w):
    if isinstance(seg, list):  # polygons
        rle = mask_utils.merge(mask_utils.frPyObjects(seg, h, w))
    elif isinstance(seg["counts"], list):  # uncompressed RLE
        rle = mask_utils.frPyObjects(seg, h, w)
    else:
        rle = dict(seg)
        if isinstance(rle["counts"], str):
            rle["counts"] = rle["counts"].encode()
    return rle


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cvat_json")
    ap.add_argument("--test-scenes", type=int, nargs="*", default=[])
    a = ap.parse_args()

    src = json.loads(Path(a.cvat_json).read_text())
    name_to_obj = {v: int(k) for k, v in json.loads((ROOT / "data" / "object_names.json").read_text()).items()}
    cvat_cat = {c["id"]: c["name"] for c in src["categories"]}
    unknown = set(cvat_cat.values()) - set(name_to_obj)
    if unknown:
        raise SystemExit(f"CVAT labels not in data/object_names.json: {sorted(unknown)}")

    has_model = {i for i in name_to_obj.values() if (ROOT / "data" / "models" / f"obj_{i:06d}.ply").exists()}
    skipped = {}

    images, id_map, dev, test = [], {}, [], []
    for im in src["images"]:
        m = NAME_RE.search(Path(im["file_name"]).stem)
        if not m:
            raise SystemExit(f"unexpected file name {im['file_name']} (expected s<scene>_f<frame>)")
        scene, frame = int(m.group(1)), int(m.group(2))
        new_id = len(images) + 1
        id_map[im["id"]] = (new_id, im["height"], im["width"])
        images.append({"id": new_id, "scene_id": scene, "image_id": frame, "width": im["width"],
                       "height": im["height"], "file_name": f"{scene:06d}/rgb/{frame:06d}"})
        (test if scene in a.test_scenes else dev).append(f"{scene} {frame}")

    anns = []
    for ann in src["annotations"]:
        if not ann.get("segmentation"):
            continue  # box-only annotation: no mask
        name = cvat_cat[ann["category_id"]]
        if name_to_obj[name] not in has_model:
            skipped[name] = skipped.get(name, 0) + 1
            continue
        iid, h, w = id_map[ann["image_id"]]
        rle = to_rle(ann["segmentation"], h, w)
        area = int(mask_utils.area(rle))
        if area == 0:
            continue
        rle["counts"] = rle["counts"].decode()
        anns.append({"id": len(anns) + 1, "image_id": iid,
                     "category_id": name_to_obj[cvat_cat[ann["category_id"]]],
                     "segmentation": rle, "area": area,
                     "bbox": [float(x) for x in mask_utils.toBbox(rle)], "iscrowd": 0})

    cats = [{"id": i, "name": n} for n, i in sorted(name_to_obj.items(), key=lambda x: x[1]) if i in has_model]
    (ROOT / "data" / "gt").mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "gt" / "gt_coco.json").write_text(json.dumps(
        {"images": images, "annotations": anns, "categories": cats}))
    (ROOT / "data" / "splits").mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "splits" / "dev.txt").write_text("\n".join(dev) + "\n")
    (ROOT / "data" / "splits" / "test.txt").write_text("\n".join(test) + ("\n" if test else ""))

    per_obj = {}
    for x in anns:
        per_obj[x["category_id"]] = per_obj.get(x["category_id"], 0) + 1
    print(f"{len(images)} images ({len(dev)} dev, {len(test)} test), {len(anns)} masks")
    print("masks per object:", {next(c['name'] for c in cats if c['id'] == k): v for k, v in sorted(per_obj.items())})
    if skipped:
        print("left out (no CAD model in data/models yet):", skipped)
    if not test:
        print("WARNING: no test split. Pass --test-scenes to hold out some recordings.")


if __name__ == "__main__":
    main()
