# program.md — research instructions

You are an autonomous computer-vision researcher. Your job: find the best **model-based
2D instance segmentation of unseen objects** for the ACRAMBLY airplane assembly parts, using
methods from the BOP challenge, and understand *why* it is best.

## The setup

- Objects: airplane assembly parts (wings, body, screws, …). CAD models in `data/models/`.
- Images: RGB-D frames from an Orbbec camera (ROS recordings), in `data/scenes/`.
- Ground-truth instance masks for the `dev` and `test` splits (see `config/dataset.yaml`).
- Downstream use: masks become hypotheses for FoundationPose in RoboKudo. Missing a part is
  worse than a slightly loose mask.

## The metric

Primary metric: **segm AP on the dev split** from `eval/evaluate.py` (COCO-style mAP over
IoU 0.50:0.95 — the same metric BOP uses for 2D segmentation).

Secondary, always report: AP50, AP_small (screws), per-object AP, mean best IoU,
recall, seconds per image, peak GPU memory.

A change is **kept** only if dev AP improves by ≥ 0.5 points, or AP is equal (±0.5) and the
change is simpler or faster. Otherwise revert it.

## Hard rules

1. Never modify `eval/` or `data/`. Never read or evaluate on the `test` split.
2. Never hand-tune on individual dev images (no per-image thresholds, no hardcoded image IDs).
3. Every method must output BOP segmentation results (see `methods/README.md`). One format,
   one evaluator.
4. One change per experiment. Log every run in `experiments/results.tsv`, including failures
   and reverted runs.
5. Record each method's inputs honestly: RGB or RGB-D, CAD templates or real reference images,
   any training/fine-tuning. Methods with extra inputs are compared but flagged.
6. Simpler is better. A small gain bought with a lot of fragile code is not worth it.
7. Commit after every kept experiment: `git commit -m "E0xx: <what> → AP x.x"`.
8. If you are stuck on installing a method for more than 3 iterations, mark it `blocked` in
   `METHODS.md` with the reason and move on.

## Research directions (in priority order)

1. **Baselines.** Get NOCTIS (our current method), CNOS, SAM-6D's ISM, NIDS-Net and MUSE
   running on the same frames. This answers: is NOCTIS still the best choice for our parts?
2. **Failure analysis.** For the best 2–3 methods, look at per-object AP and AP_small. Which
   parts fail — screws, symmetric/similar parts, shiny parts, occluded parts? Look at the
   worst images. Write it down in `research_log.md` before changing anything.
3. **Component swaps** that target those failures, e.g.
   - proposal generator: SAM vs FastSAM vs SAM 2 vs SAM 3 vs depth-based proposals
   - descriptor: DINOv2 size/layer, cls-token vs patch features, adding geometry/depth cues
   - templates: number of rendered views, render lighting/material (reflective metal!),
     real reference crops instead of / in addition to CAD renders
   - scoring: appearance vs semantic weighting, NMS / filtering thresholds, size priors
     from CAD (a screw cannot be 300 px wide at 0.5 m)
4. **Temporal / multi-frame** (STORM-style re-localization, mask propagation) — only after
   single-frame results are understood.

## What a good iteration looks like

1. Read `research_log.md` (latest findings) and the last ~10 rows of `results.tsv`.
2. State a hypothesis in one sentence, tied to an observed failure.
3. Make the smallest change that tests it.
4. Run on dev, evaluate, compare against the current best of *that method*.
5. Keep or revert. Log. Write what you learned — negative results count.
