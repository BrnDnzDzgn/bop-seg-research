#!/usr/bin/env bash
# Usage: methods/<name>/run.sh <split> <out_dir>
# Produces <out_dir>/predictions.json (BOP segmentation format) and <out_dir>/run_info.json
set -euo pipefail

SPLIT="$1"
OUT="$2"
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
mkdir -p "$OUT"

# 1. activate this method's environment
# conda activate <env_name>

# 2. run the method on the frames listed for this split
#    frame list:  $ROOT/data/splits/$SPLIT.txt   (lines: "<scene_id> <image_id>")
#    CAD models:  $ROOT/data/models/
#    frames:      $ROOT/data/scenes/
# python "$HERE/upstream/..." ...

# 3. convert/copy the output to $OUT/predictions.json

# 4. record peak VRAM etc. in $OUT/run_info.json

echo "TODO: implement $HERE/run.sh" >&2
exit 1
