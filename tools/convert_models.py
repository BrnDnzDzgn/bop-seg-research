"""Convert CAD meshes to BOP model format in data/models/.

Each input PLY becomes obj_XXXXXX.ply (object id = position in the list, starting at 1),
scaled to millimetres, vertex colours kept. Also writes models_info.json (diameter,
min_x/y/z, size_x/y/z) and data/object_names.json (id -> file name without extension).

Usage (the exact command used for this dataset is in data/README.md):
  python tools/convert_models.py --scale 1000 \
      --models path/BottomWing.ply path/Chassis.ply ... \
      --color Bolt=30,90,140
  --scale 1000      the source meshes are in metres
  --color NAME=R,G,B  replace a model's vertex colour (when the CAD colour != the real part)
Append new models at the END of the list so existing object ids never change.
"""
import argparse, json
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]

ap = argparse.ArgumentParser()
ap.add_argument("--models", nargs="+", required=True, help="PLY files in object-id order")
ap.add_argument("--scale", type=float, default=1.0, help="multiply coordinates (1000 = m -> mm)")
ap.add_argument("--color", nargs="*", default=[], help="NAME=R,G,B overrides")
ap.add_argument("--out", default=str(ROOT / "data" / "models"))
args = ap.parse_args()

colors = {k: [int(c) for c in v.split(",")] for k, v in (s.split("=") for s in args.color)}
out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
info, names = {}, {}
for obj_id, path in enumerate(args.models, start=1):
    path = Path(path).expanduser()
    name = path.stem
    mesh = trimesh.load(path, process=False)
    mesh.apply_scale(args.scale)
    if name in colors:
        mesh.visual.vertex_colors = np.tile(colors[name] + [255], (len(mesh.vertices), 1)).astype(np.uint8)
    mesh.export(out / f"obj_{obj_id:06d}.ply")
    v = mesh.vertices
    hull = mesh.convex_hull.vertices if len(v) > 4 else v
    diameter = float(np.max(np.linalg.norm(hull[:, None] - hull[None], axis=-1)))
    lo, size = v.min(0), v.max(0) - v.min(0)
    info[str(obj_id)] = {"diameter": diameter,
                         "min_x": float(lo[0]), "min_y": float(lo[1]), "min_z": float(lo[2]),
                         "size_x": float(size[0]), "size_y": float(size[1]), "size_z": float(size[2])}
    names[str(obj_id)] = name
    rgb = mesh.visual.vertex_colors[0, :3].tolist()
    print(f"{obj_id:2d} {name:30s} size [mm] {size.round(1)}  diameter {diameter:6.1f}  rgb {rgb}")

(out / "models_info.json").write_text(json.dumps(info, indent=2))
(out.parent / "object_names.json").write_text(json.dumps(names, indent=2))
print(f"wrote {len(names)} models to {out}")
