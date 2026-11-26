"""Pick frames to annotate and copy them into one folder for CVAT.

Picks N evenly spaced frames from every scene in data/scenes/, copies the RGB images to
annotation/to_label/ named  s<scene>_f<frame>.png  (cvat_to_gt.py reads the ids back from
these names), and writes annotation/cvat_labels.json to paste into CVAT's label editor.

Usage:  python tools/prepare_annotation.py --per-scene 8
"""
import argparse, json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-scene", type=int, default=8)
    a = ap.parse_args()

    out = ROOT / "annotation" / "to_label"
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for scene in sorted(p for p in (ROOT / "data" / "scenes").iterdir() if p.is_dir()):
        frames = sorted((scene / "rgb").glob("*.png")) + sorted((scene / "rgb").glob("*.jpg"))
        if not frames:
            continue
        k = min(a.per_scene, len(frames))
        picks = [frames[round(i * (len(frames) - 1) / max(k - 1, 1))] for i in range(k)]
        for f in dict.fromkeys(picks):  # dedupe, keep order
            dst = out / f"s{int(scene.name):06d}_f{int(f.stem):06d}{f.suffix}"
            shutil.copy2(f, dst)
            n += 1
    names = json.loads((ROOT / "data" / "object_names.json").read_text())
    labels = [{"name": name, "attributes": []} for _, name in sorted(names.items(), key=lambda x: int(x[0]))]
    (ROOT / "annotation" / "cvat_labels.json").write_text(json.dumps(labels, indent=2))
    print(f"copied {n} frames to {out}")
    print(f"CVAT labels -> {ROOT / 'annotation' / 'cvat_labels.json'}")


if __name__ == "__main__":
    main()
