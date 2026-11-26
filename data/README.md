# data/ — read-only for agents

Use the BOP dataset layout so the upstream methods can read it with minimal glue:

``` 
data/
  models/
    obj_000001.ply ...      # CAD meshes, units = millimetres
    models_info.json        # diameter, min/max extents per object (bop_toolkit can compute it)
  scenes/
    000001/                 # one folder per recording / scene
      rgb/000000.png ...
      depth/000000.png ...  # uint16, scale given in scene_camera.json (depth_scale)
      scene_camera.json     # {"0": {"cam_K": [...9 floats], "depth_scale": 1.0}, ...}
  gt/
    gt_coco.json            # instance masks, COCO format (see below)
  splits/
    dev.txt                 # "<scene_id> <image_id>" per line — agent tunes on these
    test.txt                # held out — human only
  object_names.json         # {"1": "left_wing", "2": "fuselage", "3": "screw_m3", ...}
```

## Ground truth format (`gt/gt_coco.json`)

Standard COCO instance segmentation, with two extra fields on each image so it can be
matched to BOP predictions:

```json
{
  "images": [{"id": 0, "scene_id": 1, "image_id": 0, "width": 1280, "height": 720, "file_name": "000001/rgb/000000.png"}],
  "annotations": [{"id": 0, "image_id": 0, "category_id": 3, "segmentation": {"size": [720,1280], "counts": "..."},
                   "area": 512, "bbox": [x,y,w,h], "iscrowd": 0}],
  "categories": [{"id": 3, "name": "screw_m3"}]
}
```

(`annotations[].image_id` refers to `images[].id`; `images[].image_id` is the BOP frame number.)

## Getting ground truth

You don't write `gt/gt_coco.json` or `splits/` by hand: follow step 4 in the main README
(`tools/prepare_annotation.py` → CVAT → `tools/cvat_to_gt.py`).

## How `models/` was made (23 objects)

Source meshes (metres, vertex-coloured): the 12 airplane parts from
`~/Downloads/datasets/airplane/colored/` and 11 bolts/nuts/holders from
`~/Downloads/battat/colored/`. Ids 1–12 = airplane parts, 13–23 = battat extras.

```bash
O=~/Downloads/datasets/airplane/colored; N=~/Downloads/battat/colored; M=""
for n in BottomWing Chassis FrontWheel MotorGrill Propeller RearWheelLeft RearWheelRight RearWing TopWing UnderBody UpperBody Window; do M="$M $O/$n/$n.ply"; done
for n in Airplane_vertical_holder Bolt BoltHolder HolderBottomWing HolderTopWing HolderUnderBody HolderUpperBody HolderWindow Nut Plane_horizontal_holder Plane_horizontal_holder_tall; do M="$M $N/$n/$n.ply"; done
python tools/convert_models.py --scale 1000 --models $M
```
Add new models at the end of the list so existing ids stay the same.
