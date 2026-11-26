# CLAUDE.md

Claude Code reads this file automatically at the start of every session in this folder.

This repo compares BOP-challenge segmentation methods on airplane assembly parts.

- Research rules and goals: `program.md` — follow them.
- Per-iteration loop instructions: `PROMPT.md` (used by `ralph.sh`).
- Current to-do list: `fix_plan.md`. Method status: `METHODS.md`.
- Never edit `eval/evaluate.py`. Never evaluate on the `test` split.
- `data/` is prepared by the human (with your help in interactive sessions only). During the
  Ralph loop, treat `data/` as read-only.
- Heavy runs (GPU) happen on the GPU server, never on the Mac.
