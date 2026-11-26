"""Frozen evaluator: BOP-format segmentation predictions vs COCO ground truth.

Usage:
  python eval/evaluate.py --pred experiments/E001_noctis/predictions.json --split dev \
      [--exp-id E001 --method noctis --variant default --append]

Prints and saves metrics.json next to the predictions. Do not modify (see program.md).
"""
import argparse, contextlib, io, json
from pathlib import Path

import numpy as np
from pycocotools import mask as mask_utils
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

ROOT = Path(__file__).resolve().parents[1]


def load_split(split):
    lines = (ROOT / "data" / "splits" / f"{split}.txt").read_text().split()
    return {(int(a), int(b)) for a, b in zip(lines[0::2], lines[1::2])}


def evaluate(gt_path, pred_path, split):
    gt_data = json.loads(Path(gt_path).read_text())
    # pycocotools treats annotation id 0 as "unmatched" -> renumber annotations from 1
    for i, ann in enumerate(gt_data["annotations"], start=1):
        ann["id"] = i
    gt = COCO()
    gt.dataset = gt_data
    with contextlib.redirect_stdout(io.StringIO()):
        gt.createIndex()
    frames = load_split(split)
    key_to_id = {(im["scene_id"], im["image_id"]): im["id"] for im in gt.dataset["images"]}
    img_ids = [key_to_id[k] for k in frames if k in key_to_id]
    missing = len(frames) - len(img_ids)
    if missing:
        raise SystemExit(f"{missing} split frames have no GT image entry")

    preds, times = [], {}
    for p in json.loads(Path(pred_path).read_text()):
        k = (int(p["scene_id"]), int(p["image_id"]))
        if k not in frames:
            continue
        iid = key_to_id[k]
        seg = dict(p["segmentation"])
        if isinstance(seg["counts"], list):  # uncompressed RLE -> compressed
            seg = mask_utils.frPyObjects(seg, *seg["size"])
        preds.append({"image_id": iid, "category_id": int(p["category_id"]),
                      "score": float(p["score"]), "segmentation": seg})
        times[iid] = float(p.get("time", np.nan))

    m = {"n_images": len(img_ids), "n_gt": len(gt.getAnnIds(imgIds=img_ids)),
         "n_pred": len(preds)}
    if not preds:
        m.update(AP=0.0, AP50=0.0, AP75=0.0, AP_small=0.0, recall=0.0,
                 mean_best_iou=0.0, per_object_AP={}, sec_per_img=float("nan"))
        return m

    with contextlib.redirect_stdout(io.StringIO()):
        dt = gt.loadRes(preds)
        ev = COCOeval(gt, dt, "segm")
        ev.params.imgIds = img_ids
        ev.evaluate(); ev.accumulate(); ev.summarize()
    s = ev.stats  # -1 means "no GT in this bucket"
    pct = lambda v: round(100 * v, 2) if v >= 0 else None
    m.update(AP=pct(s[0]), AP50=pct(s[1]), AP75=pct(s[2]), AP_small=pct(s[3]),
             recall=pct(s[8]))

    # per-object AP (IoU .50:.95, all areas, maxDets=100)
    prec = ev.eval["precision"][:, :, :, 0, -1]
    per_obj = {}
    for ci, cat_id in enumerate(ev.params.catIds):
        p = prec[:, :, ci]
        p = p[p > -1]
        if p.size:
            name = gt.cats[cat_id].get("name", str(cat_id))
            per_obj[name] = round(100 * float(p.mean()), 2)
    m["per_object_AP"] = per_obj

    # mean best IoU: for each GT instance, best IoU with any same-class prediction (0 if none)
    best = []
    for iid in img_ids:
        for ann in gt.loadAnns(gt.getAnnIds(imgIds=iid)):
            g = gt.annToRLE(ann)
            cands = [d["segmentation"] for d in dt.loadAnns(dt.getAnnIds(imgIds=iid))
                     if d["category_id"] == ann["category_id"]]
            best.append(float(mask_utils.iou(cands, [g], [0]).max()) if cands else 0.0)
    m["mean_best_iou"] = round(100 * float(np.mean(best)), 2) if best else None

    t = [v for v in times.values() if not np.isnan(v)]
    m["sec_per_img"] = round(float(np.mean(t)), 3) if t else None
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred", required=True)
    ap.add_argument("--split", default="dev", choices=["dev", "test"])
    ap.add_argument("--gt", default=str(ROOT / "data" / "gt" / "gt_coco.json"))
    ap.add_argument("--exp-id"); ap.add_argument("--method"); ap.add_argument("--variant", default="")
    ap.add_argument("--append", action="store_true", help="append a row to experiments/results.tsv")
    a = ap.parse_args()

    m = evaluate(a.gt, a.pred, a.split)
    out = Path(a.pred).with_name(f"metrics_{a.split}.json")
    out.write_text(json.dumps(m, indent=2))
    print(json.dumps(m, indent=2))

    if a.append:
        info_p = Path(a.pred).with_name("run_info.json")
        info = json.loads(info_p.read_text()) if info_p.exists() else {}
        import datetime
        row = [a.exp_id or "", datetime.date.today().isoformat(), a.method or info.get("method", ""),
               a.variant or info.get("variant", ""), info.get("inputs", ""), info.get("templates", ""),
               a.split, m["AP"], m["AP50"], m["AP75"], m["AP_small"], m["mean_best_iou"], m["recall"],
               m["sec_per_img"], info.get("peak_vram_gb", ""), "", info.get("commit", ""), ""]
        with open(ROOT / "experiments" / "results.tsv", "a") as f:
            f.write("\t".join("" if v is None else str(v) for v in row) + "\n")


if __name__ == "__main__":
    main()
