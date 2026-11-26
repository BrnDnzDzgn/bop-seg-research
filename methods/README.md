# Method adapter contract

Each method lives in `methods/<name>/`:

```
methods/<name>/
  run.sh          # entry point (copy from _template/)
  env.md          # how the environment was created (conda env name, CUDA, commit hash)
  upstream/       # cloned original repo (git-ignored)
  patches/        # any changes we made to upstream, as .patch files
```

`run.sh` is called as:

```
methods/<name>/run.sh <split> <out_dir> [extra args]
```

and must write **`<out_dir>/predictions.json`** in BOP 2D segmentation results format — a JSON
list, one entry per detected instance:

```json
{
  "scene_id": 1,
  "image_id": 42,
  "category_id": 3,          // obj_id from data/models
  "score": 0.87,
  "bbox": [x, y, w, h],
  "segmentation": {"size": [H, W], "counts": "<COCO RLE string>"},
  "time": 1.23               // seconds for the whole image (same value for all its detections)
}
```

This is the format CNOS, SAM-6D, NOCTIS and MUSE already produce for BOP submissions, so most
adapters only need to point the method at our data and copy its output.

Also write `<out_dir>/run_info.json`: `{"method", "variant", "inputs": "RGB|RGB-D",
"templates": "cad|real|both", "peak_vram_gb", "commit"}`.
