# research_log.md

Append-only. Newest entries at the bottom. Format:

```
## YYYY-MM-DD — <experiment ID or task>
Did: ...
Result: ...
Learned: ...
Next: ...
```

## Context (from the human)
- Current pipeline: RGB → NOCTIS (CustomSamAutomaticMaskGenerator / GroundedSAM proposals →
  DINOv2-style descriptors → semantic + appearance matching → filtering/NMS) → RoboKudo
  hypotheses → FoundationPose.
- Known hard cases: small screws, similar-looking parts, reflective metal, overlapping parts.
- CAD models of all parts are available. Orbbec RGB-D recordings from ROS.
