# fix_plan.md

## Needs human
(Steps 1–5 of README.md must be done before the loop starts: CAD models, frames,
object_names.json, ground truth + splits, config/dataset.yaml.)

## Phase 1 — setup (one item per iteration)

### Data & evaluation
- [ ] Validate `data/`: models load, scale is mm, camera intrinsics present, GT matches frames
- [ ] Sanity-check the evaluator: evaluate the GT against itself → AP must be 100
- [ ] Write `methods/common/render_templates.py` if needed (shared CAD template rendering, so
      methods that render templates use the same views) — or document each method's own renderer

### Baselines (E001–E006)
- [ ] E001 NOCTIS baseline — install from github.com/code-iai/noctis, wrap in `methods/noctis/run.sh`, evaluate on dev
- [ ] E002 CNOS + SAM
- [ ] E003 CNOS + FastSAM
- [ ] E004 SAM-6D Instance Segmentation Model (ISM), RGB-D
- [ ] E005 NIDS-Net
- [ ] E006 MUSE (check whether code/weights are public first; if not → `blocked`)
- [ ] E006b Depth-NOCTIS (RGB-D; check whether code is public first)

### First comparison
- [ ] Write comparison table (AP, AP50, AP_small, per-object AP, s/img, VRAM) into
      `research_log.md`; pick the 2–3 methods worth tuning

## Phase 2 — research (one experiment per iteration, see program.md)
Candidate experiments to start with (agent adds/reorders based on failure analysis):
- [ ] E007 Failure analysis: per-object / small-object breakdown + worst 10 images, no code change
- [ ] E008 NOCTIS: alternative template selection (more views / real reference crops)
- [ ] E009 RGB vs RGB-D for methods that support both
- [ ] E010 Proposal generator swap (SAM → SAM 2 / SAM 3) in the best pipeline
- [ ] E011 Template rendering with metallic material / varied lighting for reflective parts
- [ ] E012 CAD size prior filter for screws
- [ ] E013 STORM / temporal consistency on sequential frames (only if single-frame plateaus)
