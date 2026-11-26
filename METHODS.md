# METHODS.md — method registry

Status: `todo` → `installing` → `running` → `evaluated` | `blocked (<reason>)`

All methods below are **model-based unseen-object** approaches (they use CAD models at test
time, no training on our parts) unless noted. Verify repo links and licences before cloning.

| ID | Method | Inputs | Proposals | Matching | Code | Status |
|---|---|---|---|---|---|---|
| noctis | NOCTIS (our current baseline, AICOR Uni Bremen) | RGB, CAD templates | Grounded-SAM 2 | DINOv2 cls + patch features, cyclic thresholding | github.com/code-iai/noctis (install fresh, unmodified) | todo |
| dnoctis | Depth-NOCTIS (BMVC 2025 workshop) — NOCTIS + depth | RGB-D, CAD templates | Grounded-SAM 2 | as NOCTIS + depth cues | check whether code is public (same authors, code-iai) | todo |
| cnos | CNOS (CVPR-W 2023) — BOP's default 2D detections | RGB, CAD templates | SAM or FastSAM | DINOv2 cls-token similarity | github.com/nv-nguyen/cnos (install fresh) | todo |
| sam6d | SAM-6D, Instance Segmentation Model (ISM) only | RGB-D, CAD templates | SAM / FastSAM | semantic + appearance + geometric score | github.com/JiehongLin/SAM-6D | todo |
| nids | NIDS-Net | RGB, CAD templates (or real refs) | Grounding DINO + SAM | foreground-feature averaging + weight adapter | search: "NIDS-Net instance detection segmentation" | todo |
| muse | MUSE (2025) — ranked 1st in BOP 2025 2D tracks, training-free | RGB, CAD multi-view templates | 2D proposals | uncertainty-aware similarity | arXiv 2510.17866 — check for code release | todo |
| storm | STORM (ICML 2026) | RGB(-D), single reference image or CAD renders | attention-based candidate regions | reference-query fusion + tracking verifier | github.com/dengyufuqin/Storm | todo (Phase 2, temporal) |
| sam3-cad | SAM 3 + CAD multi-view cues (anonymous BOP 2025 entry) | RGB, CAD | SAM 3 | — | not public? check BOP leaderboard | todo (watch) |

## Notes on the candidate list

- **Prisma-MPG** was suggested in an earlier brainstorm but could not be found on the BOP
  leaderboard or arXiv. Do not spend time on it unless a paper/repo turns up.
- SAM-6D's ISM is the part we want; its pose-estimation half is irrelevant here (we use
  FoundationPose downstream).
- NOCTIS, CNOS, SAM-6D and MUSE share the same skeleton (proposals → descriptors →
  template matching). Differences are in the proposal model, the descriptor and the scoring —
  which is exactly where Phase 2 component swaps should look.
- BOP 2025 tracks include an **Industrial** group (XYZ-IBD, ITODD-MV, IPD) — closer to our
  metal parts than the household-object datasets. When choosing between methods, prefer
  results on those datasets.

## Per-method notes
(agent: add install commands, gotchas, env name, runtime here)
