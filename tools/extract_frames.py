"""Extract synchronized RGB-D frames from ROS 2 bags (.mcap) into BOP scene folders.

For each bag folder: pairs every colour image with the depth image closest in time
(header stamps, max --max-dt-ms apart), keeps every --step-th pair, and writes
  data/scenes/<6-digit scene id>/rgb/<frame>.png      (8-bit RGB, decoded from JPEG)
  data/scenes/<6-digit scene id>/depth/<frame>.png    (uint16, millimetres, aligned to colour)
  data/scenes/<6-digit scene id>/scene_camera.json    (cam_K from colour camera_info, depth_scale 1.0)
and appends to data/scenes/scenes.csv (scene_id, bag name, frames written).
Scene ids follow the sorted bag names, so re-running gives the same ids.

No ROS installation needed:  pip install rosbags opencv-python-headless numpy

Usage:
  python tools/extract_frames.py ~/Downloads/data --bags all_wheels2      # try one bag first
  python tools/extract_frames.py ~/Downloads/data --per-bag 2             # all bags, 2 frames each
"""
import argparse, csv, json
from pathlib import Path

import cv2
import numpy as np
from rosbags.highlevel import AnyReader
from rosbags.typesys import Stores, get_typestore

ROOT = Path(__file__).resolve().parents[1]
COLOR = "/camera/color/image_raw/compressed"
DEPTH = "/camera/depth/image_raw"
INFO = "/camera/color/camera_info"

ap = argparse.ArgumentParser()
ap.add_argument("bag_root", help="folder containing one sub-folder per bag")
ap.add_argument("--bags", nargs="*", help="only these bag names (default: all)")
ap.add_argument("--step", type=int, default=10, help="keep every N-th synchronized pair")
ap.add_argument("--per-bag", type=int, help="instead of --step: keep N evenly spaced pairs per bag "
                "(the recordings are static, so 2 is enough)")
ap.add_argument("--max-dt-ms", type=float, default=20.0)
ap.add_argument("--out", default=str(ROOT / "data" / "scenes"))
args = ap.parse_args()

typestore = get_typestore(Stores.ROS2_HUMBLE)
all_bags = sorted(p.name for p in Path(args.bag_root).expanduser().iterdir() if any(p.glob("*.mcap")))
out_root = Path(args.out); out_root.mkdir(parents=True, exist_ok=True)
rows = []

for scene_id, bag in enumerate(all_bags, start=1):
    if args.bags and bag not in args.bags:
        continue
    colors, depths, K = [], [], None
    with AnyReader([Path(args.bag_root).expanduser() / bag], default_typestore=typestore) as r:
        conns = [c for c in r.connections if c.topic in (COLOR, DEPTH, INFO)]
        for c, _, raw in r.messages(connections=conns):
            m = r.deserialize(raw, c.msgtype)
            stamp = m.header.stamp.sec * 10**9 + m.header.stamp.nanosec
            if c.topic == INFO and K is None:
                K = [float(v) for v in m.k]
            elif c.topic == COLOR:
                colors.append((stamp, bytes(m.data)))
            elif c.topic == DEPTH:
                assert m.encoding == "16UC1", m.encoding
                depths.append((stamp, np.frombuffer(m.data, np.uint16).reshape(m.height, m.width).copy()))
    if not colors or not depths or K is None:
        print(f"{bag}: missing topics, skipped"); continue

    d_stamps = np.array([s for s, _ in depths])
    pairs = []
    for s, jpg in colors:
        j = int(np.argmin(np.abs(d_stamps - s)))
        if abs(d_stamps[j] - s) <= args.max_dt_ms * 1e6:
            pairs.append((jpg, depths[j][1]))
    if args.per_bag:
        k = min(args.per_bag, len(pairs))
        pairs = [pairs[round(i * (len(pairs) - 1) / max(k - 1, 1))] for i in range(k)]
    else:
        pairs = pairs[::args.step]

    scene = out_root / f"{scene_id:06d}"
    (scene / "rgb").mkdir(parents=True, exist_ok=True)
    (scene / "depth").mkdir(parents=True, exist_ok=True)
    cam = {}
    for i, (jpg, depth) in enumerate(pairs):
        bgr = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
        assert bgr.shape[:2] == depth.shape, (bgr.shape, depth.shape)
        cv2.imwrite(str(scene / "rgb" / f"{i:06d}.png"), bgr)
        cv2.imwrite(str(scene / "depth" / f"{i:06d}.png"), depth)
        cam[str(i)] = {"cam_K": K, "depth_scale": 1.0}
    (scene / "scene_camera.json").write_text(json.dumps(cam, indent=1))
    rows.append((f"{scene_id:06d}", bag, len(pairs)))
    print(f"{bag} -> scene {scene_id:06d}: {len(colors)} colour, {len(depths)} depth, "
          f"{len(pairs)} frames written")

index = out_root / "scenes.csv"
old = {}
if index.exists():
    old = {r[0]: r for r in csv.reader(index.open()) if r and r[0] != "scene_id"}
old.update({r[0]: r for r in rows})
with index.open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["scene_id", "bag", "frames"])
    w.writerows(sorted(old.values()))
